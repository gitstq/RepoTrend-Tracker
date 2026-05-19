"""
remove 命令 - 移除已追踪仓库
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database


def handle_remove(args: 'argparse.Namespace'):
    """处理remove命令"""
    repo = args.repo
    db = Database()

    # 检查仓库是否存在
    tracked = db.get_repo(repo)
    if not tracked:
        print(f"❌ 仓库 {repo} 未在追踪列表中")
        db.close()
        return

    # 确认删除
    snapshot_count = db.get_snapshot_count(repo)
    print(f"🗑️ 即将移除仓库: {repo}")
    print(f"   快照数据: {snapshot_count} 条")
    print(f"   ⚠️ 此操作不可撤销")

    # 自动确认（CLI工具不适合交互式确认）
    if db.remove_repo(repo):
        print(f"✅ 仓库 {repo} 已移除，共删除 {snapshot_count} 条快照数据")
    else:
        print(f"❌ 移除失败")

    db.close()
