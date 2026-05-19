# 📊 RepoTrend-Tracker

**Lightweight GitHub Repository Trend Tracking & Competitive Analysis Engine**
**轻量级GitHub仓库趋势智能追踪与竞品分析引擎**

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

---

## 简体中文

### 🎉 项目介绍

RepoTrend-Tracker 是一款轻量级的 GitHub 仓库趋势智能追踪与竞品分析引擎，帮助开发者实时监控关注仓库的发展动态，进行多维度的竞品对比分析，并通过线性回归算法预测未来趋势。

**解决的核心痛点：**
- 🔍 手动查看 GitHub 仓库数据效率低下，无法直观感知趋势变化
- ⚖️ 缺乏轻量级的竞品对比工具，难以快速评估多个同类项目
- 🔮 无法预测仓库的未来增长趋势，影响技术选型决策
- 📊 现有工具依赖复杂，安装配置繁琐

**自研差异化亮点：**
- 🚫 **零外部依赖** — 纯 Python 标准库实现，无需安装任何第三方包
- 💾 **SQLite 本地存储** — 所有数据本地化，隐私安全
- 📈 **智能趋势预测** — 基于线性回归算法，预测 Star/Fork 等指标的未来走势
- ⚖️ **多维竞品对比** — 支持 Stars/Forks/Issues/PRs/Releases 多维度对比分析
- 🖥️ **TUI 仪表盘** — 终端实时趋势仪表盘，一目了然
- 📄 **多格式报告** — 支持文本/JSON/HTML/Markdown/CSV 多种输出格式
- ⏰ **定时自动采集** — 支持定时采集模式，自动记录趋势数据

### ✨ 核心特性

- 📡 **仓库追踪** — 一条命令开始追踪任意 GitHub 仓库
- 📊 **多维数据** — Stars、Forks、Issues、PRs、Releases、Contributors 全维度采集
- 📈 **趋势分析** — 增长率、移动平均、异常值检测
- ⚖️ **竞品对比** — 多仓库多指标排名与可视化对比
- 🔮 **趋势预测** — 基于线性回归的未来趋势预测（支持自定义天数）
- 🖥️ **TUI 仪表盘** — 美观的终端实时监控面板
- 📋 **多格式报告** — Text / JSON / HTML（含 Chart.js 图表）/ Markdown / CSV
- 📤 **数据导出** — 支持导出为 CSV、JSON、HTML 格式
- 🏆 **评分系统** — 活跃度评分 + 健康度评分，量化评估仓库质量
- ⏰ **定时采集** — 可配置采集间隔，自动持续追踪
- 🔐 **Token 支持** — 可选 GitHub Token，提升 API 速率限制
- 🌍 **跨平台** — 支持 Windows、macOS、Linux

### 🚀 快速开始

**环境要求：** Python 3.8+

```bash
# 克隆仓库
git clone https://github.com/gitstq/RepoTrend-Tracker.git
cd RepoTrend-Tracker

# 无需安装依赖，直接运行
python -m repo_trend_tracker --help

# 追踪一个仓库
python -m repo_trend_tracker track vuejs/vue --once

# 查看已追踪仓库列表
python -m repo_trend_tracker list

# 生成趋势报告
python -m repo_trend_tracker report vuejs/vue --days 30

# 竞品对比
python -m repo_trend_tracker compare vuejs/vue facebook/react sveltejs/svelte

# 趋势预测
python -m repo_trend_tracker predict vuejs/vue --days 14

# 导出数据
python -m repo_trend_tracker export vuejs/vue --format csv --output vue_trends.csv

# TUI 仪表盘
python -m repo_trend_tracker dashboard
```

**可选：使用 GitHub Token 提高速率限制**

```bash
# 方式1：环境变量
export GITHUB_TOKEN=your_github_token

# 方式2：命令行参数
python -m repo_trend_tracker track vuejs/vue --token your_github_token --once
```

### 📖 详细使用指南

#### 追踪仓库

```bash
# 单次采集
python -m repo_trend_tracker track owner/repo --once

# 定时采集（每6小时）
python -m repo_trend_tracker track owner/repo --interval 6

# 自定义间隔（每12小时）
python -m repo_trend_tracker track owner/repo --interval 12
```

#### 竞品对比

```bash
# 对比 Stars
python -m repo_trend_tracker compare repo/a repo/b repo/c --metric stars

# 全维度对比
python -m repo_trend_tracker compare repo/a repo/b --metric all

# 指定对比天数
python -m repo_trend_tracker compare repo/a repo/b --days 90
```

#### 生成报告

```bash
# 文本报告（默认）
python -m repo_trend_tracker report owner/repo

# JSON 报告
python -m repo_trend_tracker report owner/repo --format json

# HTML 报告（含交互式图表）
python -m repo_trend_tracker report owner/repo --format html

# Markdown 报告
python -m repo_trend_tracker report owner/repo --format markdown
```

#### 趋势预测

```bash
# 预测 Star 增长（未来14天）
python -m repo_trend_tracker predict owner/repo --days 14

# 预测 Fork 增长
python -m repo_trend_tracker predict owner/repo --metric forks --days 30
```

### 💡 设计思路与迭代规划

**设计理念：**
- **零依赖优先** — 不引入任何第三方包，降低使用门槛
- **本地优先** — 所有数据存储在本地 SQLite，保护用户隐私
- **CLI 原生** — 终端工具，适合开发者日常工作流

**技术选型：**
- Python 标准库（urllib、sqlite3、json、csv、unittest）
- SQLite 轻量级本地数据库
- 线性回归算法（最小二乘法）
- ANSI 转义码实现终端 UI

**后续迭代计划：**
- [ ] Web 仪表盘（内置 HTTP 服务器）
- [ ] GitHub Actions 集成（自动周报）
- [ ] 邮件/钉钉/飞书通知
- [ ] 更多预测算法（指数平滑、ARIMA）
- [ ] 仓库技术栈迁移检测
- [ ] 社区热度分析（基于 Issue/PR 活跃度）

### 📦 打包与部署

```bash
# 使用 pip 安装（开发模式）
pip install -e .

# 或直接将项目目录加入 PYTHONPATH
export PYTHONPATH=/path/to/RepoTrend-Tracker

# 运行
python -m repo_trend_tracker --help
```

**兼容环境：**
- Python 3.8+
- Windows / macOS / Linux
- 无需任何外部依赖

### 🤝 贡献指南

欢迎贡献！请遵循以下规范：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加某功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 发起 Pull Request

**提交规范：** 使用 Angular 提交格式
- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具链

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 繁體中文

### 🎉 專案介紹

RepoTrend-Tracker 是一款輕量級的 GitHub 倉庫趨勢智慧追蹤與競品分析引擎，幫助開發者即時監控關注倉庫的發展動態，進行多維度的競品對比分析，並透過線性迴歸演算法預測未來趨勢。

**解決的核心痛點：**
- 🔍 手動查看 GitHub 倉庫資料效率低下，無法直觀感知趨勢變化
- ⚖️ 缺乏輕量級的競品對比工具，難以快速評估多個同類專案
- 🔮 無法預測倉庫的未來增長趨勢，影響技術選型決策
- 📊 現有工具依賴複雜，安裝配置繁瑣

**自研差異化亮點：**
- 🚫 **零外部依賴** — 純 Python 標準函式庫實現，無需安裝任何第三方套件
- 💾 **SQLite 本機儲存** — 所有資料本地化，隱私安全
- 📈 **智慧趨勢預測** — 基於線性迴歸演算法，預測 Star/Fork 等指標的未來走勢
- ⚖️ **多維競品對比** — 支援 Stars/Forks/Issues/PRs/Releases 多維度對比分析
- 🖥️ **TUI 儀表板** — 終端即時趨勢儀表板，一目了然
- 📄 **多格式報告** — 支援文字/JSON/HTML/Markdown/CSV 多種輸出格式
- ⏰ **定時自動採集** — 支援定時採集模式，自動記錄趨勢資料

### ✨ 核心特性

- 📡 **倉庫追蹤** — 一條命令開始追蹤任意 GitHub 倉庫
- 📊 **多維資料** — Stars、Forks、Issues、PRs、Releases、Contributors 全維度採集
- 📈 **趨勢分析** — 增長率、移動平均、異常值檢測
- ⚖️ **競品對比** — 多倉庫多指標排名與視覺化對比
- 🔮 **趨勢預測** — 基於線性迴歸的未來趨勢預測（支援自訂天數）
- 🖥️ **TUI 儀表板** — 美觀的終端即時監控面板
- 📋 **多格式報告** — Text / JSON / HTML（含 Chart.js 圖表）/ Markdown / CSV
- 📤 **資料匯出** — 支援匯出為 CSV、JSON、HTML 格式
- 🏆 **評分系統** — 活躍度評分 + 健康度評分，量化評估倉庫品質
- ⏰ **定時採集** — 可配置採集間隔，自動持續追蹤
- 🔐 **Token 支援** — 可選 GitHub Token，提升 API 速率限制
- 🌍 **跨平台** — 支援 Windows、macOS、Linux

### 🚀 快速開始

**環境要求：** Python 3.8+

```bash
# 克隆倉庫
git clone https://github.com/gitstq/RepoTrend-Tracker.git
cd RepoTrend-Tracker

# 無需安裝依賴，直接執行
python -m repo_trend_tracker --help

# 追蹤一個倉庫
python -m repo_trend_tracker track vuejs/vue --once

# 查看已追蹤倉庫列表
python -m repo_trend_tracker list

# 產生趨勢報告
python -m repo_trend_tracker report vuejs/vue --days 30

# 競品對比
python -m repo_trend_tracker compare vuejs/vue facebook/react sveltejs/svelte

# 趨勢預測
python -m repo_trend_tracker predict vuejs/vue --days 14

# 匯出資料
python -m repo_trend_tracker export vuejs/vue --format csv --output vue_trends.csv

# TUI 儀表板
python -m repo_trend_tracker dashboard
```

### 📖 詳細使用指南

#### 追蹤倉庫

```bash
# 單次採集
python -m repo_trend_tracker track owner/repo --once

# 定時採集（每6小時）
python -m repo_trend_tracker track owner/repo --interval 6
```

#### 競品對比

```bash
# 對比 Stars
python -m repo_trend_tracker compare repo/a repo/b repo/c --metric stars

# 全維度對比
python -m repo_trend_tracker compare repo/a repo/b --metric all
```

#### 產生報告

```bash
# 文字報告（預設）
python -m repo_trend_tracker report owner/repo

# HTML 報告（含互動式圖表）
python -m repo_trend_tracker report owner/repo --format html

# Markdown 報告
python -m repo_trend_tracker report owner/repo --format markdown
```

#### 趨勢預測

```bash
# 預測 Star 增長（未來14天）
python -m repo_trend_tracker predict owner/repo --days 14

# 預測 Fork 增長
python -m repo_trend_tracker predict owner/repo --metric forks --days 30
```

### 💡 設計思路與迭代規劃

**設計理念：**
- **零依賴優先** — 不引入任何第三方套件，降低使用門檻
- **本地優先** — 所有資料儲存在本機 SQLite，保護使用者隱私
- **CLI 原生** — 終端工具，適合開發者日常工作流程

**技術選型：**
- Python 標準函式庫（urllib、sqlite3、json、csv、unittest）
- SQLite 輕量級本機資料庫
- 線性迴歸演算法（最小平方法）
- ANSI 跳脫碼實現終端 UI

**後續迭代計畫：**
- [ ] Web 儀表板（內建 HTTP 伺服器）
- [ ] GitHub Actions 整合（自動週報）
- [ ] 郵件/釘釘/飛書通知
- [ ] 更多預測演算法（指數平滑、ARIMA）
- [ ] 倉庫技術棧遷移檢測

### 📦 打包與部署

```bash
# 使用 pip 安裝（開發模式）
pip install -e .

# 或直接將專案目錄加入 PYTHONPATH
export PYTHONPATH=/path/to/RepoTrend-Tracker

# 執行
python -m repo_trend_tracker --help
```

**相容環境：**
- Python 3.8+
- Windows / macOS / Linux
- 無需任何外部依賴

### 🤝 貢獻指南

歡迎貢獻！請遵循以下規範：

1. Fork 本倉庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: 新增某功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 發起 Pull Request

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

## English

### 🎉 Introduction

RepoTrend-Tracker is a lightweight GitHub repository trend tracking and competitive analysis engine. It helps developers monitor repository growth in real-time, perform multi-dimensional competitive comparisons, and predict future trends using linear regression algorithms.

**Core Pain Points Solved:**
- 🔍 Manually checking GitHub repo stats is inefficient and lacks trend visibility
- ⚖️ Lack of lightweight competitive comparison tools for quick project evaluation
- 🔮 Inability to predict future growth trends affecting technology decisions
- 📊 Existing tools are complex with heavy dependencies

**Differentiation Highlights:**
- 🚫 **Zero Dependencies** — Pure Python standard library, no third-party packages
- 💾 **SQLite Local Storage** — All data stored locally, privacy-first
- 📈 **Smart Trend Prediction** — Linear regression-based future trend forecasting
- ⚖️ **Multi-dimensional Comparison** — Stars/Forks/Issues/PRs/Releases analysis
- 🖥️ **TUI Dashboard** — Beautiful terminal real-time monitoring panel
- 📄 **Multi-format Reports** — Text/JSON/HTML(with Chart.js)/Markdown/CSV
- ⏰ **Scheduled Collection** — Configurable intervals for continuous tracking

### ✨ Core Features

- 📡 **Repo Tracking** — Start tracking any GitHub repo with one command
- 📊 **Multi-dimensional Data** — Stars, Forks, Issues, PRs, Releases, Contributors
- 📈 **Trend Analysis** — Growth rate, moving average, anomaly detection
- ⚖️ **Competitive Comparison** — Multi-repo multi-metric ranking & visualization
- 🔮 **Trend Prediction** — Linear regression forecasting with custom timeframes
- 🖥️ **TUI Dashboard** — Beautiful terminal monitoring panel
- 📋 **Multi-format Reports** — Text / JSON / HTML / Markdown / CSV
- 📤 **Data Export** — Export to CSV, JSON, HTML formats
- 🏆 **Scoring System** — Activity score + Health score for quality assessment
- ⏰ **Scheduled Tracking** — Configurable collection intervals
- 🔐 **Token Support** — Optional GitHub Token for higher rate limits
- 🌍 **Cross-platform** — Windows, macOS, Linux

### 🚀 Quick Start

**Requirements:** Python 3.8+

```bash
# Clone the repository
git clone https://github.com/gitstq/RepoTrend-Tracker.git
cd RepoTrend-Tracker

# No dependencies needed, run directly
python -m repo_trend_tracker --help

# Track a repository
python -m repo_trend_tracker track vuejs/vue --once

# List tracked repos
python -m repo_trend_tracker list

# Generate trend report
python -m repo_trend_tracker report vuejs/vue --days 30

# Compare repos
python -m repo_trend_tracker compare vuejs/vue facebook/react sveltejs/svelte

# Predict trends
python -m repo_trend_tracker predict vuejs/vue --days 14

# Export data
python -m repo_trend_tracker export vuejs/vue --format csv --output vue_trends.csv

# TUI Dashboard
python -m repo_trend_tracker dashboard
```

**Optional: Use GitHub Token for higher rate limits**

```bash
# Method 1: Environment variable
export GITHUB_TOKEN=your_github_token

# Method 2: Command line argument
python -m repo_trend_tracker track vuejs/vue --token your_github_token --once
```

### 📖 Usage Guide

#### Track Repositories

```bash
# One-time collection
python -m repo_trend_tracker track owner/repo --once

# Scheduled collection (every 6 hours)
python -m repo_trend_tracker track owner/repo --interval 6

# Custom interval (every 12 hours)
python -m repo_trend_tracker track owner/repo --interval 12
```

#### Competitive Comparison

```bash
# Compare by Stars
python -m repo_trend_tracker compare repo/a repo/b repo/c --metric stars

# All dimensions comparison
python -m repo_trend_tracker compare repo/a repo/b --metric all

# Custom comparison period
python -m repo_trend_tracker compare repo/a repo/b --days 90
```

#### Generate Reports

```bash
# Text report (default)
python -m repo_trend_tracker report owner/repo

# JSON report
python -m repo_trend_tracker report owner/repo --format json

# HTML report (with interactive charts)
python -m repo_trend_tracker report owner/repo --format html

# Markdown report
python -m repo_trend_tracker report owner/repo --format markdown
```

#### Trend Prediction

```bash
# Predict Star growth (next 14 days)
python -m repo_trend_tracker predict owner/repo --days 14

# Predict Fork growth
python -m repo_trend_tracker predict owner/repo --metric forks --days 30
```

### 💡 Design Philosophy & Roadmap

**Design Principles:**
- **Zero Dependencies** — No third-party packages, minimal barrier to entry
- **Local-first** — All data in local SQLite, privacy-preserving
- **CLI-native** — Terminal tool, fits developer workflows

**Tech Stack:**
- Python standard library (urllib, sqlite3, json, csv, unittest)
- SQLite lightweight local database
- Linear regression (least squares method)
- ANSI escape codes for terminal UI

**Roadmap:**
- [ ] Web dashboard (built-in HTTP server)
- [ ] GitHub Actions integration (automated weekly reports)
- [ ] Email/DingTalk/Feishu notifications
- [ ] More prediction algorithms (exponential smoothing, ARIMA)
- [ ] Tech stack migration detection
- [ ] Community activity analysis

### 📦 Installation & Deployment

```bash
# Install with pip (development mode)
pip install -e .

# Or add to PYTHONPATH
export PYTHONPATH=/path/to/RepoTrend-Tracker

# Run
python -m repo_trend_tracker --help
```

**Compatible Environments:**
- Python 3.8+
- Windows / macOS / Linux
- No external dependencies required

### 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add some feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

**Commit Convention:** Angular commit format
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related
- `chore:` Build/tooling

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
