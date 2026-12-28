<p align="center">
  <img src="assets/diagrams/banner.svg" alt="Healthcare Infrastructure on AWS with Terraform" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Terraform-1.16.5-7B42BC?logo=terraform&logoColor=white" alt="Terraform 1.16.5">
  <img src="https://img.shields.io/badge/AWS%20provider-5.x-FF9900?logo=amazonaws&logoColor=white" alt="AWS provider 5.x">
  <img src="https://img.shields.io/badge/Region-ap--south--1-232F3E?logo=amazonaws&logoColor=white" alt="Region ap-south-1">
</p>

# Healthcare Infrastructure on AWS with Terraform

**Project 5: Infrastructure as Code Foundations with Terraform.**
I built the AWS network for a healthcare application as code. It is stored in Git and built with Terraform. This page walks through every step in order, with the code, screenshots and a diagram for each step. Just scroll down.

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
- Git and GitHub with a `.gitignore`

## The flow

**Setup and GitHub** → **Lab 1** first resource → **Lab 2** split the files → **Lab 3** state bucket and lock table → **Lab 4** remote state → **Lab 5** environments → **Lab 6** VPC module

---
## Step 0: Setup and GitHub

<p align="center"><img src="assets/diagrams/setup.svg" alt="Setup and GitHub diagram" width="100%"></p>

### Goal

Get a safe place to run Terraform and a GitHub repo to keep the code. Terraform and the AWS CLI run in Ubuntu (WSL). VS Code is connected to WSL.

### Steps

#### 1. Install Terraform in Ubuntu (WSL)

```bash
sudo apt update && sudo apt install -y gnupg curl unzip wget
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com noble main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install -y terraform
terraform -version
```

My Ubuntu version name was too new for HashiCorp's repo, so I wrote `noble` in the source line instead of `$(lsb_release -cs)`. Result: Terraform v1.16.5.

#### 2. Install the AWS CLI

```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o awscliv2.zip
unzip awscliv2.zip && sudo ./aws/install
aws --version
```

#### 3. Make an IAM user and a separate profile

1. AWS Console, then IAM, then Users, then **Create user**. User name: `terraform-user`. Console access is not needed.
2. Open the user and create an access key.
3. Save it under its own profile, so it stays separate from other keys:

```bash
aws configure --profile terraform
export AWS_PROFILE=terraform
aws sts get-caller-identity
```

The last command must show `terraform-user`. Without `export AWS_PROFILE=terraform` it fails with `NoCredentials` (see the screenshots).

#### 4. VS Code

Open the project from Ubuntu with `code .`. Install the **WSL** and **HashiCorp Terraform** extensions.

#### 5. Git and GitHub

```bash
mkdir -p ~/healthcare-terraform-infra
cd ~/healthcare-terraform-infra
git config --global user.name "<your-name>"
git config --global user.email "<your-email>"
git init
```

Create `.gitignore` with these 5 lines:

```
.terraform/
*.tfstate
*.tfstate.*
*.tfvars
crash.log
```

Create an empty repo on GitHub, then:

```bash
git remote add origin https://github.com/Jhansi-112/healthcare-terraform-infra.git
git add .
git commit -m "Initial commit: add .gitignore"
git branch -M main
git push -u origin main
```

### Screenshots

**1. Create the IAM user `terraform-user` (account number hidden)**
![Create the IAM user `terraform-user` (ac](assets/screenshots/setup/01-iam-create-user.png)

**2. Terraform and AWS CLI installed, and the `aws configure --profile terraform` commands**
![Terraform and AWS CLI installed](assets/screenshots/setup/02-install-history.png)

**3. "No credentials" error, then fixed with `export AWS_PROFILE=terraform` (IDs hidden)**
!["No credentials" error](assets/screenshots/setup/03-profile-error-and-fix.png)

**4. VS Code opened from Ubuntu WSL and the identity check (IDs hidden)**
![VS Code opened from Ubuntu WSL and the i](assets/screenshots/setup/04-vscode-wsl-identity.png)

**5. Git name, `git init` and the GitHub remote (email hidden)**
![Git name](assets/screenshots/setup/05-git-config-and-init.png)

**6. First commit with the `.gitignore` file**
![First commit with the `.gitignore` file](assets/screenshots/setup/06-first-commit.png)

**7. First `git push` to GitHub**
![First `git push` to GitHub](assets/screenshots/setup/07-first-push.png)

**8. GitHub shows the first commit**
![GitHub shows the first commit](assets/screenshots/setup/08-github-first-commit.png)

### Explanation

- **Separate profile:** the `terraform` profile keeps these keys apart from my other AWS keys. `aws sts get-caller-identity` proves which user Terraform will use before I build anything.
- **`.gitignore`:** state files can hold secrets, and `.terraform/` holds a very large provider file. Neither goes to GitHub. `*.tfvars` stays on my laptop too.
- **Do not use root keys.** A dedicated IAM user is safer.

### Problems I hit

| Problem | Fix |
|---------|-----|
| `apt install terraform` failed on the repo line | Used `noble` in the source line |
| Paste did not work in the Ubuntu terminal | Ctrl+Shift+V |
| `NoCredentials` error | Run `export AWS_PROFILE=terraform` in every new terminal |
| `git push` rejected: a 674 MB file from `.terraform/` was committed | Fixed `.gitignore`, ran `git reset --mixed origin/main`, committed again and pushed |

Commit: `d07fb23` Initial commit: add .gitignore

---

## Lab 1: First resource (one S3 bucket)

<p align="center"><img src="assets/diagrams/lab1.svg" alt="Lab 1 diagram" width="100%"></p>

### Goal

Write one Terraform file, build one S3 bucket, check it in AWS, then destroy it.

### Steps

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

### Screenshots

**1. The code in `lab1/main.tf` and the start of `terraform plan`**
![The code in `lab1/main.tf` and the start](assets/screenshots/lab1/01-main-tf.png)

**2. `terraform init` and `terraform validate`**
![`terraform init` and `terraform validate](assets/screenshots/lab1/02-init.png)

**3. `terraform plan`: 1 to add**
![`terraform plan`: 1 to add](assets/screenshots/lab1/03-plan.png)

**4. `terraform apply`: 1 added, then `terraform state list`**
![`terraform apply`: 1 added](assets/screenshots/lab1/04-apply.png)

**5. The bucket in the S3 console (account number hidden)**
![The bucket in the S3 console (account nu](assets/screenshots/lab1/05-s3-console.png)

**6. `terraform destroy`: the bucket is removed**
![`terraform destroy`: the bucket is remov](assets/screenshots/lab1/06-destroy.png)

**7. The `lab1` folder on GitHub**
![The `lab1` folder on GitHub](assets/screenshots/lab1/07-github-lab1.png)

### Explanation

- **provider:** a plugin that lets Terraform talk to AWS. `init` downloads it. I pin the version with `~> 5.0`.
- **resource:** one thing to build. Here it is one S3 bucket.
- **plan** only previews. **apply** builds. **destroy** deletes.
- **state:** Terraform's notes about what it built. In this lab the state file is `terraform.tfstate` on my laptop. Lab 4 moves it to S3.

### Common errors

| Error | Fix |
|-------|-----|
| `BucketAlreadyExists` | Change the numbers in the bucket name |
| `No valid credential sources` or `AccessDenied` | Run `export AWS_PROFILE=terraform` again |
| `Invalid bucket name` | Use only small letters, numbers and hyphens |

Commit: `2013068` Lab 1: first S3 bucket

---

## Lab 2: Split the code into files

<p align="center"><img src="assets/diagrams/lab2.svg" alt="Lab 2 diagram" width="100%"></p>

### Goal

Build the same bucket again, but with the code split into files that each do one job, and no hard-coded values.

### Steps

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

### Screenshots

**1. The five files in `lab2` and `terraform init`**
![The five files in `lab2` and `terraform ](assets/screenshots/lab2/01-explorer-five-files.png)

**2. `terraform init`, `fmt` and `validate`: configuration is valid**
![`terraform init`](assets/screenshots/lab2/02-init-validate.png)

**3. `terraform plan`: 1 to add**
![`terraform plan`: 1 to add](assets/screenshots/lab2/03-plan.png)

**4. `terraform apply`: 1 added, with the `bucket_arn` output**
![`terraform apply`: 1 added](assets/screenshots/lab2/04-apply-output.png)

**5. The lab2 bucket in the S3 console (account number hidden)**
![The lab2 bucket in the S3 console (accou](assets/screenshots/lab2/05-s3-console.png)

**6. `terraform destroy`: 1 destroyed**
![`terraform destroy`: 1 destroyed](assets/screenshots/lab2/06-destroy.png)

**7. `git commit` and `git push` for Lab 2**
![`git commit` and `git push` for Lab 2](assets/screenshots/lab2/07-git-commit-push.png)

### Explanation

Terraform reads every `.tf` file in a folder as one. The file names are a team habit that makes code easy to find.

| File | Its job |
|------|---------|
| `provider.tf` | Which cloud, which version, which region |
| `variables.tf` | The inputs the code needs |
| `main.tf` | The resources to build |
| `outputs.tf` | Values printed after apply |
| `terraform.tfvars` | The real values (not pushed to GitHub) |

The value flows like this: `terraform.tfvars` gives `bucket_name`, `variables.tf` declares it, `main.tf` uses `var.bucket_name`, and `outputs.tf` prints the result. The same code can now serve dev, qa and prod with different values.

### Common errors

| Error | Fix |
|-------|-----|
| Red line on `var.region` or `Reference to undeclared input variable` | `variables.tf` is missing or not saved. I hit this and created the file |
| `No value for required variable` | `terraform.tfvars` is missing from the `lab2` folder |
| `BucketAlreadyExists` | Change the numbers in `terraform.tfvars` |

Commit: `37de557` Lab 2: split files

---

## Lab 3: State bucket and lock table

<p align="center"><img src="assets/diagrams/lab3.svg" alt="Lab 3 diagram" width="100%"></p>

### Goal

Create the place where Terraform will keep its state: an S3 bucket (versioned, encrypted, private) and a DynamoDB table for locking. Five resources in total.

### Steps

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

### Screenshots

**1. The code (encryption rule) and `init`, `fmt`, `validate`**
![The code (encryption rule) and `init`](assets/screenshots/lab3/01-code-and-init.png)

**2. `terraform plan`: 5 to add**
![`terraform plan`: 5 to add](assets/screenshots/lab3/02-plan.png)

**3. `terraform apply`: 5 added**
![`terraform apply`: 5 added](assets/screenshots/lab3/03-apply.png)

**4. The state bucket `jhansi-tf-state-0214` in S3 (account number hidden)**
![The state bucket `jhansi-tf-state-0214` ](assets/screenshots/lab3/04-s3-bucket-list.png)

**5. Bucket properties: versioning is enabled (account number hidden)**
![Bucket properties: versioning is enabled](assets/screenshots/lab3/05-s3-versioning.png)

**6. DynamoDB table `terraform-locks` is Active (account number hidden)**
![DynamoDB table `terraform-locks` is Acti](assets/screenshots/lab3/06-dynamodb-table.png)

**7. `git commit` and `git push` for Lab 3**
![`git commit` and `git push` for Lab 3](assets/screenshots/lab3/07-git-commit-push.png)

### Explanation

| Resource | Why |
|----------|-----|
| Bucket | Holds the state files |
| Versioning | Keeps old copies of the state, so a bad change can be undone |
| Encryption `AES256` | AWS locks the files on save and unlocks them when Terraform reads. No key to manage, no cost |
| Public access block | Nobody on the internet can read the state, which can contain secrets |
| DynamoDB table | Gives a lock, so two people cannot apply at the same time |

`LockID` is the key name Terraform needs for the lock table. `PAY_PER_REQUEST` means I pay only when it is used.

### Common errors

| Error | Fix |
|-------|-----|
| `BucketAlreadyExists` | Change the numbers in the bucket name |
| `AccessDenied` or `No valid credential sources` | Run `export AWS_PROFILE=terraform` again |
| Apply stops halfway | Run `terraform apply` again. It continues where it stopped |

Commit: `1bf6d9f` Lab 3: state bucket and lock table

---

## Lab 4: Move the state to S3

<p align="center"><img src="assets/diagrams/lab4.svg" alt="Lab 4 diagram" width="100%"></p>

### Goal

Stop keeping the state file on my laptop. Keep it in the S3 bucket from Lab 3, with the DynamoDB lock. Lab 3 must be applied first.

### Steps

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

### Screenshots

**1. The `backend "s3"` block in `lab3/main.tf`**
![The `backend "s3"` block in `lab3/main.t](assets/screenshots/lab4/01-backend-block.png)

**2. `terraform init -migrate-state` asks to copy the state**
![`terraform init -migrate-state` asks to ](assets/screenshots/lab4/02-migrate-state.png)

**3. The backend is configured**
![The backend is configured](assets/screenshots/lab4/03-migrate-success.png)

**4. The `lab3/` folder in the state bucket (account number hidden)**
![The `lab3/` folder in the state bucket (](assets/screenshots/lab4/04-s3-lab3-state.png)

**5. `aws s3 ls` shows the state file, and `terraform state list`**
![`aws s3 ls` shows the state file](assets/screenshots/lab4/05-s3-ls-and-state-list.png)

**6. `terraform plan`: No changes**
![`terraform plan`: No changes](assets/screenshots/lab4/06-plan-no-changes.png)

**7. `git commit` and `git push` for Lab 4**
![`git commit` and `git push` for Lab 4](assets/screenshots/lab4/07-git-commit-push.png)

**8. The commit on GitHub**
![The commit on GitHub](assets/screenshots/lab4/08-github-commit.png)

### Explanation

- **Local state:** the notes live on one laptop. Only I can see them.
- **Remote state:** the notes live in S3. A team can share them, S3 keeps old versions, and DynamoDB locks them while someone applies.
- The `key` is the path of the state file inside the bucket.
- A yellow warning says `dynamodb_table` is deprecated and `use_lockfile` is preferred. It is only a warning. My course uses DynamoDB for locking.

### Common errors

| Error | Fix |
|-------|-----|
| `NoSuchBucket` | Typo in the bucket name. Compare it with S3 |
| `Backend configuration changed` | Run `terraform init -migrate-state` again |
| `AccessDenied` or `No valid credential sources` | Run `export AWS_PROFILE=terraform` again |

Commit: `46086ab` Lab 4: S3 backend and state migration

---

## Lab 5: Environment folders (dev, qa, prod)

<p align="center"><img src="assets/diagrams/lab5.svg" alt="Lab 5 diagram" width="100%"></p>

### Goal

Make three environment folders. They share one bucket and one lock table, but each has its own state key. A mistake in dev cannot touch prod. This lab builds no AWS resources, so it costs nothing.

### Steps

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

### Screenshots

**1. Make the folders, copy the files, and `grep key` shows three different keys**
![Make the folders](assets/screenshots/lab5/01-mkdir-cp-sed-grep.png)

**2. `terraform init` in `dev`: backend configured**
![`terraform init` in `dev`: backend confi](assets/screenshots/lab5/02-init-dev.png)

**3. `terraform apply`: 0 added and the environment output**
![`terraform apply`: 0 added and the envir](assets/screenshots/lab5/03-apply-zero-added.png)

**4. `aws s3 ls`: four state files**
![`aws s3 ls`: four state files](assets/screenshots/lab5/04-s3-ls-state-files.png)

**5. The state bucket folders in the S3 console (account number hidden)**
![The state bucket folders in the S3 conso](assets/screenshots/lab5/05-s3-console-folders.png)

**6. `git commit` and `git push` for Lab 5**
![`git commit` and `git push` for Lab 5](assets/screenshots/lab5/06-git-push.png)

**7. The `envs` folder on GitHub**
![The `envs` folder on GitHub](assets/screenshots/lab5/07-github-envs.png)

### Explanation

- **Same bucket, different key.** The key is the file path inside the bucket. Three keys mean three separate state files.
- **Same code, different values.** Only `terraform.tfvars` changes. dev uses `10.0.0.0/16`, qa uses `10.1.0.0/16` and prod uses `10.2.0.0/16`.
- **Why separate state:** a bad `apply` in dev cannot change prod, and one environment's lock does not block another.

### Common errors

| Error | Fix |
|-------|-----|
| `NoSuchBucket` | Typo in the bucket name |
| `No value for required variable` | `terraform.tfvars` is missing in that folder |
| `AccessDenied` | Run `export AWS_PROFILE=terraform` again |

Commit: `dcfb9b0` Lab 5: dev, qa, prod environment folders

---

## Lab 6: VPC module

<p align="center"><img src="assets/diagrams/lab6.svg" alt="Lab 6 diagram" width="100%"></p>

### Goal

Build the network for the healthcare app as a reusable module, and call it from `envs/dev`. The VPC has 3 public subnets, 3 private subnets, an Internet Gateway, one NAT Gateway and route tables. The NAT Gateway costs about $0.045 per hour, so I destroy everything the same day.

### Steps

```bash
export AWS_PROFILE=terraform
cd ~/healthcare-terraform-infra
mkdir -p modules/vpc
```

Create 3 files in `modules/vpc`.

`modules/vpc/variables.tf`

```hcl
variable "name" {
  type = string
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "az_count" {
  type    = number
  default = 3
}
```

`modules/vpc/main.tf`

```hcl
data "aws_availability_zones" "available" {
  state = "available"
}

resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true
  tags                 = { Name = "${var.name}-vpc" }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.main.id
  tags   = { Name = "${var.name}-igw" }
}

resource "aws_subnet" "public" {
  count                   = var.az_count
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, count.index)
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = true
  tags                    = { Name = "${var.name}-public-${count.index + 1}" }
}

resource "aws_subnet" "private" {
  count             = var.az_count
  vpc_id            = aws_vpc.main.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, count.index + 10)
  availability_zone = data.aws_availability_zones.available.names[count.index]
  tags              = { Name = "${var.name}-private-${count.index + 1}" }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }
  tags = { Name = "${var.name}-public-rt" }
}

resource "aws_route_table_association" "public" {
  count          = var.az_count
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

resource "aws_eip" "nat" {
  domain = "vpc"
}

# One NAT only, to save cost while practising
resource "aws_nat_gateway" "main" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.public[0].id
  tags          = { Name = "${var.name}-nat" }
  depends_on    = [aws_internet_gateway.igw]
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.main.id
  }
  tags = { Name = "${var.name}-private-rt" }
}

resource "aws_route_table_association" "private" {
  count          = var.az_count
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private.id
}
```

`modules/vpc/outputs.tf`

```hcl
output "vpc_id" {
  value = aws_vpc.main.id
}

output "public_subnet_ids" {
  value = aws_subnet.public[*].id
}

output "private_subnet_ids" {
  value = aws_subnet.private[*].id
}
```

Replace 2 files in `envs/dev` (the other two stay the same).

`envs/dev/main.tf`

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

module "vpc" {
  source   = "../../modules/vpc"
  name     = var.name
  vpc_cidr = var.vpc_cidr
  az_count = 3
}
```

`envs/dev/outputs.tf`

```hcl
output "environment" {
  value = var.name
}

output "vpc_id" {
  value = module.vpc.vpc_id
}
```

Run Terraform in dev:

```bash
cd ~/healthcare-terraform-infra/envs/dev
terraform init
terraform fmt -recursive
terraform validate
terraform plan
terraform apply
```

`init` must show `Initializing modules...` because there is a new module. `plan` shows `Plan: 18 to add, 0 to change, 0 to destroy.` `apply` (type `yes`) shows `Apply complete! Resources: 18 added` and the `vpc_id` output. The NAT Gateway takes 1 to 2 minutes.

Check in the AWS console (Mumbai region, VPC): `dev-vpc` with `10.0.0.0/16`, 6 subnets, `dev-igw`, `dev-nat`, `dev-public-rt` and `dev-private-rt`.

Destroy the same day, then push:

```bash
terraform destroy
cd ~/healthcare-terraform-infra
git add .
git status
git commit -m "Lab 6: VPC module and dev environment"
git push
```

`terraform destroy` shows `Destroy complete! Resources: 18 destroyed.` The state bucket and lock table from Lab 3 are not touched.

### Screenshots

**1. `terraform init` installs the new module (IDs hidden)**
![`terraform init` installs the new module](assets/screenshots/lab6/01-init-modules.png)

**2. `fmt`, `validate` and the start of `plan`**
![`fmt`](assets/screenshots/lab6/02-validate-plan.png)

**3. `terraform plan`: 18 to add**
![`terraform plan`: 18 to add](assets/screenshots/lab6/03-plan-18.png)

**4. `terraform apply`: 18 added, with the `vpc_id` output**
![`terraform apply`: 18 added](assets/screenshots/lab6/04-apply-complete-18.png)

**5. Your VPCs: `dev-vpc` is Available (account number hidden)**
![Your VPCs: `dev-vpc` is Available (accou](assets/screenshots/lab6/05-console-vpc.png)

**6. VPC details: CIDR `10.0.0.0/16`, DNS enabled (owner ID hidden)**
![VPC details: CIDR `10.0.0.0/16`](assets/screenshots/lab6/06-console-vpc-details.png)

**7. Resource map: 6 subnets in 3 availability zones**
![Resource map: 6 subnets in 3 availabilit](assets/screenshots/lab6/07-console-resource-map.png)

**8. Resource map: route tables and gateways**
![Resource map: route tables and gateways](assets/screenshots/lab6/08-console-resource-map-routes.png)

**9. Internet gateway `dev-igw` is attached**
![Internet gateway `dev-igw` is attached](assets/screenshots/lab6/09-console-igw.png)

**10. Route tables: `dev-public-rt` and `dev-private-rt`**
![Route tables: `dev-public-rt` and `dev-p](assets/screenshots/lab6/10-console-route-tables.png)

**11. Subnets in the dev VPC**
![Subnets in the dev VPC](assets/screenshots/lab6/11-console-subnets.png)

**12. `terraform destroy`: 18 destroyed**
![`terraform destroy`: 18 destroyed](assets/screenshots/lab6/12-destroy-18.png)

**13. `git commit` and `git push` for Lab 6**
![`git commit` and `git push` for Lab 6](assets/screenshots/lab6/13-git-commit-push.png)

**14. The `modules/vpc` folder on GitHub**
![The `modules/vpc` folder on GitHub](assets/screenshots/lab6/14-github-modules-vpc.png)

### Explanation

**The 18 resources**

| Resource | Count |
|----------|-------|
| VPC | 1 |
| Internet Gateway | 1 |
| Public subnets | 3 |
| Private subnets | 3 |
| Route tables (public, private) | 2 |
| Route table associations | 6 |
| Elastic IP for the NAT | 1 |
| NAT Gateway | 1 |
| **Total** | **18** |

- **Module:** a folder of code with inputs (`variables.tf`), resources (`main.tf`) and results (`outputs.tf`). `envs/dev` calls it with a `module` block and passes `name`, `vpc_cidr` and `az_count`. No copy and paste.
- **`count = 3`** builds 3 public and 3 private subnets, one per availability zone.
- **`cidrsubnet(var.vpc_cidr, 8, count.index)`** cuts `/24` subnets out of the VPC range. Public subnets get `10.0.0.0/24`, `10.0.1.0/24` and `10.0.2.0/24`. Private subnets use `count.index + 10`: `10.0.10.0/24`, `10.0.11.0/24` and `10.0.12.0/24`.
- **Public subnets** route `0.0.0.0/0` to the Internet Gateway. **Private subnets** route `0.0.0.0/0` to the NAT Gateway, so they can reach the internet but nobody can reach them.
- **One NAT Gateway only**, to save cost while practising. A real production setup would use one per availability zone.
- **Destroyed the same day.** The NAT Gateway alone took about 1 minute to delete.

### Common errors

| Error | Fix |
|-------|-----|
| `Module not installed` | Run `terraform init` again |
| `NoSuchBucket` | Typo in the bucket name in `envs/dev/main.tf` |
| `AddressLimitExceeded` or `VpcLimitExceeded` | AWS allows 5 Elastic IPs and 5 VPCs per region. Delete unused ones |
| `Unsupported argument` or a red line | A typo, or a file in the wrong folder |

Commit: `ce044f8` Lab 6: VPC module and dev environment

---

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

## Next steps

EC2, load balancer, Auto Scaling Group, RDS, S3, IAM and EKS, added one module at a time.
