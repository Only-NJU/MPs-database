# cursorscript

本仓库**仅收录微塑料检测在线平台**（FastAPI + `app/frontend`）。  
范围说明：**[`REPO_SCOPE.md`](REPO_SCOPE.md)** · 前端维护约定：**[`app/WEB_SCOPE.md`](app/WEB_SCOPE.md)**

> 若曾 push 过含大目录的旧提交，远程历史里可能仍有副本，见 `REPO_SCOPE.md` 末尾。

## 快速开始（微塑料平台）

1. **Python 依赖**（在仓库根目录）  
   `pip install -r requirements.txt`

2. **环境变量**（不要提交 `.env`）  
   复制 `env.example` 为 `.env`，按需填写密钥，参见文件内注释。

3. **启动后端**  
   `python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`

4. **启动前端**  
   `cd app/frontend` → `npm install` → `npm run dev`  
   浏览器访问：<http://127.0.0.1:5173>

更完整的说明：**[`app/README.md`](app/README.md)**

## 提交到 GitHub（展示用）

步骤与提交前检查清单：**[`GITHUB.md`](GITHUB.md)**

**切勿提交：** `.env`、`*.db`（本地 SQLite）、`results.csv` 等生成物——详见 `.gitignore` 与 `GITHUB.md`。

## 本地其他工程（不入库）

`MPs_distribution/`、`diffMPs/`、`open-notebook/`、`latency_bench*` 等若仍在你磁盘上，**不会被 Git 跟踪**（见 `.gitignore`），仅供本机使用。
