# Lab 5: Environment folders (dev, qa, prod)

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/lab5.svg" alt="Lab 5 diagram" width="100%"></p>

## Goal

Make three environment folders. They share one bucket and one lock table, but each has its own state key. A mistake in dev cannot touch prod. This lab builds no AWS resources, so it costs nothing.

## Steps

```bash
export AWS_PROFILE=terraform
cd ~/healthcare-terraform-infra
mkdir -p envs/dev envs/qa envs/prod
ls envs
```

Create 4 files in `envs/dev`.

`main.tf`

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
    key            = "dev/terraform.tfstate"
    region         = "ap-south-1"
    dynamodb_table = "terraform-locks"
    encrypt        = true
  }
}

provider "aws" {
  region = var.region
}
```

`variables.tf`

```hcl
variable "region" {
  type    = string
  default = "ap-south-1"
}

variable "name" {
  type = string
}

variable "vpc_cidr" {
  type = string
}
```

`outputs.tf`

```hcl
output "environment" {
  value = var.name
}
```

`terraform.tfvars`

```hcl
name     = "dev"
vpc_cidr = "10.0.0.0/16"
```

Copy to qa and prod and change only the key and the values:

```bash
cd ~/healthcare-terraform-infra/envs
cp dev/main.tf dev/variables.tf dev/outputs.tf qa/
cp dev/main.tf dev/variables.tf dev/outputs.tf prod/
sed -i 's#dev/terraform.tfstate#qa/terraform.tfstate#' qa/main.tf
sed -i 's#dev/terraform.tfstate#prod/terraform.tfstate#' prod/main.tf
printf 'name     = "qa"\nvpc_cidr = "10.1.0.0/16"\n' > qa/terraform.tfvars
printf 'name     = "prod"\nvpc_cidr = "10.2.0.0/16"\n' > prod/terraform.tfvars
grep key dev/main.tf qa/main.tf prod/main.tf
```

`grep` must show three different keys: `dev/`, `qa/` and `prod/`.

Run Terraform in each folder (`dev`, `qa`, `prod`):

```bash
cd ~/healthcare-terraform-infra/envs/dev
terraform init
terraform validate
terraform plan
terraform apply
```

Type `yes`. You see `Apply complete! Resources: 0 added` and `environment = "dev"`. That is correct, because there are no resources yet. Terraform still writes a state file to S3.

Check the three state files:

```bash
aws s3 ls s3://jhansi-tf-state-0214/ --recursive
```

You see `dev/`, `qa/`, `prod/` and `lab3/` state files.

Push to GitHub:

```bash
cd ~/healthcare-terraform-infra
git add .
git status
git commit -m "Lab 5: dev, qa, prod environment folders"
git push
```

The `.tfvars` files do not show in `git status`. `.gitignore` blocks them, which is correct.

## Screenshots

**1. Make the folders, copy the files, and `grep key` shows three different keys**
![Make the folders](../assets/screenshots/lab5/01-mkdir-cp-sed-grep.png)

**2. `terraform init` in `dev`: backend configured**
![`terraform init` in `dev`: backend confi](../assets/screenshots/lab5/02-init-dev.png)

**3. `terraform apply`: 0 added and the environment output**
![`terraform apply`: 0 added and the envir](../assets/screenshots/lab5/03-apply-zero-added.png)

**4. `aws s3 ls`: four state files**
![`aws s3 ls`: four state files](../assets/screenshots/lab5/04-s3-ls-state-files.png)

**5. The state bucket folders in the S3 console (account number hidden)**
![The state bucket folders in the S3 conso](../assets/screenshots/lab5/05-s3-console-folders.png)

**6. `git commit` and `git push` for Lab 5**
![`git commit` and `git push` for Lab 5](../assets/screenshots/lab5/06-git-push.png)

**7. The `envs` folder on GitHub**
![The `envs` folder on GitHub](../assets/screenshots/lab5/07-github-envs.png)

## Explanation

- **Same bucket, different key.** The key is the file path inside the bucket. Three keys mean three separate state files.
- **Same code, different values.** Only `terraform.tfvars` changes. dev uses `10.0.0.0/16`, qa uses `10.1.0.0/16` and prod uses `10.2.0.0/16`.
- **Why separate state:** a bad `apply` in dev cannot change prod, and one environment's lock does not block another.

## Common errors

| Error | Fix |
|-------|-----|
| `NoSuchBucket` | Typo in the bucket name |
| `No value for required variable` | `terraform.tfvars` is missing in that folder |
| `AccessDenied` | Run `export AWS_PROFILE=terraform` again |

## Interview line

"Each environment has its own folder and its own state key in the same bucket, so environments are isolated."

Commit: `dcfb9b0` Lab 5: dev, qa, prod environment folders
