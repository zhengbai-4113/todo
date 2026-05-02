#!/usr/bin/env python3
"""
🗒️  待办事项管理器 - Todo Manager
一个功能完整的命令行待办事项应用
"""

import json
import os
from datetime import datetime


# ─── 数据文件路径 ───────────────────────────────────────────
DATA_FILE = "todos.json"

# ─── 优先级配置 ─────────────────────────────────────────────
PRIORITIES = {
    "1": ("高", "🔴"),
    "2": ("中", "🟡"),
    "3": ("低", "🟢"),
}


# ══════════════════════════════════════════════════════════
#  数据操作
# ══════════════════════════════════════════════════════════

def load_todos() -> list:
    """从文件加载待办事项"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_todos(todos: list) -> None:
    """保存待办事项到文件"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


def next_id(todos: list) -> int:
    """生成下一个唯一 ID"""
    return max((t["id"] for t in todos), default=0) + 1


# ══════════════════════════════════════════════════════════
#  核心功能
# ══════════════════════════════════════════════════════════

def add_todo(todos: list) -> None:
    """添加新任务"""
    print("\n── 添加新任务 ──────────────────────")
    title = input("  任务标题：").strip()
    if not title:
        print("  ⚠️  标题不能为空！")
        return

    print("  优先级：1=高🔴  2=中🟡  3=低🟢")
    pri_key = input("  选择优先级 [默认=2]：").strip() or "2"
    priority_name, priority_icon = PRIORITIES.get(pri_key, ("中", "🟡"))

    due = input("  截止日期（可选，格式 YYYY-MM-DD）：").strip()
    if due:
        try:
            datetime.strptime(due, "%Y-%m-%d")
        except ValueError:
            print("  ⚠️  日期格式无效，已忽略。")
            due = ""

    todo = {
        "id": next_id(todos),
        "title": title,
        "done": False,
        "priority": priority_name,
        "priority_icon": priority_icon,
        "due": due,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    todos.append(todo)
    save_todos(todos)
    print(f"\n  ✅ 已添加：{priority_icon} {title}")


def list_todos(todos: list, show_done: bool = False) -> None:
    """显示任务列表"""
    filtered = [t for t in todos if show_done or not t["done"]]

    print("\n── 待办事项列表 ────────────────────")
    if not filtered:
        label = "所有任务" if show_done else "待完成任务"
        print(f"  （暂无{label}）")
        return

    # 排序：优先级（高→低），然后按 ID
    priority_order = {"高": 0, "中": 1, "低": 2}
    filtered.sort(key=lambda t: (priority_order.get(t["priority"], 9), t["id"]))

    for t in filtered:
        status = "✅" if t["done"] else "⬜"
        due_str = f"  📅 {t['due']}" if t.get("due") else ""
        title_str = f"\033[9m{t['title']}\033[0m" if t["done"] else t["title"]
        print(
            f"  [{t['id']:>3}] {status} {t['priority_icon']} {title_str}{due_str}"
        )


def complete_todo(todos: list) -> None:
    """标记任务为完成"""
    list_todos(todos)
    print("\n── 完成任务 ─────────────────────────")
    raw = input("  请输入任务编号（可多个，用逗号分隔）：").strip()
    ids = {int(x) for x in raw.split(",") if x.strip().isdigit()}
    count = 0
    for t in todos:
        if t["id"] in ids and not t["done"]:
            t["done"] = True
            count += 1
            print(f"  ✅ 已完成：{t['title']}")
    if count:
        save_todos(todos)
    else:
        print("  ⚠️  未找到对应的待完成任务。")


def delete_todo(todos: list) -> None:
    """删除任务"""
    list_todos(todos, show_done=True)
    print("\n── 删除任务 ─────────────────────────")
    raw = input("  请输入要删除的任务编号（可多个，用逗号分隔）：").strip()
    ids = {int(x) for x in raw.split(",") if x.strip().isdigit()}
    before = len(todos)
    todos[:] = [t for t in todos if t["id"] not in ids]
    removed = before - len(todos)
    if removed:
        save_todos(todos)
        print(f"  🗑️  已删除 {removed} 个任务。")
    else:
        print("  ⚠️  未找到对应任务。")


def search_todos(todos: list) -> None:
    """搜索任务"""
    keyword = input("\n  🔍 请输入搜索关键词：").strip().lower()
    results = [t for t in todos if keyword in t["title"].lower()]
    if results:
        print(f"\n  找到 {len(results)} 个匹配任务：")
        for t in results:
            status = "✅" if t["done"] else "⬜"
            print(f"    [{t['id']:>3}] {status} {t['priority_icon']} {t['title']}")
    else:
        print("  （未找到匹配任务）")


def show_stats(todos: list) -> None:
    """显示统计信息"""
    total = len(todos)
    done = sum(1 for t in todos if t["done"])
    pending = total - done
    hi = sum(1 for t in todos if t["priority"] == "高" and not t["done"])

    print("\n── 统计信息 ─────────────────────────")
    print(f"  📊 总任务数：{total}")
    print(f"  ✅ 已完成：  {done}")
    print(f"  ⬜ 待完成：  {pending}")
    print(f"  🔴 高优先级待完成：{hi}")
    if total:
        pct = done / total * 100
        bar_len = 20
        filled = int(bar_len * done / total)
        bar = "█" * filled + "░" * (bar_len - filled)
        print(f"  进度  [{bar}] {pct:.0f}%")


# ══════════════════════════════════════════════════════════
#  主循环
# ══════════════════════════════════════════════════════════

MENU = """
╔══════════════════════════════════╗
║     🗒️   待办事项管理器          ║
╠══════════════════════════════════╣
║  1  添加任务                     ║
║  2  查看待完成任务                ║
║  3  查看所有任务（含已完成）       ║
║  4  标记任务完成                  ║
║  5  删除任务                     ║
║  6  搜索任务                     ║
║  7  统计信息                     ║
║  0  退出                        ║
╚══════════════════════════════════╝"""


def main():
    todos = load_todos()

    while True:
        print(MENU)
        choice = input("  请选择操作：").strip()

        if choice == "1":
            add_todo(todos)
        elif choice == "2":
            list_todos(todos, show_done=False)
        elif choice == "3":
            list_todos(todos, show_done=True)
        elif choice == "4":
            complete_todo(todos)
        elif choice == "5":
            delete_todo(todos)
        elif choice == "6":
            search_todos(todos)
        elif choice == "7":
            show_stats(todos)
        elif choice == "0":
            print("\n  👋 再见！\n")
            break
        else:
            print("\n  ⚠️  无效选项，请重新输入。")

        input("\n  按回车键继续…")


if __name__ == "__main__":
    main()
