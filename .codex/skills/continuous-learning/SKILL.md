---
name: continuous-learning
description: >
  Extract reusable patterns from completed sessions and save them as new skills or
  instincts. Use when: session is ending and had interesting solutions, user says
  "remember this for next time", user asks to "save this pattern", or after solving
  a complex problem that took multiple attempts. Also trigger on: "learn from this",
  "create a skill from what we did", "turn this into a skill".
---

# Continuous Learning

Extract patterns từ session và lưu thành skills/instincts để dùng lại.

## Khi nào dùng

- "Nhớ cách này cho lần sau"
- "Tạo skill từ những gì chúng ta vừa làm"
- "Save pattern này"
- Sau khi giải quyết vấn đề phức tạp qua nhiều lần thử
- Cuối session có insights đáng giá

## Khi KHÔNG dùng

- Session quá ngắn (< 5 messages) hoặc không có gì đặc biệt
- Vấn đề quá specific, không reusable
- User không muốn lưu gì

---

## Pattern Detection

Nhận biết pattern đáng lưu:

| Loại | Ví dụ | Giá trị |
|------|-------|---------|
| Error resolution | Cách fix lỗi cụ thể | Cao nếu lỗi phổ biến |
| Workaround | Solution cho limitation của library | Cao |
| User correction | User sửa cách Codex/agent làm | Rất cao |
| Debugging technique | Approach debug hiệu quả | Trung bình |
| Project convention | Cách tổ chức code trong project này | Cao với project đó |
| Prompt pattern | Prompt structure hoạt động tốt | Cao |

**Không lưu:**
- Simple typo fixes
- One-time hacks
- External API issues (có thể thay đổi)

---

## Quy trình Extract

### 1. Identify pattern
```
Session summary:
- Vấn đề gặp phải là gì?
- Giải pháp cuối cùng là gì?
- Có gì surprising hoặc non-obvious?
- Sẽ gặp lại vấn đề này không?
```

### 2. Categorize
```
- Skill mới: pattern đủ lớn để thành skill riêng
- Instinct: rule ngắn thêm vào skill hiện có
- Note: ghi chú cho project cụ thể
```

### 3. Write skill/instinct

**Format instinct (ngắn):**
```markdown
## Instinct: [Tên ngắn gọn]
**Context:** Khi nào áp dụng
**Pattern:** Làm gì cụ thể
**Lý do:** Tại sao cách này tốt hơn
**Ví dụ:**
```code
[before/after hoặc example]
```
```

**Format skill mới:** Dùng cấu trúc SKILL.md chuẩn.

---

## Output Format

```markdown
## Patterns từ Session hôm nay

### Instinct mới: [Tên]
**Thêm vào skill:** [tên skill]

[Nội dung instinct]

---

### Skill mới đề xuất: [Tên]
**Lý do tạo skill riêng:** [Giải thích]

[Outline SKILL.md đề xuất]

---

Bạn muốn tôi:
A) Lưu ngay vào skills folder?
B) Chỉnh sửa trước khi lưu?
C) Bỏ qua lần này?
```

---

## Lưu Instinct vào SKILL.md hiện có

Khi user confirm, append vào cuối SKILL.md phù hợp:

```markdown
---

## Learned Instincts

### [Ngày] — [Tên instinct]
[Nội dung instinct từ session]
```
