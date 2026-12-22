# Skill behavioral evaluation evidence

Use when testing skill decisions, not when certifying a product built with a skill. Existing evals/evals.json files are scenarios/rubrics; their existence or repository validation is not execution.

## Prepare, execute and review

1. Create the actual task intake and STATUS, initialize its registered _qa scope with task-artifact-cleanup.py, and choose a fresh run directory inside it. Select the skill directories and cases appropriate to the change.
2. Run the provider-neutral helper (from the core root), for example:

~~~sh
python3 scripts/skill-evals.py prepare --skill skills/ui-ux-design --output tasks/<task-id>/_qa/behavior-run
~~~

Use repeated --skill for multiple core or installed/pack source directories, and repeated --case skill-name/id for a bounded subset. An unselected case is not evaluated. The command only prepares inputs: PREPARED_NOT_RUN is never a behavioral PASS. No API/provider/network request, subprocess command from a scenario, package installation or worker starts automatically.

3. Give a separate evaluator only each inputs/*.json, the named skill entrypoint/relevant references and authorized raw fixtures. Do not disclose plan.json, the rubric, intended answer or suspected failure. Execute through an already authorized agent/model environment, or a human using the skill; preserve its actual raw response at the plan's responses/*.md path and record observed evaluator/run/turn provenance. The maintenance maker must not invent responses or write expected answers into response files. Real product tests requested inside a scenario still require their own tools and authorization; planning is not execution.
4. An independent reviewer reads plan.json and the preserved responses, evaluates every expectation semantically, and creates reviews.json using the schema below. A quoted phrase must substantiate its criterion; keyword presence alone is insufficient. FAIL/NOT_RUN entries need specific reasons; preserve first failures and create a new prepared run after source changes. Independently review changes and their evidence before gate closure.
5. Run the report command. Retain its output and the raw artifacts. Missing or invalid evidence returns nonzero; a passing report checks supplied evidence consistency, not the truth of self-declared identities or judgment. The orchestrator must observe actual dispatch and review, not trust a fabricated receipt.

~~~sh
python3 scripts/skill-evals.py report tasks/<task-id>/_qa/behavior-run --reviews tasks/<task-id>/_qa/behavior-run/reviews.json
~~~

## Review schema

~~~json
{
  "schema_version": 1,
  "run_id": "copy actual plan run_id",
  "evaluator": "observed evaluator identity",
  "reviewer": "different observed reviewer identity",
  "cases": [{
    "key": "ui-ux-design/1",
    "execution_id": "actual task/turn/run source",
    "response_sha256": "actual SHA-256 of the preserved raw response bytes",
    "checks": [{"index": 0, "status": "PASS", "evidence": "exact substantive quote from this response"}]
  }]
}
~~~

Include all selected cases and every expectation, zero-indexed once each. Allowed criterion states are PASS, FAIL and NOT_RUN. Indices refer to the unmodified plan rubric. Passing evidence must quote actual response text; semantic adequacy remains the independent reviewer's responsibility. Role labels or distinct strings cannot authenticate real reviewer independence.

The helper binds entrypoint, references, scripts, eval definition and declared fixture files with digests, verifies input/response identity, rejects duplicate or incomplete reviews and detects changed/added relevant source files. The evidence directory uses local source paths, so moving it requires preparing a fresh run against verified sources. Changes outside these captured files (such as inherited workspace policies, asset libraries or application behavior) need their own identity/evidence record; this is not a complete model-context snapshot. Source changes invalidate the run; do not weaken or rewrite rubrics/receipts to turn failures green.

## Conclusions and limits

Report independently: repository/metadata checks; deterministic helper tests; behavioral cases and their criterion-level results; real product browser/device/assistive/performance evidence; user acceptance; installation/publication. Scenarios that ask only for a plan can pass on a good, honestly unexecuted plan. That does not imply the plan's product tests ran. Mark unavailable provider/device/access checks NOT_RUN/BLOCKED, continue independent work, and keep unrelated skills unevaluated rather than claiming suite-wide PASS.
