# Synthetic adoption exercise — draft evidence

Date: 2026-12-30  
Scope: the local candidate playbook, no external services, no real reviewer sessions in the toy exercise, no merge/deployment/publication.  
Command from kit root: `python3 -B examples/synthetic-adoption/replay.py`.

The first local run returned exit 0 and **31 PASS / 0 FAIL**. It exercised eight fictional checklist requirements across 12 cases, an intentional in-memory replay mutation detected for the intended failure (then the unmodified guard passed), 14 synthetic workflow gate conditions, and three starter-kit checks (required files, local Markdown link targets, entry-point template fields). See actual scenario labels printed by the script; no customer data, external service, credentials or third-party dependency involved.

A subsequent document review found a small mismatch in the example prose: it said replay “returns current state”; the toy method has no return payload and instead leaves the stored state unchanged. Corrected wording to match the requirement and tested behavior, not changed the test expectation to match the code. The candidate was re-run after adding this evidence note.

## What this evidence does and does not verify

- The example's specified checks ran in a local Python 3 environment with standard library. The intentional mutant exists only for the isolated synthetic test. The script made no network call or real deployment and cannot grant actual access/permissions.
- The fixture role/approval sequence models explicit boundaries; it does not represent an actual independent two-reviewer or three-auditor process or real hosted CI. A user following the guide must verify actual capabilities, reviewer independence and exact candidate checks.
- Required template presence and local link targets checked. This is not full Markdown rendering, browser/mobile/accessibility QA, security certification or a guarantee every owner/project will arrive at the same solution.
- Official vendor setup references are informational links, not a claim that every user/account/device has the same capabilities, permission or allowance. No paid setup or subscription actions performed.
- No private project names, repository URLs, personal identifiers or raw internal prompts included. All examples fictional. Actual public reuse license and publication remain the owner's decision.
