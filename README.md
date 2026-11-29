# Noël Infini · 荧光点阵圣诞树

单文件互动圣诞树：WebGL 荧光点阵、照片贴合树冠、点击放大、光波脉冲、四档雪量、Canvas 录屏 MP4。

## 功能

- 照片上传后按锥面面积均匀分布并贴合树冠，最多 180 张。
- 照片 Blob 缓存到浏览器 IndexedDB，下次打开自动恢复；删除单张同步清理。
- Canvas 录屏导出 MP4，可先选择目标文件夹再开始录制；权限在开始/停止的点击手势内刷新。
- 内置预览沙箱会禁用目录选择器，页面会提示在系统浏览器中打开。

## 三种运行方式

### 1. 直接打开 HTML

双击 `noel-infini.html`（建议 Chrome / Edge）。照片缓存按浏览器、本机用户和打开方式隔离。

### 2. Windows 便携 exe

在 `packaging/electron` 下构建：

```bash
npm install
npm run dist
```

产物在 `packaging/electron/dist` 中，形如 `Noel Infini.exe`，双击即可运行。Electron 版通过原生目录对话框补齐录屏保存能力，缓存逻辑与 HTML 版相同。

### 3. 安卓可安装 PWA

`packaging/pwa` 是完整 PWA 目录。把它部署到任意 HTTPS 静态站点（例如启用 GitHub Pages 后访问 `/packaging/pwa/`），用安卓 Chrome 打开，再选择「添加到主屏幕」，即可全屏运行；Service Worker 会缓存应用外壳，照片仍保存在 IndexedDB。

本地预览：

```bash
cd packaging/pwa
python -m http.server 8080
```

然后访问 `http://localhost:8080`。注意 Service Worker 只在 HTTPS 或 localhost 下生效。

## 按钮说明

- `＋` 上传照片
- `✕` 删除选中照片
- `✖` 清空当前照片和缓存
- `⌫` 仅清除缓存照片（当前照片保留，下次打开不恢复）
- `↻` 自动旋转
- `✧` 光波脉冲
- `◎` 复位视角
- `▤` 选择录屏保存目录
- `⏺` 开始 / 停止录屏

## 代码结构

- `noel-infini.html`：最终单文件页面（带照片缓存与录屏目录保存）
- `generate_noel.py`：点阵坐标生成器（固定随机种子，可重复生成）
- `christmas-3d-tree.html` / `christmas-snow-tree.html`：其他圣诞树页面
- `preview-*.png`：效果预览图
- `packaging/electron/`：Electron 便携版源码工程（不含构建产物和 exe）
- `packaging/pwa/`：安卓可安装 PWA
- `Python荧光点阵圣诞树-打包.zip`、`荧光3D圣诞树-打包.zip`：可直接分发的压缩包
- `index.html`：GitHub Pages 入口页，跳转到 PWA
- `PUBLISH.md`：发布与打包说明

Windows 便携版 exe 体积约 101 MB，未提交到仓库；请在本地按 `packaging/electron` 的说明构建，或作为 GitHub Release 附件上传。
