<p align="center">
  <img src="assets/diagrams/banner.svg" alt="Healthcare Infrastructure on AWS with Terraform" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Terraform-1.16.5-7B42BC?logo=terraform&logoColor=white" alt="Terraform 1.16.5">
  <img src="https://img.shields.io/badge/AWS%20provider-5.x-FF9900?logo=amazonaws&logoColor=white" alt="AWS provider 5.x">
  <img src="https://img.shields.io/badge/Region-ap--south--1-232F3E?logo=amazonaws&logoColor=white" alt="Region ap-south-1">
  <img src="https://img.shields.io/badge/Tracked%20in-Jira%20MDP--26-2684FF?logo=jira&logoColor=white" alt="Jira MDP-26">
</p>

# Healthcare Infrastructure on AWS with Terraform

**Project 5: Infrastructure as Code Foundations with Terraform.**
I built the AWS network for a healthcare application as code. It is stored in Git, tracked in Jira and built with Terraform. Every lab has its own notes, screenshots and a diagram in the `docs` folder.

## Architecture

<p align="center">
  <img src="assets/diagrams/overall.svg" alt="Architecture of the whole project" width="100%">
</p>

## What this project shows

- Infrastructure written as code (HCL), not clicked in the AWS console
- Code split into provider, variables, main and outputs files
- Remote state in S3 (versioning, encryption, no public access) with a DynamoDB lock
- A reusable VPC module: 3 public subnets, 3 private subnets, Internet Gateway, NAT Gateway
- Separate dev, qa and prod folders, each with its own state file
- Git and GitHub with a `.gitignore`, and a Jira board with an Epic, branch, pull request and merge

## Project steps

| # | Step | Tools | What I did | Notes |
|---|------|-------|------------|-------|
| 0 | Setup and GitHub | WSL, Terraform, AWS CLI, IAM, Git | Installed the tools, made the IAM user and profile, created the repo and `.gitignore` | [Read](docs/00-setup-and-github.md) |
| 1 | First resource | Terraform, S3 | One S3 bucket: init, plan, apply, destroy | [Read](docs/01-lab1-first-resource.md) |
| 2 | Split the files | Terraform | provider, variables, main, outputs and a tfvars file | [Read](docs/02-lab2-split-files.md) |
| 3 | State bucket and lock table | S3, DynamoDB | Versioned, encrypted, private bucket and the `terraform-locks` table (5 resources) | [Read](docs/03-lab3-state-bucket-and-lock-table.md) |
| 4 | Remote state | S3 backend | Moved the state file from my laptop to S3 | [Read](docs/04-lab4-remote-state.md) |
| 5 | Environments | S3 backend | dev, qa and prod folders, each with its own state key | [Read](docs/05-lab5-environments.md) |
| 6 | VPC module | VPC, subnets, IGW, NAT | A reusable module called from dev: 18 resources | [Read](docs/06-lab6-vpc-module.md) |
| 7 | Jira and pull request | Jira, GitHub | Epic MDP-26, 11 tasks, branch, commit, pull request #1, merge | [Read](docs/07-jira-and-pull-request.md) |

## Folder structure

```
healthcare-terraform-infra/
├── lab1/          First resource: one S3 bucket
├── lab2/          Same bucket, files split
├── lab3/          State bucket + DynamoDB lock table (Lab 3), then the S3 backend (Lab 4)
├── modules/
│   └── vpc/       Reusable VPC module
├── envs/
│   ├── dev/       Calls the VPC module, own state file
│   ├── qa/        Own state file
│   └── prod/      Own state file
├── docs/          Notes for each step
├── assets/
│   ├── diagrams/      Animated SVG diagrams
│   └── screenshots/   Proof for each step
└── tools/         Scripts that make the diagrams and check the images
```

## Results

| Check | Result |
|-------|--------|
| Lab 3 apply | 5 resources added (bucket, versioning, encryption, public access block, lock table) |
| Lab 4 | State moved to `lab3/terraform.tfstate` in S3, `terraform plan` shows no changes |
| Lab 5 | Three separate state files in S3: `dev/`, `qa/`, `prod/` |
| Lab 6 plan and apply | 18 to add, 18 added |
| Lab 6 destroy | 18 destroyed the same day, so the NAT Gateway stopped costing money |
| Git history | 10 commits for the project work (pull request #1 merged), then this portfolio commit |

## How state is stored

- Bucket: S3 with versioning, AES256 encryption and all public access blocked
- Lock: DynamoDB table `terraform-locks`
- One state file per environment: `dev/terraform.tfstate`, `qa/terraform.tfstate`, `prod/terraform.tfstate` (and `lab3/terraform.tfstate` for the state bucket itself)

## How to run an environment

```bash
export AWS_PROFILE=terraform
cd envs/dev
terraform init
terraform fmt -recursive
terraform validate
terraform plan
terraform apply
```

Bucket names are global, so change the numbers in the bucket names if you reuse this code.

## Clean up

```bash
terraform destroy
```

Run this the same day. The NAT Gateway is not free. The state bucket and the lock table cost almost nothing, so they stay.

## Problems I hit and fixed

| Problem | Fix |
|---------|-----|
| Terraform install failed: the Ubuntu version name was too new for HashiCorp's repo | Used `noble` in the apt source line |
| Paste did not work in the Ubuntu terminal | Used Ctrl+Shift+V |
| `git push` was rejected: a 674 MB provider file from `.terraform/` was committed | Fixed `.gitignore`, removed that commit with `git reset --mixed origin/main`, pushed again |
| Red line on `var.region` in Lab 2 | `variables.tf` was missing, so I created it |
| Yellow warning: `dynamodb_table` is deprecated | Only a warning. Newer Terraform prefers `use_lockfile`. My course uses DynamoDB |

## Rules I followed

- Never commit state files or tfvars (see `.gitignore`)
- Pin the provider version
- Read the plan before apply
- No secrets in code or screenshots
- Destroy practice resources the same day

## What I learned

- What a provider and a module are
- Why state must be remote and locked
- Why each environment has its own state
- How `count` and modules build a network without copy-paste
- How a Jira ticket ID links a branch, a commit and a pull request

## Next steps

EC2, load balancer, Auto Scaling Group, RDS, S3, IAM and EKS, added one module at a time.
