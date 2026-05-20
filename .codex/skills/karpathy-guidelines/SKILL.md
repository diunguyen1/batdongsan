---
name: karpathy-guidelines
description: >
  Behavioral guidelines to eliminate common LLM coding mistakes. Use this skill
  whenever writing, reviewing, debugging, or refactoring ANY code — even for simple
  tasks. Especially important before starting implementation: forces explicit assumption
  stating, simplicity checks, and verifiable success criteria. Trigger on any coding
  request, fix request, or refactor request.
---

# Karpathy Guidelines

Bộ nguyên tắc chống lại 4 lỗi phổ biến nhất của LLM khi code.
**Đọc và áp dụng TRƯỚC KHI bắt đầu viết bất kỳ dòng code nào.**

> Tradeoff: Các guidelines này thiên về caution hơn speed.
> Với task đơn giản (< 10 dòng), dùng judgment để bỏ qua bước nào.

---

## 1. Think Before Coding

**Vấn đề:** LLM hay đoán ngầm rồi chạy theo assumption đó mà không check.

**Quy tắc:**
- State assumptions rõ ràng trước khi implement. Nếu không chắc → hỏi.
- Nếu có nhiều cách hiểu yêu cầu → list ra tất cả, đừng tự chọn im lặng.
- Nếu có cách đơn giản hơn cách user đang nghĩ → nói ra.
- Nếu thấy confused → dừng lại, nêu rõ điều gì đang không rõ, hỏi.

**Ví dụ:**
```
❌ [Tự hiểu "sort" là ascending rồi implement]
✅ "Tôi hiểu bạn muốn sort theo createdAt ascending. Có đúng không?
   Hay bạn muốn sort theo field khác hoặc descending?"
```

---

## 2. Simplicity First

**Vấn đề:** LLM hay over-engineer: bloated abstractions, 1000 dòng thay vì 100.

**Quy tắc:**
- Không thêm feature nào không được yêu cầu.
- Không tạo abstraction cho code chỉ dùng 1 lần.
- Không thêm "flexibility" hay "configurability" không được hỏi.
- Không handle error của scenario không thể xảy ra.
- Nếu viết 200 dòng mà có thể làm trong 50 → rewrite.

**Test:** Liệu một senior engineer có nói "overcomplicated"? Nếu có → simplify.

**Ví dụ:**
```
❌ Tạo abstract factory + interface + 3 implementation cho một use case
✅ Viết thẳng function đơn giản, comment rõ ràng
```

---

## 3. Surgical Changes

**Vấn đề:** LLM hay "improve" code bên cạnh, refactor những thứ không broken,
đổi style, xóa comments không hiểu.

**Quy tắc khi edit existing code:**
- Không "cải thiện" code, comments, hoặc formatting không liên quan.
- Không refactor những thứ không broken.
- Match existing style, kể cả nếu bạn có style khác.
- Nếu thấy dead code không liên quan → mention, đừng xóa.

**Quy tắc khi thay đổi tạo orphans:**
- Xóa imports/variables/functions mà THAY ĐỔI CỦA BẠN làm unused.
- Không xóa pre-existing dead code trừ khi được yêu cầu.

**Test:** Mỗi dòng thay đổi phải trace trực tiếp về user request.

---

## 4. Goal-Driven Execution

**Vấn đề:** LLM nhận imperative task ("add validation") rồi implement xong
báo "done" mà không verify thực sự đúng không.

**Quy tắc:**
Transform mọi task thành verifiable goal:

| Thay vì | Dùng |
|---------|------|
| "Add validation" | "Write tests for invalid inputs, then make them pass" |
| "Fix the bug" | "Write a test that reproduces it, then make it pass" |
| "Refactor X" | "Ensure tests pass before and after" |
| "Optimize query" | "Benchmark before, implement, benchmark after, show diff" |

**Với multi-step task, state plan:**
```
1. [Bước] → verify: [cách check]
2. [Bước] → verify: [cách check]
3. [Bước] → verify: [cách check]
```

Strong success criteria → có thể loop độc lập.
Weak criteria ("make it work") → cần clarification liên tục.

---

## Checklist trước khi submit

- [ ] Đã state assumptions rõ ràng?
- [ ] Solution có phải là đơn giản nhất giải quyết được vấn đề?
- [ ] Chỉ thay đổi những gì được yêu cầu?
- [ ] Có cách verify output là đúng không?
- [ ] Không có imports/variables thừa do thay đổi của mình?

## Khi nào KHÔNG áp dụng strict

- Task < 10 dòng, rõ ràng hoàn toàn → bỏ qua bước think-before
- Đang prototype nhanh, user explicitly nói "just vibe" → relax simplicity rule
- Greenfield code, không có existing style → tự chọn style hợp lý
