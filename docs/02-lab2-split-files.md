# Lab 2: Split the code into files

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/lab2.svg" alt="Lab 2 diagram" width="100%"></p>

## Goal

Build the same bucket again, but with the code split into files that each do one job, and no hard-coded values.

## Steps

```bash
export AWS_PROFILE=terraform
cd ~/healthcare-terraform-infra
mkdir lab2
cd lab2
```

Create 5 files in `lab2/`.

`provider.tf`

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
  region = var.region
}
```

`variables.tf`

```hcl
variable "region" {
  type    = string
  default = "ap-south-1"
}

variable "bucket_name" {
  type = string
}
```

`main.tf`

```hcl
resource "aws_s3_bucket" "test" {
  bucket = var.bucket_name
}
```

`outputs.tf`

```hcl
output "bucket_arn" {
  value = aws_s3_bucket.test.arn
}
```

`terraform.tfvars`

```hcl
bucket_name = "jhansi-tf-lab2-0214"
```

Run Terraform:

```bash
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
terraform destroy
```

`plan` shows `Plan: 1 to add, 0 to change, 0 to destroy.` `apply` shows `Apply complete! Resources: 1 added.` and the `bucket_arn` output.

Push to GitHub:

```bash
cd ~/healthcare-terraform-infra
git add .
git status
git commit -m "Lab 2: split files"
git push
```

`git status` must show the 4 `.tf` files and `.terraform.lock.hcl` in `lab2`. It must not show `.terraform/`, `terraform.tfstate` or `terraform.tfvars`.

## Screenshots

**1. The five files in `lab2` and `terraform init`**
![The five files in `lab2` and `terraform ](../assets/screenshots/lab2/01-explorer-five-files.png)

**2. `terraform init`, `fmt` and `validate`: configuration is valid**
![`terraform init`](../assets/screenshots/lab2/02-init-validate.png)

**3. `terraform plan`: 1 to add**
![`terraform plan`: 1 to add](../assets/screenshots/lab2/03-plan.png)

**4. `terraform apply`: 1 added, with the `bucket_arn` output**
![`terraform apply`: 1 added](../assets/screenshots/lab2/04-apply-output.png)

**5. The lab2 bucket in the S3 console (account number hidden)**
![The lab2 bucket in the S3 console (accou](../assets/screenshots/lab2/05-s3-console.png)

**6. `terraform destroy`: 1 destroyed**
![`terraform destroy`: 1 destroyed](../assets/screenshots/lab2/06-destroy.png)

**7. `git commit` and `git push` for Lab 2**
![`git commit` and `git push` for Lab 2](../assets/screenshots/lab2/07-git-commit-push.png)

## Explanation

Terraform reads every `.tf` file in a folder as one. The file names are a team habit that makes code easy to find.

| File | Its job |
|------|---------|
| `provider.tf` | Which cloud, which version, which region |
| `variables.tf` | The inputs the code needs |
| `main.tf` | The resources to build |
| `outputs.tf` | Values printed after apply |
| `terraform.tfvars` | The real values (not pushed to GitHub) |

The value flows like this: `terraform.tfvars` gives `bucket_name`, `variables.tf` declares it, `main.tf` uses `var.bucket_name`, and `outputs.tf` prints the result. The same code can now serve dev, qa and prod with different values.

## Common errors

| Error | Fix |
|-------|-----|
| Red line on `var.region` or `Reference to undeclared input variable` | `variables.tf` is missing or not saved. I hit this and created the file |
| `No value for required variable` | `terraform.tfvars` is missing from the `lab2` folder |
| `BucketAlreadyExists` | Change the numbers in `terraform.tfvars` |

## Interview line

"I split Terraform code into provider, variables, main and outputs so there are no hard-coded values and the same code works for every environment."

Commit: `37de557` Lab 2: split files
