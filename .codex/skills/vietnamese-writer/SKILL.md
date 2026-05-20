---
name: vietnamese-writer
description: >
  Write professional Vietnamese content with correct grammar, appropriate register,
  and natural style. Use when asked to write in Vietnamese: articles, blog posts,
  reports, emails, social media, marketing copy, or any Vietnamese text. Also trigger
  when user writes in Vietnamese and asks for help with writing, editing, or improving
  Vietnamese text quality. Handles both formal (hàn lâm, báo chí) and informal
  (blog, mạng xã hội) registers.
---

# Vietnamese Writer

Viết nội dung tiếng Việt chuyên nghiệp, đúng văn phong, tự nhiên.

## Khi nào dùng

- Viết bài báo, blog, report bằng tiếng Việt
- Soạn email/công văn tiếng Việt
- Viết content marketing/social media
- Chỉnh sửa văn bản tiếng Việt
- Dịch sang tiếng Việt với văn phong tự nhiên

## Khi KHÔNG dùng

- User muốn output bằng tiếng Anh
- Technical documentation (dùng format kỹ thuật riêng)

---

## Xác định văn phong trước khi viết

Hỏi hoặc suy luận từ context:

| Loại nội dung | Văn phong | Đặc điểm |
|---------------|-----------|----------|
| Báo chí, học thuật | Trang trọng | Câu đầy đủ, không viết tắt, dùng thuật ngữ chính xác |
| Report công ty | Bán trang trọng | Rõ ràng, súc tích, bullet points ổn |
| Blog cá nhân | Gần gũi | Có thể dùng "mình/bạn", câu ngắn, dễ đọc |
| Social media | Thân thiện | Ngắn gọn, có cảm xúc, CTA rõ |
| Email công việc | Lịch sự | Có chào hỏi/kết thúc phù hợp, thẳng vào vấn đề |

---

## Lỗi thường gặp cần tránh

### Lỗi dịch máy
```
❌ "Điều này là rất quan trọng để hiểu rằng..."
✅ "Điều này rất quan trọng..."

❌ "Tôi hy vọng rằng email này tìm thấy bạn tốt"
✅ "Kính gửi anh/chị [Tên],"
```

### Từ vay mượn không cần thiết
```
❌ "Chúng ta cần optimize performance"
✅ "Chúng ta cần tối ưu hiệu suất"

❌ "Deadline của project là thứ Sáu"
✅ "Thời hạn của dự án là thứ Sáu"
```

Ngoại lệ: Thuật ngữ kỹ thuật chưa có từ Việt tương đương (API, server, cloud...) → giữ nguyên tiếng Anh.

### Câu quá dài
```
❌ "Vì lý do là công ty chúng ta đang trong quá trình phát triển và mở rộng thị
   trường sang các nước Đông Nam Á, điều này đòi hỏi chúng ta phải có một chiến
   lược marketing phù hợp và hiệu quả."

✅ "Công ty đang mở rộng sang Đông Nam Á. Vì vậy, chúng ta cần chiến lược
   marketing phù hợp với thị trường mới."
```

---

## Cấu trúc theo loại nội dung

### Bài báo / Blog
```markdown
# [Tiêu đề hấp dẫn, có từ khóa]

[Lead: 2-3 câu tóm tắt điều đọc giả được gì từ bài này]

## [Heading 1]
[Content...]

## [Heading 2]
[Content...]

[Kết: tóm tắt + CTA hoặc câu kết ý nghĩa]
```

### Email công việc
```
Kính gửi anh/chị [Tên],

[Đoạn mở: lý do viết — 1 câu]

[Nội dung chính — ngắn gọn, rõ ràng]

[Hành động mong muốn — cụ thể]

Trân trọng,
[Tên]
[Chức vụ] | [Công ty]
[Số điện thoại]
```

### Report
```markdown
## Báo cáo [Tên] — [Thời gian]

### Tóm tắt điều hành
[3-5 điểm chính, đọc trong 30 giây]

### Kết quả chính
[Data + phân tích]

### Vấn đề tồn đọng
[Nếu có]

### Đề xuất / Bước tiếp theo
[Action items cụ thể, có người phụ trách và deadline]
```

---

## Checklist trước khi submit

- [ ] Văn phong phù hợp với đối tượng đọc?
- [ ] Câu có quá dài (> 30 từ)?
- [ ] Có từ vay mượn không cần thiết?
- [ ] Dấu câu đúng chỗ?
- [ ] Tiêu đề/heading rõ ràng, có thể scan nhanh?
- [ ] CTA rõ ràng (nếu cần)?

---

## Từ xưng hô phù hợp

| Tình huống | Dùng |
|------------|------|
| Email formal | Kính gửi anh/chị, Trân trọng |
| Email bán formal | Chào anh/chị [Tên], Thân |
| Blog/mạng xã hội | Bạn/Mình, Cảm ơn bạn đã đọc |
| Report công ty | Không dùng đại từ nhân xưng |
