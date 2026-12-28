# Step 0: Setup and GitHub

[Back to the main README](../README.md)

<p align="center"><img src="../assets/diagrams/setup.svg" alt="Setup and GitHub diagram" width="100%"></p>

## Goal

Get a safe place to run Terraform and a GitHub repo to keep the code. Terraform and the AWS CLI run in Ubuntu (WSL). VS Code is connected to WSL.

## Steps

### 1. Install Terraform in Ubuntu (WSL)

```bash
sudo apt update && sudo apt install -y gnupg curl unzip wget
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com noble main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install -y terraform
terraform -version
```

My Ubuntu version name was too new for HashiCorp's repo, so I wrote `noble` in the source line instead of `$(lsb_release -cs)`. Result: Terraform v1.16.5.

### 2. Install the AWS CLI

```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o awscliv2.zip
unzip awscliv2.zip && sudo ./aws/install
aws --version
```

### 3. Make an IAM user and a separate profile

1. AWS Console, then IAM, then Users, then **Create user**. User name: `terraform-user`. Console access is not needed.
2. Open the user and create an access key.
3. Save it under its own profile, so it stays separate from other keys:

```bash
aws configure --profile terraform
export AWS_PROFILE=terraform
aws sts get-caller-identity
```

The last command must show `terraform-user`. Without `export AWS_PROFILE=terraform` it fails with `NoCredentials` (see the screenshots).

### 4. VS Code

Open the project from Ubuntu with `code .`. Install the **WSL** and **HashiCorp Terraform** extensions.

### 5. Git and GitHub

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

## Screenshots

**1. Create the IAM user `terraform-user` (account number hidden)**
![Create the IAM user `terraform-user` (ac](../assets/screenshots/setup/01-iam-create-user.png)

**2. Terraform and AWS CLI installed, and the `aws configure --profile terraform` commands**
![Terraform and AWS CLI installed](../assets/screenshots/setup/02-install-history.png)

**3. "No credentials" error, then fixed with `export AWS_PROFILE=terraform` (IDs hidden)**
!["No credentials" error](../assets/screenshots/setup/03-profile-error-and-fix.png)

**4. VS Code opened from Ubuntu WSL and the identity check (IDs hidden)**
![VS Code opened from Ubuntu WSL and the i](../assets/screenshots/setup/04-vscode-wsl-identity.png)

**5. Git name, `git init` and the GitHub remote (email hidden)**
![Git name](../assets/screenshots/setup/05-git-config-and-init.png)

**6. First commit with the `.gitignore` file**
![First commit with the `.gitignore` file](../assets/screenshots/setup/06-first-commit.png)

**7. First `git push` to GitHub**
![First `git push` to GitHub](../assets/screenshots/setup/07-first-push.png)

**8. GitHub shows the first commit**
![GitHub shows the first commit](../assets/screenshots/setup/08-github-first-commit.png)

## Explanation

- **Separate profile:** the `terraform` profile keeps these keys apart from my other AWS keys. `aws sts get-caller-identity` proves which user Terraform will use before I build anything.
- **`.gitignore`:** state files can hold secrets, and `.terraform/` holds a very large provider file. Neither goes to GitHub. `*.tfvars` stays on my laptop too.
- **Do not use root keys.** A dedicated IAM user is safer.

## Problems I hit

| Problem | Fix |
|---------|-----|
| `apt install terraform` failed on the repo line | Used `noble` in the source line |
| Paste did not work in the Ubuntu terminal | Ctrl+Shift+V |
| `NoCredentials` error | Run `export AWS_PROFILE=terraform` in every new terminal |
| `git push` rejected: a 674 MB file from `.terraform/` was committed | Fixed `.gitignore`, ran `git reset --mixed origin/main`, committed again and pushed |

## Interview line

"I use a dedicated IAM user and a named profile for Terraform, and I keep state files, tfvars and the `.terraform` folder out of Git."

Commit: `d07fb23` Initial commit: add .gitignore
