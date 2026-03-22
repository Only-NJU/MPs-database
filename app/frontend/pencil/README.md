# Pencil MCP 与页面对齐说明

本目录用于存放 **Pencil**（或同类设计工具）导出的设计资产，便于与实现对照迭代。

## 页面映射（建议画布命名）

| 画布 / 页面 | 路由 | 实现文件 |
|-------------|------|----------|
| Home | `/` | `src/pages/HomePage.tsx` |
| UploadRaw | `/upload` | `src/pages/UploadPage.tsx` |
| DatasetDashboard | `/dataset` | `src/pages/DatasetPage.tsx` |
| GuideViewer | `/guides` | `src/pages/GuidesPage.tsx` |

## Design tokens

全局样式变量见 `src/design-tokens.css`（`--color-*`、`--radius`、`--space`）。在 Pencil 中定稿颜色与间距后，将数值同步到该文件即可统一视觉。

## `.pen` 文件

可将 Pencil 导出的 `.pen` 放在本目录并纳入版本控制；实现时不直接读取 `.pen`，仅作设计与协作参考。
