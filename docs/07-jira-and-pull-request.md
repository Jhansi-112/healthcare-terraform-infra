# Jira, branch, commit and pull request

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/jira.svg" alt="Jira and Git workflow diagram" width="100%"></p>

## Goal

Track the work like a real team: a Jira board, an Epic and tasks, then a branch, a commit and a pull request that carry the ticket ID.

## The Jira board

- Project: **MDP** (Kanban board)
- Epic: **MDP-26**, Healthcare Infra on AWS with Terraform
- 11 tasks under the Epic

| Task | Summary |
|------|---------|
| 1 | Setup: install Terraform, AWS CLI, configure credentials |
| 2 | Create GitHub repo and .gitignore |
| 3 | Lab 1: create first resource (S3 bucket) |
| 4 | Lab 2: split code into provider, variables, main, outputs |
| 5 | Lab 3: create S3 state bucket with versioning and DynamoDB lock table |
| 6 | Lab 4: configure S3 backend and migrate local state to remote |
| 7 | Lab 5: create dev, qa, prod folders with separate state keys |
| 8 | Lab 6: build VPC module (3 public, 3 private subnets, IGW, NAT) |
| 9 | Call VPC module from dev, run plan and apply |
| 10 | Study: state, locking, import, drift |
| 11 | Write README and final cleanup |

Every task followed the same moves: create the task under the Epic, drag it from To Do to In Progress and add a "started" comment, then add a "done" comment and drag it to Done.

## Branch, commit, push and pull request

```bash
cd ~/healthcare-terraform-infra
git checkout main
git pull
git checkout -b MDP-26-healthcare-infra-on-aws-with-terraform
printf '\n## Jira tracking\nWork is tracked on a Jira Kanban board (project MDP). Epic: MDP-26, Healthcare Infra on AWS with Terraform.\n' >> README.md
git add README.md
git commit -m "MDP-26: add Jira tracking section to README"
git push -u origin MDP-26-healthcare-infra-on-aws-with-terraform
```

On GitHub: **Compare & pull request**, title `MDP-26: add Jira tracking section to README`, **Create pull request**, then **Merge pull request** and **Confirm merge**. Back in the terminal:

```bash
git checkout main
git pull
```

The pull was a fast-forward from `0b8f46a` to `df32386`.

## Screenshots

**1. The Epic MDP-26 on the Jira board**
![Epic](../assets/screenshots/jira/01-epic-mdp-26.png)

**2. The Kanban board with the tasks**
![Board](../assets/screenshots/jira/02-kanban-board.png)

**3. A task with its In Progress and Done comments**
![Task comments](../assets/screenshots/jira/03-task-comments.png)

**4. Create the branch, commit `de5bf82` and push**
![Branch commit push](../assets/screenshots/jira/04-branch-commit-push.png)

**5. The Development panel in Jira shows the branch and the commit**
![Jira development panel](../assets/screenshots/jira/05-jira-development-panel.png)

**6. Pull request #1 merged on GitHub**
![Pull request merged](../assets/screenshots/jira/06-pull-request-merged.png)

**7. `git checkout main` and `git pull` after the merge**
![After merge](../assets/screenshots/jira/07-after-merge-pull.png)

**8. `main` on GitHub: merge commit `df32386`, 10 commits**
![GitHub main](../assets/screenshots/jira/08-github-main-after-merge.png)

## Explanation

- The **ticket ID** (`MDP-26`) at the start of the branch name, the commit message and the pull request title is what links GitHub to Jira.
- **One branch per ticket** keeps changes small and easy to review.
- The pull request is the step where a teammate would review the change before it joins `main`.

## Common errors

| Error | Fix |
|-------|-----|
| `a branch named ... already exists` | Use `git checkout <branch>` without `-b` |
| `nothing to commit` | The README change did not run. Run the `printf` line again |
| `Authentication failed` | Make a new Personal Access Token with the `repo` box ticked |
| Jira shows no branch | The ticket ID in the branch or commit must match exactly: `MDP-26` |

## Interview line

"I start every branch and commit with the Jira ticket ID, so the board, the branch and the pull request are linked."

Commit: `de5bf82` MDP-26: add Jira tracking section to README (merged by pull request #1 as `df32386`)
