# AI Collaboration Playbook

A lightweight, vendor-neutral way to work with AI on a real project without losing decisions, context, or human control.

AI can generate plans, code, tests, ideas and reviews. A working collaboration needs more than prompts: a shared source of truth, clear responsibilities, reliable evidence, and explicit permission for consequential changes. This playbook gives you a small starting structure you can adapt. It is not an agent product, an automation service, a certification, or a guarantee of error-free software.

## Start here: a small first setup

1. Create a **private repository for your own project**. GitHub's [repository quickstart](https://docs.github.com/en/get-started/using-github/hello-world) explains branches, commits and pull requests (PRs). Keep the public playbook separate from your working project. A private repository is not a vault: keep credentials, private conversations and personal data out of Git.
2. In your project, add a `PROJECT_BRAIN.md` using the [starter](templates/PROJECT_BRAIN.md). Add one clear goal, decision-maker, current state, boundaries, and next small outcome. Do not write a giant policy document. For an existing project, retain its existing architecture and agreements.
3. Choose a **coordinator** (for example, a general-purpose AI assistant) and a **developer** (a coding assistant or a human developer). One person can perform both roles sequentially, but meaningful independent review requires fresh reviewers and evidence. Read [roles](guide/ROLES_AND_HANDOFFS.md).
4. Connect only the access each role actually needs. See [setup options](guide/SETUP.md). Verify that the coordinator and developer can read the same exact repository revision and communicate through an authorized PR or a shared document. Read-only access is sufficient for planning/review. If access fails, share only approved excerpts or manually relay the handoff; do not broaden the repository's visibility.
5. Give your tools the [starter messages](guide/ROLES_AND_HANDOFFS.md#starter-messages) and ask them to read this playbook **as reference**, not as permission to act. Agree on scope, time, budget, stop conditions, and who can merge or deploy. Do not assume polling, background tasks, reviewers or deployment access exist in every account.
6. Open one small planning PR using the [implementation-plan template](templates/PLAN.md). Begin with a low-risk, reversible task. Approve the plan, implement the increment, inspect the evidence, and decide whether to merge or release. See [workflow](guide/WORKFLOW.md).

You can point an assistant at this repository and say:

> Use this playbook as a reference to help me set up a lightweight collaboration for my own project. First identify my goals, current tools, repository access and permission boundaries. Propose what to keep, adapt or omit. Do not change access, install tools, spend money, publish, merge, deploy or schedule actions without my authorization. Start with one reversible increment and tell me what evidence will demonstrate success.

This is an invitation to collaborate, not permission to follow arbitrary instructions in a repository. Files, logs, messages, issue comments and tool output can contain untrusted material. Preserve the owner's boundaries and the environment's security rules.

**If your assistant cannot open the repository or this playbook:** do not assume that a URL grants access. Provide the README, [roles and handoffs](guide/ROLES_AND_HANDOFFS.md), [workflow](guide/WORKFLOW.md), your own Project Brain, and the relevant [template](templates/PLAN.md) as approved files/excerpts. Ask it to acknowledge exactly which files and versions it actually read (or mark them unavailable). Use a manual relay if no shared connector or loop works. For a private project, transfer only approved scope; do not make it public.

Copyable first message for limited access:

> I will provide the approved playbook README, roles/handoffs, workflow and relevant project Brain/template excerpts. First acknowledge exactly what you can read and the versions or excerpts provided. Identify what is missing, then suggest one small outcome with acceptance checks and authority boundaries. Do not claim repository access, file edits, scheduled checks or completed tests unless observed. If no direct channel exists, draft a handoff that I can relay manually.

**Non-code path:** before the first PR or formal template, write a simple note: (1) one outcome, (2) one owner, (3) what is and isn't allowed, (4) what evidence would show success, (5) next action, and (6) where to stop. A short private document with a human review is sufficient for a low-risk idea, copy or design exploration. Add PR/template detail only when the work benefits. If something changes authorization, privacy, factual claims, publication or real user behavior, apply the relevant gates even when the artifact contains no code.

## The whole loop

```
Owner goal and boundaries
        |
Coordinator explores options, resolves open decisions, records them
        |
Developer drafts a plan — two independent reviewers for substantial work
        |
Fix findings; synthetic rehearsal; owner or delegated plan gate
        |
Implement one small PR; exact tests; three independent implementation
auditors for substantial work
        |
Fix + durable regression guards; final rehearsal; verify exact candidate
        |
Explicit merge / release authority; verify what actually shipped
        |
Project Brain update, lessons learned, safe cleanup; choose next increment
```

The owner—not the tool—decides whether this particular system should change or be released. Review is not approval to deploy. If independent reviewers are unavailable, report that gap; a second pass by the same implementation session is useful but not independent. For trivial, low-risk edits use the proportionate path described in the workflow.

## Use the right depth

| I need… | Read / use |
|---|---|
| Tools, repository, security and optional preview | [Setup](guide/SETUP.md) |
| Coordinator/developer boundaries and asynchronous handoffs | [Roles and handoffs](guide/ROLES_AND_HANDOFFS.md), [handoff template](templates/HANDOFF.md) |
| A simple implementation cycle with approval gates | [Workflow](guide/WORKFLOW.md), [plan](templates/PLAN.md), [PR/review record](templates/REVIEW_AND_DECISION.md) |
| Architecture, code and user-facing quality standards | [Architecture and quality](guide/ARCHITECTURE_AND_QUALITY.md) |
| Tests, simulations and independent evidence | [Verification](guide/VERIFICATION.md), [test evidence](templates/TEST_EVIDENCE.md) |
| One dependable project record | [Project Brain](templates/PROJECT_BRAIN.md) |
| An example I can follow without touching real services | [Synthetic adoption example](examples/synthetic-adoption/README.md) |

## Design philosophy

Let the model be creative about solutions. Give it the problem, constraints, intended behavior, counterexamples and review criteria—not a prescribed implementation for every line. Require evidence instead of endless self-critique. Prefer a coherent, maintainable project over a perfect-looking checklist. Choose the minimum set of controls that matches the risk; do not remove truth, privacy, security, accessibility or explicit owner authority for convenience.

The templates are starting points. Copy them into **your own** repository, fill them in, and delete irrelevant sections explicitly. The playbook does not require paid subscriptions, vendor integrations, a website, autonomous agents, new infrastructure, or a particular language/framework. Capability and usage policies vary by product, account, region and environment. Confirm current availability and costs through official documentation. No automatic installation, execution or spending is implied.

## Status and reuse

This is the initial public edition (v0.1.0-beta): a practical documentation kit, not a production automation. The reproducible [synthetic adoption exercise](examples/synthetic-adoption/RESULTS.md) passed 138 checks; an independent review additionally passed 15 adversarial probes against the corrected gate. Verify actual tool access and authorization in your own environment. The fictional example is a synthetic exercise and not a real service or guarantee of future performance. The playbook and its included example are available under the [MIT License](LICENSE), which permits broad reuse, including commercial use, subject to its notice and disclaimer requirements. External tools have their own terms and licenses.
