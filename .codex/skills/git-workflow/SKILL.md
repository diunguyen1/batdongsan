---
name: git-workflow
description: >
  Git workflow patterns including branching strategies, commit conventions (conventional
  commits), PR descriptions, changelog generation, merge vs rebase, conflict resolution,
  release management, remote repository setup, and GitHub security best practices.
  Trigger on: git, commit, branch, PR, pull request, merge, rebase, changelog, release,
  tag, remote, push, pull, clone, origin, upstream, GitHub, GitLab, SSH key, PAT,
  personal access token, gitignore, force push, git version, setup repo, new repository.
---

# Git Workflow Patterns

Best practices cho Git version control, branching strategies, và collaborative development.

## Khi nào dùng skill này

- Setup Git workflow cho project mới / clone / push repo lên GitHub
- Chọn branching strategy
- Viết commit messages và PR descriptions
- Resolve merge conflicts
- Manage releases và version tags
- Generate changelog
- Setup SSH key, PAT, remote URL
- Review bảo mật trước khi push (secrets, .gitignore)
- Hỏi về Git version compatibility hoặc GitHub-specific behavior

## Khi KHÔNG dùng

- Task không liên quan đến version control
- Câu hỏi về Git syntax thuần túy (chỉ cần tra docs)
- CI/CD pipeline setup (dùng DevOps skill nếu có)

---

## Branching Strategies

### GitHub Flow — Đơn giản, phù hợp đa số

```
main (protected, always deployable)
├── feature/user-auth    → PR → merge to main
├── feature/payment      → PR → merge to main
└── fix/login-bug        → PR → merge to main
```

**Rules:**
- `main` luôn deployable
- Tạo branch từ `main`, PR về `main`
- Deploy ngay sau merge

**Dùng khi:** SaaS, web apps, startup, team nhỏ-vừa.

### Trunk-Based — High velocity

```
main (trunk)
├── feature branch (tối đa 1-2 ngày)
└── feature branch (tối đa 1-2 ngày)
```

**Rules:** Feature flags ẩn code chưa xong. CI phải pass trước merge.

**Dùng khi:** Team 5+ senior, CI/CD mạnh, deploy nhiều lần/ngày.

### GitFlow — Scheduled releases

```
main          ← production
develop       ← integration
├── feature/* → develop
├── release/* → main + develop
└── hotfix/*  → main + develop
```

**Dùng khi:** Enterprise, regulated industries, release có lịch.

---

## Commit Messages — Conventional Commits

### Format

```
<type>(<scope>): <subject>

[optional body]

[optional footer]
```

### Types

| Type | Dùng cho | Ví dụ |
|------|----------|-------|
| `feat` | Feature mới | `feat(auth): add OAuth2 login` |
| `fix` | Bug fix | `fix(api): handle null response` |
| `docs` | Documentation | `docs: update README setup steps` |
| `style` | Formatting | `style: fix indentation in utils` |
| `refactor` | Refactor | `refactor(db): extract query builder` |
| `test` | Tests | `test(auth): add JWT expiry tests` |
| `chore` | Build/deps | `chore: upgrade lodash to 4.17.21` |
| `perf` | Performance | `perf(query): add index on user_id` |
| `ci` | CI config | `ci: add GitHub Actions workflow` |
| `revert` | Revert | `revert: feat(auth): add OAuth2 login` |

### Breaking changes

```
feat(api)!: rename /users endpoint to /accounts

BREAKING CHANGE: /users is now /accounts.
Migration: update all client calls from /users to /accounts.
```

### Subject rules

- Imperative mood: "add feature" không phải "added feature"
- Không capitalize chữ đầu: "add auth" không phải "Add auth"
- Không dấu chấm ở cuối
- Tối đa 72 ký tự
- Scope là module/component bị ảnh hưởng

---

## PR Description Template

```markdown
## Tóm tắt
<!-- Một câu mô tả thay đổi này làm gì -->

## Vấn đề / Context
<!-- Link issue: Closes #123 -->
<!-- Tại sao cần thay đổi này? -->

## Thay đổi
- [ ] Thay đổi 1
- [ ] Thay đổi 2

## Testing
<!-- Đã test gì? Cách reproduce? -->
- [ ] Unit tests pass
- [ ] Manual test: [mô tả steps]

## Screenshots (nếu có UI)

## Checklist
- [ ] Self-review code
- [ ] Tests added/updated
- [ ] Docs updated nếu cần
- [ ] Breaking changes documented
```

---

## Merge vs Rebase

| | Merge | Rebase |
|--|-------|--------|
| History | Preserve, thấy merge commits | Linear, clean |
| Conflict | Giải quyết 1 lần | Có thể giải quyết nhiều lần |
| Khi dùng | Feature branches vào main | Sync branch với main |
| Không dùng | Shared branches | Public/shared branches |

**Golden rule:** Không rebase public branch (main, develop).

---

## Release & Versioning (SemVer)

```
MAJOR.MINOR.PATCH
  │      │     └── Bug fixes, no breaking change
  │      └──────── New features, backward compatible
  └─────────────── Breaking changes
```

### Release checklist

```bash
# 1. Tạo release branch
git checkout -b release/1.2.0 develop

# 2. Bump version
npm version 1.2.0  # hoặc update package.json

# 3. Update CHANGELOG.md

# 4. Merge vào main
git checkout main && git merge release/1.2.0

# 5. Tag
git tag -a v1.2.0 -m "Release 1.2.0"
git push origin v1.2.0

# 6. Merge ngược lại develop
git checkout develop && git merge main
```

---

## Conflict Resolution

```bash
# Xem conflicts
git status

# Sau khi sửa files
git add <resolved-files>
git commit  # hoặc git rebase --continue

# Nếu muốn abort
git merge --abort
git rebase --abort
```

**Tips:**
- Dùng `git log --merge` để xem commits gây conflict
- `git diff --ours` và `git diff --theirs` để so sánh
- Prefer small, frequent merges để tránh conflict lớn

---

## Useful aliases

```bash
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global alias.st "status -sb"
git config --global alias.co "checkout"
git config --global alias.br "branch"
git config --global alias.undo "reset HEAD~1 --mixed"
```


---

## Remote, Security & GitHub Gotchas

Xem chi tiết trong `references/remote-and-security.md`. Nội dung bao gồm:

- **Remote setup** — `git remote add/set-url/rename`, clone HTTPS vs SSH, sync fork
- **Bảo mật khi push** — .gitignore chuẩn, secrets không được commit, xử lý khi lỡ commit secret
- **Authentication** — SSH key setup, Personal Access Token (PAT), credential manager
- **Git version compatibility** — tính năng theo version, recommended global config
- **GitHub-specific gotchas** — force push, protected branches, Git LFS, GitHub Actions secrets
- **Checklist trước khi push** — bảo mật + code quality + GitHub setup

> ⚠️ Đọc phần Bảo mật trước khi push lần đầu lên repo public.
