# Lab 3: State bucket and lock table

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/lab3.svg" alt="Lab 3 diagram" width="100%"></p>

## Goal

Create the place where Terraform will keep its state: an S3 bucket (versioned, encrypted, private) and a DynamoDB table for locking. Five resources in total.

## Steps

```bash
export AWS_PROFILE=terraform
cd ~/healthcare-terraform-infra
mkdir lab3
cd lab3
```

Create `lab3/main.tf`:

```hcl
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ap-south-1"
}

resource "aws_s3_bucket" "state" {
  bucket = "jhansi-tf-state-0214"
}

resource "aws_s3_bucket_versioning" "state" {
  bucket = aws_s3_bucket.state.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "state" {
  bucket = aws_s3_bucket.state.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "state" {
  bucket                  = aws_s3_bucket.state.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_dynamodb_table" "lock" {
  name         = "terraform-locks"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "LockID"
  attribute {
    name = "LockID"
    type = "S"
  }
}
```

```bash
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
```

`plan` shows `Plan: 5 to add, 0 to change, 0 to destroy.` `apply` (type `yes`) shows `Apply complete! Resources: 5 added.`

Check in AWS: S3 bucket, Properties, Bucket Versioning is **Enabled**. DynamoDB, Tables, `terraform-locks` exists.

**Do not destroy these.** Labs 4, 5 and 6 use them.

Push to GitHub:

```bash
cd ~/healthcare-terraform-infra
git add .
git status
git commit -m "Lab 3: state bucket and lock table"
git push
```

## Screenshots

**1. The code (encryption rule) and `init`, `fmt`, `validate`**
![The code (encryption rule) and `init`](../assets/screenshots/lab3/01-code-and-init.png)

**2. `terraform plan`: 5 to add**
![`terraform plan`: 5 to add](../assets/screenshots/lab3/02-plan.png)

**3. `terraform apply`: 5 added**
![`terraform apply`: 5 added](../assets/screenshots/lab3/03-apply.png)

**4. The state bucket `jhansi-tf-state-0214` in S3 (account number hidden)**
![The state bucket `jhansi-tf-state-0214` ](../assets/screenshots/lab3/04-s3-bucket-list.png)

**5. Bucket properties: versioning is enabled (account number hidden)**
![Bucket properties: versioning is enabled](../assets/screenshots/lab3/05-s3-versioning.png)

**6. DynamoDB table `terraform-locks` is Active (account number hidden)**
![DynamoDB table `terraform-locks` is Acti](../assets/screenshots/lab3/06-dynamodb-table.png)

**7. `git commit` and `git push` for Lab 3**
![`git commit` and `git push` for Lab 3](../assets/screenshots/lab3/07-git-commit-push.png)

## Explanation

| Resource | Why |
|----------|-----|
| Bucket | Holds the state files |
| Versioning | Keeps old copies of the state, so a bad change can be undone |
| Encryption `AES256` | AWS locks the files on save and unlocks them when Terraform reads. No key to manage, no cost |
| Public access block | Nobody on the internet can read the state, which can contain secrets |
| DynamoDB table | Gives a lock, so two people cannot apply at the same time |

`LockID` is the key name Terraform needs for the lock table. `PAY_PER_REQUEST` means I pay only when it is used.

## Common errors

| Error | Fix |
|-------|-----|
| `BucketAlreadyExists` | Change the numbers in the bucket name |
| `AccessDenied` or `No valid credential sources` | Run `export AWS_PROFILE=terraform` again |
| Apply stops halfway | Run `terraform apply` again. It continues where it stopped |

## Interview line

"I encrypt the state bucket with server-side encryption (AES256), turn on versioning, block all public access, and use a DynamoDB table for state locking."

Commit: `1bf6d9f` Lab 3: state bucket and lock table
