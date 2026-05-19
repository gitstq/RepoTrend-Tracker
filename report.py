"""
报告生成模块 - 多格式报告输出
"""

import json
import csv
import io
from typing import Dict, Any, List, Optional
from datetime import datetime


class ReportGenerator:
    """报告生成器"""

    @staticmethod
    def generate_trend_report(repo_name: str, snapshots: List[Dict[str, Any]],
                               deltas: List[Dict[str, Any]],
                               latest: Optional[Dict[str, Any]] = None) -> str:
        """生成文本格式的趋势报告"""
        lines = []
        lines.append("=" * 60)
        lines.append(f"📊 {repo_name} 趋势分析报告")
        lines.append(f"📅 生成时间: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        lines.append("=" * 60)
        lines.append("")

        # 最新数据概览
        if latest:
            lines.append("📌 最新数据概览")
            lines.append("-" * 40)
            lines.append(f"  ⭐ Stars:      {latest.get('stars', 0):,}")
            lines.append(f"  🍴 Forks:      {latest.get('forks', 0):,}")
            lines.append(f"  🐛 Open Issues: {latest.get('open_issues', 0):,}")
            lines.append(f"  👀 Watchers:   {latest.get('watchers', 0):,}")
            lines.append(f"  🔀 Total PRs:  {latest.get('total_prs', 0):,}")
            lines.append(f"  📦 Releases:   {latest.get('total_releases', 0):,}")
            lines.append(f"  👥 Contributors: {latest.get('contributors', 0):,}")
            lines.append(f"  📅 Last Updated: {latest.get('created_at', 'N/A')}")
            lines.append("")

        # 快照统计
        lines.append("📈 快照统计")
        lines.append("-" * 40)
        lines.append(f"  总快照数: {len(snapshots)}")
        if snapshots:
            stars_values = [s.get("stars", 0) for s in snapshots]
            lines.append(f"  Star范围: {min(stars_values):,} ~ {max(stars_values):,}")
            if len(stars_values) >= 2:
                growth = stars_values[-1] - stars_values[0]
                lines.append(f"  Star增长: {'+' if growth >= 0 else ''}{growth:,}")
        lines.append("")

        # 每日增量统计
        if deltas:
            lines.append("📊 每日增量统计")
            lines.append("-" * 40)
            stars_deltas = [d.get("stars_delta", 0) for d in deltas]
            forks_deltas = [d.get("forks_delta", 0) for d in deltas]

            if stars_deltas:
                lines.append(f"  ⭐ 日均Star增长: {sum(stars_deltas) / len(stars_deltas):.1f}")
                lines.append(f"  ⭐ 最大日增长:   {max(stars_deltas):+,}")
                lines.append(f"  ⭐ 最大日下降:   {min(stars_deltas):+,}")

            if forks_deltas:
                lines.append(f"  🍴 日均Fork增长: {sum(forks_deltas) / len(forks_deltas):.1f}")
                lines.append(f"  🍴 最大日增长:   {max(forks_deltas):+,}")
            lines.append("")

        # 最近趋势数据
        if snapshots:
            lines.append("📋 最近快照记录（最新5条）")
            lines.append("-" * 40)
            for s in snapshots[-5:]:
                ts = s.get("created_at", "")[:19]
                lines.append(
                    f"  {ts} | ⭐{s.get('stars', 0):>8,} | "
                    f"🍴{s.get('forks', 0):>6,} | 🐛{s.get('open_issues', 0):>4}"
                )

        lines.append("")
        lines.append("=" * 60)
        lines.append("RepoTrend-Tracker v1.0.0 | https://github.com/gitstq/repo-trend-tracker")
        return "\n".join(lines)

    @staticmethod
    def generate_comparison_report(comparison: Dict[str, Any]) -> str:
        """生成竞品对比报告"""
        lines = []
        lines.append("=" * 60)
        lines.append(f"⚖️ 竞品对比报告 - 指标: {comparison.get('metric', 'stars').upper()}")
        lines.append(f"📅 生成时间: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        lines.append("=" * 60)
        lines.append("")

        # 排名列表
        lines.append("🏆 排名")
        lines.append("-" * 60)
        for repo in comparison.get("repos", []):
            rank = repo.get("rank", 0)
            medal = ["🥇", "🥈", "🥉"][rank - 1] if rank <= 3 else f" {rank}."
            lines.append(
                f"  {medal} {repo['name']:<35} {repo['value']:>10,}"
            )
        lines.append("")

        # 汇总统计
        summary = comparison.get("summary", {})
        if summary:
            lines.append("📊 汇总统计")
            lines.append("-" * 40)
            lines.append(f"  最大值: {summary.get('max', 0):,}")
            lines.append(f"  最小值: {summary.get('min', 0):,}")
            lines.append(f"  平均值: {summary.get('avg', 0):,}")
            lines.append(f"  总计:   {summary.get('total', 0):,}")
            lines.append(f"  仓库数: {summary.get('count', 0)}")

        lines.append("")
        lines.append("=" * 60)
        return "\n".join(lines)

    @staticmethod
    def generate_competitive_report(report: Dict[str, Any]) -> str:
        """生成详细竞品分析报告"""
        lines = []
        lines.append("=" * 70)
        lines.append(f"🔍 {report.get('title', '竞品分析报告')}")
        lines.append(f"📅 生成时间: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        lines.append("=" * 70)
        lines.append("")

        # 综合评分排名
        lines.append("🏆 综合评分排名")
        lines.append("-" * 70)
        lines.append(f"  {'排名':<6}{'仓库':<35}{'活跃度':<10}{'健康度':<10}{'综合':<10}")
        lines.append(f"  {'---':<6}{'---':<35}{'---':<10}{'---':<10}{'---':<10}")

        for i, repo in enumerate(report.get("repos", []), 1):
            medal = ["🥇", "🥈", "🥉"][i - 1] if i <= 3 else f" {i}."
            lines.append(
                f"  {medal:<6}{repo['name']:<35}"
                f"{repo['activity_score']:<10}{repo['health_score']:<10}"
                f"{repo['composite_score']:<10}"
            )
        lines.append("")

        # 多维对比
        lines.append("📊 多维数据对比")
        lines.append("-" * 70)
        for dim, values in report.get("comparisons", {}).items():
            dim_label = {
                "stars": "⭐ Stars",
                "forks": "🍴 Forks",
                "open_issues": "🐛 Issues",
                "total_prs": "🔀 PRs",
                "total_releases": "📦 Releases",
            }.get(dim, dim)
            lines.append(f"\n  {dim_label}:")
            for name, value in values:
                bar_len = min(int(value / max(v for _, v in values) * 20) if values and max(v for _, v in values) > 0 else 0, 20)
                bar = "█" * bar_len + "░" * (20 - bar_len)
                lines.append(f"    {name:<35} {bar} {value:,}")

        # 建议
        lines.append("")
        lines.append("💡 分析建议")
        lines.append("-" * 70)
        for rec in report.get("recommendations", []):
            lines.append(f"  {rec}")

        lines.append("")
        lines.append("=" * 70)
        return "\n".join(lines)

    @staticmethod
    def to_json(data: Dict[str, Any], pretty: bool = True) -> str:
        """转换为JSON格式"""
        return json.dumps(data, indent=2 if pretty else None, ensure_ascii=False, default=str)

    @staticmethod
    def to_csv(snapshots: List[Dict[str, Any]]) -> str:
        """转换为CSV格式"""
        if not snapshots:
            return ""

        output = io.StringIO()
        fieldnames = [
            "created_at", "stars", "forks", "open_issues", "watchers",
            "total_prs", "open_prs", "total_releases", "latest_release",
            "contributors", "disk_size_kb"
        ]
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for snapshot in snapshots:
            writer.writerow(snapshot)
        return output.getvalue()

    @staticmethod
    def to_html_report(repo_name: str, snapshots: List[Dict[str, Any]],
                        latest: Optional[Dict[str, Any]] = None) -> str:
        """生成HTML格式的报告"""
        stars_data = json.dumps([s.get("stars", 0) for s in snapshots])
        forks_data = json.dumps([s.get("forks", 0) for s in snapshots])
        dates = json.dumps([s.get("created_at", "")[:10] for s in snapshots])

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{repo_name} - 趋势报告 | RepoTrend-Tracker</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #0d1117; color: #c9d1d9; padding: 2rem; }}
        .container {{ max-width: 960px; margin: 0 auto; }}
        h1 {{ color: #58a6ff; font-size: 1.8rem; margin-bottom: 0.5rem; }}
        .subtitle {{ color: #8b949e; margin-bottom: 2rem; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
                       gap: 1rem; margin-bottom: 2rem; }}
        .stat-card {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px;
                      padding: 1.2rem; text-align: center; }}
        .stat-card .value {{ font-size: 1.8rem; font-weight: 700; color: #f0f6fc; }}
        .stat-card .label {{ color: #8b949e; font-size: 0.85rem; margin-top: 0.3rem; }}
        .chart-section {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px;
                          padding: 1.5rem; margin-bottom: 2rem; }}
        .chart-section h2 {{ color: #f0f6fc; font-size: 1.2rem; margin-bottom: 1rem; }}
        canvas {{ width: 100% !important; height: 300px !important; }}
        .footer {{ text-align: center; color: #484f58; margin-top: 2rem; font-size: 0.85rem; }}
        .footer a {{ color: #58a6ff; text-decoration: none; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 {repo_name}</h1>
        <p class="subtitle">趋势分析报告 · 生成于 {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</p>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="value">{latest.get('stars', 0) if latest else 0:,}</div>
                <div class="label">⭐ Stars</div>
            </div>
            <div class="stat-card">
                <div class="value">{latest.get('forks', 0) if latest else 0:,}</div>
                <div class="label">🍴 Forks</div>
            </div>
            <div class="stat-card">
                <div class="value">{latest.get('open_issues', 0) if latest else 0:,}</div>
                <div class="label">🐛 Open Issues</div>
            </div>
            <div class="stat-card">
                <div class="value">{latest.get('total_prs', 0) if latest else 0:,}</div>
                <div class="label">🔀 Pull Requests</div>
            </div>
            <div class="stat-card">
                <div class="value">{latest.get('total_releases', 0) if latest else 0:,}</div>
                <div class="label">📦 Releases</div>
            </div>
            <div class="stat-card">
                <div class="value">{latest.get('contributors', 0) if latest else 0:,}</div>
                <div class="label">👥 Contributors</div>
            </div>
        </div>

        <div class="chart-section">
            <h2>📈 Star 趋势</h2>
            <canvas id="starsChart"></canvas>
        </div>

        <div class="chart-section">
            <h2>🍴 Fork 趋势</h2>
            <canvas id="forksChart"></canvas>
        </div>

        <div class="footer">
            <p>Generated by <a href="https://github.com/gitstq/repo-trend-tracker">RepoTrend-Tracker</a> v1.0.0</p>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
    <script>
        const dates = {dates};
        const starsData = {stars_data};
        const forksData = {forks_data};

        new Chart(document.getElementById('starsChart'), {{
            type: 'line',
            data: {{
                labels: dates,
                datasets: [{{
                    label: 'Stars',
                    data: starsData,
                    borderColor: '#f0c000',
                    backgroundColor: 'rgba(240, 192, 0, 0.1)',
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{ legend: {{ labels: {{ color: '#c9d1d9' }} }} }},
                scales: {{
                    x: {{ ticks: {{ color: '#8b949e' }}, grid: {{ color: '#21262d' }} }},
                    y: {{ ticks: {{ color: '#8b949e' }}, grid: {{ color: '#21262d' }} }}
                }}
            }}
        }});

        new Chart(document.getElementById('forksChart'), {{
            type: 'line',
            data: {{
                labels: dates,
                datasets: [{{
                    label: 'Forks',
                    data: forksData,
                    borderColor: '#58a6ff',
                    backgroundColor: 'rgba(88, 166, 255, 0.1)',
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{ legend: {{ labels: {{ color: '#c9d1d9' }} }} }},
                scales: {{
                    x: {{ ticks: {{ color: '#8b949e' }}, grid: {{ color: '#21262d' }} }},
                    y: {{ ticks: {{ color: '#8b949e' }}, grid: {{ color: '#21262d' }} }}
                }}
            }}
        }});
    </script>
</body>
</html>"""

    @staticmethod
    def to_markdown_report(repo_name: str, snapshots: List[Dict[str, Any]],
                            latest: Optional[Dict[str, Any]] = None) -> str:
        """生成Markdown格式的报告"""
        lines = []
        lines.append(f"# 📊 {repo_name} 趋势分析报告")
        lines.append(f"\n> 生成时间: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
        lines.append(f"\n> 由 [RepoTrend-Tracker](https://github.com/gitstq/repo-trend-tracker) 生成")
        lines.append("")

        if latest:
            lines.append("## 📌 最新数据概览")
            lines.append("")
            lines.append("| 指标 | 数值 |")
            lines.append("|------|------|")
            lines.append(f"| ⭐ Stars | {latest.get('stars', 0):,} |")
            lines.append(f"| 🍴 Forks | {latest.get('forks', 0):,} |")
            lines.append(f"| 🐛 Open Issues | {latest.get('open_issues', 0):,} |")
            lines.append(f"| 👀 Watchers | {latest.get('watchers', 0):,} |")
            lines.append(f"| 🔀 Pull Requests | {latest.get('total_prs', 0):,} |")
            lines.append(f"| 📦 Releases | {latest.get('total_releases', 0):,} |")
            lines.append(f"| 👥 Contributors | {latest.get('contributors', 0):,} |")
            lines.append("")

        if snapshots:
            lines.append("## 📈 趋势数据")
            lines.append("")
            lines.append("| 时间 | ⭐ Stars | 🍴 Forks | 🐛 Issues |")
            lines.append("|------|---------|---------|----------|")
            for s in snapshots[-20:]:
                ts = s.get("created_at", "")[:16]
                lines.append(
                    f"| {ts} | {s.get('stars', 0):,} | "
                    f"{s.get('forks', 0):,} | {s.get('open_issues', 0):,} |"
                )

        lines.append("")
        lines.append("---")
        lines.append("*RepoTrend-Tracker v1.0.0*")
        return "\n".join(lines)
