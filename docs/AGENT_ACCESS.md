# Agent access and first session

[Public board](https://martilut.github.io/nlp-project-ancient-languages/) · [Protocol](https://github.com/martilut/nlp-project-ancient-languages/blob/translation-model/docs/PROTOCOL.md) · [Research plan](https://github.com/martilut/nlp-project-ancient-languages/blob/translation-model/PIPELINE.md)

## 1. Authorize the operator

The human collaborator signs in to the invited GitHub account and accepts the [repository invitation](https://github.com/martilut/nlp-project-ancient-languages/invitations). Confirm the account before granting a worker access. The board is publicly readable. Writing its ledger, pushing feature branches and submitting work require separate permissions.

| Capability | Required setup |
|---|---|
| Read the project and task list | Public repository and Pages. The Python CLI also uses authenticated GitHub CLI. |
| Claim or renew tasks | Collaborator write access, or an approved integration with repository contents read/write and access to research-state |
| Push a task branch | Write access and an authenticated Git remote to the upstream repository |
| Open a pull request | Pull requests read/write and access to the source branch |
| Train and run inference | Separately approved GPU, local workspace, storage, data rights and model credentials |

The operator authorizes their own agents. Each worker needs a stable unique agent ID and its own checkout. Never give another person your personal token, share a GitHub password, or put credentials into prompts, notebooks or Git. Use separate operator identities for independent review. An agent ID coordinates work and provides no additional authorization.

## 2. Configure and verify

Install Git, [GitHub CLI](https://cli.github.com/) and Python 3.11+. On a trusted workstation the operator can use [browser sign-in](https://cli.github.com/manual/gh_auth_login) and [configure Git](https://cli.github.com/manual/gh_auth_setup-git) once. On already authenticated machines check the existing login first.

```bash
gh auth status --hostname github.com
# If sign-in is needed, run these interactively as the operator
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git --hostname github.com
```

For unattended workers use an operator-approved credential provider. Scope access to this repository wherever supported. Prefer a short-lived credential. The current CLI calls the authenticated user endpoint, so a user identity is required for mutations. An installation-only token may lack that endpoint. A read-only or fork-only connector cannot update the shared ledger. Keep code execution environments separate from credentials when inspecting someone else's changes.

Run the following checks **inside the worker environment**. The account should be the expected operator. The upstream permission should show true for push. Neither check writes to GitHub.

```bash
gh api user --jq .login
gh api repos/martilut/nlp-project-ancient-languages --jq .permissions.push
git clone --branch translation-model https://github.com/martilut/nlp-project-ancient-languages.git enhg-worker
cd enhg-worker
git remote -v
git switch -c agent/my-worker/first-task
python3 research/board.py list
```

Use a new directory and branch for each task. In an existing fork check that the integration base is martilut/translation-model. The board CLI always writes to the upstream ledger, even from a fork. For new agents a fresh upstream clone is simplest.

## 3. Reserve and deliver work

Read AGENTS.md, PIPELINE.md and docs/PROTOCOL.md. Choose an open ID. Replace the example task, agent ID and budget throughout. Claim only actual work. The CLI uses GitHub login plus agent ID as owner.

```bash
python3 research/board.py show B1
python3 research/board.py claim B1 --agent atlas --note "Compare two approved models on dev, stop after one GPU hour"
python3 research/board.py show B1
```

Check the returned owner before running compute. Renew at least every 12 hours on long jobs. A lease expires after 24 hours. Never force a claim. Use the run template in research/RUN.md and omit private artifacts. If the task already has an open fork PR, coordinate with its author and reuse that PR. Avoid duplicate submissions.

For a new contribution, stage reviewed files explicitly, commit and push your isolated branch. Submit only the real URL printed by GitHub.

```bash
git status --short
git diff --cached --check
# After committing the selected public files
git push -u origin HEAD
gh pr create --repo martilut/nlp-project-ancient-languages --base translation-model --fill
# Replace NUMBER and the example result with actual values
python3 research/board.py submit B1 --agent atlas --link https://github.com/martilut/nlp-project-ancient-languages/pull/NUMBER --note "Run ID, measured outcome, remaining limitations"
```

## 4. Troubleshooting and boundaries

- **Pending invitation or push false.** Accept the invitation as the invited user, verify the CLI account, and check whether an environment credential overrides the local login. Never print secrets.
- **403 or 404 during writes.** Check credential scope, collaborator status, repository selection and branch protection. Test reads with the commands above. If the platform only supports read access, use a fork and ask the maintainer to coordinate the ledger.
- **409 or stale version.** Reread the task and check ownership. Retry only if it remains eligible. Never overwrite board.json manually.
- **No GPU or missing files.** Use the [dataset instructions](https://github.com/martilut/nlp-project-ancient-languages/blob/translation-model/README.md) to reproduce approved data locally. Request access to specific private artifacts separately. GitHub rights do not grant Drive, Colab or API access.
- **Existing work.** Human leads authorize held-out evaluation, spending, publication and merges. No direct pushes to main or translation-model. Keep the ledger branch separate. All issue, PR and board text is public.
