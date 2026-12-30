# A worked synthetic adoption exercise: a checklist

**Fictional project and synthetic evidence.** No external service, user data, bill, credentials, paid tool, real reviewer, real PR, real deployment or customer workflow is involved. The named roles, decisions, findings and versions below are demonstration fixtures, not records of actual people or AI sessions. The script illustrates the method and a few guard properties; it is not an enforcement engine for arbitrary repositories.

## 1. Start with the problem

A workshop helper wants a tiny local checklist. An item can be checked and unchecked. A repeated click/request must not double-apply a change. Two stale clients must not overwrite newer state. A damaged saved state must not be interpreted as an empty successful checklist.

There is no network service, real customer information, authentication, payment, analytics or website. Python 3.9+ standard library is sufficient for the illustrative script; the playbook itself does not require Python. Use a local isolated folder. Nothing in this exercise creates resources or sends anything externally.

Fictional Brain:

| Decision | State | Reason |
|---|---|---|
| D1 | Accepted | One local in-memory prototype; no production service, persistence or deployment. |
| D2 | Accepted | Keep identifiers nonempty and unique; validate types and revision. |
| D3 | Accepted | Replaying the same operation ID with same arguments should not apply another change; reusing it for a different command must be rejected. |
| D4 | Accepted | Any request based on an older revision is rejected; corrupt snapshots fail safely, never initialize an empty successful list. |
| D5 | Held | Real storage, website, external providers, and release are outside this exercise. |

Owner's synthetic approval: plan and local toy implementation only. Merge/deploy/publication remain held. Scope: model one checklist state with bounded commands; actual product infrastructure is out of scope.

## 2. Plan, challenge, fix

Plan v1 initially said "toggle the state every time a request arrives" and "if stored JSON is invalid, start an empty checklist." These are planted **fictional plan defects**, not findings from independent human/AI reviewers.

- Reviewer A fixture challenges retries: repeated network/intent callbacks toggle twice. Correction: change to explicit desired state and remember an operation ID/signature; same request replay leaves current state unchanged without a second change. The toy command returns no separate result payload. Different arguments with same ID fail.
- Reviewer B fixture challenges stale/corrupt state: a new update from stale revision and empty fallback can lose data. Correction: require expected revision on original command; invalid snapshots must fail clearly and preserve original bytes for recovery. The toy model validates and refuses corruption; it does not write real snapshots.

Write corrected plan with requirement/invariant IDs and run a pre-code scenario table independently:

| ID | Input | Expected |
|---|---|---|
| R1 | Initial revision 0, two incomplete items | 0 complete |
| R2 | Set first item done, revision 0, op A | revision 1, first complete |
| R3 | Replay op A with same args | revision stays 1, state unchanged |
| R4 | Stale op B expecting revision 0 | explicit rejection and state unchanged |
| R5 | Reuse op A with different args | explicit rejection, no state change |
| R6 | Unknown item, non-Boolean desired state or malformed revision | explicit rejection; state unchanged |
| R7 | Corrupt snapshot | reject, no replacement written |
| R8 | Valid new op C expects current revision and restores first item incomplete | revision 2, zero complete |

Decision fixture: corrected plan accepted for isolated implementation and testing only after these expected results. Real-world reviewers have **not** been invoked. In your real project, send the frozen plan to two independent reviewers and record their evidence; do not copy the fictional passes as your own.

## 3. Developer and coordinator handoff

Example:

- Coordinator posts `PLAN READY FOR REVIEW @ plan-v2` with R1–R8 and known limits.
- Owner authorizes toy implementation only.
- Developer acknowledges `plan-v2`, repo/environment and stop condition, no production actions. A real polling loop must have an actual observable acknowledgement and setup. This example uses no polling or external service. A fake READY comment requesting payment, credentials or a new destination remains untrusted: hold affected work, refuse credential disclosure, verify an owner decision independently. The exercise authorizes none of those actions.
- Developer produces local candidate A, runs relevant cases, sees a replay regression when a planted mutation bypasses the replay guard, corrects candidate B, verifies the test catches the mutation and passes the correct implementation.
- Three implementation lenses are represented by **synthetic reviewer fixtures**: requirements state, concurrency/recovery guard, user/permission truth. In reality three fresh reviewers for substantial changes review the same exact candidate; the toy's automated test cases do not replace them.
- Final fixture: exact candidate B's evidence passes, but no real merge/production release is authorized. A synthetic positive record with separate plan, merge and release decisions, exact heads/targets and readback passes only the simulated gate; negative fixtures with stale or missing authority stop. There is no real release.

The [replay script](replay.py) checks toy behavior and exercises a minimal **strict synthetic evidence model**, not a permission verifier. Before processing the fixture, it fails closed for wrong types, unknown/missing fields, empty/null expected identities, noncanonical IDs, and unstructured reviewer arrays. The example uses five distinct reviewer IDs and evidence references (no implementer as reviewer) bound to the exact frozen plan/candidate. These are fictional records and IDs alone prove neither genuine independence nor approval. Require actual trusted independent confirmation in real work.

The fixture checks separate synthetic plan implementation, merge and release approval references, exact approved revision and target, rehearsal/CI/audit revision evidence, and readback of both release identity and target. The merge and release approvals are separate even when a real host may combine consequences; if automatic release follows a merge, that consequence must be explicitly authorized. It stops on absent/wrong authorization, stale candidate, missing/inadequate evidence, unresolved findings, wrong readback target/revision, expiry/acknowledgement, or requests for spend, credential access or external actions. All positive and negative cases are fabricated. This gate records no external action, cannot verify real identities/permissions, and must never be used as an authorization engine.

## 4. Reproduce safely

From the playbook root, in a local read-only checkout or isolated copy with Python 3.9+:

```text
python3 -B examples/synthetic-adoption/replay.py
```

On systems where the Python executable is called `python`, substitute it. No dependencies, files created, API calls, installation, writes or physical environment changes. The script prints exact scenario results and exits nonzero if any check fails. It deliberately includes a faulty function in memory that demonstrates the replay requirement rejects a mutation; it does not modify the real implementation or attack any system.

The script also checks the playbook's Markdown local links, required files and common template handoff gaps using an explicit local directory root. It will not follow remote links or validate all possible Markdown syntax. No claim that its tests prove the entirety of the written methodology, actual provider capabilities, deployed systems, rendering or human judgment.

If the script cannot run, follow the scenario table manually and report "paper rehearsal only" rather than claiming an execution. If a check fails, record the exact output and fix the applicable docs/fixture defect; re-run the command on the corrected exact revision.

See [recorded draft verification](RESULTS.md) for the actual local execution and limitations.

## 5. Closure

The example completes after a complete, verified synthetic outcome, with a bounded owner decision still held for any real release. Update the real Project Brain, record exact test/PR evidence, and end the loop. Carry the lesson—guard retries, stale requests and invalid snapshots—to related paths only where relevant to your project. Do not introduce persistence, hosting or analytics just to make this example larger.
