# 仓库范围说明

本仓库**仅收录微塑料在线数据集平台**相关代码：

| 跟踪内容 | 路径 |
|----------|------|
| 后端 + 前端 + 迁移 + 指南资源 | `app/` |
| 依赖清单 | `requirements.txt` |
| 说明与 GitHub 指引 | `README.md`、`GITHUB.md`、`env.example`、本文件 |

**不跟踪**（见 `.gitignore`）：`MPs_distribution/`、`diffMPs/`、`open-notebook/`、`latency_bench*`、根目录 `*.xlsx` 等。

## 若你曾把多余文件 commit 过

更新 `.gitignore` 后，需**从 Git 索引中移除**（不删本地文件）：

```powershell
cd D:\cursorscript

git rm -r --cached MPs_distribution diffMPs open-notebook 2>$null
git rm --cached latency_bench.py latency_bench.yaml latency_bench_qwen3max_only.yaml README_latency_bench.md 2>$null
git rm --cached extraction_results.xlsx extraction_results_smiles.xlsx SMILES.txt 2>$null
git rm --cached "使用说明.md" "运行说明.txt" 2>$null
git rm -r --cached .vscode 2>$null

git add .gitignore REPO_SCOPE.md
git status
git commit -m "chore: scope repo to microplastics platform only"
```

确认 `git status` 中不再出现应忽略的大目录后再 `git push`。

## 历史已整理（未 push 前）

若你曾误把大目录 commit 进本地、但**尚未 `git push`**，可用「孤儿分支」重写为**仅一条初始提交**（本仓库已按此处理）。之后 `git push` 时远程只会收到精简历史。

## 若你已经把「含大目录」的旧提交 push 过

远程仍可能保留旧对象。可选：`git push --force`、 [git-filter-repo](https://github.com/newren/git-filter-repo) 清历史，或删库重建；并**轮换**曾出现在仓库中的密钥。
