# The workflow: plan, challenge, build, verify, decide

The purpose is to get meaningful work done with less rework—not to produce more paperwork. Keep increments small, make the status observable, and scale review to the actual risk. A design-only project can use the same approach with prototype/asset evidence instead of CI.

## A tiny non-code path

For a low-risk non-code task (idea exploration, draft copy, paper prototype), a private note can be the first artifact: goal, allowed scope, acceptance checklist, actual evidence, next owner and stop. Review the content and decisions directly; a PR, programming language or CI installation is unnecessary until it serves the project. If copy/design changes the actual offer, permissions, rights, truth, accessibility or publication, the relevant authority/review gates still apply. Never call an untested concept a working or published product.

## Step 0 — Discover and establish authority

Read the relevant existing Project Brain, decisions, requirements, code, prior PRs, and standards. Start in breadth (what depends on this, who owns it) and then depth (exact paths, interfaces, state and acceptance constraints). A missing/inaccessible source is not evidence that no rule exists. Resolve genuine contradictions or gaps with the named owner; a stale implementation that contradicts a clear decision is a defect, not a new policy choice.

For a new project, agree a small first outcome, constraints, access, budget, safe environment, decision rights, rollback and stop point. Do not treat a brainstorm as a build authorization.

## Step 1 — Plan before changing code

Check for an existing implementation plan first. If one is suitable, correct/extend it rather than write a duplicate. If not, create one using [the plan template](../templates/PLAN.md). Cover user/business rules and journeys, data model and invariants, integration/seams, affected/unaffected surfaces, code architecture, applicable legal/privacy/security/UI/UX/design/voice/brand and accessibility checks, failure/recovery modes, tests, dependencies, acceptance/rollback and sequencing. For a real product, identify what must be true at launch versus a prototype; avoid production-scale refactoring for a low-risk prototype unless required for safety.

For substantial changes, have **two independent plan reviewers** challenge the same frozen revision, separately, before they see each other's findings. Ask for concrete contradictions, gaps, infeasible assertions, boundary failures, risk and falsifiable acceptance checks. The author analyses each finding (accept, adapt, reject with evidence; unresolved blockers remain) and corrects the plan. Reviewers are not votes; twelve enthusiastic summaries cannot outweigh one demonstrated critical defect.

Use a focused recheck of changed high-risk or disputed areas if needed; no automatic endless review rounds. Only after the review findings are resolved to an acceptable extent and the **named plan gate** is satisfied may implementation start. For a trivial non-risky change, a short plan and appropriate lighter review are enough; see below.

Run a synthetic **pre-implementation rehearsal** against the plan: walk real journeys, edge and failure scenarios on paper or as deterministic fixtures, compare proposed outputs with an independent oracle, identify where the requirements contradict each other. For meaningful uncertainty, try bounded randomized combinations with reproducible seeds. Use only fictional/sanitized data. Record expected results before running any implementation.

## Step 2 — Implementation in small increments

Create or reuse the authorized feature/fix branch; base it on the intended clean target commit. One coherent increment per PR. Keep unrelated changes separate; document the actual design tradeoff and deviations (new business behavior needs approval). Prefer reuse, simple interfaces and stable ownership boundaries. Preserve existing user behavior and data unless the approved scope explicitly changes it. Keep test fixtures isolated. Do not add dependencies, external integrations, new analytics or real credentials just because they are convenient.

Run applicable local checks at implementation milestones. Capture the exact commit/working tree state and complete command outcomes, not summaries alone. Use a clean target with only intended changes and review the staged diff before commit; `git status` should contain no unrelated changes at the stated checkpoint. Do not discard, overwrite or stash other people's work without authorization.

## Step 3 — Independent implementation audits

When a substantial coherent scope is complete, ask **three independent reviewers** (people or fresh isolated assistant contexts) to inspect the exact candidate and evidence. Example perspectives:
1. requirement/truth, correctness, data handling and state invariants;
2. architecture, integration, race/rollback, security and privacy;
3. user journey, accessibility/UX/design/communication/brand and regression.

These are lenses, not silos. Review in breadth and depth and consider interactions with previous increments. A reviewer who cannot actually run tests should say so and provide scoped read-only observations. Don't relabel an author self-check as independent.

Analyze and disposition findings, fix those confirmed or accepted, and prove the correction against the approved requirement and relevant controls. A defect must leave a durable guard: reproduce failing before fix (or prove the post-fix test rejects a deliberately reintroduced fault in an isolated copy), repair, pass, and search adjacent cases. Retain the cheapest meaningful regression signal. Never weaken a gate or change the expected output solely to make a failing suite green.

Run a final synthetic rehearsal after fixes. Use evidence appropriate to the actual change: unit/integration/end-to-end, failure/recovery, accessibility/UI regression, security/policy, system interaction, exact requirements. Full tests on the final candidate and a clean commit-bound check are different from a report of old passing tests.

## Step 4 — Gate the exact candidate

A PR review record is a concise evidence-backed handoff (see [review and decision](../templates/REVIEW_AND_DECISION.md)). Record exact head, compares/base, commands and results, known gaps, applicable quality gates, risks, stop and rollback. CI must pass on the candidate that will be merged and with the required environment; verify the base is current and evidence corresponds to the exact final candidate. Do not use an old green badge, a previously published build or an untested merged head as proof.

If the project has **no hosted CI** and no required hosted workflow, name that fact as N/A for hosted CI; still run the applicable local build, test, static or review checks and record their evidence. Do not invent a CI badge or install CI merely to satisfy this guide. If required hosted CI exists but fails or is unavailable, that is not N/A: record the failure or limitation.

If required hosted CI cannot run, record the reason and ask whether the owner's established process permits locally reproducing the **full required** suite against the exact head under an appropriate equivalent environment. Keep differences explicit; run every required applicable job locally, record evidence in the PR, and respect server-side branch protection. Do not disable/bypass required checks, fabricate results or announce release if merge is blocked. If preview/runtime evidence is required but unavailable, record the unmet gate and stop at the safe boundary.

Review and approval are different:
- [Quality gates](ARCHITECTURE_AND_QUALITY.md) judge actual scope with evidence, failing independently; they do not grant new permissions.
- A reviewer can say `PASS (tested scope)` and still recommend an owner decision.
- Owner (or an explicit named bounded delegation) grants merge/release permission. If auto-deploy triggers when merging, approve the combined consequence before merge.
- In a batch/multi-increment update, review end-to-end seams and coherence, not just each isolated PR. A change can pass unit checks yet conflict with another feature, locale or data lifecycle.

## Step 5 — Preview, release and confirm (when authorized)

For UI or product changes, validate the actual agreed preview, without real user data or unintended production services. Inspect responsive views and changed interactions; compare approved baseline where relevant. If external preview is unnecessary or not authorized, use local evidence. Do not loosen protection to test.
 
After explicit authorization, merge the exact approved candidate via the agreed workflow. Never assume merge is publication. Verify the actual merged revision/tree and—if a release is approved—deployment ID, target, timestamp/artifact and read-only smoke tests. If preview or production state differs from the candidate, record and stop; don't silently release a replacement. A failed post-release check requires containment, owner notification and an approved rollback/safe recovery plan. No unauthorized production edits or rollback. Shared state and live customer data remain protected.

Only after verification:
- Update the Brain with completed evidence, open risks, decisions, and the next owner.
- Preserve meaningful artifacts, acceptance records and reproducible failure evidence.
- Mark the lane done or awaiting specific owner decision; stop any temporary watch.
- Clean branches/worktrees only if merged/abandoned state and ownership are verified, no uncommitted/unmerged user work or dependency exists, evidence retained, deletion authorized. Do not force-delete branches, rewrite history or clean someone else's workspace. A PR being closed is not proof its code was merged.

## Full vs light path

| Area | Light (eligible only if no consequential behavior or exposure changes) | Full (default for substantial or uncertain risk) |
|---|---|---|
| Plan | Short acceptance criteria, one appropriate reviewer if material | Implementation plan, two independent challenges |
| Rehearsal | Small relevant happy/failure check or explicit justified N/A | Complete affected matrix, including boundary/negative/recovery; deterministic randomized combinations where useful |
| Implementation review | Self-check plus proportionate independent review (one or two where warranted) | Three independent auditors across frozen candidate, fixes and focused proof |
| Always | Scoped authorization, correct exact artifact, appropriate tests, truthful evidence, privacy/security/accessibility/rights where affected, separate merge/release decision | Same minimum rules plus all applicable risk controls |
| Examples | Local typo, doc-only change, a straightforward nonbehavioral visual adjustment with approved copy | Authentication, permissions, money/regulated behavior, privacy/consent, production data, critical calculations, concurrency/migrations/deletions, meaningful new UX flow or large cross-system changes |

Never use light path just because a file is Markdown or a diff is small: legal wording, claims, system permission change, user-facing navigation, privacy event and migration may be high-risk. If the risk is unclear, use the full path or pause for a decision. Independent review is a deliberate requirement during substantive work, not a guarantee of finding all problems. Document known limits openly.

## Finished means observable

The owner asked for an outcome, not a process ritual. For each increment be able to answer:
- What problem was solved and which requirements prove it?
- What exact version was reviewed, tested and accepted, and what was not tested?
- What changed, what did not, and what still might fail?
- If release was authorized, what actually shipped and how verified?
- What is the next owner/action; is the loop still needed?
