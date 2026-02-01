# 快速开始 - GitHub Pages 部署

## 一键部署

```bash
# 1. 构建静态网站
python build_for_github_pages.py

# 2. 提交更改
git add docs/
git commit -m "Deploy to GitHub Pages"
git push

# 3. 在 GitHub 上启用 Pages
# - 进入仓库 Settings > Pages
# - Source 选择 "Deploy from a branch"
# - Branch 选择 main/master
# - Folder 选择 /docs
# - 点击 Save
```

## 本地测试

在推送到 GitHub 之前，可以在本地测试：

```bash
# 启动本地测试服务器
python test_local.py

# 然后在浏览器中访问
# http://localhost:8000/          (首页)
# http://localhost:8000/contact   (联系页面)
# http://localhost:8000/source    (模型库)
# http://localhost:8000/results   (结果页面)
```

**重要提示**：
- 不要直接用浏览器打开 HTML 文件（`file://` 协议），因为绝对路径 `/static/` 不会工作
- 必须使用 HTTP 服务器（`test_local.py`）
- 服务器会自动处理路径，将 `/contact` 转换为 `/contact.html`
- 如果遇到 404 错误，确保服务器正在运行，并且访问的 URL 正确（不要包含 `.html` 扩展名）

## 验证部署

1. 等待几分钟让 GitHub Pages 构建完成
2. 访问 `https://<username>.github.io/<repository-name>/`
3. 检查数据表格是否正常显示
4. 检查图片是否正常显示

## 常见问题

### 数据不显示？

- 打开浏览器开发者工具（F12）
- 查看 Console 标签是否有错误
- 查看 Network 标签，确认 `data.json` 是否成功加载

### 样式丢失？

- 检查 `docs/static/` 目录是否存在
- 确认 HTML 中的路径是否正确（应该是 `/static/...`）

### 需要更新数据？

```bash
# 重新运行构建脚本
python build_for_github_pages.py

# 提交并推送
git add docs/data.json
git commit -m "Update data"
git push
```

## 自动部署

项目已配置 GitHub Actions，推送到 main/master 分支时会自动构建和部署。

首次使用需要在仓库 Settings > Actions > General 中启用 Actions。

