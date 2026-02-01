# RobustnessBenchFrontBackEnd

Robustness Benchmark 前后端项目

## 项目说明

这是一个 Flask 应用，用于展示模型鲁棒性基准测试结果。项目已配置支持 GitHub Pages 静态网站部署。

## 本地运行

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行 Flask 应用

```bash
python main.py
```

应用将在 `http://localhost:5000` 启动。

## GitHub Pages 部署

项目已配置为支持 GitHub Pages 静态网站部署。详细说明请查看 [GITHUB_PAGES_SETUP.md](GITHUB_PAGES_SETUP.md)。

### 快速部署

1. 运行构建脚本：
   ```bash
   python build_for_github_pages.py
   ```

2. 提交并推送 `docs/` 目录到 GitHub

3. 在 GitHub 仓库设置中启用 Pages，选择 `docs` 文件夹作为源

## 项目结构

- `main.py` - Flask 应用主文件
- `templates/` - HTML 模板
- `static/` - 静态资源（CSS、JS、图片等）
- `docs/` - GitHub Pages 输出目录（构建后生成）
- `build_for_github_pages.py` - 完整构建脚本
- `export_data.py` - 数据导出脚本
- `generate_static.py` - 静态 HTML 生成脚本
- `convert_to_static.py` - API 调用转换脚本

## 功能特性

- 模型性能数据展示
- 交互式数据表格（支持筛选、排序、搜索）
- API 文档页面
- 联系表单

## 许可证

[添加许可证信息]
