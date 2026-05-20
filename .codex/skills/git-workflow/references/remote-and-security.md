# Git Remote, Security & GitHub Reference

## Khi nào đọc file này

Load file này khi cần chi tiết về: setup remote repository, bảo mật khi push lên
GitHub, authentication (SSH/PAT), Git version compatibility, hoặc GitHub-specific
gotchas như force push, protected branches, LFS.

---

## Remote Repository Setup

### Khởi tạo repo mới và đẩy lên GitHub

```bash
# Bước 1: Init local repo
git init
git add .
git commit -m "chore: initial commit"

# Bước 2: Tạo repo trên GitHub (qua web hoặc CLI)
gh repo create my-project --public --source=. --remote=origin
# Hoặc thủ công sau khi tạo trên github.com:
git remote add origin https://github.com/username/my-project.git

# Bước 3: Push lần đầu
git branch -M main           # Đổi branch về 'main' nếu đang là 'master'
git push -u origin main      # -u = set upstream, chỉ cần làm 1 lần
```

### Clone repo về local

```bash
# HTTPS (không cần SSH key, dùng PAT để auth)
git clone https://github.com/username/repo.git

# SSH (cần setup SSH key — khuyến nghị cho daily use)
git clone git@github.com:username/repo.git

# Clone vào folder tên khác
git clone https://github.com/username/repo.git my-folder-name

# Clone chỉ 1 branch cụ thể (nhanh hơn với repo lớn)
git clone --branch main --single-branch https://github.com/username/repo.git
```

### Quản lý remote

```bash
# Xem danh sách remotes
git remote -v

# Thêm remote (ví dụ: fork + upstream)
git remote add upstream https://github.com/original-owner/repo.git

# Đổi URL remote (ví dụ: chuyển từ HTTPS sang SSH)
git remote set-url origin git@github.com:username/repo.git

# Xóa remote
git remote remove old-remote

# Rename remote
git remote rename origin upstream
```

### Sync fork với upstream

```bash
git fetch upstream
git checkout main
git merge upstream/main   # hoặc: git rebase upstream/main
git push origin main
```

---

## Bảo mật khi Push lên GitHub

### ⚠️ KHÔNG BAO GIỜ commit những thứ này

```
❌ API keys, secret keys, private keys
❌ Passwords, database credentials
❌ .env files chứa secrets thật
❌ Private SSH keys (~/.ssh/id_rsa)
❌ AWS/GCP/Azure credentials
❌ JWT signing secrets
❌ OAuth client secrets
```

**Nếu lỡ commit secret → xem phần "Xử lý khi lỡ commit secret" bên dưới.**

### .gitignore chuẩn cho mọi project

```gitignore
# Environment & Secrets
.env
.env.*
!.env.example        # Cho phép file example (không có secret thật)
*.pem
*.key
*.p12
*.pfx

# Credentials files
.aws/credentials
.gcloud/
*.json.credentials

# OS files
.DS_Store
Thumbs.db
desktop.ini

# IDE
.idea/
.vscode/settings.json
*.swp
*.swo

# Dependencies (không commit vào repo)
node_modules/
vendor/
.venv/
__pycache__/
*.pyc

# Build outputs
dist/
build/
*.egg-info/
.next/
out/

# Logs
*.log
logs/

# Test coverage
coverage/
.coverage
htmlcov/
```

**Tạo nhanh .gitignore:** Dùng [gitignore.io](https://gitignore.io) hoặc:
```bash
curl -sL https://www.toptal.com/developers/gitignore/api/python,node,macos > .gitignore
```

### Lưu secrets đúng cách

```bash
# Dùng environment variables, không hardcode
export DATABASE_URL="postgresql://..."

# .env.example — commit file này (chỉ chứa tên biến, không có giá trị)
DATABASE_URL=
API_KEY=
SECRET_KEY=

# Dùng secret manager (production)
# AWS Secrets Manager, GCP Secret Manager, HashiCorp Vault, Doppler
```

### Xử lý khi lỡ commit secret

```bash
# Bước 1: NGAY LẬP TỨC revoke/rotate secret đó (quan trọng nhất!)
# Bước 2: Xóa khỏi history (nếu chưa push)

# Option A: Nếu commit cuối (chưa push)
git reset HEAD~1
# Sửa file, xóa secret, rồi commit lại

# Option B: Nếu đã push → dùng git-filter-repo (không dùng filter-branch nữa)
pip install git-filter-repo
git filter-repo --path secrets.env --invert-paths --force
git push origin --force --all
git push origin --force --tags

# Lưu ý: force push sẽ ảnh hưởng mọi người đang clone repo
# Thông báo cho team và yêu cầu họ re-clone
```

---

## Authentication — SSH vs HTTPS vs PAT

| | SSH Key | HTTPS + PAT | HTTPS + credential manager |
|--|---------|-------------|---------------------------|
| Setup | Phức tạp hơn | Đơn giản | Đơn giản |
| Daily use | Không cần nhập gì | Cần PAT | Tự động |
| Security | Cao nhất | Cao (nếu PAT scoped) | Phụ thuộc storage |
| Khuyến nghị | ✅ Dev machine | ✅ CI/CD | ✅ Người mới |

### Setup SSH key cho GitHub

```bash
# 1. Tạo SSH key
ssh-keygen -t ed25519 -C "your-email@example.com"
# Lưu tại ~/.ssh/id_ed25519 (default)

# 2. Thêm vào SSH agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519

# 3. Copy public key
cat ~/.ssh/id_ed25519.pub
# Dán vào: GitHub → Settings → SSH and GPG keys → New SSH key

# 4. Test connection
ssh -T git@github.com
# Kết quả: "Hi username! You've successfully authenticated..."
```

### Personal Access Token (PAT) cho HTTPS

```bash
# Tạo PAT: GitHub → Settings → Developer settings → Personal access tokens
# Scope tối thiểu: repo (full), không cần admin

# Lưu PAT vào credential manager (không hardcode)
git config --global credential.helper store     # macOS/Linux (lưu file)
git config --global credential.helper osxkeychain  # macOS keychain
git config --global credential.helper manager     # Windows

# Khi push lần đầu, nhập username + PAT (không phải password)
```

---

## Git Version Compatibility

### Kiểm tra version đang dùng

```bash
git --version
# Output: git version 2.x.x
```

### Các tính năng theo version

| Tính năng | Git version tối thiểu | Lưu ý |
|-----------|----------------------|-------|
| `git switch` / `git restore` | 2.23+ | Thay thế `git checkout` |
| `git worktree` | 2.5+ | Nhiều working trees |
| `git sparse-checkout` | 2.25+ | Clone một phần repo lớn |
| `git maintenance` | 2.29+ | Auto-maintenance background |
| `git log --remerge-diff` | 2.36+ | Xem diff qua merge |
| `init.defaultBranch = main` | 2.28+ | Đặt default branch là main |
| `git filter-repo` | Plugin, mọi version | Thay thế filter-branch |
| Signed commits (SSH) | 2.34+ | Thay vì GPG |

### Recommended config cho version mới

```bash
# Set default branch name là 'main' (Git 2.28+)
git config --global init.defaultBranch main

# Dùng rebase khi pull thay vì merge (Git 2.27+)
git config --global pull.rebase true

# Auto stash khi rebase (Git 2.27+)
git config --global rebase.autoStash true

# Hiển thị submodule status (Git 2.13+)
git config --global status.submoduleSummary true

# Tự động prune remote branches đã xóa
git config --global fetch.prune true

# Dùng patience diff algorithm (tốt hơn cho merge conflicts)
git config --global diff.algorithm patience
```

### Backward compatibility gotchas

```bash
# ❌ git checkout -b branch (cũ nhưng vẫn hoạt động mọi version)
# ✅ git switch -c branch (mới, rõ ràng hơn — Git 2.23+)

# ❌ git checkout -- file (phục hồi file)
# ✅ git restore file (Git 2.23+)

# ❌ git branch -m master main (đổi local branch)
# + git push origin -u main (đổi default trên remote — cần quyền admin)
# Xem: GitHub Settings → Branches → Default branch

# ❌ git filter-branch --tree-filter ... (deprecated, chậm, nguy hiểm)
# ✅ git filter-repo (cần cài riêng, nhanh hơn 10-100x)
```

---

## GitHub-specific Gotchas

### Force push — Cẩn thận

```bash
# Force push — GHI ĐÈ HISTORY trên remote
git push --force origin branch-name

# Safer alternative: --force-with-lease
# Chỉ force push nếu remote chưa có commits mới từ người khác
git push --force-with-lease origin branch-name

# ❌ KHÔNG BAO GIỜ force push vào: main, develop, release/*
# ✅ OK force push vào: feature branch của riêng bạn (khi rebase)
```

### Protected branches

GitHub cho phép protect branches với rules:
- Require PR reviews trước khi merge
- Require CI checks pass
- Restrict who can push directly
- Disallow force push

```bash
# Setup qua GitHub UI: Settings → Branches → Add rule
# Pattern: main, develop, release/*

# Nếu bị block khi push vào protected branch:
# → Tạo feature branch, mở PR
```

### Large files — Git LFS

```bash
# Git không phù hợp cho files > 100MB
# GitHub từ chối files > 100MB, warning files > 50MB

# Dùng Git LFS cho: videos, datasets lớn, binary files
git lfs install
git lfs track "*.psd" "*.mp4" "*.zip"
git add .gitattributes
git add large-file.psd
git commit -m "chore: add design files via LFS"
```

### GitHub Actions — CI/CD secrets

```yaml
# .github/workflows/deploy.yml
# Secrets được set tại: Settings → Secrets → Actions

env:
  API_KEY: ${{ secrets.API_KEY }}      # ✅ Dùng secrets
  API_KEY: "hardcoded-value"           # ❌ Không bao giờ làm thế này
```

---

## Checklist trước khi Push lên GitHub

```
Bảo mật:
[ ] .gitignore đã exclude .env, secrets, credentials?
[ ] git status — không có file nhạy cảm nào staged?
[ ] git diff --staged — không có hardcoded keys/passwords?
[ ] README.md có thông tin cần thiết?

Code quality:
[ ] Tests pass locally?
[ ] Linting pass?
[ ] Commit messages theo conventional commits?
[ ] Branch name có ý nghĩa (feature/xxx, fix/xxx)?

GitHub setup:
[ ] Repo visibility đúng (public/private)?
[ ] Branch protection rules đã set cho main?
[ ] .github/workflows/ nếu cần CI/CD?
[ ] LICENSE file nếu là public repo?
```
