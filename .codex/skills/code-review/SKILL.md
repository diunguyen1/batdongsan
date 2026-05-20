---
name: code-review
description: >
  Structured code review covering security, performance, readability, maintainability,
  and correctness. Use this skill when asked to: review code, check code quality,
  audit code, find bugs, find security issues, give feedback on code, or when user
  pastes code and asks "what do you think?". Output structured review with severity
  levels. Works for any language.
---

# Code Review

Structured review theo checklist. Mỗi issue có severity level rõ ràng.

## Khi nào dùng

- User paste code và hỏi "review giúp tôi"
- "Tìm bugs trong code này"
- "Code này có vấn đề gì không?"
- "Security audit"
- Pre-merge review

## Khi KHÔNG dùng

- User chỉ muốn giải thích code (không cần review)
- Task là viết code mới (dùng karpathy-guidelines)

---

## Severity Levels

| Level | Ký hiệu | Ý nghĩa |
|-------|---------|---------|
| Critical | 🔴 | Bug/security issue, phải fix trước deploy |
| Warning | 🟡 | Code smell, technical debt, nên fix |
| Suggestion | 🟢 | Improvement, style, best practice |
| Info | ℹ️ | Giải thích, câu hỏi, context |

---

## Review Checklist

### 1. Correctness (Đúng không?)

- [ ] Logic có đúng với yêu cầu?
- [ ] Edge cases được handle? (null, empty, overflow, boundary)
- [ ] Async/concurrent code có race condition?
- [ ] Error handling đầy đủ?
- [ ] Return values được check?

### 2. Security

> ⚠️ Khi task là security audit chuyên sâu → dùng **security-review** skill thay thế.
> Dưới đây là quick check cho code review thông thường.

- [ ] SQL injection? (parameterized queries, không string concat)
- [ ] XSS? (escape output, không dùng innerHTML với user input)
- [ ] CSRF protection trên state-changing endpoints?
- [ ] Path traversal? (validate file paths)
- [ ] SSRF? (validate URLs do user cung cấp)
- [ ] Sensitive data (passwords, tokens, PII) có bị log hoặc expose trong response?
- [ ] Input validation ở server side (không chỉ client)?
- [ ] Authentication/Authorization check đúng chỗ (không chỉ trên UI)?
- [ ] Broken Access Control — user có thể xem/sửa data của người khác?
- [ ] Dependencies có CVE đã biết? (npm audit / pip-audit)
- [ ] Secrets/API keys không hardcode trong source?

### 3. Performance

- [ ] N+1 query problem?
- [ ] Unnecessary loops hoặc nested loops?
- [ ] Memory leaks? (event listeners không unsubscribe, refs không cleanup)
- [ ] Caching phù hợp?
- [ ] Database queries có index?

### 4. Readability & Maintainability

- [ ] Function/variable names mô tả rõ ý định?
- [ ] Functions quá dài? (> 50 dòng → cân nhắc split)
- [ ] Magic numbers/strings cần constant?
- [ ] Dead code?
- [ ] Comments giải thích "tại sao" không phải "cái gì"?
- [ ] Consistent style với codebase?

### 5. Test Coverage

- [ ] Happy path được test?
- [ ] Edge cases được test?
- [ ] Error cases được test?
- [ ] Tests có meaningful assertions?

---

## Output Format

```markdown
## Code Review: [Tên file/component]

### Tóm tắt
[1-2 câu overall assessment]

**Phải fix (Critical):** N issues
**Nên fix (Warning):** N issues
**Có thể cải thiện (Suggestion):** N issues

---

### 🔴 Critical Issues

**[Line X]** [Tên issue]
```code
[code snippet có vấn đề]
```
**Vấn đề:** [Giải thích rõ ràng]
**Fix:**
```code
[code đề xuất]
```

---

### 🟡 Warnings

[tương tự]

---

### 🟢 Suggestions

[tương tự]

---

### Điểm tốt
[Mention những thứ được làm đúng — quan trọng cho morale và learning]
```

---

## Nguyên tắc review tốt

- **Specific, không vague:** "Line 42: biến `d` không rõ ý nghĩa" tốt hơn "naming kém"
- **Giải thích tại sao:** Không chỉ "đây là bad practice" mà giải thích rủi ro cụ thể
- **Đề xuất fix cụ thể:** Khi có thể, show code đã sửa
- **Balance:** Luôn mention điểm tốt — code review không chỉ là tìm lỗi
- **Priority rõ ràng:** Critical issues cần fix trước deploy, suggestions là optional
- **Ask, không assume:** Khi không chắc intent → hỏi trước khi flag là bug

---

## Language-specific checks

### JavaScript/TypeScript
- `===` thay vì `==`
- Không `var`, dùng `const`/`let`
- Promise rejection được handle
- TypeScript: không dùng `any`

### Python
- Exception handling không catch `Exception` rộng
- `with` statement cho file/resource
- List comprehension vs loop (readability first)
- f-strings thay vì % formatting

### SQL
- Parameterized queries, không string concatenation
- Transactions cho multi-step operations
- Indexes cho WHERE/JOIN columns
- Pagination cho large result sets
