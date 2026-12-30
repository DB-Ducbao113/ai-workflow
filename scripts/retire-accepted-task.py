#!/usr/bin/env python3
"""Guarded King of Tokyo task retirement. Default is read-only preflight.

The operator must have witnessed task-specific user acceptance. No inference
from dates, a COMPLETE heading, or a previous unrelated chat is permitted.
"""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from datetime import datetime, timezone

REQUIRED = ('Technical closure: COMPLETE', 'Worker state: QUIESCENT')
BLOCKED = re.compile(r'\b(?:RETIREMENT_PENDING|CLEANUP_BLOCKED|IN_PROGRESS|REWORK|BLOCKED|WAITING_USER|NOT_RUN|STALE|PENDING)\b', re.I)

class UnsafeRetirement(Exception):
    pass

def require(ok, message):
    if not ok:
        raise UnsafeRetirement(message)

def text_file(path):
    require(path.is_file() and not path.is_symlink(), f'Missing/unsafe file: {path.name}')
    return path.read_text(encoding='utf-8')

def scan_tree(path):
    total = 0
    count = 0
    for root, dirs, files in os.walk(path, followlinks=False):
        for name in dirs + files:
            item = Path(root) / name
            mode = item.lstat().st_mode
            require(stat.S_ISREG(mode) or stat.S_ISDIR(mode), f'Unsafe entry: {item}')
            if stat.S_ISREG(mode):
                total += item.stat().st_size
                count += 1
    return count, total

def preflight(repo, task_name):
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{2,120}', task_name) is not None, 'Invalid task ID')
    task_root = repo / 'tasks'
    require(task_root.is_dir() and not task_root.is_symlink(), 'Missing/unsafe tasks root')
    task = task_root / task_name
    require(task.is_dir() and not task.is_symlink(), 'Missing/unsafe task directory')
    status = text_file(task / 'STATUS.md')
    approval = text_file(task / 'APPROVAL.md')
    require(all(value in status for value in REQUIRED), 'Task has not recorded technical completion and quiescent workers')
    require(not BLOCKED.search(status), 'Status contains unresolved/blocking work')
    require(re.search(r'^Decision:\s*USER_APPROVED\s*$', approval, re.M), 'Missing explicit USER_APPROVED')
    require(re.search(r'^Task ID:\s*' + re.escape(task_name) + r'\s*$', approval, re.M), 'Approval task ID mismatch')
    require(re.search(r'^Approval source:\s*\S+', approval, re.M), 'Missing approval source')
    require(re.search(r'^Approval quote:\s*\S+', approval, re.M), 'Missing user acceptance quote')
    require(re.search(r'^Approved at:\s*\d{4}-\d{2}-\d{2}', approval, re.M), 'Missing approval date')
    receipt = task / 'RETIREMENT-READY.md'
    ready = text_file(receipt)
    require('Gate verification: PASS' in ready, 'Independent gate verification not recorded')
    require('Deliverables preserved: YES' in ready, 'Deliverables not confirmed preserved')
    require('Dependencies cleared: YES' in ready, 'References/dependencies not cleared')
    require('Workers inactive: YES' in ready, 'Active worker status not verified')
    require('Ledger verification: PASS' in ready, 'Canonical ledger verification not recorded')
    ledger_files = ('dispatch-plan.json', 'loop-plan.json', 'loop-state.json')
    if any((task / name).exists() for name in ledger_files):
        require(all((task / name).is_file() for name in ledger_files), 'Partial canonical ledger; cannot verify completion')
        verifier = Path(__file__).with_name('execution-loop.py')
        result = subprocess.run([sys.executable, str(verifier), str(task), 'assert-complete'],
                                capture_output=True, text=True, timeout=30)
        require(result.returncode == 0, 'Canonical ledger assert-complete did not PASS')
    count, size = scan_tree(task)
    archive = repo / 'tasks-archive'
    require(not archive.is_symlink(), 'Unsafe archive directory')
    require(not (archive / (task_name + '.md')).exists(), 'Closure receipt already exists')
    return task, archive, count, size

def delete_directory_fd(parent_fd, name):
    flags = os.O_RDONLY | os.O_DIRECTORY | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(name, flags, dir_fd=parent_fd)
    try:
        for entry in os.scandir(fd):
            mode = entry.stat(follow_symlinks=False).st_mode
            if stat.S_ISDIR(mode):
                delete_directory_fd(fd, entry.name)
            elif stat.S_ISREG(mode):
                os.unlink(entry.name, dir_fd=fd)
            else:
                raise UnsafeRetirement(f'Unsafe entry during deletion: {entry.name}')
    finally:
        os.close(fd)
    os.rmdir(name, dir_fd=parent_fd)

def run(args):
    repo = Path(args.repo).resolve(strict=True)
    require(not (repo / 'tasks').is_symlink(), 'Symlinked tasks root')
    if not args.apply:
        task, _, count, size = preflight(repo, args.task)
        print(json.dumps({'task': args.task, 'status': 'ELIGIBLE', 'files': count, 'bytes': size}, ensure_ascii=False))
        return
    lock = repo / 'tasks' / '.retirement.lock'
    fd = os.open(lock, os.O_CREAT | os.O_RDWR | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        task, archive, count, size = preflight(repo, args.task)
        info = {'task': args.task, 'status': 'ELIGIBLE', 'files': count, 'bytes': size}
        require(args.confirm_user_approval and args.confirm_workers_quiescent,
                'Apply requires observed user approval and independently confirmed quiescent workers')
        archive.mkdir(exist_ok=True)
        # Receipt lives outside the deleted directory. Write it before retirement.
        receipt = archive / (args.task + '.md')
        receipt_content = (f'# Retired task: {args.task}\n\nStatus: RETIRING\n'
                           f'Files: {count}\nBytes: {size}\n'
                           f'Retired at: {datetime.now(timezone.utc).isoformat()}\n'
                           'Verified gates, user acceptance, preserved deliverables, and worker quiescence recorded in task preflight.\n')
        with open(receipt, 'x', encoding='utf-8') as stream:
            stream.write(receipt_content)
            stream.flush()
            os.fsync(stream.fileno())
        root_fd = os.open(repo / 'tasks', os.O_RDONLY | os.O_DIRECTORY | getattr(os, 'O_NOFOLLOW', 0))
        quarantine = '.retiring-' + args.task
        try:
            require(not (repo / 'tasks' / quarantine).exists(), 'Quarantine already exists')
            os.rename(args.task, quarantine, src_dir_fd=root_fd, dst_dir_fd=root_fd)
            delete_directory_fd(root_fd, quarantine)
        finally:
            os.close(root_fd)
        require(not task.exists(), 'Task directory remains after retirement')
        receipt.write_text(receipt_content.replace('Status: RETIRING', 'Status: RETIRED'), encoding='utf-8')
        print(json.dumps({**info, 'status': 'RETIRED', 'receipt': str(receipt)}, ensure_ascii=False))
    finally:
        os.close(fd)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, help='King of Tokyo repository root')
    parser.add_argument('--task', help='Exact task directory name')
    parser.add_argument('--scan', action='store_true', help='Read-only inventory of every task and its retirement blockers')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--confirm-user-approval', action='store_true')
    parser.add_argument('--confirm-workers-quiescent', action='store_true')
    args = parser.parse_args()
    try:
        if args.scan:
            require(not args.apply, '--scan cannot apply deletions')
            repo = Path(args.repo).resolve(strict=True)
            root = repo / 'tasks'
            require(root.is_dir() and not root.is_symlink(), 'Unsafe tasks root')
            results = []
            for entry in sorted(root.iterdir()):
                if not entry.is_dir() or entry.is_symlink():
                    continue
                try:
                    _, _, count, size = preflight(repo, entry.name)
                    results.append({'task': entry.name, 'status': 'ELIGIBLE', 'files': count, 'bytes': size})
                except UnsafeRetirement as error:
                    results.append({'task': entry.name, 'status': 'RETIREMENT_PENDING', 'reason': str(error)})
            print(json.dumps({'tasks': results, 'eligible': sum(x['status'] == 'ELIGIBLE' for x in results)}, ensure_ascii=False, indent=2))
            return 0
        require(args.task is not None, '--task is required unless --scan is set')
        run(args)
    except (UnsafeRetirement, OSError, ValueError) as error:
        print(json.dumps({'status': 'RETIREMENT_PENDING', 'reason': str(error)}, ensure_ascii=False))
        return 2
    return 0

if __name__ == '__main__':
    sys.exit(main())
