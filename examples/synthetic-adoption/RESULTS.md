# Synthetic adoption exercise — draft evidence

Date: 2026-12-30  
Scope: local candidate playbook, no external services, no real reviewer sessions in the toy exercise, no merge/deployment/publication.  
Command from kit root: `python3 -B examples/synthetic-adoption/replay.py`.  
Environment: Python 3.12.16, standard library.

## Initial and corrected runs

The initial local exercise returned exit 0, **31 PASS / 0 FAIL**. It exercised the fictional checklist requirements, an intentional in-memory replay mutation, 14 simple synthetic workflow gate conditions and three starter-kit checks. A document review also found a small prose mismatch: replay was said to “return current state” even though the toy method has no return payload. The wording was corrected to say that replay leaves current state unchanged.

Independent challenge of that first candidate identified substantive false passes: strings like "false" could act as true Boolean evidence; reviewer strings could pass array counts; whitespace aliases could appear distinct; missing/empty agreeing candidate identities could pass; and the positive fixture omitted separate approved-plan authorization and exact release target/readback identity. Those failures exposed a weak teaching example, not a production issue; the first passing run must not be treated as sufficient proof.

The corrected synthetic fixture validates a strict explicit evidence shape, real Boolean types and canonical nonempty IDs, distinct reviewer/evidence records bound to the frozen plan/candidate, no implementer self-review, a separately recorded owner/delegated plan decision, exact candidate-based and target-specific merge/release approvals, and matching final readback target and head. It rejects unknown/missing/malformed fields and out-of-scope requests for spend, credentials or external actions. All identities and evidence references in the exercise are fabricated; schema validity is never independent proof of real authority.

The documentation also adds an explicit untrusted/malformed handoff stop procedure, safe manual relay when reading/access is unavailable, bootstrap using only the minimum files or approved excerpts, a tiny non-code path and the distinction between nonexistent hosted CI and required-but-unavailable hosted CI.

The first revised run correctly exposed one obsolete documentation field check after the review template split merge and release approval: **135 PASS / 1 FAIL**. That check was updated to require both new explicit headings and the independently verified authority field rather than the removed combined label. Additional regression checks verify cross-phase evidence reuse and the bootstrap/handoff/CI boundaries.

**Final corrected local run:** exit 0, **138 PASS / 0 FAIL**. It includes the original checklist/intentional mutation tests, positive and adversarial synthetic gate fixtures for plan approval, reviewer integrity, malformed input, exact targets, stale evidence, unapproved external actions and readback failures, and required-file/link/template/bootstrap checks. Scenario names and exact results are reproduced by the command above. No test was silently skipped; none of the tests invokes a network service or creates a real workflow.

## What this evidence does and does not verify

- The specified executable checks ran locally in the named Python version using the standard library; the deliberate mutant exists only in the isolated toy logic. Nothing was deployed, paid for, or shared with an outside audience in the exercise.
- The toy gate models an explicit strict structure for fictional reviews, decisions and exact candidate/target evidence. It does not authenticate real identities or documents, grant permission, or represent actual independent two-reviewer/three-auditor sign-off or hosted CI. Users must verify real trusted authority, workflow context, tool access and evidence independently. Do not deploy the toy gate as a security mechanism.
- Required template presence, local link targets and selected handoff fields were checked. This is not full Markdown rendering, external link/runtime availability, browser/mobile/accessibility QA, a security certification or a guarantee of correctness for arbitrary projects.
- Vendor references are informational, not proof every user/account/device has a capability or allowance. No paid setup.
- Source sanitization checked known private identifiers; no real private project links, private agent prompts, secrets or personal data belong in the kit. Examples are fictional. Actual public reuse licensing and publication remain separate owner decisions.
