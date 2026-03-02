# NewsBeacon

NewsBeacon 是一个自动化新闻订阅与推送工具：定时抓取 RSS 新闻、去重、可选使用 Gemini 进行摘要，并通过 xxtui 推送到你的设备。

## 功能

- 支持多 RSS 源抓取（可在 Web 页面配置）
- SQLite 本地去重，避免重复推送
- 支持 Gemini 摘要（可选）
- 支持 xxtui 推送通知
- 提供本地 Web 管理界面（查看日志、修改配置、手动触发）

## 项目结构

- `main.py`：程序入口，启动调度器与 Web 服务
- `app.py`：Flask Web 管理界面与 API
- `fetcher.py`：RSS 抓取
- `notifier.py`：Gemini 摘要与 xxtui 推送
- `database.py`：SQLite 去重存储
- `config.py` / `config_manager.py`：配置加载与保存
- `templates/index.html`：前端页面

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动程序

```bash
python main.py
```

默认会启动本地 Web 管理页（默认端口 `5088`）：

```text
http://localhost:5088
```

## 配置说明

程序运行后会在项目目录生成 `settings.json`（本地配置文件），主要字段：

- `PORT`：Web 服务端口
- `XXTUI_TOKEN`：xxtui 推送 token
- `GEMINI_API_KEY`：Gemini API Key（可选）
- `RSS_FEEDS`：RSS 源列表
- `SCHEDULE_TIMES`：每日定时任务时间（如 `08:00`）

你可以直接在 Web 页面修改配置并保存，无需手改文件。

## 打包（可选）

项目包含 `main.spec`，可使用 PyInstaller 打包：

```bash
pyinstaller main.spec
```

## 安全与隐私

- 请不要提交任何真实密钥到 GitHub。
- 当前 `.gitignore` 已忽略 `settings.json`（以及 `sitting.json`、`.env`、数据库和构建产物）。
- 推送前建议执行一次检查：

```bash
git status
```

确保没有把 token、API key 或本地数据文件加入提交。
