"""
list 命令 - 列出已追踪仓库
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database
from ..analyzer import TrendAnalyzer


def handle_list(args: 'argparse.Namespace'):
    """处理list命令"""
    db = Database()
    repos = db.get_tracked_repos(sort_by=args.sort, limit=args.limit)

    if not repos:
        print("📭 暂无已追踪的仓库")
        print("   使用 'track <owner/repo>' 命令添加仓库")
        db.close()
        return

    print(f"📜 已追踪仓库列表 (共{len(repos)}个)")
    print("=" * 75)
    print(f"  {'仓库名称':<38} {'⭐Stars':>10} {'语言':<10} {'状态':<8}")
    print("-" * 75)

    for repo in repos:
        name = repo.get("full_name", "unknown")
        stars = repo.get("latest_stars", 0) or 0
        lang = repo.get("language", "N/A") or "N/A"
        last_snap = repo.get("last_snapshot_at", "")

        status = "🟢 活跃" if last_snap else "⚪ 待采集"
        if len(name) > 36:
            name = name[:33] + "..."

        print(f"  {name:<38} {stars:>10,} {lang:<10} {status:<8}")

    print("-" * 75)
    print(f"  💡 提示: 使用 'report <repo>' 查看详细趋势报告")

    db.close()
