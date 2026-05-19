"""
track 命令 - 追踪GitHub仓库趋势
"""

import time
import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database
from ..github_client import GitHubClient
from ..analyzer import TrendAnalyzer


def handle_track(args: 'argparse.Namespace'):
    """处理track命令"""
    repo = args.repo
    token = args.token or os.environ.get("GITHUB_TOKEN")

    # 验证仓库格式
    if "/" not in repo:
        print("❌ 仓库格式错误，请使用 owner/repo 格式")
        return

    # 初始化
    db = Database()
    client = GitHubClient(token)

    print(f"📡 开始追踪仓库: {repo}")
    print("-" * 50)

    # 获取仓库信息
    print("🔍 正在获取仓库信息...")
    info = client.get_full_snapshot(repo)
    if not info:
        print("❌ 无法获取仓库信息，请检查仓库名称或网络连接")
        db.close()
        return

    # 添加到数据库
    is_new = db.add_repo(
        full_name=repo,
        description=info.get("description", ""),
        language=info.get("language", ""),
        homepage=info.get("homepage", ""),
        topics=info.get("topics", [])
    )

    if is_new:
        print(f"✅ 新增追踪仓库: {repo}")
    else:
        print(f"🔄 更新已有仓库: {repo}")

    # 保存快照
    if db.save_snapshot(repo, info):
        print(f"📊 快照已保存:")
        print(f"   ⭐ Stars:       {info.get('stars', 0):,}")
        print(f"   🍴 Forks:       {info.get('forks', 0):,}")
        print(f"   🐛 Open Issues: {info.get('open_issues', 0):,}")
        print(f"   🔀 Total PRs:   {info.get('total_prs', 0):,}")
        print(f"   📦 Releases:    {info.get('total_releases', 0):,}")
        print(f"   👥 Contributors: {info.get('contributors', 0):,}")

        # 计算活跃度评分
        activity = TrendAnalyzer.calculate_activity_score(info)
        health = TrendAnalyzer.calculate_health_score(info)
        print(f"   📈 活跃度评分:  {activity}/100")
        print(f"   💚 健康度评分:  {health}/100")
    else:
        print("❌ 快照保存失败")

    # 定时采集模式
    if not args.once:
        interval_hours = args.interval
        interval_seconds = interval_hours * 3600
        print(f"\n⏰ 定时采集模式已启动，间隔: {interval_hours}小时")
        print("   按 Ctrl+C 停止")
        print("-" * 50)

        try:
            while True:
                time.sleep(interval_seconds)
                print(f"\n🔄 [{time.strftime('%Y-%m-%d %H:%M:%S')}] 正在采集 {repo}...")
                info = client.get_full_snapshot(repo)
                if info and db.save_snapshot(repo, info):
                    print(f"   ✅ 快照已更新 - ⭐{info.get('stars', 0):,}")
                else:
                    print("   ❌ 采集失败，将在下次间隔重试")
        except KeyboardInterrupt:
            print("\n⏹️ 定时采集已停止")

    db.close()
