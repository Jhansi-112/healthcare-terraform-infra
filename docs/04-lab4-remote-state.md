# Lab 4: Move the state to S3

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/lab4.svg" alt="Lab 4 diagram" width="100%"></p>

## Goal

Stop keeping the state file on my laptop. Keep it in the S3 bucket from Lab 3, with the DynamoDB lock. Lab 3 must be applied first.

## Steps

```bash
export AWS_PROFILE=terraform
cd ~/healthcare-terraform-infra/lab3
ls
terraform state list
```

You see `terraform.tfstate` and the 5 resources from Lab 3.

Open `lab3/main.tf`. Inside the `terraform { }` block, after `required_providers`, add the backend:

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    bucket         = "jhansi-tf-state-0214"
    key            = "lab3/terraform.tfstate"
    region         = "ap-south-1"
    dynamodb_table = "terraform-locks"
    encrypt        = true
  }
}
```

Move the state:

```bash
terraform init -migrate-state
```

Terraform asks "Do you want to copy existing state to the new backend?" Type `yes`.

Check the state is in S3, then test it:

```bash
aws s3 ls s3://jhansi-tf-state-0214/lab3/
terraform state list
terraform plan
```

`state list` still shows 5 resources. `plan` shows **No changes**. The local `terraform.tfstate` is now empty, which is correct.

Push to GitHub:

```bash
cd ~/healthcare-terraform-infra
git add .
git status
git commit -m "Lab 4: S3 backend and state migration"
git push
```

Only `lab3/main.tf` should show as changed.

## Screenshots

**1. The `backend "s3"` block in `lab3/main.tf`**
![The `backend "s3"` block in `lab3/main.t](../assets/screenshots/lab4/01-backend-block.png)

**2. `terraform init -migrate-state` asks to copy the state**
![`terraform init -migrate-state` asks to ](../assets/screenshots/lab4/02-migrate-state.png)

**3. The backend is configured**
![The backend is configured](../assets/screenshots/lab4/03-migrate-success.png)

**4. The `lab3/` folder in the state bucket (account number hidden)**
![The `lab3/` folder in the state bucket (](../assets/screenshots/lab4/04-s3-lab3-state.png)

**5. `aws s3 ls` shows the state file, and `terraform state list`**
![`aws s3 ls` shows the state file](../assets/screenshots/lab4/05-s3-ls-and-state-list.png)

**6. `terraform plan`: No changes**
![`terraform plan`: No changes](../assets/screenshots/lab4/06-plan-no-changes.png)

**7. `git commit` and `git push` for Lab 4**
![`git commit` and `git push` for Lab 4](../assets/screenshots/lab4/07-git-commit-push.png)

**8. The commit on GitHub**
![The commit on GitHub](../assets/screenshots/lab4/08-github-commit.png)

## Explanation

- **Local state:** the notes live on one laptop. Only I can see them.
- **Remote state:** the notes live in S3. A team can share them, S3 keeps old versions, and DynamoDB locks them while someone applies.
- The `key` is the path of the state file inside the bucket.
- A yellow warning says `dynamodb_table` is deprecated and `use_lockfile` is preferred. It is only a warning. My course uses DynamoDB for locking.

## Common errors

| Error | Fix |
|-------|-----|
| `NoSuchBucket` | Typo in the bucket name. Compare it with S3 |
| `Backend configuration changed` | Run `terraform init -migrate-state` again |
| `AccessDenied` or `No valid credential sources` | Run `export AWS_PROFILE=terraform` again |

## Interview line

"I moved local state to an S3 backend with versioning and a DynamoDB lock using `terraform init -migrate-state`."

Commit: `46086ab` Lab 4: S3 backend and state migration
