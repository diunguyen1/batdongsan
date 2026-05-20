# Doc Sync Rules — Change Management Reference

## Nguyên tắc bất biến

> **Tài liệu stale còn tệ hơn không có tài liệu.**
> Người dùng follow hướng dẫn sai → frustration, support tickets, mất trust.

---

## Khi nào bắt buộc cập nhật docs

### Luôn cập nhật (không ngoại lệ)

| Thay đổi | Docs PHẢI update |
|---------|-----------------|
| Thêm tính năng mới cho end user | User Guide + Release Notes |
| Thay đổi UI (vị trí button, tên menu, flow) | User Guide (steps liên quan) |
| Xóa tính năng | User Guide (xóa section) + Changelog (Removed) + FAQ |
| Thay đổi role/permission | Admin Guide + PRD |
| Thay đổi pricing/tier | Feature comparison + Onboarding |
| Thêm/sửa error messages | Troubleshooting section |
| Breaking change bất kỳ | Changelog với migration path |

### Cần đánh giá (case by case)

| Thay đổi | Có thể cần update |
|---------|-----------------|
| Refactor không ảnh hưởng UX | Chỉ nếu có technical docs |
| Performance improvement | Release Notes nếu đáng kể (>20%) |
| Bug fix nhỏ không user-facing | Có thể skip User Guide |
| Internal API change | API docs nếu external consumers |

---

## Quy trình cập nhật khi có thay đổi

### Template: Impact Assessment

Dùng khi có feature change. Copy vào task/ticket:

```
## 📝 Doc Update Needed

**Thay đổi:** [Mô tả tính năng thay đổi]
**Loại:** [ ] Thêm mới  [ ] Sửa đổi  [ ] Xóa  [ ] Breaking change

**Modules cần update:**
- [ ] PRD: [Phần nào cần sửa]
- [ ] User Guide: [Section nào, step nào]
- [ ] Admin Guide: [Nếu có]
- [ ] Onboarding/Tutorial: [Nếu có]
- [ ] FAQ: [Câu hỏi nào cần thêm/sửa]
- [ ] Troubleshooting: [Error mới nào]
- [ ] Release Notes/Changelog: [Luôn cần]
- [ ] README: [Nếu setup thay đổi]
- [ ] In-app help text: [Nếu có]

**Người phụ trách docs:** ___________
**Deadline:** ___ (trước / cùng lúc với code merge)
**Reviewed by:** ___________
```

---

## Đặt tên và tổ chức file docs

### Cấu trúc khuyến nghị

```
docs/
├── prd/
│   ├── PRD-auth-system.md          # PRD theo tính năng
│   ├── PRD-dashboard.md
│   └── PRD-notifications.md
│
├── user-guide/
│   ├── README.md                   # Index / quick nav
│   ├── getting-started.md          # Onboarding mới
│   ├── features/
│   │   ├── authentication.md
│   │   ├── dashboard.md
│   │   └── admin-panel.md
│   └── troubleshooting.md
│
├── admin-guide/
│   ├── user-management.md
│   └── system-settings.md
│
└── CHANGELOG.md                    # Tất cả releases
```

### Quy tắc đặt tên

```
✓ Kebab-case: user-guide-auth.md
✓ Prefix rõ ràng: PRD-, ADR-, GUIDE-
✓ Tên mô tả nội dung, không mô tả version: "auth-system.md" không phải "auth-v2-final-FINAL.md"
✓ Dùng CHANGELOG.md (not changelog, not release-notes, not CHANGES)

❌ "doc1.md", "feature_doc_v3_FINAL_revised.docx"
```

---

## Versioning cho PRD

### Khi nào tăng version

| Thay đổi | Version |
|---------|---------|
| Typo, formatting | Không tăng |
| Clarification nhỏ | Patch: 1.0 → 1.0.1 |
| Thêm/sửa requirements | Minor: 1.0 → 1.1 |
| Thay đổi scope lớn, redesign | Major: 1.0 → 2.0 |

### Status lifecycle

```
🟡 Draft → 🔵 In Review → 🟢 Approved → 🔵 In Development → ✅ Shipped → ⚫ Deprecated
```

- **Draft:** Đang viết, chưa review
- **In Review:** Đang chờ stakeholder review
- **Approved:** Đã có sign-off, sẵn sàng implement
- **In Development:** Dev đang build
- **Shipped:** Đã release
- **Deprecated:** Tính năng đã xóa hoặc thay thế bởi PRD mới

---

## Doc Debt — Nhận biết và xử lý

### Dấu hiệu docs đang stale

```
⚠️ Indicators cần check:
- Bước X trong guide nhắc đến button không còn tồn tại
- Screenshot không match UI hiện tại
- Date cập nhật > 3 tháng với app đang active development
- "Coming soon" / "Sẽ được thêm" nhưng tính năng đã live
- Broken links đến sections khác
- FAQ có câu hỏi về tính năng đã xóa
- Error messages trong Troubleshooting không match error thực tế
```

### Doc debt triage

```
Mức độ | Định nghĩa | Xử lý
────────────────────────────────────────────────────────
P0     | User follow docs sẽ làm sai / gây hại | Fix ngay hôm nay
P1     | User confused, nhiều support tickets   | Fix trong sprint này
P2     | Outdated nhưng không block              | Fix trong 2 sprints
P3     | Minor inaccuracy / typo                 | Fix khi có time
```

---

## Review Checklist — Trước khi merge docs

### Checklist tự review

```
Nội dung:
☐ Thông tin đúng với behavior hiện tại?
☐ Các bước có thể follow end-to-end mà không bị stuck?
☐ Edge cases và error states được đề cập?
☐ Version/Date đã cập nhật?

Ngôn ngữ:
☐ Câu ngắn, rõ ràng, không ambiguous?
☐ Consistent terminology (không lúc gọi "button", lúc gọi "nút")?
☐ Không có typos?
☐ Dùng tiếng Việt tự nhiên (không dịch máy)?

Cross-references:
☐ Links đến sections khác còn hoạt động?
☐ Nếu thay đổi section này, có sections khác đề cập đến nó không?
☐ Release Notes đã được cập nhật?

Format:
☐ Follow đúng template?
☐ Code blocks, tables, headings consistent?
☐ Mục lục còn đúng (nếu có)?
```

### Checklist review cho reviewer

```
User perspective test:
☐ Đọc như người dùng mới — có bị stuck ở bước nào không?
☐ Assumptions về kiến thức kỹ thuật có phù hợp với target audience?
☐ Warning/note boxes có ở đúng chỗ?

Completeness:
☐ Tất cả modules liên quan đã được cập nhật?
☐ Breaking changes có migration path rõ ràng?
☐ Deprecated features có deadline và alternative?
```

---

## Công cụ hỗ trợ

### Tìm docs stale tự động

```bash
# Tìm files docs chưa được update > 90 ngày
find ./docs -name "*.md" -mtime +90 | sort

# Tìm "TODO" còn sót trong docs
grep -r "TODO\|FIXME\|Coming soon\|TBD\|Sẽ cập nhật" docs/ --include="*.md"

# Tìm broken internal links
grep -r "\[.*\](\./" docs/ --include="*.md" | \
  while IFS= read -r line; do
    file=$(echo "$line" | cut -d: -f1)
    link=$(echo "$line" | grep -oP '\(\.\/[^)]+\)')
    # check if file exists
  done

# List tất cả docs với last-modified date
find ./docs -name "*.md" -exec stat -f "%m %N" {} \; | sort -rn | head -20
```

### Git hook — nhắc cập nhật docs khi sửa code

```bash
# .git/hooks/post-commit
#!/bin/bash
# Kiểm tra nếu có thay đổi trong các file UI/API quan trọng
changed=$(git diff --name-only HEAD~1 HEAD 2>/dev/null)

if echo "$changed" | grep -qE "app/|components/|api/|pages/"; then
  echo ""
  echo "⚠️  DOC REMINDER ⚠️"
  echo "Files UI/API đã thay đổi. Nhớ cập nhật:"
  echo "  - docs/user-guide/ nếu UI/flow thay đổi"
  echo "  - CHANGELOG.md cho release notes"
  echo "  - docs/prd/ nếu requirements thay đổi"
  echo ""
fi
```

```bash
chmod +x .git/hooks/post-commit
```
