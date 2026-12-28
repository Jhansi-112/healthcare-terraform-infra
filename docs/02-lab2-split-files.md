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

**1. The 5 files in the `lab2` folder**
![Five files](../assets/screenshots/lab2/01-explorer-five-files.png)

**2. Code of `provider.tf` and `variables.tf`**
![provider and variables](../assets/screenshots/lab2/02-code-provider-variables.png)

**3. Code of `main.tf`, `outputs.tf` and `terraform.tfvars`**
![main outputs tfvars](../assets/screenshots/lab2/03-code-main-outputs-tfvars.png)

**4. `init` and `validate`**
![init and validate](../assets/screenshots/lab2/04-init-validate.png)

**5. `terraform plan`**
![plan](../assets/screenshots/lab2/05-plan.png)

**6. `terraform apply` with the `bucket_arn` output**
![apply](../assets/screenshots/lab2/06-apply-output.png)

**7. The bucket in the S3 console**
![S3 console](../assets/screenshots/lab2/07-s3-console.png)

**8. `terraform destroy`**
![destroy](../assets/screenshots/lab2/08-destroy.png)

**9. The `lab2` folder on GitHub**
![GitHub lab2](../assets/screenshots/lab2/09-github-lab2.png)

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
