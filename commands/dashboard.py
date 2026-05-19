"""
dashboard 命令 - TUI趋势仪表盘
"""

import time
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database
from ..analyzer import TrendAnalyzer, PredictionEngine


# ANSI颜色代码
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_DARK = "\033[48;5;236m"


def clear_screen():
    """清屏"""
    os.system("cls" if os.name == "nt" else "clear")


def render_bar(value: int, max_value: int, width: int = 20) -> str:
    """渲染进度条"""
    if max_value == 0:
        return "░" * width
    filled = min(int((value / max_value) * width), width)
    return "█" * filled + "░" * (width - filled)


def render_dashboard(repos_data: list):
    """渲染仪表盘"""
    clear_screen()

    # 标题
    title = f"{Colors.BOLD}{Colors.CYAN}📊 RepoTrend-Tracker — 趋势仪表盘{Colors.RESET}"
    separator = f"{Colors.DIM}{'═' * 70}{Colors.RESET}"
    time_str = f"{Colors.DIM}📅 {time.strftime('%Y-%m-%d %H:%M:%S')} | 每{60}秒刷新 | Ctrl+C 退出{Colors.RESET}"

    print(f"\n  {title}")
    print(f"  {separator}")
    print(f"  {time_str}")
    print()

    if not repos_data:
        print(f"  {Colors.YELLOW}📭 暂无已追踪的仓库{Colors.RESET}")
        print(f"  {Colors.DIM}   使用 'track <owner/repo>' 添加仓库{Colors.RESET}")
        return

    # 找到最大Star数用于进度条
    max_stars = max((r.get("latest_stars", 0) or 0) for r in repos_data) or 1

    for repo in repos_data:
        name = repo.get("full_name", "unknown")
        stars = repo.get("latest_stars", 0) or 0
        lang = repo.get("language", "N/A") or "N/A"
        last_snap = repo.get("last_snapshot_at", "")

        # 仓库标题行
        print(f"  {Colors.BOLD}{Colors.WHITE}📦 {name}{Colors.RESET}")
        print(f"  {Colors.DIM}{'─' * 66}{Colors.RESET}")

        # Star进度条
        bar = render_bar(stars, max_stars, 40)
        print(f"  {Colors.YELLOW}⭐{Colors.RESET} {stars:>12,}  {Colors.GREEN}{bar}{Colors.RESET}  {Colors.DIM}{lang}{Colors.RESET}")

        # 状态信息
        status = f"{Colors.GREEN}🟢 活跃{Colors.RESET}" if last_snap else f"{Colors.DIM}⚪ 待采集{Colors.RESET}"
        snap_time = last_snap[:16].replace("T", " ") if last_snap else "N/A"
        print(f"  {Colors.DIM}   📅 最后采集: {snap_time}  |  状态: {status}{Colors.RESET}")
        print()

    # 底部统计
    total_stars = sum(r.get("latest_stars", 0) or 0 for r in repos_data)
    active_count = sum(1 for r in repos_data if r.get("last_snapshot_at"))
    print(f"  {separator}")
    print(f"  {Colors.DIM}📦 总计: {len(repos_data)}个仓库 | "
          f"⭐ 总Stars: {total_stars:,} | "
          f"🟢 活跃: {active_count}{Colors.RESET}")
    print()


def handle_dashboard(args: 'argparse.Namespace'):
    """处理dashboard命令"""
    db = Database()
    refresh = args.refresh

    try:
        while True:
            repos = db.get_tracked_repos(sort_by="stars", limit=15)
            render_dashboard(repos)
            time.sleep(refresh)
    except KeyboardInterrupt:
        clear_screen()
        print(f"\n  {Colors.CYAN}📊 RepoTrend-Tracker 仪表盘已关闭{Colors.RESET}\n")
    finally:
        db.close()
