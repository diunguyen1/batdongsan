# PRD Template — Copy & Điền

> Hướng dẫn: Copy file này, đổi tên thành `PRD-[ten-tinh-nang].md`,
> điền vào các section. Xóa các comment `<!-- ... -->` sau khi điền xong.

---

# [TÊN TÍNH NĂNG] — Product Requirements Document

<!-- Ví dụ: Hệ thống Phân quyền Người dùng — PRD -->

**Version:** 1.0
**Status:** 🟡 Draft
**Ngày tạo:** DD/MM/YYYY
**Cập nhật lần cuối:** DD/MM/YYYY
**Author:** [Tên]
**Reviewer:** [Tên]
**Stakeholders:** [PM, Dev Lead, Designer, QA...]

---

## Lịch sử thay đổi

| Version | Ngày | Thay đổi | Author |
|---------|------|---------|--------|
| 1.0 | DD/MM/YYYY | Initial draft | |

<!-- Luôn cập nhật bảng này khi có thay đổi nội dung -->

---

## 1. Tổng quan (Overview)

<!-- 3-5 câu: bối cảnh, tính năng là gì, tại sao cần làm ngay bây giờ -->

**Bối cảnh:**
[Mô tả tình trạng hiện tại và lý do cần tính năng này]

**Tính năng:**
[Mô tả ngắn gọn tính năng sẽ làm gì]

**Giá trị mang lại:**
[Benefit cho user / business là gì]

---

## 2. Vấn đề cần giải quyết (Problem Statement)

### Vấn đề của người dùng
<!-- Mô tả cụ thể pain points, dùng ví dụ thực tế nếu có -->

- **Vấn đề 1:** [Mô tả]
  - Người bị ảnh hưởng: [Ai]
  - Tần suất gặp phải: [Hàng ngày / tuần...]
  - Impact: [Mất bao nhiêu thời gian / tiền / frustration]

- **Vấn đề 2:** [Mô tả]

### Hậu quả nếu không giải quyết
[Điều gì xảy ra nếu không làm tính năng này]

---

## 3. Mục tiêu (Goals & Non-Goals)

### ✅ Mục tiêu (In Scope)
<!-- Dùng outcomes đo lường được, không phải outputs -->

- [ ] [Goal 1: Metric — Ví dụ: Giảm thời gian onboarding user từ 30 phút → 5 phút]
- [ ] [Goal 2]
- [ ] [Goal 3]

### ❌ Ngoài phạm vi (Out of Scope)
<!-- Rõ ràng về những gì KHÔNG làm để tránh scope creep -->

- [Không làm X trong version này]
- [Không hỗ trợ Y platform]

---

## 4. Người dùng mục tiêu (Target Users)

| Persona | Mô tả | Nhu cầu chính | Frequency |
|---------|-------|--------------|-----------|
| [Admin] | [Quản trị viên hệ thống] | [Quản lý quyền truy cập] | Hàng tuần |
| [End User] | [Nhân viên sử dụng app] | [Thực hiện X nhanh] | Hàng ngày |

---

## 5. Yêu cầu chức năng (Functional Requirements)

<!-- Format: FR-[số thứ tự]: [Mô tả]
     Priority: P0 = Must have, P1 = Should have, P2 = Nice to have -->

### 5.1 [Nhóm tính năng: Ví dụ — Đăng nhập]

**FR-01** `P0` **[Tên yêu cầu]**
- **Mô tả:** [User/Hệ thống phải làm gì]
- **Trigger:** [Điều kiện bắt đầu]
- **Hành vi chính:** [Mô tả flow chính]
- **Edge cases:**
  - Khi [trường hợp đặc biệt 1]: [xử lý thế nào]
  - Khi [trường hợp đặc biệt 2]: [xử lý thế nào]
- **Error states:** [Lỗi có thể xảy ra và cách hiển thị]

**FR-02** `P0` **[Tên yêu cầu]**
- **Mô tả:**
- **Trigger:**
- **Hành vi chính:**
- **Edge cases:**
- **Error states:**

### 5.2 [Nhóm tính năng 2]

**FR-03** `P1` **[Tên yêu cầu]**
- ...

---

## 6. Yêu cầu phi chức năng (Non-Functional Requirements)

### Performance
- [ ] Load time trang: < [X]s với [Y]th percentile
- [ ] API response time: < [X]ms
- [ ] Hỗ trợ đồng thời [X] concurrent users

### Security
- [ ] [Yêu cầu bảo mật cụ thể]
- [ ] Chỉ role [X] được phép thực hiện [Y]

### Accessibility
- [ ] WCAG [AA / AAA]
- [ ] Hỗ trợ screen reader
- [ ] Mobile responsive: 375px, 768px, 1024px+

### Reliability
- [ ] Uptime: [X]%
- [ ] Data retention: [X] ngày

---

## 7. User Flow

<!-- Option A: Text flow -->
```
[Điểm bắt đầu]
    ↓
[Hành động 1]
    ↓
[Điều kiện] ──── [Không] ──→ [Error state]
    │
  [Có]
    ↓
[Kết quả]
```

<!-- Option B: Mermaid diagram -->
```mermaid
flowchart TD
    A[User mở app] --> B{Đã đăng nhập?}
    B -- Có --> C[Dashboard]
    B -- Không --> D[Trang Login]
    D --> E[Đăng nhập Google]
    E --> C
```

---

## 8. UI/UX Notes

### Màn hình chính
- **[Tên màn hình]:** [Mô tả layout, elements quan trọng]
- Figma link: [URL nếu có]

### Design Principles cho tính năng này
- [Principle 1: Ví dụ — Ưu tiên single action per screen]
- [Principle 2]

### Copy / Microcopy
<!-- Text quan trọng cần nhất quán -->

| Element | Text |
|---------|------|
| [Button CTA] | "[Text]" |
| [Error message khi X] | "[Text]" |
| [Empty state] | "[Text]" |
| [Success message] | "[Text]" |

---

## 9. Tiêu chí chấp nhận (Acceptance Criteria)

<!-- Format: Khi [Điều kiện], [Hành động], thì [Kết quả mong đợi] -->

- [ ] **AC-01:** Khi user [hành động X], hệ thống [phải hiển thị Y trong Z giây]
- [ ] **AC-02:** Khi user nhập sai [field], hệ thống [hiển thị error message cụ thể]
- [ ] **AC-03:** Khi user không có quyền, hệ thống [redirect về trang X / hiển thị 403]
- [ ] **AC-04:** Khi [edge case], hệ thống [xử lý gracefully bằng cách Y]
- [ ] **AC-05:** Tính năng hoạt động đúng trên: Chrome, Safari, Firefox, Mobile Chrome, Mobile Safari

---

## 10. Metrics đo lường thành công

| Metric | Baseline hiện tại | Target | Thời gian đo | Cách đo |
|--------|------------------|--------|--------------|---------|
| [Metric 1] | [X] | [Y] | [Z tuần sau launch] | [Analytics event / SQL query] |
| [Metric 2] | | | | |

---

## 11. Technical Considerations

<!-- PM điền sơ, Dev điền chi tiết -->

- **API changes:** [Endpoints mới / thay đổi]
- **Database changes:** [Tables / columns mới]
- **Third-party integrations:** [Services bên ngoài cần dùng]
- **Performance risks:** [Bottlenecks tiềm ẩn]
- **Migration needed:** [Có / Không — mô tả nếu có]

---

## 12. Dependencies & Risks

### Dependencies
| Dependency | Team/Person | Status | ETA |
|------------|------------|--------|-----|
| [API từ team X] | [Tên] | 🟡 In progress | [Date] |
| [Design mockup] | [Designer] | ✅ Done | |

### Risks
| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| [Risk 1] | Cao/Trung/Thấp | Cao/Trung/Thấp | [Cách giảm thiểu] |

---

## 13. Launch Plan

### Rollout Strategy
- [ ] Internal testing: [Date]
- [ ] Beta users ([X]%): [Date]
- [ ] Full rollout: [Date]

### Rollback Plan
[Làm gì nếu cần rollback]

### Communication
- [ ] User notification: [Email / In-app banner / Release notes]
- [ ] Training needed: [Có / Không]
- [ ] Support team briefing: [Date]

---

## 14. Open Questions

<!-- Các câu hỏi chưa có câu trả lời, cần quyết định trước khi ship -->

| # | Câu hỏi | Owner | Deadline | Quyết định |
|---|---------|-------|----------|-----------|
| 1 | [Câu hỏi] | [Ai quyết định] | [Date] | [Để trống cho đến khi quyết định] |

---

## Appendix

### Nghiên cứu người dùng (nếu có)
[Link hoặc tóm tắt user research, survey results]

### Tài liệu liên quan
- [Link PRD tính năng liên quan]
- [Link design file]
- [Link technical spec]
