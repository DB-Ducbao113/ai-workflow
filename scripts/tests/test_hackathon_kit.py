"""Hackathon 24h: deterministic CLI and local readiness negative checks.

No organizer claim, network, Git mutations, app deployment or live
browser automation is performed by these tests.
"""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
KIT_PATH = ROOT / "scripts/hackathon-kit.py"
SPEC = importlib.util.spec_from_file_location("aco_hackathon_kit", KIT_PATH)
kit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(kit)


class HackathonKitTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="aco-hackathon-fixture-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "workspace"
        self.root.mkdir()

    def put(self, name, content):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content if isinstance(content, bytes) else content.encode())
        return file

    def start(self, team=4):
        return kit.init(self.root, "Fictional Campus Demo Sprint", team)

    def prepare(self, *, reviewed=True):
        self.start()
        self.put("inputs/challenge.md", "Synthetic water fountain reporter brief.\n")
        kit.bind(self.root, "challenge", "inputs/challenge.md")
        for number in range(1, 4):
            name = f"AC-{number:02d}"
            kit.add_acceptance(self.root, name, "One expected visible interface outcome " + name)
            self.put(f"tests/evidence-{name}.log",
                     f"CASE={name} EXPECTED=success ACTUAL=success\nEXIT_CODE=0\n")
            kit.record_case(self.root, name, "PASS", f"tests/evidence-{name}.log",
                            "Observed expected local test result: case " + name)
        for name, ext in (("demo", "html"), ("runbook", "md"),
                          ("pitch", "md"), ("fallback", "txt")):
            self.put(f"deliverables/{name}.{ext}",
                     f"Demo artifact for {name}; synthetic data only.\n")
            kit.bind_artifact(self.root, name, f"deliverables/{name}.{ext}")
        if reviewed:
            self.put("qa/independent-review.md",
                     "Other reviewer inspected fixture source and tests; NOT authenticated.\n")
            kit.bind_review(self.root, "qa/independent-review.md")

    def test_init_team_size_and_local_private_state(self):
        state = self.start(3)
        self.assertEqual(state["team_size"], 3)
        self.assertEqual(state["duration_hours"], 24)
        self.assertIsNone(state["rules"])
        self.assertIsNone(state["challenge"])
        self.assertEqual(kit.state_file(self.root).stat().st_mode & 0o777, 0o600)
        self.assertTrue((self.root / ".hackathon/.gitignore").is_file())

    def test_invalid_team_sizes_are_blocked(self):
        for size in (0, 1, 2, 6, 200):
            with self.subTest(size=size):
                with self.assertRaises(kit.KitError):
                    kit.init(self.root, "Synthetic Hackathon 24 hours", size)
        self.assertFalse(kit.state_file(self.root).exists())

    def test_existing_session_not_clobbered(self):
        self.start()
        before = kit.state_file(self.root).read_bytes()
        with self.assertRaises(kit.KitError):
            self.start()
        self.assertEqual(before, kit.state_file(self.root).read_bytes())

    def test_no_source_no_criteria_no_artifacts_is_blocked(self):
        self.start()
        summary = kit.preflight(self.root, "rehearsal")
        self.assertEqual(summary["status"], "BLOCKED")
        self.assertTrue(summary["summary"]["blocked"] > 2)
        self.assertEqual(summary["canonical_gate"], "NOT_VERIFIED")

    def test_synthetic_complete_rehearsal_preflight(self):
        self.prepare()
        result = kit.preflight(self.root, "rehearsal")
        self.assertEqual(result["status"], "LOCAL_PREFLIGHT_PASS")
        self.assertEqual(result["summary"]["blocked"], 0)
        self.assertEqual(result["external_eligibility"], "UNVERIFIED")
        self.assertEqual(result["official_submission"], "NOT_VERIFIED")
        self.assertEqual(result["canonical_gate"], "NOT_VERIFIED")

    def test_synthetic_rehearsal_never_implies_official_contest_readiness(self):
        self.prepare()
        result = kit.preflight(self.root, "contest")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("ORGANIZER_RULE_COPY", [x["check"] for x in
                       result["checks"] if x["status"] == "BLOCKED"])

    def test_source_file_copy_and_review_still_do_not_authenticate_organizer(self):
        self.prepare()
        self.put("inputs/rules.md", "Unverified sample organizer rules for fixture.\n")
        kit.bind(self.root, "rules", "inputs/rules.md")
        result = kit.preflight(self.root, "contest")
        self.assertEqual(result["status"], "BLOCKED")
        # A new rules revision invalidates every old case and review even
        # if the brief and previous test log bytes themselves did not change.
        for number in range(1, 4):
            identifier = f"AC-{number:02d}"
            kit.record_case(self.root, identifier, "PASS",
                            f"tests/evidence-{identifier}.log",
                            "Rechecked against new rules for " + identifier)
        kit.bind_review(self.root, "qa/independent-review.md")
        result = kit.preflight(self.root, "contest")
        self.assertEqual(result["status"], "LOCAL_PREFLIGHT_PASS")
        self.assertEqual(result["external_eligibility"], "UNVERIFIED")
        self.assertEqual(result["canonical_gate"], "NOT_VERIFIED")

    def test_changed_rules_or_challenge_invalidate_preflight(self):
        self.prepare()
        self.put("inputs/challenge.md", "New and different sponsor conditions.\n")
        result = kit.preflight(self.root, "rehearsal")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("CHALLENGE_SOURCE", [x["check"] for x in
                       result["checks"] if x["status"] == "BLOCKED"])

    def test_rebinding_new_challenge_invalidates_old_tests_and_review(self):
        self.prepare()
        self.put("inputs/new-challenge.md", "New organizer prompt now has different product requirements.\n")
        kit.bind(self.root, "challenge", "inputs/new-challenge.md")
        result = kit.preflight(self.root, "rehearsal")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("CASE_AC-01", [x["check"] for x in
                      result["checks"] if x["status"] == "BLOCKED"])
        self.assertIn("INDEPENDENT_REVIEW_RECORD", [x["check"] for x in
                      result["checks"] if x["status"] == "BLOCKED"])

    def test_rebinding_changed_demo_invalidates_old_review(self):
        self.prepare()
        self.put("deliverables/new-demo.html", "New demo contains different functionality.\n")
        kit.bind_artifact(self.root, "demo", "deliverables/new-demo.html")
        result = kit.preflight(self.root, "rehearsal")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("INDEPENDENT_REVIEW_RECORD", [x["check"] for x in
                      result["checks"] if x["status"] == "BLOCKED"])

    def test_two_acceptance_cases_cannot_share_same_test_evidence(self):
        self.prepare()
        with self.assertRaises(kit.KitError):
            kit.record_case(self.root, "AC-02", "PASS",
                            "tests/evidence-AC-01.log",
                            "Copying an old PASS case does not verify a different requirement")

    def test_failed_case_blocks_even_if_other_cases_pass(self):
        self.prepare()
        kit.record_case(self.root, "AC-02", "FAIL", "tests/evidence-AC-02.log",
                        "Observed validation failed as expected in a negative run")
        result = kit.preflight(self.root, "rehearsal")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("CASE_AC-02", [x["check"] for x in
                       result["checks"] if x["status"] == "BLOCKED"])

    def test_no_case_can_be_added_twice(self):
        self.start()
        kit.add_acceptance(self.root, "AC-01", "One happy path is demonstrated")
        with self.assertRaises(kit.KitError):
            kit.add_acceptance(self.root, "AC-01", "New easier acceptance dropped by developer")

    def test_missing_or_outside_evidence_rejected(self):
        self.start()
        kit.add_acceptance(self.root, "AC-01", "The user sees the correct result")
        for bad in ("missing.log", "../outside.log"):
            with self.subTest(bad=bad):
                with self.assertRaises(kit.KitError):
                    kit.record_case(self.root, "AC-01", "PASS", bad,
                                    "A claimed result without verified test evidence")

    def test_changed_test_evidence_invalidates_preflight(self):
        self.prepare()
        self.put("tests/evidence-AC-01.log", "Replaced test result after the initial observation.\n")
        result = kit.preflight(self.root, "rehearsal")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("CASE_AC-01", [x["check"] for x in
                       result["checks"] if x["status"] == "BLOCKED"])

    def test_missing_review_blocks(self):
        self.prepare(reviewed=False)
        result = kit.preflight(self.root, "rehearsal")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("INDEPENDENT_REVIEW_RECORD", [x["check"] for x in
                       result["checks"] if x["status"] == "BLOCKED"])

    def test_review_same_as_test_output_is_blocked(self):
        self.prepare(reviewed=False)
        with self.assertRaises(kit.KitError):
            kit.bind_review(self.root, "tests/evidence-AC-01.log")

    def test_reusing_identical_deliverable_for_multiple_roles_is_blocked(self):
        self.start()
        self.put("deliverables/a.md", "identical content reused for pitch and runbook\n")
        self.put("deliverables/b.md", "identical content reused for pitch and runbook\n")
        kit.bind_artifact(self.root, "pitch", "deliverables/a.md")
        with self.assertRaisesRegex(kit.KitError, "Distinct deliverables"):
            kit.bind_artifact(self.root, "runbook", "deliverables/b.md")

    def test_review_mutation_detected(self):
        self.prepare()
        self.put("qa/independent-review.md", "Modified post-review.\n")
        self.assertEqual(kit.preflight(self.root, "rehearsal")["status"], "BLOCKED")

    def test_deliverable_source_map_denied(self):
        self.prepare()
        self.put("deliverables/map.map", "{\"private\": true}")
        kit.bind_artifact(self.root, "demo", "deliverables/map.map")
        self.assertEqual(kit.preflight(self.root, "rehearsal")["status"], "BLOCKED")

    def test_deliverable_secret_denied_and_no_leak_in_message(self):
        self.prepare()
        secret = "ghp_" + "A" * 38
        self.put("deliverables/demo.html", "<html>" + secret + "</html>")
        kit.bind_artifact(self.root, "demo", "deliverables/demo.html")
        report = kit.preflight(self.root, "rehearsal")
        self.assertEqual(report["status"], "BLOCKED")
        self.assertNotIn(secret, json.dumps(report))

    def test_source_mapping_url_denied(self):
        self.prepare()
        self.put("deliverables/demo.html", "<script>//# sourceMappingURL=secret.map</script>")
        kit.bind_artifact(self.root, "demo", "deliverables/demo.html")
        self.assertEqual(kit.preflight(self.root, "rehearsal")["status"], "BLOCKED")

    def test_archive_disguised_as_html_is_not_published(self):
        self.prepare()
        hidden = b"PK\x03\x04" + b"fictional hidden proprietary archive data"
        self.assertFalse(kit.inspect_payload("deliverables/demo.html", hidden)[0])
        self.put("deliverables/demo.html", hidden)
        kit.bind_artifact(self.root, "demo", "deliverables/demo.html")
        report = kit.preflight(self.root, "rehearsal")
        self.assertEqual(report["status"], "BLOCKED")
        output = Path(self.temp.name) / "archive-attack.zip"
        with self.assertRaises(kit.KitError):
            kit.create_bundle(self.root, output, "rehearsal")
        self.assertFalse(output.exists())

    def test_bundler_refuses_intervening_session_state_change(self):
        self.prepare()
        original = kit._preflight_unlocked

        def modify_after_pass(root, profile):
            result = original(root, profile)
            self.assertEqual(result["status"], "LOCAL_PREFLIGHT_PASS")
            # Out-of-band local same-UID metadata tampering after preflight.
            state = kit.read_state(root)
            state["acceptance"]["AC-01"]["result"] = "FAIL"
            kit.store_state(root, state)
            return result

        archive = Path(self.temp.name) / "stale-state.zip"
        with mock.patch.object(kit, "_preflight_unlocked", side_effect=modify_after_pass):
            with self.assertRaises(kit.KitError):
                kit.create_bundle(self.root, archive, "rehearsal")
        self.assertFalse(archive.exists())

    def test_symlink_evidence_denied(self):
        self.start()
        self.put("inputs/original.md", "Synthetic challenge text.\n")
        (self.root / "inputs/linked.md").symlink_to("original.md")
        with self.assertRaises(kit.KitError):
            kit.bind(self.root, "challenge", "inputs/linked.md")

    def test_artifact_must_not_leave_workspace(self):
        self.start()
        external = Path(self.temp.name) / "outside.txt"
        external.write_text("Not authorized for distribution.\n")
        with self.assertRaises(kit.KitError):
            kit.bind_artifact(self.root, "runbook", str(external))

    def test_session_and_git_internal_state_cannot_be_evidence(self):
        self.start()
        with self.assertRaises(kit.KitError):
            kit.bind(self.root, "challenge", ".hackathon/session.json")
        self.put(".git/README.md", "private git administrative note.\n")
        with self.assertRaises(kit.KitError):
            kit.bind_artifact(self.root, "runbook", ".git/README.md")

    def test_local_bundle_contains_only_declared_deliverables(self):
        self.prepare()
        self.put("private/.env", "PROTECTED=do-not-export\n")
        dest = Path(self.temp.name) / "rehearsal.zip"
        result = kit.create_bundle(self.root, dest, "rehearsal")
        self.assertEqual(result["status"], "LOCAL_BUNDLE_CREATED")
        self.assertEqual(result["external_submission"], "NOT_PERFORMED")
        with ZipFile(dest) as z:
            names = z.namelist()
            self.assertEqual(len(names), 5)
            self.assertIn("LOCAL-MANIFEST.json", names)
            self.assertTrue(all(n.startswith("deliverables/") or n == "LOCAL-MANIFEST.json"
                                for n in names))
            self.assertNotIn(".env", " ".join(names))
            manifest = json.loads(z.read("LOCAL-MANIFEST.json"))
            self.assertEqual(manifest["official_submission"], "NOT_VERIFIED")

    def test_bundle_refuses_missing_rules_in_contest_mode(self):
        self.prepare()
        dest = Path(self.temp.name) / "contest.zip"
        with self.assertRaises(kit.KitError):
            kit.create_bundle(self.root, dest, "contest")
        self.assertFalse(dest.exists())

    def test_bundle_refuses_existing_output(self):
        self.prepare()
        dest = Path(self.temp.name) / "existing.zip"
        dest.write_text("private previous output must not be overwritten")
        with self.assertRaises(kit.KitError):
            kit.create_bundle(self.root, dest, "rehearsal")
        self.assertEqual(dest.read_text(), "private previous output must not be overwritten")

    def test_phase_has_explicit_fixed_boundaries(self):
        self.assertEqual(kit.current_phase(0)["phase"], "brief")
        self.assertEqual(kit.current_phase(13)["phase"], "integration")
        self.assertEqual(kit.current_phase(18)["phase"], "hardening")
        self.assertEqual(kit.current_phase(23)["phase"], "submission")
        self.assertEqual(kit.current_phase(24)["phase"], "finished")
        for hour in (-1, 25):
            with self.assertRaises(kit.KitError):
                kit.current_phase(hour)

    def test_cli_negative_exit_code_and_json_scope(self):
        self.start()
        command = [sys.executable, str(KIT_PATH), "--root", str(self.root),
                   "check", "--profile", "contest"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        data = json.loads(result.stdout)
        self.assertEqual(data["status"], "BLOCKED")
        self.assertEqual(data["official_submission"], "NOT_VERIFIED")

    def test_cli_rehearsal_positive_exit_code(self):
        self.prepare()
        command = [sys.executable, str(KIT_PATH), "--root", str(self.root),
                   "check", "--profile", "rehearsal"]
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "LOCAL_PREFLIGHT_PASS")

    def test_real_cli_end_to_end_workflow_without_event_submission(self):
        def cli(*arguments, success=True):
            result = subprocess.run(
                [sys.executable, str(KIT_PATH), "--root", str(self.root), *arguments],
                capture_output=True, text=True
            )
            if success:
                self.assertEqual(result.returncode, 0, result.stderr)
            return result

        self.put("challenge.txt", "Clearly synthetic organizer prompt for CLI rehearsal.\n")
        self.put("case.txt", "CASE=AC-01\nEXPECTED=user sees result\nACTUAL=result shown\nEXIT_CODE=0\n")
        artifacts = {}
        for key, suffix in (("demo", "html"), ("pitch", "md"),
                            ("runbook", "md"), ("fallback", "txt")):
            filename = f"{key}.{suffix}"
            self.put(filename, f"Original synthetic fixture artifact {key}.\n")
            artifacts[key] = filename
        self.put("review.md", "External reviewer label is not authenticated.\n")
        cli("init", "--event", "Synthetic CLI End to End Sprint", "--team-size", "3")
        cli("bind-source", "--kind", "challenge", "--file", "challenge.txt")
        cli("add-ac", "--id", "AC-01",
            "--expected", "The input is processed into a visible success outcome")
        cli("record-case", "--id", "AC-01", "--result", "PASS",
            "--evidence", "case.txt",
            "--observed", "Test command captured actual synthetic local result")
        for key, filename in artifacts.items():
            cli("bind-artifact", "--kind", key, "--file", filename)
        cli("bind-review", "--file", "review.md")
        parsed = json.loads(cli("check", "--profile", "rehearsal").stdout)
        self.assertEqual(parsed["status"], "LOCAL_PREFLIGHT_PASS")
        self.assertEqual(parsed["canonical_gate"], "NOT_VERIFIED")
        official = json.loads(cli("check", "--profile", "contest", success=False).stdout)
        self.assertEqual(official["status"], "BLOCKED")
        zip_path = self.root / "output" / "synthetic-rehearsal.zip"
        packaged = json.loads(cli("bundle", "--profile", "rehearsal",
                                  "--output", str(zip_path)).stdout)
        self.assertEqual(packaged["external_submission"], "NOT_PERFORMED")
        self.assertEqual(packaged["status"], "LOCAL_BUNDLE_CREATED")
        with ZipFile(zip_path) as zipped:
            self.assertEqual(len(zipped.namelist()), 5)
            self.assertNotIn("challenge.txt", zipped.namelist())
            self.assertEqual(json.loads(zipped.read("LOCAL-MANIFEST.json"))
                             ["official_submission"], "NOT_VERIFIED")

    def test_concurrent_cli_updates_do_not_lose_distinct_acceptance_items(self):
        self.start()
        self.put("challenge.md", "Clearly synthetic initial challenge for concurrent updates.\n")
        kit.bind(self.root, "challenge", "challenge.md")
        pending = []
        for number in range(1, 7):
            pending.append(subprocess.Popen(
                [sys.executable, str(KIT_PATH), "--root", str(self.root),
                 "add-ac", "--id", f"AC-{number:02d}", "--expected",
                 f"User sees correct behavior number {number} after input"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
        for process in pending:
            stdout, stderr = process.communicate(timeout=15)
            self.assertEqual(process.returncode, 0, stderr + stdout)
        self.assertEqual(len(kit.read_state(self.root)["acceptance"]), 6)

    def test_concurrent_cli_initialization_has_one_owner(self):
        other = Path(self.temp.name) / "init-race"
        commands = [sys.executable, str(KIT_PATH), "--root", str(other),
                    "init", "--event", "Synthetic concurrent init sprint", "--team-size", "4"]
        first = subprocess.Popen(commands, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True)
        second = subprocess.Popen(commands, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True)
        output1 = first.communicate(timeout=15)
        output2 = second.communicate(timeout=15)
        self.assertEqual(sorted((first.returncode, second.returncode)), [0, 2])
        self.assertEqual(kit.read_state(other)["team_size"], 4)

    def test_bundler_rechecks_exact_bytes_if_modified_after_preflight(self):
        self.prepare()
        original = kit._preflight_unlocked
        credential = "ghp_" + "A" * 40

        def hostile_swap(root, profile):
            baseline = original(root, profile)
            self.assertEqual(baseline["status"], "LOCAL_PREFLIGHT_PASS")
            self.put("deliverables/demo.html", "<html>" + credential + "</html>\n")
            # Simulates a same-UID process editing the data and editable
            # session file even though legitimate CLI operations are locked.
            state = kit.read_state(root)
            state["artifacts"]["demo"] = kit.snapshot(root, "deliverables/demo.html")
            kit.store_state(root, state)
            return baseline

        output = Path(self.temp.name) / "hostile.zip"
        with mock.patch.object(kit, "_preflight_unlocked", side_effect=hostile_swap):
            with self.assertRaises(kit.KitError):
                kit.create_bundle(self.root, output, "rehearsal")
        self.assertFalse(output.exists())

    def test_tampered_state_fails_closed(self):
        self.start()
        file = kit.state_file(self.root)
        file.write_text("not JSON")
        with self.assertRaises(kit.KitError):
            kit.preflight(self.root, "rehearsal")


if __name__ == "__main__":
    unittest.main()
