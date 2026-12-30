# Skill behavioral evaluation evidence

Use when testing skill decisions, not when certifying a product built with a skill. Existing evals/evals.json files are scenarios/rubrics; their existence or repository validation is not execution.

## Prepare, execute and review

1. Create the actual task intake and STATUS, initialize its registered _qa scope with task-artifact-cleanup.py, and choose a fresh run directory inside it. Select the skill directories and cases appropriate to the change.
2. Run the provider-neutral helper (from the core root), for example:

~~~sh
python3 scripts/skill-evals.py prepare --skill skills/ui-ux-design --output tasks/<task-id>/_qa/behavior-run
~~~

For the entire local registry, use a fresh output path. Use canonical repository directories rather than host symlinks.

~~~sh
python3 scripts/skill-evals.py prepare --registered --output tasks/<task-id>/_qa/registered-run
~~~

This checks for at least two distinct prompts per registered skill before writing.
A skill's own `evals/evals.json` takes precedence. For a registered skill without
one, add the skill ID and its list of cases to [the shared scenarios](../evals/registered.json).
Each case needs a unique ID within the skill, a prompt and nonempty expectations.
Keep fixtures relative to the skill. The shared file keeps pack sources intact.
Version changed scenarios before preparing a fresh run and preserve their prior
definitions and completed evidence. See `evals/CHANGELOG.md` for the current BA
fixture, hypothesis-driven Game rubric and local specialist additions. A version
field records provenance; it does not approve a rubric or replace independent
review. Never rewrite historical grades against a changed scenario.
A newly registered skill without coverage stops preparation and names the gap.
For a single scenario, add `--case business-analyst/2`. The report groups selected
case counts by skill. It checks the registered source list and selected keys for
runs prepared with this option. Retain the original plan separately for comparison.
This is a consistency check, not tamper-proof storage.

Use repeated --skill for multiple core or installed/pack source directories, and repeated --case skill-name/id for a bounded subset. An unselected case is not evaluated. The command only prepares inputs: PREPARED_NOT_RUN is never a behavioral PASS. No API/provider/network request, subprocess command from a scenario, package installation or worker starts automatically.

3. Give a separate evaluator only each inputs/*.json, the named skill entrypoint/relevant references and authorized raw fixtures. Do not disclose plan.json, the rubric, intended answer or suspected failure. Execute through an already authorized agent/model environment, or a human using the skill; preserve its actual raw response at the plan's responses/*.md path and record observed evaluator/run/turn provenance. The maintenance maker must not invent responses or write expected answers into response files. Real product tests requested inside a scenario still require their own tools and authorization; planning is not execution.

   For source-use evidence, the parent initializes the capture helper after
   preparation and before dispatch. Only initialization reads the private plan;
   its rubric-free index is safe for the evaluator. Run commands serially:

   ~~~sh
   python3 scripts/skill-eval-capture.py init <run> --evaluator <observed-worker-id>
   python3 scripts/skill-eval-capture.py begin <run> <skill/id>
   python3 scripts/skill-eval-capture.py sources <run> <absolute-reference-path>
   python3 scripts/skill-eval-capture.py save <run> < answer.json
   python3 scripts/skill-eval-capture.py verify <run>
   ~~~

   The begin command emits and hashes the input and mandatory skill bytes per case;
   sources emits only frozen allowed references/scripts/fixtures for that case.
   The answer.json contains exactly key, the raw answer, and the actual host
   execution_id. A supplied source list is rejected. Missing mandatory emissions,
   source/input drift, or an existing first answer prevents saving; verification
   also checks the preserved responses and all recorded source hashes. Keep the
   index/state and actual host observations with the run. An incomplete capture
   cannot establish source-use PASS even if semantic grades pass. The helper
   records emitted bytes, not comprehension or authenticated identities; the
   parent independently confirms host/tool delivery, evaluator independence and
   semantic review. Do not retrofit a missing historical read with a new event.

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
