# 发布到 GitHub（手动步骤）

本机没有 `gh` / GitHub 连接器，且访问 Git 凭据被安全策略拦截，因此没有自动推送。仓库已在本目录初始化并提交，按下面步骤即可发布。

## 1. 创建远端仓库

在 GitHub 网页新建仓库，例如 `noel-infini-christmas-tree`，可见性自选，**不要**勾选初始化 README。

## 2. 推送源码

在本目录执行（把 `<你的用户名>` 换成实际账号）：

```bash
git branch -M main
git remote add origin https://github.com/<你的用户名>/noel-infini-christmas-tree.git
git push -u origin main
```

如果本机 Git 凭据管理器已登录 GitHub，会弹出授权或直接使用缓存。

## 3. 启用安卓 PWA

仓库 Settings → Pages → Source 选择 `Deploy from a branch`，分支选 `main`、目录选 `/ (root)`，保存。

完成后访问：

```
https://<你的用户名>.github.io/noel-infini-christmas-tree/
```

根页面会跳转到 `packaging/pwa/`。用安卓 Chrome 打开该地址，菜单里选「添加到主屏幕」即可安装。

## 4. Windows exe

在 `packaging/electron` 下执行：

```bash
npm install
npm run dist
```

产物位于 `packaging/electron/dist`，把便携 exe 上传到 GitHub Releases 即可分发（二进制未提交到仓库，避免超过单文件 100 MB 限制）。
