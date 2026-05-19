"""
compare 命令 - 竞品对比分析
"""

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database
from ..github_client import GitHubClient
from ..analyzer import CompareEngine, TrendAnalyzer
from ..report import ReportGenerator


def handle_compare(args: 'argparse.Namespace'):
    """处理compare命令"""
    repos = args.repos
    metric = args.metric
    days = args.days
    token = args.token if hasattr(args, 'token') else os.environ.get("GITHUB_TOKEN")

    if len(repos) < 2:
        print("❌ 至少需要2个仓库进行对比")
        return

    db = Database()
    client = GitHubClient(token)

    print(f"⚖️ 竞品对比分析")
    print(f"📊 对比指标: {metric.upper()}")
    print(f"📅 对比天数: {days}天")
    print(f"📦 对比仓库: {', '.join(repos)}")
    print("-" * 60)

    # 获取各仓库数据
    repos_data = []
    for repo in repos:
        # 先尝试从数据库获取最新快照
        latest = db.get_latest_snapshot(repo)
        if latest:
            repo_info = latest
            repo_info["full_name"] = repo
            print(f"  📡 {repo} - 从本地缓存加载")
        else:
            # 从GitHub API获取
            print(f"  🌐 {repo} - 从GitHub API获取...")
            repo_info = client.get_full_snapshot(repo)
            if not repo_info:
                print(f"  ❌ {repo} - 获取失败，跳过")
                continue
            # 保存到数据库
            db.add_repo(repo, repo_info.get("description", ""),
                       repo_info.get("language", ""))
            db.save_snapshot(repo, repo_info)

        repos_data.append(repo_info)

    if len(repos_data) < 2:
        print("\n❌ 有效仓库不足2个，无法进行对比")
        db.close()
        return

    # 执行对比
    comparison = CompareEngine.compare_repos(repos_data, metric)
    print("\n" + ReportGenerator.generate_comparison_report(comparison))

    # 如果是all指标，生成详细竞品报告
    if metric == "all":
        report = CompareEngine.generate_competitive_report(repos_data)
        print("\n" + ReportGenerator.generate_competitive_report(report))

    db.close()
