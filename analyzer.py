"""
分析引擎模块 - 趋势分析、竞品对比、预测
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta


class TrendAnalyzer:
    """趋势分析引擎"""

    @staticmethod
    def calculate_growth_rate(values: List[float]) -> float:
        """计算增长率"""
        if len(values) < 2 or values[0] == 0:
            return 0.0
        return ((values[-1] - values[0]) / values[0]) * 100

    @staticmethod
    def calculate_average(values: List[float]) -> float:
        """计算平均值"""
        if not values:
            return 0.0
        return sum(values) / len(values)

    @staticmethod
    def calculate_std_dev(values: List[float]) -> float:
        """计算标准差"""
        if len(values) < 2:
            return 0.0
        avg = TrendAnalyzer.calculate_average(values)
        variance = sum((v - avg) ** 2 for v in values) / len(values)
        return math.sqrt(variance)

    @staticmethod
    def linear_regression(values: List[float]) -> Tuple[float, float]:
        """线性回归（最小二乘法）

        Returns:
            (slope, intercept) - 斜率和截距
        """
        n = len(values)
        if n < 2:
            return 0.0, 0.0

        x = list(range(n))
        sum_x = sum(x)
        sum_y = sum(values)
        sum_xy = sum(xi * yi for xi, yi in zip(x, values))
        sum_x2 = sum(xi ** 2 for xi in x)

        denominator = n * sum_x2 - sum_x ** 2
        if denominator == 0:
            return 0.0, 0.0

        slope = (n * sum_xy - sum_x * sum_y) / denominator
        intercept = (sum_y - slope * sum_x) / n
        return slope, intercept

    @staticmethod
    def predict_future(values: List[float], days: int = 14) -> List[float]:
        """预测未来趋势（线性回归）"""
        if len(values) < 3:
            return [values[-1] if values else 0] * days

        slope, intercept = TrendAnalyzer.linear_regression(values)
        predictions = []
        for i in range(days):
            pred = slope * (len(values) + i) + intercept
            predictions.append(max(0, round(pred, 2)))
        return predictions

    @staticmethod
    def calculate_moving_average(values: List[float], window: int = 7) -> List[float]:
        """计算移动平均"""
        if len(values) < window:
            return values
        result = []
        for i in range(len(values)):
            start = max(0, i - window + 1)
            window_values = values[start:i + 1]
            result.append(TrendAnalyzer.calculate_average(window_values))
        return result

    @staticmethod
    def detect_anomalies(values: List[float], threshold: float = 2.0) -> List[int]:
        """检测异常值（基于Z-Score）"""
        if len(values) < 3:
            return []
        avg = TrendAnalyzer.calculate_average(values)
        std = TrendAnalyzer.calculate_std_dev(values)
        if std == 0:
            return []
        anomalies = []
        for i, v in enumerate(values):
            z_score = abs(v - avg) / std
            if z_score > threshold:
                anomalies.append(i)
        return anomalies

    @staticmethod
    def calculate_activity_score(repo_data: Dict[str, Any]) -> float:
        """计算仓库活跃度评分（0-100）"""
        score = 0.0

        # Star增长速度评分（权重25%）
        stars = repo_data.get("stars", 0)
        if stars > 100000:
            score += 25
        elif stars > 10000:
            score += 20
        elif stars > 1000:
            score += 15
        elif stars > 100:
            score += 10
        else:
            score += 5

        # Fork活跃度评分（权重15%）
        forks = repo_data.get("forks", 0)
        if forks > 10000:
            score += 15
        elif forks > 1000:
            score += 12
        elif forks > 100:
            score += 8
        else:
            score += 3

        # Issue活跃度评分（权重15%）
        issues = repo_data.get("open_issues", 0)
        if issues > 500:
            score += 15
        elif issues > 100:
            score += 12
        elif issues > 10:
            score += 8
        else:
            score += 3

        # PR活跃度评分（权重20%）
        prs = repo_data.get("total_prs", 0)
        if prs > 10000:
            score += 20
        elif prs > 1000:
            score += 16
        elif prs > 100:
            score += 10
        else:
            score += 4

        # Release活跃度评分（权重15%）
        releases = repo_data.get("total_releases", 0)
        if releases > 100:
            score += 15
        elif releases > 20:
            score += 12
        elif releases > 5:
            score += 8
        else:
            score += 3

        # 贡献者评分（权重10%）
        contributors = repo_data.get("contributors", 0)
        if contributors > 500:
            score += 10
        elif contributors > 100:
            score += 8
        elif contributors > 20:
            score += 5
        else:
            score += 2

        return min(100, round(score, 1))

    @staticmethod
    def calculate_health_score(repo_data: Dict[str, Any]) -> float:
        """计算仓库健康度评分（0-100）"""
        score = 50.0  # 基础分

        # 有License加分
        if repo_data.get("license"):
            score += 10

        # 有描述加分
        if repo_data.get("description"):
            score += 5

        # 有homepage加分
        if repo_data.get("homepage"):
            score += 5

        # 有topics加分
        topics = repo_data.get("topics", [])
        if len(topics) >= 3:
            score += 5
        elif len(topics) >= 1:
            score += 3

        # Star/Fork比例健康
        stars = repo_data.get("stars", 0)
        forks = repo_data.get("forks", 0)
        if stars > 0 and forks > 0:
            ratio = forks / stars
            if 0.05 <= ratio <= 0.5:
                score += 10
            elif ratio > 0.5:
                score += 5  # fork过多可能表示不够原创

        # Issue/Star比例（社区参与度）
        issues = repo_data.get("open_issues", 0)
        if stars > 0:
            issue_ratio = issues / stars
            if 0.001 <= issue_ratio <= 0.05:
                score += 10
            elif issue_ratio > 0.05:
                score += 5  # issue多说明活跃但可能有维护压力

        # 最近更新（通过pushed_at判断）
        pushed_at = repo_data.get("pushed_at", "")
        if pushed_at:
            try:
                last_push = datetime.fromisoformat(pushed_at.replace("Z", "+00:00"))
                days_since = (datetime.utcnow() - last_push.replace(tzinfo=None)).days
                if days_since <= 7:
                    score += 5
                elif days_since <= 30:
                    score += 3
                elif days_since <= 90:
                    score += 1
            except (ValueError, TypeError):
                pass

        return min(100, round(score, 1))


class CompareEngine:
    """竞品对比引擎"""

    @staticmethod
    def compare_repos(repos_data: List[Dict[str, Any]],
                      metric: str = "stars") -> Dict[str, Any]:
        """对比多个仓库"""
        if not repos_data:
            return {"error": "无数据可对比"}

        comparison = {
            "repos": [],
            "metric": metric,
            "rankings": {},
            "summary": {}
        }

        metrics_map = {
            "stars": "stars",
            "forks": "forks",
            "issues": "open_issues",
            "prs": "total_prs",
            "releases": "total_releases",
        }

        key = metrics_map.get(metric, "stars")

        # 排名
        sorted_repos = sorted(repos_data, key=lambda r: r.get(key, 0), reverse=True)
        for i, repo in enumerate(sorted_repos):
            name = repo.get("full_name", "unknown")
            comparison["rankings"][name] = i + 1
            comparison["repos"].append({
                "name": name,
                "value": repo.get(key, 0),
                "rank": i + 1,
                "language": repo.get("language", "N/A"),
                "description": repo.get("description", "")[:80],
            })

        # 汇总统计
        values = [r.get(key, 0) for r in repos_data]
        if values:
            comparison["summary"] = {
                "max": max(values),
                "min": min(values),
                "avg": round(sum(values) / len(values), 2),
                "total": sum(values),
                "count": len(values),
            }

        return comparison

    @staticmethod
    def generate_competitive_report(repos_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成竞品分析报告"""
        if len(repos_data) < 2:
            return {"error": "至少需要2个仓库进行竞品分析"}

        report = {
            "title": "竞品分析报告",
            "generated_at": datetime.utcnow().isoformat(),
            "repos": [],
            "comparisons": {},
            "recommendations": []
        }

        # 各仓库评分
        for repo in repos_data:
            name = repo.get("full_name", "unknown")
            activity = TrendAnalyzer.calculate_activity_score(repo)
            health = TrendAnalyzer.calculate_health_score(repo)
            report["repos"].append({
                "name": name,
                "language": repo.get("language", "N/A"),
                "stars": repo.get("stars", 0),
                "forks": repo.get("forks", 0),
                "activity_score": activity,
                "health_score": health,
                "composite_score": round((activity * 0.6 + health * 0.4), 1),
            })

        # 排名
        report["repos"].sort(key=lambda r: r["composite_score"], reverse=True)

        # 多维对比
        dimensions = ["stars", "forks", "open_issues", "total_prs", "total_releases"]
        for dim in dimensions:
            values = [(r.get("full_name", ""), r.get(dim, 0)) for r in repos_data]
            values.sort(key=lambda x: x[1], reverse=True)
            report["comparisons"][dim] = values

        # 生成建议
        if report["repos"]:
            best = report["repos"][0]
            worst = report["repos"][-1]
            report["recommendations"] = [
                f"🏆 综合评分最高: {best['name']} (评分: {best['composite_score']})",
                f"📊 活跃度最高: {max(report['repos'], key=lambda r: r['activity_score'])['name']}",
                f"💚 健康度最高: {max(report['repos'], key=lambda r: r['health_score'])['name']}",
                f"⚠️ 需要关注: {worst['name']} (评分: {worst['composite_score']})",
            ]

        return report


class PredictionEngine:
    """趋势预测引擎"""

    @staticmethod
    def predict_stars(snapshots: List[Dict[str, Any]], days: int = 14) -> Dict[str, Any]:
        """预测Star增长趋势"""
        if len(snapshots) < 3:
            return {"error": "数据不足，至少需要3个快照点"}

        values = [s.get("stars", 0) for s in snapshots]
        slope, intercept = TrendAnalyzer.linear_regression(values)

        # 计算日均增长
        if len(values) >= 2:
            daily_growth = (values[-1] - values[0]) / len(values)
        else:
            daily_growth = 0

        # 预测未来值
        predictions = TrendAnalyzer.predict_future(values, days)

        # 计算置信度（基于R²）
        avg = TrendAnalyzer.calculate_average(values)
        ss_tot = sum((v - avg) ** 2 for v in values)
        ss_res = sum((v - (slope * i + intercept)) ** 2 for i, v in enumerate(values))
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

        return {
            "current_stars": values[-1],
            "predicted_stars": predictions[-1] if predictions else values[-1],
            "daily_growth_rate": round(daily_growth, 2),
            "weekly_growth_rate": round(daily_growth * 7, 2),
            "monthly_growth_rate": round(daily_growth * 30, 2),
            "predictions": predictions,
            "confidence": round(r_squared * 100, 1),
            "trend": "📈 上升" if slope > 0 else ("📉 下降" if slope < 0 else "➡️ 平稳"),
            "slope": round(slope, 4),
        }

    @staticmethod
    def predict_all_metrics(snapshots: List[Dict[str, Any]],
                            days: int = 14) -> Dict[str, Any]:
        """预测所有指标"""
        result = {}
        metrics = ["stars", "forks", "open_issues", "total_prs", "total_releases"]

        for metric in metrics:
            values = [s.get(metric, 0) for s in snapshots]
            if len(values) >= 3:
                predictions = TrendAnalyzer.predict_future(values, days)
                slope, _ = TrendAnalyzer.linear_regression(values)
                result[metric] = {
                    "current": values[-1],
                    "predicted": predictions[-1] if predictions else values[-1],
                    "trend": "📈" if slope > 0 else ("📉" if slope < 0 else "➡️"),
                    "slope": round(slope, 4),
                }

        return result
