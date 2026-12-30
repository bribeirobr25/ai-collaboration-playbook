# Setup: choose the smallest workable arrangement

## 1. A project repository that you control

Use an existing repository or create a private one under your own account/organization. The playbook itself can be public; your project's code, decisions and evidence do not need to be. [GitHub's repository creation instructions](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository) and [PR quickstart](https://docs.github.com/en/pull-requests/get-started/pull-request-quickstart) are enough to begin in the browser.

- Identify repository owner, default branch, who can read, who can write, who can merge, and which changes may trigger deployment. A GitHub PR proposes a change; merging it can have real side effects if integrations are configured.
- On new branches, use a descriptive short name such as `docs/plan-reading-list` or `fix/checklist-validation`. A branch and commit identify work for review; a commit SHA identifies a precise revision.
- Use a README and a small `PROJECT_BRAIN.md`. A `docs/decisions/`, `docs/plans/`, and `docs/evidence/` directory is optional when you have enough work to justify them. Never turn Git history into a record of customer identifiers, secret values, private prompts or sensitive screenshots. Deleting the latest version does not remove historic exposure.
- Verify the repository visibility, connected app permissions and CI/deployment settings before the first push. Start with review/PR-only permissions where possible; disable or restrict automatic production release until you have reviewed the actual trigger. Branch restrictions and required checks are useful where available; do not bypass a missing or failed requirement.

### Minimal project layout

```
README.md
PROJECT_BRAIN.md
docs/
  plans/              # optional, small plan for each substantive increment
  decisions/          # optional, dated decisions that outgrow the Brain
  evidence/           # optional, sanitized test/review/release summaries
src/                  # only if software
tests/                # only if relevant
```

Do not copy the entire playbook into every project unless needed. Adopt one shared version/reference, then add project-specific rules to your own repository. Keep source of truth singular; the Brain can link to detailed files and exact PRs.

## 2. How your tools access work

| Option | Useful for | What to check |
|---|---|---|
| GitHub browser alone | Read/edit small files, draft PRs, reviews, handoffs | Owner, visibility, exact branches, write/merge scope |
| Git + any editor | Developer edits and local tests | Git installed, repository clone authorized, remote and branch correct |
| GitHub CLI | Optional PR/issue workflows | Sign-in and least-required authorization; no pasted secrets |
| General assistant (ChatGPT, a personal assistant such as Dot where available, or another tool) | Product exploration, planning, coordination, independent review | It may have read-only or no repository access; schedules/background work and connectors are account-dependent |
| Coding assistant (Claude Code, Codex, another editor/CLI agent) | Code review, implementation, tests in an authorized environment | Correct repo/branch, sandbox, package manager, tool permissions, usage/cost, test data |
| Another independent assistant or human reviewer | Challenge a frozen plan or candidate | Fresh context, actual independence, access to same exact artifact; read-only where possible |

You do not need all these tools. A single human and a coding assistant can use the playbook manually. Use independent reviewers where necessary and feasible; when they are unavailable, disclose that the independence gate is unmet and do not falsely label review complete. A general chat assistant may be able to reason about supplied files but not run tests or access private repos. The developer should report capabilities honestly and offer authorized alternatives.

Official starting points:
- [Git downloads](https://git-scm.com/downloads/) and [Git tutorial](https://git-scm.com/docs/gittutorial).
- [GitHub CLI quickstart](https://docs.github.com/en/github-cli/github-cli/quickstart), optional; the GitHub website works without it.
- [Connecting GitHub to ChatGPT](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt), where supported. Connection, readable repositories and write capability depend on the specific tool and permissions; choose only the repositories required. A link does not transfer credentials or access.
- [Codex learning/starting resources](https://developers.openai.com/training/codex).
- [Claude Code quickstart](https://code.claude.com/docs/en/quickstart).

These are official references checked when drafting. Product UI, plans, quotas, installation and availability change. Use current official instructions rather than a copied install command from an old project guide. Do not start a paid API session, upgrade accounts, install plugins/dependencies or grant broad organization access just to adopt this playbook.

## 3. Agree permissions and a small first task

Before inviting a tool, define/read its access. Start with read-only discovery; move to narrow write access only for the authorized repository/branch. Explicitly choose who may create PRs, post comments, merge, create previews, deploy or operate production. Actions can be delegated for clearly bounded scope but not inferred from general intent like “ship something.” Keep personal or real customer data out of prompts and synthetic tests; use sample values.

If the developer is working locally, ask for an observable check-in in the same authorized PR/thread. Useful first handoff: “Read existing docs and code at this revision; identify the applicable constraints, current gaps and one bounded implementation plan; don't modify code until the stated plan gate.” See [handoffs](ROLES_AND_HANDOFFS.md#starter-messages).

A connector can be optional; lack of access does not make the project impossible. If the assistant cannot read the public playbook itself, provide approved copies/excerpts of README, [roles and handoffs](ROLES_AND_HANDOFFS.md), [workflow](WORKFLOW.md), your Project Brain, and the relevant template(s). Record source/version and ask the recipient to confirm the actual files and revisions/excerpts read. Missing files or capabilities stay marked unavailable; use manual relay and do not fabricate access or an active loop. The owner can provide a sanctioned file, a pasted scope-limited excerpt or a GitHub PR link the assistant can actually read; keep restricted source private. Do not make a private repo public to work around authentication. Never paste API tokens or passwords in chat or a PR. Set secrets using the service's supported secret-management flow; verify only presence/name/access, not values.

## 4. Optional preview or website

A website is **not** a prerequisite. First run the project's build and test locally or in its approved isolated environment. If the project already uses a hosting provider, preserve that workflow. For a web project whose owner chooses Vercel, [deployment documentation](https://vercel.com/docs/deployments) and [environment documentation](https://vercel.com/docs/deployments/environments) explain preview vs production.

- Confirm account/team/project, linked branch, build settings, environment, credential scopes, billing terms, preview protection and what is deployed automatically. Preview URLs may be accessible to others depending on settings; don't treat an obscure URL as a security control. Use synthetic data and approved access, no production credentials or real customer data in unapproved previews.
- A preview is not a production release. Review exact source revision/build output, actual URL and access scope. If using local/CLI workflow, verify the deployed snapshot was built from the intended exact clean source. If you need a private preview, keep its protection rather than turning it off to make review easier.
- Test the actual preview at relevant viewport sizes, keyboard/assistive workflows, changed calculations and failures; verify expected environment and no accidental live side effects.
- Owner explicitly authorizes production deployment **after** review and scope gates. If merges trigger release automatically, authorize that consequence before merge. Record exact candidate, deployment and verification separately. Stop if project configuration implies unexpected spend, permissions, real data or public exposure.

## 5. Small dry run

Before production work, run [the synthetic adoption example](../examples/synthetic-adoption/README.md) or follow its paper version. Use it to verify that both roles understand the workflow, that a reviewer can identify the exact candidate, and that an owner decision is separate from a green test suite. This does not validate every product's real-world deployment, and no external services are needed.
