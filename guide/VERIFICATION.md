# Verification and adversarial testing

**Tests are a way to learn what is true, not a certificate.** Run checks that can fail for the wrong behavior, use an independent expected outcome, and show what was not covered. Work in isolated environments with fictional/sanitized data and authorized test tools. Never attempt destructive probing, sabotage, real transactions or customer-state modifications in production.

## Before implementation: rehearse the plan

Choose named acceptance conditions. Write the expected result before implementation or independently derive it from the product requirement. Walk actual user/business flows and data/state seams. Use small representative tables, state diagrams or executable fixtures as useful. Ask:
- Happy path, empty/zero, invalid/missing/non-finite/maximum input, unexpected combination, error/timeout, stale data and retry?
- Are time, currency, units and assumptions explicit? Could two different interpretations produce the same-looking result?
- Does the plan handle repeated requests, reordering, competing edits, lost connectivity, restart, corruption and rollback?
- What does the user see and can they recover? Are rights, consent, access, visibility and disclosures preserved?
- Does the change affect another surface, locale, data consumer, analytics signal or release trigger?
- Is this feasible within the actual time, equipment and access constraints?

Use [the evidence template](../templates/TEST_EVIDENCE.md) to capture scenario ID, requirement ID, fixture, expected, observed, instrument, outcome and limits. Mark pre-implementation checks as model/spec rehearsals, not implementation test results.

## After implementation: test the exact candidate

| Class | What it proves (scoped) | Example |
|---|---|---|
| Unit | Isolated rule or transformation works against known expectation | Values at min/max, empty, invalid, exact formula from independent oracle |
| Integration / contract | Adjacent services/modules exchange the right state/data and recover appropriately | Duplicate events, unauthorized actor, old version payload, transient failure |
| End-to-end | A representative user journey works in a real built environment | First-time state, keyboard/mobile and failure/undo; verify actual UI and resulting data |
| Mechanical / static | Some syntax, dependency, style, type, build and policy constraints | Actual full suite exit codes, lint/type/build, security dependency check and scan scope |
| Adversarial / mutation ("sabotage") | A load-bearing test notices an intentionally wrong behavior | In a separate authorized disposable copy, introduce a small known bug, confirm the intended test fails, remove mutation, restore candidate and verify exact hash |
| Recovery / corruption | Invalid or damaged state fails safely and recovery preserves approved invariants | Parse broken fixture; crash/restart, lost response, divergent version, retry without duplicate writes |
| Visual / factual | Real output and claims match actual behavior and design | Actual preview widths, labels, alt, locale, contrast, navigation, source timestamps |
| System coherence | The new increment fits with other increments and owned constraints | Repeated path across boundaries, policy consistency, cache/refresh/storage/seams |

A test that inspects nothing, matches an empty set, shares the implementation's mistaken formula, or passes all invalid cases offers little evidence. A strong assertion can still defend the wrong behavior, so trace high-risk expected results back to a named requirement and not just existing code. When two methods agree, consider whether they share an assumption or implementation defect.

### Randomized simulation, when useful

For combination-heavy behavior (many state transitions, timing, numeric ranges, input grids or failure sequences), deterministic property-based testing and Monte Carlo-style randomized sampling can reveal unexpected combinations. They complement—not replace—chosen edge cases, state transitions, requirements review, and real integration testing.

State the hypothesis/invariants, distribution/coverage, bounds, seed(s), iteration count and independent expected/oracle. Record counterexamples precisely; each known counterexample becomes a fixed regression case. Repeat using the same seed after correction to prove reproduction and use additional seeds where useful. Do not infer probabilities or guarantees about production from unrepresentative synthetic samples. A mathematical requirement should often be tested against an independent calculation or exact identity, not solely randomized output. Stop at the agreed compute/time cap.

### Lesson-to-regression rule

1. Confirm defect and requirement; preserve sanitized reproduction.
2. Write a test/check that fails while the bug exists. If already fixed, demonstrate the check catches the defect using an isolated copy, then restore exact candidate.
3. Apply focused fix; prove test passes and nearby invariants still hold.
4. Search for the mechanism elsewhere (explicit search, files/states covered); fix related cases or register with owner.
5. Retain a meaningful automatic guard when possible (type, input validation, assertion, integration/E2E, lint/static check). If genuinely non-automatable, add a mandatory human review step and explain the limit. A note alone does not detect recurrence.

## Evidence must bind to the candidate

Record base and exact head, environment/tool versions, clean-state check, commands, actual exit status, actual output summary and counts, test fixtures/deterministic seeds, skipped/unavailable checks, scope and remaining limitations. Use complete logs where available, sanitize sensitive material before committing or sharing. Never allow a truncated command or ignored failure code to represent green. If command has multiple stages, verify each required exit code. Collect hashes or file IDs for generated deliverables when useful; do not claim an old hash verifies a changed file.

Run final required full CI/relevant tests on the exact candidate. Hosted CI status may be stale, wrong branch or missing jobs: check real head and complete required runs. If there is no hosted CI and no required hosted workflow for the project, record hosted CI as N/A explicitly and run all applicable local checks. If required hosted CI is unavailable (not merely nonexistent) and existing owner policy permits local equivalence, reproduce full required workflow on exact head and state environment differences, exact commands and results; branch protection still applies. No rerouting around required checks.

For real UI/deployments, record actual preview/production version+URL, browser/width/environment, responsive/relevant functionality, accessibility/locale/failure checks, known untested runtime/device states. Only review authorized read-only live surfaces; real destructive tests are not allowed. A merged PR or healthy HTTP response alone is not evidence every path works.

## Honest result vocabulary

- **PASS:** specific instrument/command, expected vs observed result, candidate/version, scope limits.
- **FAIL:** demonstrated deviation or failed required check, blocking status and next owner.
- **N/A:** explain why this change does not touch that surface (a diff/readback or relevant proof).
- **NOT VERIFIED:** inaccessible source, unavailable runner, simulated-only evidence, external service not checked; do not reinterpret as PASS.
- **Hypothesis:** plausible risk not reproduced, clear proposed test or owner risk decision.
- **Fixed:** confirmed defect corrected and verified at new exact candidate; retain regression proof.
- **Release approved:** explicit owner/delegated authorization; separate from technical pass.

If reviews disagree, reconcile by requirements and reproducible evidence, not votes. Preserve withdrawn/incorrect findings honestly. Avoid repeated costly review if nothing relevant changed; required gates must still cover the exact final candidate.
