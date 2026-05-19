"""
GitHub API 客户端模块 - 零依赖HTTP请求
"""

import json
import urllib.request
import urllib.error
import urllib.parse
import time
import hashlib
from typing import Optional, Dict, Any, List


class GitHubClient:
    """GitHub API客户端（零外部依赖）"""

    API_BASE = "https://api.github.com"

    def __init__(self, token: Optional[str] = None):
        """初始化客户端

        Args:
            token: GitHub Personal Access Token（可选，提高速率限制）
        """
        self.token = token
        self.rate_limit_remaining = 60
        self.rate_limit_reset = 0

    def _request(self, path: str, params: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """发送HTTP请求到GitHub API"""
        if params:
            query = urllib.parse.urlencode(params)
            url = f"{self.API_BASE}{path}?{query}"
        else:
            url = f"{self.API_BASE}{path}"

        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "RepoTrend-Tracker/1.0.0"
        }
        if self.token:
            headers["Authorization"] = f"token {self.token}"

        req = urllib.request.Request(url, headers=headers)

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                # 更新速率限制信息
                remaining = resp.headers.get("X-RateLimit-Remaining")
                reset = resp.headers.get("X-RateLimit-Reset")
                if remaining:
                    self.rate_limit_remaining = int(remaining)
                if reset:
                    self.rate_limit_reset = int(reset)

                data = json.loads(resp.read().decode("utf-8"))
                return data
        except urllib.error.HTTPError as e:
            if e.code == 403 and self.rate_limit_remaining <= 0:
                # 速率限制，等待重置
                wait_time = max(self.rate_limit_reset - int(time.time()), 60)
                print(f"⏳ API速率限制，等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
                return self._request(path, params)
            elif e.code == 404:
                print(f"❌ 仓库不存在或无法访问: {path}")
                return None
            else:
                print(f"❌ API请求失败: HTTP {e.code}")
                return None
        except urllib.error.URLError as e:
            print(f"❌ 网络错误: {e.reason}")
            return None
        except Exception as e:
            print(f"❌ 请求异常: {e}")
            return None

    def get_repo_info(self, full_name: str) -> Optional[Dict[str, Any]]:
        """获取仓库基本信息"""
        data = self._request(f"/repos/{full_name}")
        if data:
            return {
                "full_name": data.get("full_name", full_name),
                "description": data.get("description", "") or "",
                "language": data.get("language", "") or "",
                "homepage": data.get("homepage", "") or "",
                "topics": data.get("topics", []),
                "stars": data.get("stargazers_count", 0),
                "forks": data.get("forks_count", 0),
                "open_issues": data.get("open_issues_count", 0),
                "watchers": data.get("subscribers_count", 0),
                "total_releases": 0,  # 需要额外请求
                "latest_release": "",
                "total_commits": 0,  # 需要额外请求
                "contributors": 0,  # 需要额外请求
                "disk_size_kb": data.get("size", 0),  # KB
                "created_at": data.get("created_at", ""),
                "pushed_at": data.get("pushed_at", ""),
                "license": (data.get("license") or {}).get("spdx_id", ""),
                "default_branch": data.get("default_branch", "main"),
            }
        return None

    def get_releases_count(self, full_name: str) -> tuple:
        """获取仓库的Release数量和最新版本"""
        data = self._request(f"/repos/{full_name}/releases", {"per_page": 1})
        if data and isinstance(data, list):
            latest = data[0].get("tag_name", "") if data else ""
            # 获取总数（通过last page）
            link_header = ""
            return 0, latest
        return 0, ""

    def get_total_prs(self, full_name: str) -> tuple:
        """获取仓库的PR总数和打开的PR数"""
        # 打开的PR数
        open_data = self._request(f"/repos/{full_name}/pulls", {
            "state": "open", "per_page": 1
        })
        open_prs = 0
        if open_data and isinstance(open_data, list):
            # 从搜索API获取总数
            pass

        # 总PR数（通过搜索API）
        search_data = self._request("/search/issues", {
            "q": f"repo:{full_name} type:pr",
            "per_page": 1
        })
        total_prs = 0
        if search_data:
            total_prs = search_data.get("total_count", 0)

        # 打开PR数
        search_open = self._request("/search/issues", {
            "q": f"repo:{full_name} type:pr state:open",
            "per_page": 1
        })
        if search_open:
            open_prs = search_open.get("total_count", 0)

        return total_prs, open_prs

    def get_contributors_count(self, full_name: str) -> int:
        """获取仓库的贡献者数量"""
        data = self._request(f"/repos/{full_name}/contributors", {"per_page": 1})
        if data and isinstance(data, list):
            # 从Link header获取总数
            return 0
        return 0

    def get_full_snapshot(self, full_name: str) -> Optional[Dict[str, Any]]:
        """获取仓库的完整快照数据"""
        info = self.get_repo_info(full_name)
        if not info:
            return None

        # 获取PR数据
        total_prs, open_prs = self.get_total_prs(full_name)
        info["total_prs"] = total_prs
        info["open_prs"] = open_prs

        # 获取Release数据
        releases_data = self._request(f"/repos/{full_name}/releases", {"per_page": 5})
        if releases_data and isinstance(releases_data, list):
            info["total_releases"] = len(releases_data)  # 近期release
            info["latest_release"] = releases_data[0].get("tag_name", "") if releases_data else ""
        else:
            info["total_releases"] = 0
            info["latest_release"] = ""

        # 获取贡献者数据
        contributors_data = self._request(f"/repos/{full_name}/contributors", {"per_page": 1})
        if contributors_data and isinstance(contributors_data, list):
            info["contributors"] = len(contributors_data)
        else:
            info["contributors"] = 0

        # 获取提交数（通过API统计）
        commits_data = self._request(f"/repos/{full_name}/commits", {"per_page": 1})
        if commits_data and isinstance(commits_data, list):
            info["total_commits"] = 0  # GitHub API不直接提供总数
        else:
            info["total_commits"] = 0

        return info

    def search_repos(self, query: str, sort: str = "stars",
                     order: str = "desc", per_page: int = 10) -> List[Dict[str, Any]]:
        """搜索GitHub仓库"""
        data = self._request("/search/repositories", {
            "q": query,
            "sort": sort,
            "order": order,
            "per_page": per_page
        })
        if data and "items" in data:
            return data["items"]
        return []

    def get_trending_repos(self, language: str = "", since: str = "daily") -> List[Dict[str, Any]]:
        """获取GitHub Trending仓库（通过搜索API模拟）"""
        date_map = {
            "daily": ">2026-05-18",
            "weekly": ">2026-05-12",
            "monthly": ">2026-04-19",
        }
        date_filter = date_map.get(since, date_map["daily"])

        query = f"created:{date_filter}"
        if language:
            query += f" language:{language}"

        return self.search_repos(query, sort="stars", per_page=20)
