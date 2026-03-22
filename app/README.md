# 微塑料检测平台（`app/`）

后端（FastAPI）与前端（Vite/React）均在本目录；**网页与前端相关修改请只在此目录进行**，勿在仓库根目录新建 `frontend/` 等（见 [`WEB_SCOPE.md`](WEB_SCOPE.md)）。

## 后端

在**仓库根目录**执行（`uvicorn` 需能 import `app` 包）：

```bash
cd <仓库根目录>
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API 文档（需 Basic Auth）：`http://127.0.0.1:8000/docs`（用户名/密码见 `app/main.py` 中 `DOC_USERNAME` / `DOC_PASSWORD`）
- 简易上传页：`http://127.0.0.1:8000/upload`
- 数据库：仓库根目录 `microplastics.db`（SQLite，由 `app/config.py` 指定）

### 环境变量

在仓库根目录复制模板（**勿将 `.env` 提交到 Git**）：

```bash
copy env.example .env
```

| 变量 | 说明 |
|------|------|
| `DASHSCOPE_API_KEY` 或 `LLM_API_KEY` | LLM 调用（OpenAI 兼容） |
| `LLM_BASE_URL` | 默认 DashScope 兼容端点 |
| `LLM_MODEL` | 默认 `qwen-turbo` |

完整占位说明见根目录 [`../env.example`](../env.example)。推送到 GitHub 前请阅读 [`../GITHUB.md`](../GITHUB.md)。

### Alembic（可选，在仓库根目录执行）

```bash
alembic -c app/alembic.ini upgrade head
```

迁移配置位于 **`app/alembic.ini`** 与 **`app/alembic/`**（勿在仓库根目录保留旧版 `alembic/`）。

## 前端

前端工程路径：**`app/frontend/`**

```bash
cd app/frontend
npm install
npm run dev
```

开发服务器：`http://127.0.0.1:5173`，Vite 将 `/api` 与 `/static` 代理到后端 `8000`。

> PowerShell 若禁止执行 `npm.ps1`，可使用：`npm.cmd install` 或见 `app/frontend/README.md`。

生产构建：在 `app/frontend` 执行 `npm run build`，将 `dist/` 由 Nginx 等同源托管，并把 `/api` 反代到 FastAPI。

## 主要 API

- `POST /api/upload-microplastics` — 原始 Metadata + Microplastics CSV
- `GET /api/templates/statistics` — 统计模板；`POST /api/datasets/{accession}/upload-statistics`
- `GET /api/datasets/{accession}/statistics` — 查询长表统计
- `POST /api/datasets/{accession}/aggregate-statistics` — 从原始颗粒聚合占比
- `POST /api/datasets/{accession}/llm/evaluate` — LLM 评价
- `GET /api/guides` — 指南列表；静态文件 `/static/guides/*`

## 目录结构（节选）

```
app/
├── README.md              # 本文件
├── WEB_SCOPE.md           # 网页/前端维护范围约定
├── main.py                # FastAPI 入口
├── config.py
├── models.py
├── routers/
├── services/
├── alembic.ini            # Alembic 配置（与下方 alembic/ 配套）
├── alembic/               # 数据库迁移脚本（env.py、versions/）
├── assets/guides/         # 检测指南静态文件
└── frontend/              # Vite + React 前端（唯一前端工程）
    ├── index.html
    ├── vite.config.ts
    ├── pencil/            # Pencil 设计说明
    └── src/
```
