# Task tool recommendations — <task ID>

This is an advisory Gate 0 record, **not** a new approval, task spec, skill
registry or evidence that a host command executed. See
[the task recommendation policy](../workflow/TASK-TOOL-RECOMMENDATIONS.md).

**Task / requirement:** <bounded objective and relevant requirement IDs>

**Host and surface:** <Claude Code CLI / Codex CLI / Antigravity App or CLI /
other / NOT_VERIFIED>

## Existing skills

| Registered skill ID | Owner / path | Availability | Reason for this task |
| --- | --- | --- | --- |
| <exact registry ID> | <role and SKILL.md path> | AVAILABLE in repository; host NOT_VERIFIED until checked | <required acceptance criterion> |

Use the minimal set. If none applies, write **No recommendation** rather than
inventing a skill or including the entire registry. Do not mark a skill as
installed in the host merely because it exists in the repo.

## Missing capabilities

| Candidate | Availability | Verified source or evidence | Impact / priority |
| --- | --- | --- | --- |
| None by default | NOT_VERIFIED until the actual environment is checked; NOT_INSTALLED only with evidence | <official/reviewed source, if needed> | <required blocker / optional improvement / not needed> |

**No recommendation:** <none is needed or specific, evidenced gap>. Do not
install, download or connect a missing integration without authority.

## Native commands

| Exact command | Host / surface | Reason / outcome | Verified availability |
| --- | --- | --- | --- |
| `/goal <concrete outcome and test condition>` or `none` | <host> | <why it benefits this task> | <AVAILABLE / NOT_VERIFIED> |

Recommend no more than three commands; command availability and syntax must
match the actual host. `/goal` is not a skill or substitute for Gate review.

## Model and effort

| Phase | Model / tier | Effort | Availability | Reason |
| --- | --- | --- | --- | --- |
| Plan / execute / review | <model supported by chosen host, or conditional tier> | <low / medium / high / supported higher tier> | <AVAILABLE / NOT_VERIFIED> | <task difficulty and evidence needs> |

## Availability and consent

- Availability check: <registry command, host observation or availability unknown>.
- Added skills: NONE unless separately authorized and verified.
- Model setting changes: NONE unless actually requested/applied in a supported host.
- Publication, installation, paid service or credential changes: NOT_AUTHORIZED
  unless separately evidenced.
- Follow-up rule: update only on changed scope or observed tool availability;
  do not repeat previously delivered suggestions for an unchanged task.
