#!/usr/bin/env python3
"""
session_log.py — Session Logger helper script
Dùng trong project workspace, không phải global tool.

Usage:
  python3 .claude/skills/session-logger/scripts/session_log.py write   [--project-root PATH]
  python3 .claude/skills/session-logger/scripts/session_log.py show    [--date YYYY-MM-DD]
  python3 .claude/skills/session-logger/scripts/session_log.py issues
  python3 .claude/skills/session-logger/scripts/session_log.py search KEYWORD
  python3 .claude/skills/session-logger/scripts/session_log.py summary
"""

import os
import sys
import json
import subprocess
from datetime import datetime
from pathlib import Path


# ── Project root detection ────────────────────────────────────────

def detect_project_root(start_dir: str = ".") -> Path:
    """
    Tìm project root bằng cách leo lên cây thư mục.
    Ưu tiên: git root > marker files > cwd
    """
    # 1. Git root
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=start_dir, capture_output=True, text=True
        )
        if result.returncode == 0:
            return Path(result.stdout.strip())
    except FileNotFoundError:
        pass

    # 2. Marker files
    markers = [
        "package.json", "pyproject.toml", "go.mod", "Cargo.toml",
        "CLAUDE.md", ".claude", "composer.json", "Gemfile",
        "pom.xml", "build.gradle", ".git"
    ]
    current = Path(start_dir).resolve()
    for parent in [current, *current.parents]:
        for marker in markers:
            if (parent / marker).exists():
                return parent
        if parent == parent.parent:
            break

    # 3. Fallback: cwd
    return Path(start_dir).resolve()


def get_sessions_dir(project_root: Path) -> Path:
    sessions_dir = project_root / "sessions"
    sessions_dir.mkdir(parents=True, exist_ok=True)
    return sessions_dir


# ── File paths ────────────────────────────────────────────────────

def get_log_path(sessions_dir: Path, date: str = None) -> Path:
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    return sessions_dir / f"{date}.md"


def get_master_path(sessions_dir: Path) -> Path:
    return sessions_dir / "SESSIONS.md"


# ── Read helpers ──────────────────────────────────────────────────

def show_today(sessions_dir: Path):
    today = datetime.now().strftime("%Y-%m-%d")
    log_path = get_log_path(sessions_dir, today)
    if log_path.exists():
        print(log_path.read_text(encoding="utf-8"))
    else:
        print(f"Chưa có nhật ký hôm nay ({today})")
        print(f"Đường dẫn sẽ tạo: {log_path}")


def show_date(sessions_dir: Path, date: str):
    log_path = get_log_path(sessions_dir, date)
    if log_path.exists():
        print(log_path.read_text(encoding="utf-8"))
    else:
        print(f"Không tìm thấy nhật ký ngày {date}")


def show_master(sessions_dir: Path):
    master_path = get_master_path(sessions_dir)
    if master_path.exists():
        print(master_path.read_text(encoding="utf-8"))
    else:
        print("SESSIONS.md chưa được tạo.")
        print(f"Sẽ tạo tại: {master_path}")


def show_issues(sessions_dir: Path):
    """Extract open issues từ SESSIONS.md"""
    master_path = get_master_path(sessions_dir)
    if not master_path.exists():
        print("SESSIONS.md chưa tồn tại.")
        return

    content = master_path.read_text(encoding="utf-8")
    in_issues = False
    issues = []

    for line in content.splitlines():
        if "## Vấn đề đang mở" in line or "## Open Issues" in line:
            in_issues = True
            continue
        if in_issues:
            if line.startswith("##"):
                break
            if line.startswith("- [ ]"):
                issues.append(line)

    if issues:
        print(f"Open Issues ({len(issues)}):")
        print()
        for issue in issues:
            print(f"  {issue}")
    else:
        print("Không có open issues.")


def search_sessions(sessions_dir: Path, keyword: str):
    """Tìm kiếm keyword trong tất cả session files"""
    results = []
    pattern = keyword.lower()

    for log_file in sorted(sessions_dir.glob("*.md")):
        if log_file.name == "SESSIONS.md":
            continue
        content = log_file.read_text(encoding="utf-8")
        matching_lines = [
            (i + 1, line.strip())
            for i, line in enumerate(content.splitlines())
            if pattern in line.lower()
        ]
        if matching_lines:
            results.append((log_file.name, matching_lines))

    if results:
        print(f"Tìm thấy '{keyword}' trong {len(results)} file(s):\n")
        for filename, lines in results:
            print(f"📄 {filename}")
            for lineno, line in lines[:5]:  # Chỉ show 5 dòng đầu mỗi file
                print(f"   L{lineno}: {line[:100]}")
            if len(lines) > 5:
                print(f"   ... và {len(lines) - 5} kết quả khác")
            print()
    else:
        print(f"Không tìm thấy '{keyword}' trong session logs.")


# ── Write helpers ─────────────────────────────────────────────────

def count_sessions_today(sessions_dir: Path) -> int:
    """Đếm số session đã có trong ngày hôm nay"""
    today = datetime.now().strftime("%Y-%m-%d")
    log_path = get_log_path(sessions_dir, today)
    if not log_path.exists():
        return 0
    content = log_path.read_text(encoding="utf-8")
    return content.count("# Nhật ký —") + content.count("# Session #")


def append_session(sessions_dir: Path, session_data: dict) -> Path:
    """Ghi hoặc append session vào file ngày"""
    today = datetime.now().strftime("%Y-%m-%d")
    log_path = get_log_path(sessions_dir, today)
    session_num = count_sessions_today(sessions_dir) + 1
    now_time = datetime.now().strftime("%H:%M")

    # Build content
    separator = "\n\n---\n\n" if log_path.exists() else ""
    header = f"# Nhật ký — {today}" if session_num == 1 else f"# Session #{session_num} — {now_time}"

    lines = [
        f"{separator}{header}",
        "",
        f"**Project:** {session_data.get('project', '[Unknown]')}",
        f"**Thời gian:** {now_time}",
        f"**Session #:** {session_num}",
        "",
        "---",
        "",
        "## 🎯 Mục tiêu phiên này",
    ]

    goals = session_data.get("goals", [])
    lines += [f"- {g}" for g in goals] if goals else ["- [Chưa ghi]"]

    lines += ["", "---", "", "## ✅ Đã hoàn thành"]
    completed = session_data.get("completed", [])
    lines += [f"- {c}" for c in completed] if completed else ["- [Chưa có items]"]

    problems = session_data.get("problems", [])
    if problems:
        lines += ["", "---", "", "## 🔧 Vấn đề & Giải pháp"]
        for p in problems:
            lines += [
                f"\n### {p.get('title', 'Vấn đề')}",
                f"**Triệu chứng:** {p.get('symptom', '')}",
                f"**Nguyên nhân:** {p.get('cause', '')}",
                f"**Giải pháp:** {p.get('solution', '')}",
            ]
            if p.get("files"):
                lines += [f"**Files:** {', '.join(f'`{f}`' for f in p['files'])}"]

    decisions = session_data.get("decisions", [])
    if decisions:
        lines += ["", "---", "", "## 🏗️ Quyết định kỹ thuật"]
        lines += [f"- **{d.get('decision', '')}:** {d.get('reason', '')}" for d in decisions]

    changed_files = session_data.get("changed_files", [])
    if changed_files:
        lines += ["", "---", "", "## 📁 Files đã thay đổi", "```"]
        lines += changed_files
        lines += ["```"]

    todos = session_data.get("todos", [])
    lines += ["", "---", "", "## 📋 TODO — Session sau"]
    lines += [f"- [ ] {t}" for t in todos] if todos else ["- [ ] [Chưa có]"]

    notes = session_data.get("notes", "")
    if notes:
        lines += ["", "---", "", "## 💡 Ghi chú / Insights", notes]

    content = "\n".join(lines) + "\n"

    # Append hoặc create
    mode = "a" if log_path.exists() else "w"
    with open(log_path, mode, encoding="utf-8") as f:
        f.write(content)

    return log_path


def update_master(sessions_dir: Path, session_data: dict):
    """Cập nhật SESSIONS.md với entry mới"""
    master_path = get_master_path(sessions_dir)
    today = datetime.now().strftime("%Y-%m-%d")
    session_num = count_sessions_today(sessions_dir)

    summary_line = (
        f"| [{today}]({today}.md) | #{session_num} | "
        f"{session_data.get('summary', '[Xem chi tiết]')} | "
        f"{session_data.get('main_issue', '—')} | "
        f"{session_data.get('status', '🚧')} |"
    )

    if not master_path.exists():
        # Tạo file mới
        project_name = session_data.get("project", Path(sessions_dir).parent.name)
        content = f"""# Nhật ký Sessions — {project_name}

> File này tự động cập nhật bởi session-logger skill.
> Chi tiết từng ngày xem tại: `sessions/YYYY-MM-DD.md`

---

## Tổng quan Project

**Bắt đầu:** {today}
**Stack:** {session_data.get('stack', '[Chưa ghi]')}
**Mô tả:** {session_data.get('project_desc', '[Chưa ghi]')}

---

## Tiến độ theo Session

| Ngày | Session | Hoàn thành | Vấn đề chính | Trạng thái |
|------|---------|------------|-------------|-----------|
{summary_line}

---

## Vấn đề đang mở (Open Issues)

{chr(10).join(f'- [ ] {t} — *Từ ngày {today}*' for t in session_data.get('open_issues', []))}

---

## Quyết định kỹ thuật quan trọng (ADR Summary)

{chr(10).join(f'- **{today}:** {d.get("decision", "")} — {d.get("reason", "")}' for d in session_data.get('decisions', []))}

---

## Modules đã hoàn thành

- [ ] [Chưa có module hoàn thành]

---

## Session gần nhất

**[{today}]({today}.md):** {session_data.get('summary', '[Xem chi tiết]')}
"""
        master_path.write_text(content, encoding="utf-8")
    else:
        # Update file hiện có — thêm dòng vào bảng và cập nhật "Session gần nhất"
        content = master_path.read_text(encoding="utf-8")

        # Thêm vào bảng
        table_marker = "| Ngày | Session | Hoàn thành | Vấn đề chính | Trạng thái |"
        if table_marker in content:
            # Tìm dòng cuối của bảng và thêm vào sau
            lines = content.splitlines()
            insert_pos = None
            in_table = False
            for i, line in enumerate(lines):
                if table_marker in line:
                    in_table = True
                elif in_table and not line.startswith("|") and line.strip():
                    insert_pos = i
                    break
            if insert_pos:
                lines.insert(insert_pos, summary_line)
                content = "\n".join(lines) + "\n"

        # Cập nhật "Session gần nhất"
        recent_marker = "## Session gần nhất"
        if recent_marker in content:
            lines = content.splitlines()
            for i, line in enumerate(lines):
                if recent_marker in line and i + 1 < len(lines):
                    lines[i + 1] = (
                        f"\n**[{today}]({today}.md):** "
                        f"{session_data.get('summary', '[Xem chi tiết]')}"
                    )
                    break
            content = "\n".join(lines) + "\n"

        # Close open issues nếu có
        closed = session_data.get("closed_issues", [])
        for issue in closed:
            content = content.replace(
                f"- [ ] {issue}",
                f"- [x] ~~{issue}~~ — *Fix ngày {today}*"
            )

        master_path.write_text(content, encoding="utf-8")


# ── CLI interface ─────────────────────────────────────────────────

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Session Logger")
    parser.add_argument("command",
        choices=["write", "show", "today", "issues", "search", "summary"],
        help="Command to run"
    )
    parser.add_argument("--project-root", default=".", help="Project root path")
    parser.add_argument("--date", help="Date for show command (YYYY-MM-DD)")
    parser.add_argument("keyword", nargs="?", help="Search keyword")
    parser.add_argument("--json-input", help="JSON file with session data for write command")

    args = parser.parse_args()

    project_root = detect_project_root(args.project_root)
    sessions_dir = get_sessions_dir(project_root)

    print(f"📁 Project root: {project_root}")
    print(f"📂 Sessions dir: {sessions_dir}")
    print()

    if args.command == "today":
        show_today(sessions_dir)

    elif args.command == "show":
        if args.date:
            show_date(sessions_dir, args.date)
        else:
            show_master(sessions_dir)

    elif args.command == "summary":
        show_master(sessions_dir)

    elif args.command == "issues":
        show_issues(sessions_dir)

    elif args.command == "search":
        if not args.keyword:
            print("Cần cung cấp keyword để search")
            sys.exit(1)
        search_sessions(sessions_dir, args.keyword)

    elif args.command == "write":
        if args.json_input:
            with open(args.json_input, encoding="utf-8") as f:
                session_data = json.load(f)
        else:
            # Interactive mode — Claude sẽ cung cấp data dưới dạng JSON
            print("Đọc session data từ stdin (JSON)...")
            session_data = json.load(sys.stdin)

        log_path = append_session(sessions_dir, session_data)
        update_master(sessions_dir, session_data)
        print(f"✅ Đã lưu nhật ký:")
        print(f"   {log_path}")
        print(f"   {get_master_path(sessions_dir)}")


if __name__ == "__main__":
    main()
