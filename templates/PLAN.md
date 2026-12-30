# Implementation plan — [increment ID / title]

State: [draft / revised / plan approved]  
Owner / author / scope decision / exact base SHA:  
Applicable Project Brain + decision/requirement references:  
Risk tier and justification: [full / light]  
Authorization & stop point:

## 1. Goal and acceptance
- Human/business outcome; success and out of scope.
- Acceptance IDs: concise observable conditions, expected behavior, forbidden behavior.
- Existing requirements, rules, prior work and gaps; resolve conflicts with named authority.
- Existing baseline and user journey; distinguish prototype vs production.

## 2. Proposed change
- Small coherent increment(s), dependencies/order, architecture and alternatives considered.
- Affected and unchanged interfaces/data/source paths/ownership boundaries; contracts, states, concurrency, error/recovery, compatibility and data lifecycle.
- UI/UX, accessibility, design, copy/locales, legal/rights, privacy/security, performance, brand and any other relevant gates. Mark justified N/A rather than silently omit.
- Environment, synthetic fixtures, external dependency/licensing/spend/permission limits.
- Rollback/restore and production trigger awareness; no actual release authorization implied.

## 3. Scenario matrix (expected before implementation)

| Scenario ID | Requirement | Synthetic inputs/state | Expected result / invariant | Instrument proposed |
|---|---|---|---|---|
| S-001 happy | R-001 | [fictional] | [independently derived] | [unit / journey] |
| S-002 negative/boundary | R-002 | [fixture] | [reject / safe] | [appropriate check] |
| S-003 recovery/overlap | R-003 | [fixture] | [preserve invariant] | [appropriate check] |

Add empty, malformed, bounds, failure, retries, concurrency, corruption, recovery, adjacent regression, rights/access and user-facing states when relevant. Include randomized combinations/seeds only if helpful; state time cap and expected oracle.

## 4. Independent plan challenge (substantial scope)
Freeze plan candidate: [exact ref]  
Reviewer A and B: [independence/context, actual date, evidence]  
| Finding | Requirement / evidence | Severity | Disposition (accept/adapt/reject with reason) | Correction / test / owner |
|---|---|---|---|---|

No reviewer vote overrides a proven blocker. Resolve applicable material findings. If independent review unavailable, record unmet gate/negotiate appropriate safe path; don't invent review.

## 5. Pre-implementation rehearsal
Expected matrix result and actual observed outcome at simulated scope; failures and changes; seed/iteration and limitations where used. This is not implementation evidence. Link [test evidence](TEST_EVIDENCE.md).

## 6. Decision
- Plan gate: [pass within scope / fix needed / owner decision / not verified]
- Owner/delegation authorizes: [what specifically, date, exact candidate]
- Implementation, merge/deploy, real data or spend: distinguish what is approved, held or forbidden.
- Next owner/action and stop. A plan approved for code does not equal release approval.
