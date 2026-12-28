# Lab 1: First resource (one S3 bucket)

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/lab1.svg" alt="Lab 1 diagram" width="100%"></p>

## Goal

Write one Terraform file, build one S3 bucket, check it in AWS, then destroy it.

## Steps

```bash
export AWS_PROFILE=terraform
aws sts get-caller-identity
cd ~/healthcare-terraform-infra
mkdir lab1
cd lab1
```

Create `lab1/main.tf`:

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

resource "aws_s3_bucket" "test" {
  bucket = "jhansi-tf-test-0214"
}
```

Bucket names are unique worldwide. Use small letters, numbers and hyphens only.

```bash
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
```

- `init` shows "Terraform has been successfully initialized"
- `validate` shows "Success! The configuration is valid."
- `plan` shows `Plan: 1 to add, 0 to change, 0 to destroy.`
- `apply` (type `yes`) shows `Apply complete! Resources: 1 added.`

Look at the state, then destroy:

```bash
ls
terraform state list
terraform destroy
```

Push to GitHub:

```bash
cd ~/healthcare-terraform-infra
git add .
git status
git commit -m "Lab 1: first S3 bucket"
git push
```

`git status` must show `lab1/main.tf` and `lab1/.terraform.lock.hcl`. It must not show `.terraform/` or any `.tfstate` file.

## Screenshots

**1. The code in `lab1/main.tf` and the start of `terraform plan`**
![The code in `lab1/main.tf` and the start](../assets/screenshots/lab1/01-main-tf.png)

**2. `terraform init` and `terraform validate`**
![`terraform init` and `terraform validate](../assets/screenshots/lab1/02-init.png)

**3. `terraform plan`: 1 to add**
![`terraform plan`: 1 to add](../assets/screenshots/lab1/03-plan.png)

**4. `terraform apply`: 1 added, then `terraform state list`**
![`terraform apply`: 1 added](../assets/screenshots/lab1/04-apply.png)

**5. The bucket in the S3 console (account number hidden)**
![The bucket in the S3 console (account nu](../assets/screenshots/lab1/05-s3-console.png)

**6. `terraform destroy`: the bucket is removed**
![`terraform destroy`: the bucket is remov](../assets/screenshots/lab1/06-destroy.png)

**7. The `lab1` folder on GitHub**
![The `lab1` folder on GitHub](../assets/screenshots/lab1/07-github-lab1.png)

## Explanation

- **provider:** a plugin that lets Terraform talk to AWS. `init` downloads it. I pin the version with `~> 5.0`.
- **resource:** one thing to build. Here it is one S3 bucket.
- **plan** only previews. **apply** builds. **destroy** deletes.
- **state:** Terraform's notes about what it built. In this lab the state file is `terraform.tfstate` on my laptop. Lab 4 moves it to S3.

## Common errors

| Error | Fix |
|-------|-----|
| `BucketAlreadyExists` | Change the numbers in the bucket name |
| `No valid credential sources` or `AccessDenied` | Run `export AWS_PROFILE=terraform` again |
| `Invalid bucket name` | Use only small letters, numbers and hyphens |

## Interview line

"`plan` previews the change, `apply` builds it, and the state file records what exists."

Commit: `2013068` Lab 1: first S3 bucket
