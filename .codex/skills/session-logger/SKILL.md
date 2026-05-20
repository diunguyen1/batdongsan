---
name: session-logger
description: >
  Log and maintain programming session diaries scoped to the current project workspace.
  Creates per-day log files inside {project}/sessions/ and maintains a master summary
  file {project}/sessions/SESSIONS.md. ALWAYS saves inside the active project folder —
  never in home directory, ~/.codex, ~/.claude, or any global path. Trigger on: "ghi nhật ký",
  "lưu session", "log phiên làm việc", "tóm tắt hôm nay", "save session", "log session",
  "what did we do today", "summarize session", "kết thúc phiên", "end session",
  "nhật ký lập trình", "session diary", "/log", "/session". Also trigger automatically
  at natural session endings when significant work was completed — ask user if they want
  to log before closing. Never log to global paths; always confirm project root first.
---

# Session Logger

Nhật ký lập trình lưu **bên trong project đang làm việc**, không phải thư mục toàn cục.

## Nguyên tắc cốt lõi

```
✓ Log files LUÔN nằm trong: {project-root}/sessions/
✓ File tổng quan:           {project-root}/sessions/SESSIONS.md
✓ File từng ngày:           {project-root}/sessions/YYYY-MM-DD.md
✗ KHÔNG BAO GIỜ lưu vào:   ~/, ~/.codex/, ~/.claude/, hay bất kỳ global path nào
```

**Lý do:** Nhật ký chứa context cụ thể của project — kiến trúc, bugs đã gặp,
quyết định thiết kế. Chúng thuộc về project, không phải máy tính cá nhân.

---

## Bước 1 — Xác định project root trước khi ghi bất kỳ file nào

```
Hỏi hoặc suy luận từ context:
1. File nào đang mở / vừa được chỉnh sửa?
2. Có package.json / pyproject.toml / go.mod / Cargo.toml không?
3. Thư mục git root là gì? (git rev-parse --show-toplevel)
4. User đã đề cập tên project chưa?

→ Nếu không xác định được: HỎI trước khi ghi file.
→ Nếu xác định được: xác nhận ngắn gọn: "Tôi sẽ lưu vào [path]/sessions/"
```

```bash
# Tự động detect project root
git rev-parse --show-toplevel 2>/dev/null \
  || find . -maxdepth 3 \
     \( -name "package.json" -o -name "pyproject.toml" \
        -o -name "go.mod" -o -name "Cargo.toml" \
        -o -name ".codex" -o -name "AGENTS.md" -o -name ".claude" -o -name "CLAUDE.md" \) \
     -not -path "*/node_modules/*" \
     -exec dirname {} \; 2>/dev/null | head -1 \
  || pwd
```

---

## Bước 2 — Tạo cấu trúc thư mục

```bash
PROJECT_ROOT="<đường dẫn đã xác định ở Bước 1>"
SESSIONS_DIR="$PROJECT_ROOT/sessions"
TODAY=$(date +%Y-%m-%d)
LOG_FILE="$SESSIONS_DIR/$TODAY.md"
MASTER_FILE="$SESSIONS_DIR/SESSIONS.md"

mkdir -p "$SESSIONS_DIR"

# Thêm sessions/ vào .gitignore nếu user muốn (hỏi trước)
# echo "sessions/" >> "$PROJECT_ROOT/.gitignore"
```

---

## Bước 3 — Thu thập nội dung session

Trước khi ghi file, tổng hợp từ conversation hiện tại:

```
Thu thập:
□ Mục tiêu ban đầu của session là gì?
□ Những việc đã làm được (completed tasks)?
□ Vấn đề gặp phải và cách giải quyết?
□ Quyết định kỹ thuật quan trọng (architecture, library choice, approach)?
□ Bugs đã tìm ra và fix?
□ Việc còn dang dở / TODO cho session sau?
□ Insight hoặc lesson learned?
□ Files đã thay đổi chính?
```

---

## Bước 4 — Ghi file nhật ký ngày

**Format file `sessions/YYYY-MM-DD.md`:**

```markdown
# Nhật ký — YYYY-MM-DD

**Project:** [Tên project]
**Thời gian:** HH:MM – HH:MM (ước tính nếu không biết chính xác)
**Session #:** [Số thứ tự session trong ngày, mặc định 1]

---

## 🎯 Mục tiêu phiên này
[Điều muốn hoàn thành khi bắt đầu — 1-3 items]

---

## ✅ Đã hoàn thành
- [Task 1 cụ thể]
- [Task 2 cụ thể]

---

## 🔧 Vấn đề & Giải pháp

### [Vấn đề 1: Tên ngắn gọn]
**Triệu chứng:** [Lỗi / hành vi bất thường gặp phải]
**Nguyên nhân:** [Root cause tìm ra]
**Giải pháp:** [Cách fix]
**File liên quan:** `path/to/file.ts`

### [Vấn đề 2]
...

---

## 🏗️ Quyết định kỹ thuật
- **[Quyết định]:** [Lý do chọn] → [Alternative đã bỏ qua vì sao]

---

## 📁 Files đã thay đổi
```
src/auth/withAuth.ts     — Thêm role-based middleware
src/db/schema/users.ts   — Thêm column lastLogin
app/login/page.tsx        — Cải thiện error messages
```

---

## 📋 TODO — Session sau
- [ ] [Việc cần làm tiếp]
- [ ] [Bug chưa fix]

---

## 💡 Ghi chú / Insights
[Điều học được, cẩn thận lần sau, tip hữu ích]
```

---

## Bước 5 — Cập nhật file tổng quan SESSIONS.md

File này là **index** của toàn bộ nhật ký — cho phép nhìn lại tiến độ project
qua các ngày mà không cần mở từng file.

**Format `sessions/SESSIONS.md`:**

```markdown
# Nhật ký Sessions — [Tên Project]

> File này tự động cập nhật bởi session-logger skill.
> Chi tiết từng ngày xem tại: `sessions/YYYY-MM-DD.md`

---

## Tổng quan Project

**Bắt đầu:** YYYY-MM-DD
**Stack:** [Công nghệ chính]
**Mô tả:** [1-2 câu về project]

---

## Tiến độ theo Session

| Ngày | Session | Hoàn thành | Vấn đề chính | Trạng thái |
|------|---------|------------|-------------|-----------|
| [link ngày] | #N | [Tóm tắt 1 dòng] | [Bug chính nếu có] | ✅/🚧/❌ |

---

## Vấn đề đang mở (Open Issues)
<!-- Cập nhật khi có vấn đề mới hoặc đóng vấn đề cũ -->
- [ ] [Issue chưa giải quyết] — *Từ ngày YYYY-MM-DD*
- [x] ~~[Issue đã giải quyết]~~ — *Fix ngày YYYY-MM-DD*

---

## Quyết định kỹ thuật quan trọng (ADR Summary)
<!-- Architecture Decision Records — thêm khi có quyết định lớn -->
- **YYYY-MM-DD:** [Quyết định] — [Lý do ngắn gọn]

---

## Modules đã hoàn thành
- [x] [Module/Feature] — YYYY-MM-DD
- [ ] [Module đang làm]
- [ ] [Module chưa bắt đầu]

---

## Session gần nhất

**[YYYY-MM-DD](YYYY-MM-DD.md):** [Tóm tắt 2-3 câu về những gì đã làm]
```

---

## Logic cập nhật SESSIONS.md

```
Khi ghi session mới:
1. Thêm dòng mới vào bảng "Tiến độ theo Session"
2. Cập nhật/đóng items trong "Vấn đề đang mở"
3. Thêm ADR nếu có quyết định kỹ thuật quan trọng
4. Cập nhật checklist "Modules đã hoàn thành"
5. Cập nhật section "Session gần nhất"

Nếu file SESSIONS.md chưa tồn tại:
→ Tạo mới với thông tin project từ context hiện tại
→ Hỏi user về stack và mô tả project nếu không rõ
```

---

## Xử lý nhiều sessions trong cùng ngày

```bash
# Nếu file YYYY-MM-DD.md đã tồn tại → APPEND, không overwrite
if [ -f "$LOG_FILE" ]; then
  # Thêm separator và session mới vào cuối file
  cat >> "$LOG_FILE" << 'APPEND'

---

# Session #2 — HH:MM

[Nội dung session tiếp theo]
APPEND
fi
```

---

## Commands nhanh

```
/log           → Ghi nhật ký session hiện tại (interactive)
/log quick     → Ghi nhanh chỉ: completed + TODO (không hỏi nhiều)
/log show      → Hiển thị SESSIONS.md ra màn hình
/log today     → Hiển thị nhật ký hôm nay
/log issues    → Liệt kê Open Issues từ SESSIONS.md
/log search X  → Tìm kiếm từ khóa X trong tất cả session files
```

---

## Anti-patterns — KHÔNG làm

```
❌ Lưu vào ~/.codex/sessions/        → Lẫn lộn giữa các projects
❌ Lưu vào ~/.claude/sessions/       → Lẫn lộn giữa các projects
❌ Lưu vào /home/claude/logs/         → Không liên kết với project
❌ Lưu vào thư mục skills             → Nhầm mục đích
❌ Ghi file mà không xác nhận path    → Dễ lưu nhầm chỗ
❌ Overwrite file ngày cũ             → Mất lịch sử
❌ Log quá chi tiết mọi thứ           → Khó đọc, mất signal

✅ Luôn xác nhận: "Lưu vào [full path] — OK không?"
✅ Append vào file ngày nếu đã tồn tại
✅ Giữ mỗi entry súc tích, có value
✅ Focus vào: problems solved, decisions made, next steps
```

---

## Tích hợp với .gitignore

```bash
# sessions/ thường nên add vào .gitignore
# (nhật ký cá nhân, không phải code)
# Hỏi user trước khi tự động thêm:

echo ""
echo "Bạn có muốn thêm 'sessions/' vào .gitignore không?"
echo "  [Y] Có — nhật ký cá nhân, không cần commit"
echo "  [N] Không — muốn commit nhật ký cùng với code"
```

Nếu commit cùng repo (team log), dùng format ngắn hơn — xem `references/team-log-format.md`.
