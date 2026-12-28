#!/usr/bin/env python3
"""Makes the animated SVG diagrams. Run from the repo root:  python3 tools/make_diagrams.py"""
import os
from xml.sax.saxutils import escape as esc

OUT = "assets/diagrams"
W = 800
WARN = []

STYLE = """<style>
text{font-family:'Segoe UI',Arial,sans-serif}
.h{font-size:18px;font-weight:700;fill:#fff}
.t{font-size:15px;font-weight:600;fill:#eaf2ff}
.s{font-size:12px;fill:#a9bddb}
.n{font-size:12px;fill:#ffd37a}
.r{font-size:12px;fill:#ff8a8a}
.m{font-size:13px;font-family:Consolas,monospace;fill:#c7f9cc}
.f{fill:none;stroke:#5eead4;stroke-width:2.2;stroke-dasharray:8 6;animation:d 1s linear infinite}
.b{animation:p 3s ease-in-out infinite}
.w1{animation:m 9s linear infinite}
.w2{animation:m 14s linear infinite}
.w3{animation:m 22s linear infinite}
@keyframes d{to{stroke-dashoffset:-14}}
@keyframes p{50%{opacity:.6}}
@keyframes m{to{transform:translateX(-400px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""


def wave(y, cls, color, op):
    d = f"M-400,{y} Q-300,{y-30} -200,{y} " + " ".join(f"T{x},{y}" for x in range(0, 1201, 200))
    return f'<path class="{cls}" d="{d}" fill="none" stroke="{color}" stroke-width="2" opacity="{op}"/>'


class Svg:
    def __init__(self, name, h, title=None):
        self.name, self.h, self.parts = name, h, []
        if title:
            self.parts.append(f'<text class="h" x="20" y="30">{esc(title)}</text>')

    def box(self, x, y, w, h, title, subs=(), c="#8b5cf6", delay=0):
        if len(title) * 8.7 > w - 14:
            WARN.append(f"{self.name}: title too wide: {title}")
        for s in subs:
            if len(s) * 6.6 > w - 14:
                WARN.append(f"{self.name}: sub too wide: {s}")
        if subs and 28 + 17 * len(subs) + 6 > h:
            WARN.append(f"{self.name}: box too short: {title}")
        p = self.parts
        p.append(f'<rect class="b" style="animation-delay:{delay}s" x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#0f1b3a" stroke="{c}" stroke-width="2"/>')
        ty = y + 24 if subs else y + h / 2 + 5
        p.append(f'<text class="t" x="{x + w / 2}" y="{ty}" text-anchor="middle">{esc(title)}</text>')
        for i, s in enumerate(subs):
            p.append(f'<text class="s" x="{x + w / 2}" y="{y + 43 + 17 * i}" text-anchor="middle">{esc(s)}</text>')

    def row(self, x, y, w, h, left, right, c):
        self.parts.append(f'<rect class="b" x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#0f1b3a" stroke="{c}" stroke-width="2"/>')
        self.parts.append(f'<text class="t" x="{x + 12}" y="{y + h / 2 + 5}">{esc(left)}</text>')
        self.parts.append(f'<text class="s" x="{x + w - 12}" y="{y + h / 2 + 4}" text-anchor="end">{esc(right)}</text>')

    def frame(self, x, y, w, h, title, c="#ff9900"):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#ffffff" fill-opacity=".03" stroke="{c}" stroke-width="1.5" stroke-dasharray="6 5"/>')
        self.parts.append(f'<text class="n" x="{x + 14}" y="{y + 20}">{esc(title)}</text>')

    def arrow(self, pts, dur=2.4, begin=0):
        d = "M" + " L".join(f"{a},{b}" for a, b in pts)
        self.parts.append(f'<path class="f" d="{d}" marker-end="url(#a)"/>')
        self.parts.append(f'<circle r="4.5" fill="#fff"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{d}"/></circle>')

    def text(self, x, y, s, cls="n", anchor="middle"):
        self.parts.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}">{esc(s)}</text>')

    def save(self):
        h = self.h
        bg = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a1128"/><stop offset="1" stop-color="#16265a"/></linearGradient>'
              f'<marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#5eead4"/></marker></defs>'
              f'<rect width="{W}" height="{h}" rx="14" fill="url(#bg)"/>'
              + wave(int(h * .30), "w1", "#38bdf8", .22) + wave(int(h * .55), "w2", "#a78bfa", .20) + wave(int(h * .80), "w3", "#5eead4", .18))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{esc(self.name)}">'
               + STYLE + bg + "".join(self.parts) + "</svg>")
        os.makedirs(OUT, exist_ok=True)
        with open(f"{OUT}/{self.name}.svg", "w", encoding="utf-8") as fh:
            fh.write(svg)


P, O, G, B, K = "#8b5cf6", "#ff9900", "#22c55e", "#38bdf8", "#64748b"


def banner():
    s = Svg("banner", 170)
    s.parts.append('<text x="400" y="70" text-anchor="middle" style="font-size:26px;font-weight:800;fill:#fff">Healthcare Infrastructure on AWS with Terraform</text>')
    s.parts.append('<text class="s" x="400" y="98" text-anchor="middle" style="font-size:14px">Project 5 · Infrastructure as Code Foundations with Terraform · ap-south-1</text>')
    s.arrow([(120, 135), (680, 135)], dur=5)
    s.text(400, 158, "Terraform · AWS S3 · DynamoDB · VPC · GitHub · Jira", "n")
    s.save()


def overall():
    s = Svg("overall", 490, "Architecture · the whole project")
    s.box(20, 50, 160, 70, "WSL + VS Code", ["you write .tf code"], B)
    s.box(240, 50, 210, 70, "GitHub repo", ["healthcare-terraform-infra", "code only, no state files"], G)
    s.box(510, 50, 200, 70, "Jira · MDP-26", ["Epic + 11 tasks", "branch → PR #1 → merge"], "#2684ff")
    s.arrow([(180, 85), (240, 85)]); s.text(210, 76, "git push", "s")
    s.arrow([(450, 85), (510, 85)]); s.text(480, 76, "ticket ID", "s")
    s.box(20, 170, 160, 78, "Terraform", ["init · plan · apply", "provider ~> 5.0"], P)
    s.arrow([(100, 120), (100, 170)])
    s.frame(230, 150, 550, 320, "AWS · ap-south-1 (Mumbai)")
    s.box(250, 175, 300, 80, "S3 state bucket", ["jhansi-tf-state-0214", "versioning · AES256 · no public access"], O)
    s.box(570, 175, 190, 80, "DynamoDB", ["terraform-locks", "state lock · LockID"], O)
    s.arrow([(180, 209), (250, 209)])
    for i, (n, c) in enumerate([("dev", "10.0.0.0/16"), ("qa", "10.1.0.0/16"), ("prod", "10.2.0.0/16")]):
        x = 250 + 112 * i
        s.box(x, 290, 100, 70, n, [c, "own state"], G, delay=i * .4)
        s.arrow([(x + 50, 290), (x + 50, 255)], dur=1.6)
    s.arrow([(100, 248), (100, 325), (250, 325)], dur=3)
    s.box(620, 290, 150, 70, "modules/vpc", ["reusable module", "18 resources"], P)
    s.arrow([(574, 325), (620, 325)], dur=1.2)
    s.box(250, 385, 520, 56, "dev-vpc", ["3 public + 3 private subnets · IGW · NAT · route tables"], B)
    s.arrow([(695, 360), (695, 385)], dur=1.2)
    s.text(510, 458, "Applied in dev, then destroyed the same day (the NAT Gateway costs money)", "r")
    s.save()


def setup():
    s = Svg("setup", 280, "Step 0 · Setup and GitHub")
    s.box(20, 50, 160, 78, "Ubuntu (WSL)", ["VS Code + extensions"], B)
    s.box(220, 50, 160, 78, "Terraform 1.16.5", ["+ AWS CLI v2"], P)
    s.box(420, 50, 160, 78, "IAM user", ["terraform-user", "profile: terraform"], O)
    s.box(620, 50, 160, 78, "AWS", ["ap-south-1 (Mumbai)"], O)
    for x in (180, 380, 580):
        s.arrow([(x, 89), (x + 40, 89)], dur=1.2)
    s.box(20, 170, 160, 78, "Git", ["+ .gitignore", "no state, no tfvars"], G)
    s.box(220, 170, 340, 78, "GitHub repo", ["Jhansi-112/healthcare-terraform-infra", "branch: main"], G)
    s.box(600, 170, 180, 78, "First commit", ["d07fb23", ".gitignore"], G)
    s.arrow([(100, 128), (100, 170)], dur=1.6)
    s.arrow([(180, 209), (220, 209)], dur=1.2)
    s.arrow([(560, 209), (600, 209)], dur=1.2)
    s.text(400, 270, "Rule: never push .terraform/, *.tfstate or *.tfvars", "n")
    s.save()


def lab1():
    s = Svg("lab1", 300, "Lab 1 · First resource: one S3 bucket")
    s.box(30, 70, 200, 76, "main.tf", ["provider + one bucket", "everything in one file"], B)
    s.box(300, 70, 200, 76, "Terraform", ["init → plan → apply", "provider ~> 5.0"], P)
    s.box(570, 70, 200, 76, "S3 bucket", ["jhansi-tf-test-0214", "ap-south-1"], O)
    s.arrow([(230, 108), (300, 108)], dur=1.6); s.text(265, 98, "read", "s")
    s.arrow([(500, 108), (570, 108)], dur=1.6); s.text(535, 98, "create", "s")
    s.box(300, 195, 200, 60, "terraform.tfstate", ["local, on laptop"], K)
    s.arrow([(400, 146), (400, 195)], dur=1.4)
    s.text(670, 215, "terraform destroy", "r"); s.text(670, 233, "bucket deleted", "r")
    s.text(400, 288, "Commit 2013068 · Lab 1: first S3 bucket", "n")
    s.save()


def lab2():
    s = Svg("lab2", 320, "Lab 2 · Split the code into files")
    rows = [("provider.tf", "where to build"), ("variables.tf", "inputs"), ("main.tf", "what to build"),
            ("outputs.tf", "results"), ("terraform.tfvars", "my values (not pushed)")]
    for i, (a, b) in enumerate(rows):
        s.row(20, 50 + 42 * i, 330, 34, a, b, B if i < 4 else K)
    s.box(410, 110, 150, 80, "Terraform", ["reads all .tf files", "as one"], P)
    s.box(620, 110, 160, 80, "S3 bucket", ["jhansi-tf-lab2-0214"], O)
    s.arrow([(350, 150), (410, 150)], dur=1.4)
    s.arrow([(560, 150), (620, 150)], dur=1.4)
    s.arrow([(700, 190), (700, 215)], dur=1.2); s.text(700, 232, "bucket_arn printed", "n")
    s.text(400, 288, "tfvars gives the value → variables.tf declares it → main.tf uses var.bucket_name", "s")
    s.text(400, 308, "Commit 37de557 · Lab 2: split files", "n")
    s.save()


def lab3():
    s = Svg("lab3", 310, "Lab 3 · State bucket + lock table (5 resources)")
    s.box(30, 110, 150, 76, "Terraform", ["init → plan → apply", "5 added"], P)
    s.frame(230, 40, 550, 240, "Created in AWS · ap-south-1")
    s.box(250, 70, 290, 56, "S3 bucket", ["jhansi-tf-state-0214"], O)
    for i, t in enumerate(["versioning: Enabled", "encryption: AES256", "public access: blocked"]):
        s.box(250, 138 + 38 * i, 290, 32, t, (), G, delay=i * .5)
    s.box(570, 70, 190, 92, "DynamoDB table", ["terraform-locks", "hash key: LockID", "PAY_PER_REQUEST"], O)
    s.arrow([(180, 148), (230, 148)], dur=1.2)
    s.text(505, 298, "Keep these. Do not destroy until the very end. Commit 1bf6d9f", "n")
    s.save()


def lab4():
    s = Svg("lab4", 290, "Lab 4 · Move state from the laptop to S3")
    s.box(30, 90, 170, 76, "terraform.tfstate", ["on laptop (before)", "empty after migrate"], K)
    s.box(360, 90, 230, 76, "S3 state bucket", ["jhansi-tf-state-0214", "key: lab3/terraform.tfstate"], O)
    s.box(630, 90, 150, 76, "DynamoDB", ["terraform-locks", "locks during apply"], O)
    s.arrow([(200, 128), (360, 128)], dur=2); s.text(280, 118, "init -migrate-state", "s")
    s.arrow([(590, 128), (630, 128)], dur=1.2)
    s.text(400, 215, 'backend "s3" { bucket · key · region · dynamodb_table · encrypt }', "m")
    s.text(400, 245, "terraform state list → 5 resources · terraform plan → No changes", "n")
    s.text(400, 275, "Commit 46086ab · Lab 4: S3 backend and state migration", "n")
    s.save()


def lab5():
    s = Svg("lab5", 320, "Lab 5 · One state file per environment")
    for i, (n, c) in enumerate([("dev", "10.0.0.0/16"), ("qa", "10.1.0.0/16"), ("prod", "10.2.0.0/16")]):
        y = 50 + 62 * i
        s.box(30, y, 200, 52, "envs/" + n, ["vpc_cidr " + c], G, delay=i * .4)
        s.arrow([(230, y + 26), (440, y + 26)], dur=2 + i * .3)
    s.frame(420, 30, 360, 255, "S3 · jhansi-tf-state-0214")
    for i, t in enumerate(["dev/terraform.tfstate", "qa/terraform.tfstate", "prod/terraform.tfstate"]):
        s.box(440, 59 + 62 * i, 320, 34, t, (), O, delay=i * .4)
    s.box(440, 245, 320, 34, "lab3/terraform.tfstate  (Lab 4)", (), K)
    s.text(400, 304, "Same bucket, same lock table. Only the key changes. Commit dcfb9b0", "n")
    s.save()


def lab6():
    s = Svg("lab6", 470, "Lab 6 · VPC module (dev)")
    s.box(20, 95, 170, 70, "envs/dev", ['module "vpc" { }', "vpc_cidr 10.0.0.0/16"], G)
    s.box(20, 230, 170, 88, "modules/vpc", ["3 files", "count = 3 → 3 AZs", "18 resources"], P)
    s.arrow([(105, 165), (105, 230)], dur=1.6)
    s.arrow([(190, 290), (330, 290)], dur=2)
    s.frame(330, 70, 450, 365, "dev-vpc · 10.0.0.0/16 · ap-south-1")
    s.text(555, 62, "Internet", "n")
    s.box(350, 95, 410, 34, "Internet Gateway · dev-igw", (), O)
    s.arrow([(555, 95), (555, 70)], dur=1.4)
    az = ["ap-south-1a", "ap-south-1b", "ap-south-1c"]
    for i in range(3):
        x = 350 + 145 * i
        extra = "NAT lives here" if i == 0 else "route → IGW"
        s.box(x, 155, 125, 86, f"public-{i + 1}", [az[i], f"10.0.{i}.0/24", extra], B)
        s.arrow([(x + 62, 129), (x + 62, 155)], dur=1.2)
        s.box(x, 290, 125, 70, f"private-{i + 1}", [az[i], f"10.0.{10 + i}.0/24"], P)
    s.arrow([(412, 290), (412, 241)], dur=1.6)
    s.arrow([(557, 290), (557, 262), (430, 262), (430, 241)], dur=2.6)
    s.arrow([(702, 290), (702, 274), (448, 274), (448, 241)], dur=3.2)
    s.box(350, 375, 200, 52, "dev-public-rt", ["0.0.0.0/0 → IGW"], O)
    s.box(570, 375, 190, 52, "dev-private-rt", ["0.0.0.0/0 → NAT"], O)
    s.text(400, 458, "Destroyed the same day: the NAT Gateway costs money. Commit ce044f8", "r")
    s.save()


def jira():
    s = Svg("jira", 300, "Jira + Git workflow · MDP-26")
    xs = [12, 172, 332, 492, 652]
    boxes = [("Epic MDP-26", ["Healthcare Infra", "on AWS + Terraform", "11 tasks"], "#2684ff"),
             ("Branch", ["MDP-26-healthcare-", "infra-on-aws-with-", "terraform"], G),
             ("Commit", ["de5bf82", "MDP-26: add Jira", "tracking section", "to README"], G),
             ("Pull request", ["#1 · merged", "MDP-26: add Jira", "tracking section", "to README"], G),
             ("main", ["df32386", "merge of PR #1", "10 commits"], P)]
    for i, (t, sub, c) in enumerate(boxes):
        s.box(xs[i], 50, 136, 104, t, sub, c, delay=i * .4)
        if i < 4:
            s.arrow([(xs[i] + 136, 102), (xs[i + 1], 102)], dur=1.2)
    s.text(400, 190, "Kanban board (project MDP): same 3 moves for every task", "n")
    for i, (t, sub) in enumerate([("To Do", "ticket created"), ("In Progress", "comment: started"), ("Done", "comment: done + commit link")]):
        s.box(40 + 255 * i, 205, 210, 70, t, [sub], "#2684ff", delay=i * .4)
        if i < 2:
            s.arrow([(250 + 255 * i, 240), (295 + 255 * i, 240)], dur=1.2)
    s.save()


for fn in (banner, overall, setup, lab1, lab2, lab3, lab4, lab5, lab6, jira):
    fn()
print("Done. Wrote 10 diagrams to", OUT)
for w in WARN:
    print("WARNING:", w)
