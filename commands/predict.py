"""
predict 命令 - 趋势预测
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

from ..database import Database
from ..analyzer import PredictionEngine, TrendAnalyzer


def handle_predict(args: 'argparse.Namespace'):
    """处理predict命令"""
    repo = args.repo
    days = args.days
    metric = args.metric

    db = Database()

    # 获取快照数据
    snapshots = db.get_snapshots(repo, days=90)  # 使用更多历史数据提高预测精度

    if not snapshots:
        print(f"❌ 仓库 {repo} 暂无快照数据，请先使用 'track' 命令采集数据")
        db.close()
        return

    if len(snapshots) < 3:
        print(f"❌ 数据点不足（当前{len(snapshots)}个），至少需要3个快照点才能预测")
        db.close()
        return

    print(f"🔮 趋势预测: {repo}")
    print(f"📊 预测指标: {metric.upper()}")
    print(f"📅 基于最近 {len(snapshots)} 个快照点")
    print("-" * 55)

    if metric == "stars":
        prediction = PredictionEngine.predict_stars(snapshots, days)
        print(f"\n  📈 Star增长预测（未来{days}天）")
        print(f"  {'─' * 45}")
        print(f"  当前Stars:      {prediction.get('current_stars', 0):,}")
        print(f"  预测Stars:      {prediction.get('predicted_stars', 0):,.0f}")
        print(f"  日均增长:       {prediction.get('daily_growth_rate', 0):+.1f} ⭐/天")
        print(f"  周增长:         {prediction.get('weekly_growth_rate', 0):+.1f} ⭐/周")
        print(f"  月增长:         {prediction.get('monthly_growth_rate', 0):+.1f} ⭐/月")
        print(f"  趋势方向:       {prediction.get('trend', 'N/A')}")
        print(f"  回归斜率:       {prediction.get('slope', 0):.4f}")
        print(f"  预测置信度:     {prediction.get('confidence', 0)}%")

        # 显示每日预测
        predictions = prediction.get("predictions", [])
        if predictions:
            print(f"\n  📅 每日预测值:")
            print(f"  {'─' * 45}")
            for i, pred in enumerate(predictions, 1):
                bar_len = min(int(pred / max(predictions) * 20) if max(predictions) > 0 else 0, 20)
                bar = "█" * bar_len + "░" * (20 - bar_len)
                print(f"  Day {i:>3} | {bar} {pred:,.0f}")

    elif metric in ("forks", "issues"):
        values = [s.get(metric, 0) for s in snapshots]
        slope, intercept = TrendAnalyzer.linear_regression(values)
        predictions = TrendAnalyzer.predict_future(values, days)

        current = values[-1]
        predicted = predictions[-1] if predictions else current
        daily_growth = (predicted - current) / days if days > 0 else 0

        label = "🍴 Forks" if metric == "forks" else "🐛 Issues"
        trend = "📈 上升" if slope > 0 else ("📉 下降" if slope < 0 else "➡️ 平稳")

        print(f"\n  {label} 预测（未来{days}天）")
        print(f"  {'─' * 45}")
        print(f"  当前值:    {current:,}")
        print(f"  预测值:    {predicted:,.0f}")
        print(f"  日均变化:  {daily_growth:+.1f}")
        print(f"  趋势方向:  {trend}")

    db.close()
