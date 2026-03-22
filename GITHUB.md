# 将本仓库推送到 GitHub（展示）

## 提交前检查（隐私与安全）

执行 `git add` 前请确认：

| 不要提交 | 说明 |
|----------|------|
| `.env` | 含 API Key，已在 `.gitignore` |
| `microplastics.db`、`geo_results*.db` 等 | 可能含真实数据，已在 `.gitignore` |
| `results.csv`、`*_tmp_results.csv` 等 | 基准测试输出，已在 `.gitignore` |
| `app/frontend/node_modules/` | 依赖目录，已在 `.gitignore` |

自检命令：

```powershell
git status
# 若出现 .env 或 .db，不要 commit；检查是否误改 .gitignore
```

可选：`git add -n .` 预览将加入的文件。

## 首次推送步骤

1. 安装 [Git](https://git-scm.com/download/win)，终端能执行 `git --version`。

2. 在**仓库根目录**（含 `app/`、`requirements.txt` 的目录）：

```powershell
cd D:\cursorscript
git init
git add .
git commit -m "chore: initial commit - microplastics platform"
```

若提示配置用户名邮箱：

```powershell
git config --global user.name "你的名字"
git config --global user.email "你的邮箱@example.com"
```

3. 在 GitHub 新建 **Public** 空仓库（不要勾选自动添加 README，避免冲突）。

4. 关联并推送（把 URL 换成你的仓库）：

```powershell
git remote add origin https://github.com/你的用户名/仓库名.git
git branch -M main
git push -u origin main
```

HTTPS 推送时，GitHub 可能要求 **Personal Access Token** 代替密码。

## 之后更新代码

```powershell
git add .
git commit -m "描述你的修改"
git push
```

## 若曾误提交密钥

1. 立即在对应平台**作废/轮换**该密钥。  
2. 再从 Git 历史中清除敏感文件（如 `git filter-repo`）或联系仓库管理员；**仅删除新提交不够**，历史仍可见。
