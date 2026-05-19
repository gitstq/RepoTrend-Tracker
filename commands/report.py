"""
report 命令 - 生成趋势分析报告
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database
from ..analyzer import TrendAnalyzer, PredictionEngine
from ..report import ReportGenerator


def handle_report(args: 'argparse.Namespace'):
    """处理report命令"""
    repo = args.repo
    days = args.days
    fmt = args.format

    db = Database()

    # 检查仓库是否已追踪
    tracked = db.get_repo(repo)
    if not tracked:
        print(f"❌ 仓库 {repo} 尚未追踪，请先使用 'track' 命令添加")
        db.close()
        return

    # 获取快照数据
    snapshots = db.get_snapshots(repo, days)
    deltas = db.get_daily_deltas(repo, days)
    latest = db.get_latest_snapshot(repo)

    if not snapshots:
        print(f"❌ 仓库 {repo} 暂无快照数据")
        db.close()
        return

    # 生成报告
    if fmt == "text":
        report = ReportGenerator.generate_trend_report(repo, snapshots, deltas, latest)
        print(report)

        # 附加预测信息
        if len(snapshots) >= 3:
            prediction = PredictionEngine.predict_stars(snapshots, days=14)
            print("\n🔮 Star增长预测（未来14天）")
            print("-" * 40)
            print(f"  当前Stars:    {prediction.get('current_stars', 0):,}")
            print(f"  预测Stars:    {prediction.get('predicted_stars', 0):,.0f}")
            print(f"  日均增长:     {prediction.get('daily_growth_rate', 0):+.1f}")
            print(f"  周增长:       {prediction.get('weekly_growth_rate', 0):+.1f}")
            print(f"  月增长:       {prediction.get('monthly_growth_rate', 0):+.1f}")
            print(f"  趋势方向:     {prediction.get('trend', 'N/A')}")
            print(f"  预测置信度:   {prediction.get('confidence', 0)}%")

    elif fmt == "json":
        report_data = {
            "repo": repo,
            "tracked_repo": tracked,
            "latest_snapshot": latest,
            "snapshots": snapshots,
            "daily_deltas": deltas,
            "snapshot_count": len(snapshots),
        }
        if len(snapshots) >= 3:
            report_data["prediction"] = PredictionEngine.predict_stars(snapshots, days=14)
        print(ReportGenerator.to_json(report_data))

    elif fmt == "html":
        html = ReportGenerator.to_html_report(repo, snapshots, latest)
        output_file = f"{repo.replace('/', '_')}_report.html"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"📄 HTML报告已生成: {output_file}")

    elif fmt == "markdown":
        md = ReportGenerator.to_markdown_report(repo, snapshots, latest)
        print(md)

    db.close()
