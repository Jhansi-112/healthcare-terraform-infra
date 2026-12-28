# Lab 6: VPC module

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/lab6.svg" alt="Lab 6 diagram" width="100%"></p>

## Goal

Build the network for the healthcare app as a reusable module, and call it from `envs/dev`. The VPC has 3 public subnets, 3 private subnets, an Internet Gateway, one NAT Gateway and route tables. The NAT Gateway costs about $0.045 per hour, so I destroy everything the same day.

## Steps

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

## Screenshots

**1. `terraform init` installs the new module (IDs hidden)**
![`terraform init` installs the new module](../assets/screenshots/lab6/01-init-modules.png)

**2. `fmt`, `validate` and the start of `plan`**
![`fmt`](../assets/screenshots/lab6/02-validate-plan.png)

**3. `terraform plan`: 18 to add**
![`terraform plan`: 18 to add](../assets/screenshots/lab6/03-plan-18.png)

**4. `terraform apply`: 18 added, with the `vpc_id` output**
![`terraform apply`: 18 added](../assets/screenshots/lab6/04-apply-complete-18.png)

**5. Your VPCs: `dev-vpc` is Available (account number hidden)**
![Your VPCs: `dev-vpc` is Available (accou](../assets/screenshots/lab6/05-console-vpc.png)

**6. VPC details: CIDR `10.0.0.0/16`, DNS enabled (owner ID hidden)**
![VPC details: CIDR `10.0.0.0/16`](../assets/screenshots/lab6/06-console-vpc-details.png)

**7. Resource map: 6 subnets in 3 availability zones**
![Resource map: 6 subnets in 3 availabilit](../assets/screenshots/lab6/07-console-resource-map.png)

**8. Resource map: route tables and gateways**
![Resource map: route tables and gateways](../assets/screenshots/lab6/08-console-resource-map-routes.png)

**9. Internet gateway `dev-igw` is attached**
![Internet gateway `dev-igw` is attached](../assets/screenshots/lab6/09-console-igw.png)

**10. Route tables: `dev-public-rt` and `dev-private-rt`**
![Route tables: `dev-public-rt` and `dev-p](../assets/screenshots/lab6/10-console-route-tables.png)

**11. Subnets in the dev VPC**
![Subnets in the dev VPC](../assets/screenshots/lab6/11-console-subnets.png)

**12. `terraform destroy`: 18 destroyed**
![`terraform destroy`: 18 destroyed](../assets/screenshots/lab6/12-destroy-18.png)

**13. `git commit` and `git push` for Lab 6**
![`git commit` and `git push` for Lab 6](../assets/screenshots/lab6/13-git-commit-push.png)

**14. The `modules/vpc` folder on GitHub**
![The `modules/vpc` folder on GitHub](../assets/screenshots/lab6/14-github-modules-vpc.png)

## Explanation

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

## Common errors

| Error | Fix |
|-------|-----|
| `Module not installed` | Run `terraform init` again |
| `NoSuchBucket` | Typo in the bucket name in `envs/dev/main.tf` |
| `AddressLimitExceeded` or `VpcLimitExceeded` | AWS allows 5 Elastic IPs and 5 VPCs per region. Delete unused ones |
| `Unsupported argument` or a red line | A typo, or a file in the wrong folder |

## Interview line

"I wrote a reusable VPC module with `count` and `cidrsubnet`, called it from each environment, and destroyed it the same day because of the NAT Gateway cost."

Commit: `ce044f8` Lab 6: VPC module and dev environment
