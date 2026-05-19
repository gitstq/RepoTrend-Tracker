"""
RepoTrend-Tracker 单元测试
"""

import unittest
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repo_trend_tracker.analyzer import TrendAnalyzer, CompareEngine, PredictionEngine
from repo_trend_tracker.database import Database
from repo_trend_tracker.report import ReportGenerator


class TestTrendAnalyzer(unittest.TestCase):
    """趋势分析引擎测试"""

    def test_calculate_growth_rate(self):
        """测试增长率计算"""
        self.assertAlmostEqual(TrendAnalyzer.calculate_growth_rate([100, 150]), 50.0)
        self.assertAlmostEqual(TrendAnalyzer.calculate_growth_rate([100, 50]), -50.0)
        self.assertEqual(TrendAnalyzer.calculate_growth_rate([0, 100]), 0.0)
        self.assertEqual(TrendAnalyzer.calculate_growth_rate([100]), 0.0)
        self.assertEqual(TrendAnalyzer.calculate_growth_rate([]), 0.0)

    def test_calculate_average(self):
        """测试平均值计算"""
        self.assertAlmostEqual(TrendAnalyzer.calculate_average([1, 2, 3, 4, 5]), 3.0)
        self.assertEqual(TrendAnalyzer.calculate_average([]), 0.0)
        self.assertEqual(TrendAnalyzer.calculate_average([42]), 42.0)

    def test_calculate_std_dev(self):
        """测试标准差计算"""
        std = TrendAnalyzer.calculate_std_dev([1, 2, 3, 4, 5])
        self.assertGreater(std, 0)
        self.assertEqual(TrendAnalyzer.calculate_std_dev([5, 5, 5]), 0.0)
        self.assertEqual(TrendAnalyzer.calculate_std_dev([1]), 0.0)

    def test_linear_regression(self):
        """测试线性回归"""
        slope, intercept = TrendAnalyzer.linear_regression([1, 2, 3, 4, 5])
        self.assertAlmostEqual(slope, 1.0, places=5)
        self.assertAlmostEqual(intercept, 1.0, places=5)

        # 下降趋势
        slope, _ = TrendAnalyzer.linear_regression([10, 8, 6, 4, 2])
        self.assertAlmostEqual(slope, -2.0, places=5)

        # 数据不足
        slope, intercept = TrendAnalyzer.linear_regression([1])
        self.assertEqual(slope, 0.0)

    def test_predict_future(self):
        """测试趋势预测"""
        predictions = TrendAnalyzer.predict_future([100, 110, 120, 130, 140], days=5)
        self.assertEqual(len(predictions), 5)
        self.assertTrue(all(p >= 0 for p in predictions))
        self.assertTrue(predictions[-1] > predictions[0])

    def test_calculate_moving_average(self):
        """测试移动平均"""
        values = [1, 2, 3, 4, 5, 6, 7]
        ma = TrendAnalyzer.calculate_moving_average(values, window=3)
        self.assertEqual(len(ma), 7)
        self.assertAlmostEqual(ma[-1], 6.0)

    def test_detect_anomalies(self):
        """测试异常值检测"""
        values = [10, 11, 10, 12, 100, 11, 10]  # 100是异常值
        anomalies = TrendAnalyzer.detect_anomalies(values, threshold=2.0)
        self.assertIn(4, anomalies)

    def test_calculate_activity_score(self):
        """测试活跃度评分"""
        score = TrendAnalyzer.calculate_activity_score({
            "stars": 50000, "forks": 5000, "open_issues": 200,
            "total_prs": 3000, "total_releases": 50, "contributors": 300
        })
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 100)

    def test_calculate_health_score(self):
        """测试健康度评分"""
        score = TrendAnalyzer.calculate_health_score({
            "license": "MIT", "description": "Test repo",
            "homepage": "https://example.com", "topics": ["a", "b", "c"],
            "stars": 1000, "forks": 100, "open_issues": 20,
            "pushed_at": "2026-05-19T00:00:00Z"
        })
        self.assertGreater(score, 50)
        self.assertLessEqual(score, 100)


class TestCompareEngine(unittest.TestCase):
    """竞品对比引擎测试"""

    def test_compare_repos(self):
        """测试仓库对比"""
        repos_data = [
            {"full_name": "repo/a", "stars": 1000, "forks": 100, "open_issues": 10, "total_prs": 50, "total_releases": 5},
            {"full_name": "repo/b", "stars": 500, "forks": 200, "open_issues": 20, "total_prs": 100, "total_releases": 10},
            {"full_name": "repo/c", "stars": 2000, "forks": 50, "open_issues": 5, "total_prs": 30, "total_releases": 2},
        ]
        result = CompareEngine.compare_repos(repos_data, metric="stars")
        self.assertEqual(len(result["repos"]), 3)
        self.assertEqual(result["repos"][0]["name"], "repo/c")
        self.assertEqual(result["summary"]["max"], 2000)
        self.assertEqual(result["summary"]["min"], 500)

    def test_compare_empty(self):
        """测试空数据对比"""
        result = CompareEngine.compare_repos([], metric="stars")
        self.assertIn("error", result)

    def test_generate_competitive_report(self):
        """测试竞品报告生成"""
        repos_data = [
            {"full_name": "repo/a", "stars": 1000, "forks": 100, "language": "Python",
             "open_issues": 10, "total_prs": 50, "total_releases": 5,
             "description": "Repo A", "license": "MIT", "homepage": "",
             "topics": [], "pushed_at": "2026-05-19T00:00:00Z"},
            {"full_name": "repo/b", "stars": 500, "forks": 200, "language": "Go",
             "open_issues": 20, "total_prs": 100, "total_releases": 10,
             "description": "Repo B", "license": "Apache-2.0", "homepage": "",
             "topics": ["cli"], "pushed_at": "2026-05-18T00:00:00Z"},
        ]
        report = CompareEngine.generate_competitive_report(repos_data)
        self.assertIn("repos", report)
        self.assertIn("comparisons", report)
        self.assertIn("recommendations", report)
        self.assertEqual(len(report["repos"]), 2)


class TestPredictionEngine(unittest.TestCase):
    """预测引擎测试"""

    def test_predict_stars(self):
        """测试Star预测"""
        snapshots = [
            {"stars": 1000, "forks": 100},
            {"stars": 1010, "forks": 105},
            {"stars": 1025, "forks": 112},
            {"stars": 1040, "forks": 120},
            {"stars": 1060, "forks": 130},
        ]
        result = PredictionEngine.predict_stars(snapshots, days=7)
        self.assertIn("current_stars", result)
        self.assertIn("predicted_stars", result)
        self.assertIn("daily_growth_rate", result)
        self.assertIn("trend", result)
        self.assertIn("confidence", result)
        self.assertTrue(result["predicted_stars"] >= result["current_stars"])

    def test_predict_insufficient_data(self):
        """测试数据不足"""
        result = PredictionEngine.predict_stars([{"stars": 100}], days=7)
        self.assertIn("error", result)


class TestReportGenerator(unittest.TestCase):
    """报告生成器测试"""

    def test_generate_trend_report(self):
        """测试趋势报告生成"""
        snapshots = [
            {"stars": 1000, "forks": 100, "open_issues": 10, "created_at": "2026-05-17T00:00:00"},
            {"stars": 1010, "forks": 105, "open_issues": 12, "created_at": "2026-05-18T00:00:00"},
            {"stars": 1025, "forks": 112, "open_issues": 11, "created_at": "2026-05-19T00:00:00"},
        ]
        report = ReportGenerator.generate_trend_report("test/repo", snapshots, [])
        self.assertIn("test/repo", report)
        self.assertIn("1,025", report)

    def test_to_json(self):
        """测试JSON输出"""
        data = {"test": "value", "number": 42}
        result = ReportGenerator.to_json(data)
        self.assertIn("test", result)
        self.assertIn("42", result)

    def test_to_csv(self):
        """测试CSV输出"""
        snapshots = [
            {"created_at": "2026-05-19", "stars": 1000, "forks": 100},
            {"created_at": "2026-05-20", "stars": 1010, "forks": 105},
        ]
        csv = ReportGenerator.to_csv(snapshots)
        self.assertIn("created_at", csv)
        self.assertIn("1000", csv)

    def test_to_html_report(self):
        """测试HTML报告生成"""
        snapshots = [
            {"stars": 1000, "forks": 100, "created_at": "2026-05-19T00:00:00"},
        ]
        html = ReportGenerator.to_html_report("test/repo", snapshots, {"stars": 1000, "forks": 100})
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("test/repo", html)
        self.assertIn("Chart", html)

    def test_to_markdown_report(self):
        """测试Markdown报告生成"""
        snapshots = [
            {"stars": 1000, "forks": 100, "open_issues": 10, "created_at": "2026-05-19T00:00:00"},
        ]
        md = ReportGenerator.to_markdown_report("test/repo", snapshots, {"stars": 1000})
        self.assertIn("# 📊", md)
        self.assertIn("test/repo", md)
        self.assertIn("1,000", md)


class TestDatabase(unittest.TestCase):
    """数据库测试"""

    def setUp(self):
        """测试前创建临时数据库"""
        self.db = Database(":memory:")

    def tearDown(self):
        """测试后关闭数据库"""
        self.db.close()

    def test_add_and_get_repo(self):
        """测试添加和获取仓库"""
        self.assertTrue(self.db.add_repo("test/repo", "Test Repo", "Python"))
        repo = self.db.get_repo("test/repo")
        self.assertIsNotNone(repo)
        self.assertEqual(repo["full_name"], "test/repo")
        self.assertEqual(repo["language"], "Python")

    def test_add_duplicate_repo(self):
        """测试重复添加仓库"""
        self.assertTrue(self.db.add_repo("test/repo"))
        self.assertFalse(self.db.add_repo("test/repo"))

    def test_remove_repo(self):
        """测试移除仓库"""
        self.db.add_repo("test/repo")
        self.assertTrue(self.db.remove_repo("test/repo"))
        self.assertIsNone(self.db.get_repo("test/repo"))

    def test_save_and_get_snapshot(self):
        """测试保存和获取快照"""
        self.db.add_repo("test/repo")
        data = {
            "stars": 1000, "forks": 100, "open_issues": 10,
            "watchers": 50, "total_prs": 200, "open_prs": 5,
            "total_releases": 10, "latest_release": "v1.0.0",
            "total_commits": 500, "contributors": 30, "disk_size_kb": 1024
        }
        self.assertTrue(self.db.save_snapshot("test/repo", data))

        snapshots = self.db.get_snapshots("test/repo", days=30)
        self.assertEqual(len(snapshots), 1)
        self.assertEqual(snapshots[0]["stars"], 1000)

    def test_get_latest_snapshot(self):
        """测试获取最新快照"""
        self.db.add_repo("test/repo")
        self.db.save_snapshot("test/repo", {"stars": 100})
        self.db.save_snapshot("test/repo", {"stars": 200})

        latest = self.db.get_latest_snapshot("test/repo")
        self.assertEqual(latest["stars"], 200)

    def test_get_tracked_repos(self):
        """测试获取追踪列表"""
        self.db.add_repo("a/repo", language="Python")
        self.db.add_repo("b/repo", language="Go")
        repos = self.db.get_tracked_repos()
        self.assertEqual(len(repos), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
