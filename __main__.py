#!/usr/bin/env python3
"""
RepoTrend-Tracker - GitHub仓库趋势智能追踪与竞品分析引擎
主入口文件

Usage:
    python -m repo_trend_tracker track <repo> [--interval HOURS]
    python -m repo_trend_tracker compare <repo1> <repo2> [...]
    python -m repo_trend_tracker report <repo> [--days N]
    python -m repo_trend_tracker list
    python -m repo_trend_tracker remove <repo>
    python -m repo_trend_tracker dashboard
    python -m repo_trend_tracker export <repo> [--format FORMAT]
    python -m repo_trend_tracker predict <repo> [--days N]
"""

import sys
import argparse

from . import __version__


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="repo-trend-tracker",
        description="📊 RepoTrend-Tracker - GitHub仓库趋势智能追踪与竞品分析引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s track vuejs/vue --interval 6
  %(prog)s compare facebook/react vuejs/vue sveltejs/svelte
  %(prog)s report vuejs/vue --days 30
  %(prog)s list
  %(prog)s dashboard
  %(prog)s predict vuejs/vue --days 14
  %(prog)s export vuejs/vue --format csv
        """
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # track 命令
    track_parser = subparsers.add_parser("track", help="📡 追踪一个GitHub仓库的趋势数据")
    track_parser.add_argument("repo", help="GitHub仓库 (格式: owner/repo)")
    track_parser.add_argument("--interval", type=int, default=6,
                              help="采集间隔（小时），默认6小时")
    track_parser.add_argument("--token", type=str, default=None,
                              help="GitHub Personal Access Token（可选，提高API速率限制）")
    track_parser.add_argument("--once", action="store_true",
                              help="仅采集一次，不启动定时任务")

    # compare 命令
    compare_parser = subparsers.add_parser("compare", help="⚖️ 对比多个仓库的趋势数据")
    compare_parser.add_argument("repos", nargs="+", help="要对比的GitHub仓库列表")
    compare_parser.add_argument("--metric", type=str, default="stars",
                                choices=["stars", "forks", "issues", "prs", "releases", "all"],
                                help="对比指标，默认stars")
    compare_parser.add_argument("--days", type=int, default=30,
                                help="对比天数，默认30天")

    # report 命令
    report_parser = subparsers.add_parser("report", help="📋 生成仓库趋势分析报告")
    report_parser.add_argument("repo", help="GitHub仓库")
    report_parser.add_argument("--days", type=int, default=30, help="报告天数，默认30天")
    report_parser.add_argument("--format", type=str, default="text",
                               choices=["text", "json", "html", "markdown"],
                               help="报告格式，默认text")

    # list 命令
    list_parser = subparsers.add_parser("list", help="📜 列出所有已追踪的仓库")
    list_parser.add_argument("--sort", type=str, default="name",
                             choices=["name", "stars", "activity", "tracked"],
                             help="排序方式，默认name")
    list_parser.add_argument("--limit", type=int, default=20, help="显示数量，默认20")

    # remove 命令
    remove_parser = subparsers.add_parser("remove", help="🗑️ 移除已追踪的仓库")
    remove_parser.add_argument("repo", help="要移除的GitHub仓库")

    # dashboard 命令
    dash_parser = subparsers.add_parser("dashboard", help="🖥️ 显示趋势仪表盘（TUI）")
    dash_parser.add_argument("--repos", nargs="*", help="指定显示的仓库（默认全部）")
    dash_parser.add_argument("--refresh", type=int, default=60,
                             help="刷新间隔（秒），默认60秒")

    # export 命令
    export_parser = subparsers.add_parser("export", help="📤 导出仓库趋势数据")
    export_parser.add_argument("repo", help="GitHub仓库")
    export_parser.add_argument("--format", type=str, default="csv",
                               choices=["csv", "json", "html"],
                               help="导出格式，默认csv")
    export_parser.add_argument("--output", type=str, default=None,
                               help="输出文件路径（默认stdout）")
    export_parser.add_argument("--days", type=int, default=90, help="导出天数，默认90天")

    # predict 命令
    predict_parser = subparsers.add_parser("predict", help="🔮 预测仓库未来趋势")
    predict_parser.add_argument("repo", help="GitHub仓库")
    predict_parser.add_argument("--days", type=int, default=14, help="预测天数，默认14天")
    predict_parser.add_argument("--metric", type=str, default="stars",
                                choices=["stars", "forks", "issues"],
                                help="预测指标，默认stars")

    return parser


def main():
    """主入口函数"""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    # 延迟导入，避免循环依赖
    from .commands.track import handle_track
    from .commands.compare import handle_compare
    from .commands.report import handle_report
    from .commands.list_repos import handle_list
    from .commands.remove import handle_remove
    from .commands.dashboard import handle_dashboard
    from .commands.export_data import handle_export
    from .commands.predict import handle_predict

    commands = {
        "track": handle_track,
        "compare": handle_compare,
        "report": handle_report,
        "list": handle_list,
        "remove": handle_remove,
        "dashboard": handle_dashboard,
        "export": handle_export,
        "predict": handle_predict,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
