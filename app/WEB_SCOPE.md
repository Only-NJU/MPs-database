# 网页与前端维护范围

本目录 **`app/`** 为微塑料检测平台（FastAPI + Web）的**唯一工作区**。

## 必须在此目录内维护的内容

- 前端工程：`app/frontend/`（Vite + React + TS、设计 tokens、`pencil/` 设计说明）
- 后端 API：`app/` 下 Python 包（`main.py`、`routers/`、`services/`、`models.py` 等）
- 数据库迁移：`app/alembic.ini` + `app/alembic/`（命令：`alembic -c app/alembic.ini upgrade head`）
- 静态资源：`app/assets/`（如检测指南 Markdown/PDF）

## 不应在仓库根目录新增的内容

- 前端工程副本（如根目录 `frontend/`）
- 仅服务于本 Web 的页面级 README、设计稿（应放在 `app/` 或 `app/frontend/`）

若确需在根目录保留与全仓库相关的脚本（如批处理、独立 benchmark），应与 `app/` 内平台解耦，避免与 `app/frontend` 重复。

## 路径速查

| 内容 | 路径 |
|------|------|
| 前端源码 | `app/frontend/src/` |
| Vite 配置 | `app/frontend/vite.config.ts` |
| Pencil 说明 | `app/frontend/pencil/README.md` |
| 后端入口 | `app/main.py` |
| Alembic | `app/alembic.ini`、`app/alembic/versions/` |
