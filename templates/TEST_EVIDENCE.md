# Verification evidence — [candidate / task ID]

Status: [PASS within tested scope / FAIL / NOT VERIFIED]  
Exact base/head or artifact ID/hash / clean state:  
Environment, runtime/tool versions, test data class:  
Author / reviewer / date:  
Applicable requirements / plan / gate references:

| Case | Requirement / independent oracle | Fixture or condition (synthetic) | Expected | Observed | Instrument/command, exit/result | Verdict / limit |
|---|---|---|---|---|---|---|
| S-001 | R-001 | [input/state] | [derived] | [actual] | [evidence] | [PASS/FAIL/N/A/NOT VERIFIED] |

- Happy/negative/empty/boundary/invalid combinations, integration/E2E, state/concurrency, retry/failure/corruption/recovery and rollback as relevant.
- Numeric/time/source truth and assumptions independently derived where important.
- Seed/iterations, distributions/invariants, counterexample reproduction and targeted re-run (if randomized).
- Actual mechanical commands, exit codes, counts/skips, exact head and CI/workflow; sanitized link to raw evidence when useful.
- Visual/accessibility/locale actual runtime/preview widths/states; coverage limitation.
- What was not tested and why; no claimed device/production/independent test that was not run.
- If hosted CI is not configured/required: N/A hosted, run applicable local checks. If required hosted CI fails/unavailable: what failed, whether authorized local equivalence exists, full exact-head workflow replicated and environment differences; do not bypass enforced requirements.

## Confirmed defect → guard
| Finding/requirement | Reproduction and failing check | Repair / exact revision | Passing result and sabotage proof (disposable copy) | Similar cases searched/found; guard name / owner |
|---|---|---|---|---|

A passing assertion can pin wrong behavior; trace a load-bearing test to independently specified expected result. A test that doesn't observe the change is not a guard. No production sabotage, no live customer data, no unsafe environment escape, no secret-bearing evidence.

## Final rehearsal and disposition
Name exact candidate, complete affected suite, meaningful failure/recovery cases, remaining risks, scope limit, next owner and stop condition. Review is not merge/release approval.
