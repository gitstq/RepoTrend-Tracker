"""
数据库管理模块 - SQLite本地存储
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    """SQLite数据库管理器"""

    def __init__(self, db_path: Optional[str] = None):
        """初始化数据库连接"""
        if db_path is None:
            # 默认存储在用户目录下
            data_dir = os.path.join(os.path.expanduser("~"), ".repo-trend-tracker")
            os.makedirs(data_dir, exist_ok=True)
            db_path = os.path.join(data_dir, "trends.db")

        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_tables()

    def _init_tables(self):
        """初始化数据库表结构"""
        cursor = self.conn.cursor()

        # 追踪仓库表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tracked_repos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT UNIQUE NOT NULL,
                description TEXT DEFAULT '',
                language TEXT DEFAULT '',
                homepage TEXT DEFAULT '',
                topics TEXT DEFAULT '[]',
                added_at TEXT NOT NULL,
                last_snapshot_at TEXT,
                is_active INTEGER DEFAULT 1
            )
        """)

        # 趋势快照表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repo_full_name TEXT NOT NULL,
                stars INTEGER DEFAULT 0,
                forks INTEGER DEFAULT 0,
                open_issues INTEGER DEFAULT 0,
                watchers INTEGER DEFAULT 0,
                total_prs INTEGER DEFAULT 0,
                open_prs INTEGER DEFAULT 0,
                total_releases INTEGER DEFAULT 0,
                latest_release TEXT DEFAULT '',
                total_commits INTEGER DEFAULT 0,
                contributors INTEGER DEFAULT 0,
                disk_size_kb INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (repo_full_name) REFERENCES tracked_repos(full_name)
            )
        """)

        # 每日增量表（记录每日变化量）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_deltas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repo_full_name TEXT NOT NULL,
                date TEXT NOT NULL,
                stars_delta INTEGER DEFAULT 0,
                forks_delta INTEGER DEFAULT 0,
                issues_delta INTEGER DEFAULT 0,
                prs_delta INTEGER DEFAULT 0,
                releases_delta INTEGER DEFAULT 0,
                commits_delta INTEGER DEFAULT 0,
                contributors_delta INTEGER DEFAULT 0,
                UNIQUE(repo_full_name, date),
                FOREIGN KEY (repo_full_name) REFERENCES tracked_repos(full_name)
            )
        """)

        # 竞品对比组表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS compare_groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                repos TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_snapshots_repo ON snapshots(repo_full_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_snapshots_created ON snapshots(created_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_deltas_repo ON daily_deltas(repo_full_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_deltas_date ON daily_deltas(date)")

        self.conn.commit()

    def add_repo(self, full_name: str, description: str = "", language: str = "",
                 homepage: str = "", topics: Optional[List[str]] = None) -> bool:
        """添加追踪仓库"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT OR IGNORE INTO tracked_repos
                (full_name, description, language, homepage, topics, added_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                full_name, description, language, homepage,
                json.dumps(topics or [], ensure_ascii=False),
                datetime.utcnow().isoformat()
            ))
            self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def remove_repo(self, full_name: str) -> bool:
        """移除追踪仓库"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM daily_deltas WHERE repo_full_name = ?", (full_name,))
            cursor.execute("DELETE FROM snapshots WHERE repo_full_name = ?", (full_name,))
            cursor.execute("DELETE FROM tracked_repos WHERE full_name = ?", (full_name,))
            self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def get_tracked_repos(self, sort_by: str = "name", limit: int = 20) -> List[Dict[str, Any]]:
        """获取已追踪的仓库列表"""
        order_map = {
            "name": "full_name ASC",
            "stars": "latest_stars DESC",
            "activity": "last_snapshot_at DESC",
            "tracked": "added_at DESC",
        }
        order = order_map.get(sort_by, "full_name ASC")

        cursor = self.conn.cursor()
        cursor.execute(f"""
            SELECT tr.*, s.stars as latest_stars
            FROM tracked_repos tr
            LEFT JOIN (
                SELECT repo_full_name, stars,
                       ROW_NUMBER() OVER (PARTITION BY repo_full_name ORDER BY created_at DESC) as rn
                FROM snapshots
            ) s ON tr.full_name = s.repo_full_name AND s.rn = 1
            WHERE tr.is_active = 1
            ORDER BY {order}
            LIMIT ?
        """, (limit,))

        repos = []
        for row in cursor.fetchall():
            repo = dict(row)
            repo["topics"] = json.loads(repo.get("topics", "[]"))
            repos.append(repo)
        return repos

    def get_repo(self, full_name: str) -> Optional[Dict[str, Any]]:
        """获取单个仓库信息"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tracked_repos WHERE full_name = ?", (full_name,))
        row = cursor.fetchone()
        if row:
            repo = dict(row)
            repo["topics"] = json.loads(repo.get("topics", "[]"))
            return repo
        return None

    def save_snapshot(self, full_name: str, data: Dict[str, Any]) -> bool:
        """保存趋势快照"""
        try:
            now = datetime.utcnow().isoformat()
            cursor = self.conn.cursor()

            # 保存快照
            cursor.execute("""
                INSERT INTO snapshots
                (repo_full_name, stars, forks, open_issues, watchers,
                 total_prs, open_prs, total_releases, latest_release,
                 total_commits, contributors, disk_size_kb, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                full_name,
                data.get("stars", 0),
                data.get("forks", 0),
                data.get("open_issues", 0),
                data.get("watchers", 0),
                data.get("total_prs", 0),
                data.get("open_prs", 0),
                data.get("total_releases", 0),
                data.get("latest_release", ""),
                data.get("total_commits", 0),
                data.get("contributors", 0),
                data.get("disk_size_kb", 0),
                now
            ))

            # 更新仓库的最后快照时间
            cursor.execute("""
                UPDATE tracked_repos SET last_snapshot_at = ? WHERE full_name = ?
            """, (now, full_name))

            # 计算并保存每日增量
            self._compute_daily_delta(cursor, full_name, data, now)

            self.conn.commit()
            return True
        except sqlite3.Error as e:
            return False

    def _compute_daily_delta(self, cursor, full_name: str, data: Dict[str, Any], now: str):
        """计算每日增量数据"""
        today = now[:10]  # YYYY-MM-DD

        # 获取前一个快照
        cursor.execute("""
            SELECT stars, forks, open_issues, total_prs, total_releases,
                   total_commits, contributors
            FROM snapshots
            WHERE repo_full_name = ?
            ORDER BY created_at DESC
            LIMIT 1 OFFSET 1
        """, (full_name,))
        prev = cursor.fetchone()

        if prev:
            deltas = {
                "stars_delta": data.get("stars", 0) - prev["stars"],
                "forks_delta": data.get("forks", 0) - prev["forks"],
                "issues_delta": data.get("open_issues", 0) - prev["open_issues"],
                "prs_delta": data.get("total_prs", 0) - prev["total_prs"],
                "releases_delta": data.get("total_releases", 0) - prev["total_releases"],
                "commits_delta": data.get("total_commits", 0) - prev["total_commits"],
                "contributors_delta": data.get("contributors", 0) - prev["contributors"],
            }
        else:
            deltas = {k: 0 for k in [
                "stars_delta", "forks_delta", "issues_delta",
                "prs_delta", "releases_delta", "commits_delta", "contributors_delta"
            ]}

        cursor.execute("""
            INSERT OR REPLACE INTO daily_deltas
            (repo_full_name, date, stars_delta, forks_delta, issues_delta,
             prs_delta, releases_delta, commits_delta, contributors_delta)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            full_name, today,
            deltas["stars_delta"], deltas["forks_delta"], deltas["issues_delta"],
            deltas["prs_delta"], deltas["releases_delta"],
            deltas["commits_delta"], deltas["contributors_delta"]
        ))

    def get_snapshots(self, full_name: str, days: int = 30) -> List[Dict[str, Any]]:
        """获取仓库的趋势快照数据"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM snapshots
            WHERE repo_full_name = ?
            AND created_at >= datetime('now', ?)
            ORDER BY created_at ASC
        """, (full_name, f"-{days} days"))
        return [dict(row) for row in cursor.fetchall()]

    def get_daily_deltas(self, full_name: str, days: int = 30) -> List[Dict[str, Any]]:
        """获取仓库的每日增量数据"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM daily_deltas
            WHERE repo_full_name = ?
            AND date >= date('now', ?)
            ORDER BY date ASC
        """, (full_name, f"-{days} days"))
        return [dict(row) for row in cursor.fetchall()]

    def get_latest_snapshot(self, full_name: str) -> Optional[Dict[str, Any]]:
        """获取仓库的最新快照"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM snapshots
            WHERE repo_full_name = ?
            ORDER BY created_at DESC
            LIMIT 1
        """, (full_name,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_snapshot_count(self, full_name: str) -> int:
        """获取仓库的快照数量"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT COUNT(*) as cnt FROM snapshots WHERE repo_full_name = ?",
            (full_name,)
        )
        return cursor.fetchone()["cnt"]

    def save_compare_group(self, name: str, repos: List[str]) -> bool:
        """保存竞品对比组"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO compare_groups (name, repos, created_at)
                VALUES (?, ?, ?)
            """, (name, json.dumps(repos), datetime.utcnow().isoformat()))
            self.conn.commit()
            return True
        except sqlite3.Error:
            return False

    def get_compare_groups(self) -> List[Dict[str, Any]]:
        """获取所有对比组"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM compare_groups ORDER BY created_at DESC")
        groups = []
        for row in cursor.fetchall():
            group = dict(row)
            group["repos"] = json.loads(group["repos"])
            groups.append(group)
        return groups

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
