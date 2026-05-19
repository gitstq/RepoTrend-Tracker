"""
export 命令 - 导出趋势数据
"""

import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database
from ..report import ReportGenerator


def handle_export(args: 'argparse.Namespace'):
    """处理export命令"""
    repo = args.repo
    fmt = args.format
    output = args.output
    days = args.days

    db = Database()

    # 获取快照数据
    snapshots = db.get_snapshots(repo, days)

    if not snapshots:
        print(f"❌ 仓库 {repo} 暂无快照数据")
        db.close()
        return

    # 根据格式导出
    if fmt == "csv":
        content = ReportGenerator.to_csv(snapshots)
    elif fmt == "json":
        content = ReportGenerator.to_json({
            "repo": repo,
            "days": days,
            "snapshots": snapshots,
            "count": len(snapshots),
        })
    elif fmt == "html":
        latest = db.get_latest_snapshot(repo)
        content = ReportGenerator.to_html_report(repo, snapshots, latest)
    else:
        print(f"❌ 不支持的格式: {fmt}")
        db.close()
        return

    # 输出
    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✅ 数据已导出到: {output}")
        print(f"   格式: {fmt.upper()} | 快照数: {len(snapshots)} | 天数: {days}")
    else:
        sys.stdout.write(content)

    db.close()
