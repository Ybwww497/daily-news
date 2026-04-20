# 📅 每日深度日报系统 (Daily News AI Assistant)

这是一个自动化的新闻聚合与分析助手。它会定时抓取 **微博热搜** 和 **知乎热榜**，利用 **Gemini AI** 进行深度分析，并由 **企业微信** 推送到你的手机。

---

## ✨ 核心功能

- **🚀 多源抓取**：利用 Playwright 模拟浏览器，精准获取微博和知乎前 10 名热点。
- **🤖 AI 深度分析**：调用 Google Gemini 1.5 Flash 模型，对热点进行“深度分析风”总结，挖掘事件背后的社会心理与行业趋势。
- **📲 智能推送**：支持企业微信自建应用消息或群机器人 Webhook 推送。
- **⏰ 云端自动化**：基于 GitHub Actions 实现每日两次（早 8:00 / 晚 17:00）全自动运行，无需电脑常开。

---

## 🛠️ 项目结构

```text
.
├── .github/workflows/    # GitHub Actions 定时任务配置
│   └── daily.yml        # 定时运行逻辑 (08:00, 17:00)
├── main.py              # 主入口：协调爬虫、AI 摘要与推送流程
├── scraper.py           # 爬虫模块：负责微博/知乎热榜抓取
├── summarizer.py        # AI 模块：调用 Gemini API 生成深度日报
├── notifier.py          # 推送模块：支持企业微信应用/机器人
├── requirements.txt      # Python 依赖清单
├── .env.example         # 环境变量配置模板
└── README.md            # 项目说明文档
```

---

## 🚀 快速开始

### 1. 准备工作

- 获取 [Gemini API Key](https://aistudio.google.com/)。
- 准备企业微信配置（二选一）：
  - **应用方式（推荐）**：获取 `CORP_ID`, `CORP_SECRET`, `AGENT_ID`。
  - **机器人方式**：获取群机器人的 `WECHAT_WEBHOOK_URL`。

### 2. GitHub 云端部署（推荐）

1. **Fork/上传代码**：将本项目代码上传到你的 GitHub **私有** 仓库。
2. **配置 Secrets**：在 GitHub 仓库中点击 `Settings` -> `Secrets and variables` -> `Actions` -> `New repository secret`，添加以下变量：
   - `GEMINI_API_KEY`
   - `CORP_ID` / `CORP_SECRET` / `AGENT_ID` (应用推送)
   - 或 `WECHAT_WEBHOOK_URL` (机器人推送)
3. **启用 Actions**：在 `Actions` 选项卡中点击 `Enable Actions`。
4. **手动测试**：选择 `Daily News Push` -> `Run workflow` 手动触发一次。

### 3. 本地运行调试

```bash
# 安装依赖
pip install -r requirements.txt
playwright install chromium

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件并填入你的 Key

# 运行程序
python main.py
```

---

## ⚙️ 定时任务说明

在 `.github/workflows/daily.yml` 中配置了以下运行频率：
- **08:00 (北京时间)**：获取晨间热点，开启元气满满的一天。
- **17:00 (北京时间)**：复盘今日热议，掌握社会脉动。

---

## 📝 许可证

MIT License. 仅供学习与交流使用。
