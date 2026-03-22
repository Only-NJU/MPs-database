# 微塑料检测平台 · 前端

位于 **`app/frontend/`**（与后端同处 `app/` 目录，请勿在仓库根目录另建 `frontend/`）。

## 本地预览

在**本目录**执行：

```bash
cd app/frontend
npm install
npm run dev
```

浏览器：`http://127.0.0.1:5173`。需同时启动后端（见上级 [`../README.md`](../README.md)）。

### PowerShell 无法运行 `npm` 时

使用：

```powershell
& "D:\Program Files\nodejs\npm.cmd" install
& "D:\Program Files\nodejs\npm.cmd" run dev
```

（按你本机 Node 安装路径调整。）

## 结构

- `src/pages/` — 首页、原始上传、数据集仪表盘、指南
- `src/components/` — 顶栏、卡片、表格、JSON/错误面板
- `src/api/client.ts` — 与 `/api` 对接
- `src/design-tokens.css` — 设计变量（可与 Pencil 对齐）
- `pencil/README.md` — 画布与路由映射

## 生产构建

```bash
npm run build
```

将 `dist/` 由 Nginx 等同源托管，并把 `/api`、`/static` 反代到 FastAPI。
