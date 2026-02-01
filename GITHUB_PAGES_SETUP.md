# GitHub Pages 部署指南

本项目已配置为支持 GitHub Pages 静态网站部署。

## 快速开始

### 1. 本地构建

运行构建脚本生成静态网站：

```bash
python build_for_github_pages.py
```

这将：
- 从数据库导出数据为 `docs/data.json`
- 生成静态 HTML 文件到 `docs/` 目录
- 复制静态资源文件
- 添加必要的脚本文件

### 2. 推送到 GitHub

```bash
git add docs/
git commit -m "Build static site for GitHub Pages"
git push
```

### 3. 启用 GitHub Pages

1. 进入 GitHub 仓库的 Settings
2. 找到 Pages 部分
3. 在 Source 中选择 "Deploy from a branch"
4. 选择分支（通常是 `main` 或 `master`）
5. 选择 `/docs` 文件夹
6. 点击 Save

### 4. 访问网站

网站将在 `https://<username>.github.io/<repository-name>/` 可用

## 自动部署（可选）

项目已包含 GitHub Actions 工作流（`.github/workflows/deploy.yml`），可以自动构建和部署。

### 启用自动部署

1. 确保工作流文件已提交到仓库
2. GitHub Actions 会在每次推送到 main/master 分支时自动运行
3. 首次运行需要在仓库 Settings > Actions > General 中启用 Actions

## 文件结构

```
.
├── docs/                    # GitHub Pages 输出目录
│   ├── data.json           # 导出的数据文件
│   ├── index.html          # 首页
│   ├── results.html        # 结果页面
│   ├── static/             # 静态资源
│   └── .nojekyll          # 禁用 Jekyll 处理
├── templates/              # Flask 模板（源文件）
├── static/                # 静态资源（源文件）
├── export_data.py         # 数据导出脚本
├── generate_static.py     # 静态 HTML 生成脚本
├── convert_to_static.py   # API 调用转换脚本
└── build_for_github_pages.py  # 完整构建脚本
```

## 工作原理

### 数据加载

- 原始 Flask 应用使用 `/api/data` 和 `/api/select_data` API
- 静态版本使用 `data-loader.js` 从 `data.json` 加载数据
- `api-patch.js` 拦截所有 API 调用并重定向到静态数据加载器

### 路径处理

- 所有路径都使用绝对路径（以 `/` 开头）
- 如果仓库有自定义域名，可能需要调整 `generate_static.py` 中的 `BASE_URL`

## 更新数据

当数据库更新时：

1. 运行 `python build_for_github_pages.py` 重新构建
2. 提交并推送 `docs/` 目录的更改

## 注意事项

1. **发送邮件功能**：静态版本使用 `mailto:` 链接打开邮件客户端，而不是服务器端发送
2. **数据大小**：如果数据文件很大（> 1MB），可能需要考虑分页或懒加载
3. **浏览器兼容性**：使用了现代 JavaScript（async/await），需要较新的浏览器

## 本地测试

在推送到 GitHub 之前，可以在本地测试：

```bash
# 启动本地测试服务器
python test_local.py

# 然后在浏览器中访问
# http://localhost:8000/index.html
```

**重要**：不要直接用浏览器打开 HTML 文件（`file://` 协议），因为：
- 绝对路径 `/static/` 在 `file://` 协议下不会工作
- CORS 限制可能导致数据无法加载
- 必须使用 HTTP 服务器（如 `test_local.py`）

## 故障排除

### 图片不显示

- **本地测试**：使用 `python test_local.py` 启动服务器，不要直接用浏览器打开文件
- **GitHub Pages**：检查图片路径是否为 `/static/img/...`（绝对路径）
- 检查 `docs/static/img/` 目录是否存在且包含所有图片文件
- 打开浏览器开发者工具（F12），查看 Network 标签，检查图片请求是否成功

### 数据不显示

- 检查浏览器控制台是否有错误
- 确认 `docs/data.json` 文件存在且格式正确
- 检查网络请求，确认 `data.json` 可以正常加载

### 路径错误

- 如果使用自定义域名或子路径，修改 `generate_static.py` 中的 `BASE_URL`
- 检查 HTML 中的资源路径是否正确

### GitHub Pages 不更新

- 确认已选择正确的分支和文件夹
- 检查 GitHub Actions 工作流是否成功运行
- 等待几分钟让 CDN 缓存更新

