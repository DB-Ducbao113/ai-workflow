# UX writing and content acceptance

Use when designing or changing user-visible language, including a text-only change that alters meaning, comprehension, action or recovery. A typo correction can follow the content fast lane; changing consent, promises, business meaning or flow goes to the relevant owner. UI/UX owns presentation and voice; BA owns product rules, Security owns sensitive disclosures, and QA verifies the approved behavior/copy.

## Content decisions

In the design handoff record the audience/languages, desired voice and contextual tone, terminology glossary and approved product claims. Use familiar concrete words and consistent names for the same action. Keep critical meaning visible rather than hiding it in placeholders, tooltips or truncated text. Match accessible names to visible labels and include visible wording in the accessible name where required.

Maintain a scoped copy table: string/key, screen/state, intent, approved visible text, accessible name/announcement if different, interpolation/plural rules, destination/action, locale and verification case. Reuse existing localization keys and content ownership. Do not introduce a translation provider or invent legal/product claims.

| Surface | Required decision and check |
| --- | --- |
| Heading/navigation | Explain the user's location/task and use the same term at entry, destination and back path. Check scan hierarchy and deep-link context. |
| Label/helper | Persistent descriptive label; expected format, units and constraints before submission when useful. Required/optional meaning is consistent. Placeholder examples never replace the label. |
| Primary action | Verb and object/outcome where needed, such as Save address or Send invitation; ambiguous Continue is justified by visible context. State price/destructive consequences before the action when required by the spec. |
| Validation | Name the problematic field or value and actionable fix in user language. Associate field errors and summary links with controls, preserve input and focus appropriately. Do not expose backend traces or blame the user. |
| Service/network failure | Explain the known failure and available retry/recovery. Distinguish failed, pending and unknown outcomes; never promise a save/payment succeeded without confirmation. Route retry/idempotency behavior to the contract owner. |
| Loading/progress | State the ongoing action and cancellation/continuation when supported. No invented percentage or completion time; avoid repeated disruptive announcements. |
| Empty/no results | Distinguish first use from no matches or insufficient access, and give a reachable next step suited to that cause. |
| Success | Confirm what completed and the next step; avoid redundant celebration on every small interaction. |
| Disabled/destructive | Explain unavailable prerequisites where needed. Confirm meaningful consequences or offer undo according to requirements; button text matches the actual operation. |
| Conflict/session/permission | Explain what is preserved, what needs user attention and the allowed recovery. Do not invent merge policy or imply permission was granted when denied. |

## Localization and typography with actual copy

Use supported language data and actual strings, not English placeholders. Check Vietnamese diacritics/glyph fallback when Vietnamese is supported; long labels, multi-line wrapping, plurals/zero, interpolation, dates/time zones, currency/numbers, RTL and mixed-direction text when relevant. Pseudo-localization expansion is a stress test, not proof of translation quality; no fixed +30% length guarantees fit. Keep critical CTA, errors, consent and navigation meaning readable at narrow widths and large text. Do not solve overflow by shrinking type, hiding meaning or changing the action label without review.

## Cases to derive before implementation

For each changed content behavior define expected exact meaning and observable outcome, then select relevant cases:
- Valid action: visible label, accessible name, actual action and destination agree.
- Invalid/missing/boundary input: understandable associated error, entered values retained, correction and resubmission succeed.
- Network timeout with uncertain outcome: honest status and safe recovery; no contradictory success message or duplicate operation.
- Empty vs filtered vs denied state: distinct cause and actionable next step.
- Long supported-locale strings, dynamic values and large text: no loss of essential wording or blocked action.
- Screen reader/keyboard journey: name, order, focus and error/status feedback support completing the task; automation-only output does not establish assistive usability.

Review copy in the running UI with real data as well as in the table. Record comprehension observations from representative user testing when available; editorial review does not prove usability with users. Content approval, runtime verification and user acceptance are separate.

## Reference targets

Authored guidance, not copied content. Live retrieval was unavailable on 2026-12-22; verify current component guidance when applying it.
- [GOV.UK error messages](https://design-system.service.gov.uk/components/error-message/): specific, actionable errors and field association.
- [WAI form notifications](https://www.w3.org/WAI/tutorials/forms/notifications/): validation, feedback and accessible notification patterns.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/): Labels or Instructions, Error Identification/Suggestion, Label in Name, Language and Status Messages; apply relevant levels and exceptions.
