#!/usr/bin/env python3
"""
生成静态 HTML 文件用于 GitHub Pages
"""
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
import shutil
import json

# 设置路径
TEMPLATES_DIR = Path('templates')
STATIC_DIR = Path('static')
DOCS_DIR = Path('docs')
BASE_URL = '/Robust-ART'  # GitHub Pages 的 base URL，如果仓库名是 repo，则设为 '/repo'

def fix_paths(content: str, is_html: bool = True) -> str:
    """修复路径，将相对路径改为适合 GitHub Pages 的路径"""
    # 替换静态资源路径 - 处理多种格式
    # 先处理相对路径，统一转换为绝对路径
    content = content.replace('../static/', '/static/')
    content = content.replace('./static/', '/static/')
    
    # 如果有 base URL，在所有绝对路径前添加 base URL
    if BASE_URL and BASE_URL != '':
        # 先处理静态资源路径（避免重复处理）
        content = content.replace('src="/static/', f'src="{BASE_URL}/static/')
        content = content.replace("src='/static/", f"src='{BASE_URL}/static/")
        content = content.replace('href="/static/', f'href="{BASE_URL}/static/')
        content = content.replace("href='/static/", f"href='{BASE_URL}/static/")
        content = content.replace('url("/static/', f'url("{BASE_URL}/static/')
        content = content.replace("url('/static/", f"url('{BASE_URL}/static/")
        
        # 修复其他页面链接（但要避免重复处理已经包含 base URL 的路径）
        # 只处理以 / 开头但不以 BASE_URL 开头的路径
        import re
        # 处理 href="/xxx" 但不包含 BASE_URL 的情况
        content = re.sub(rf'href="/(?!{BASE_URL[1:]})', f'href="{BASE_URL}/', content)
        content = re.sub(rf"href='/(?!{BASE_URL[1:]})", f"href='{BASE_URL}/", content)
        # 处理 action="/xxx"
        content = re.sub(rf'action="/(?!{BASE_URL[1:]})', f'action="{BASE_URL}/', content)
        content = re.sub(rf"action='/(?!{BASE_URL[1:]})", f"action='{BASE_URL}/", content)
        # 处理 src="/xxx"（但排除已经处理过的 /static/）
        content = re.sub(rf'src="/(?!{BASE_URL[1:]}|static/)', f'src="{BASE_URL}/', content)
        content = re.sub(rf"src='/(?!{BASE_URL[1:]}|static/)", f"src='{BASE_URL}/", content)
    
    return content

def generate_static_site():
    """生成静态网站"""
    # 创建输出目录
    DOCS_DIR.mkdir(exist_ok=True)
    
    # 设置 Jinja2 环境
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(['html', 'xml'])
    )
    
    # 读取数据文件（如果存在）
    data_file = Path('docs/data.json')
    all_data = []
    if data_file.exists():
        with open(data_file, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
    
    # 定义路由映射
    routes = {
        'index.html': 'index.html',
        'contact.html': 'contact.html',
        'source.html': 'source.html',
        'server_table.html': 'results.html',
        'server_table1.html': 'results1.html',
        'server_table2.html': 'results2.html',
        'elements.html': 'elements.html',
    }
    
    # API 文档页面
    api_routes = {
        'apitemp/index.html': 'api/index.html',
        'apitemp/RobustART.html': 'api/main.html',
        'apitemp/RobustART.metrics.html': 'api/metrics.html',
        'apitemp/RobustART.model.html': 'api/model.html',
        'apitemp/RobustART.noise.html': 'api/noise.html',
        'apitemp/RobustART.noise.add_noise.html': 'api/noise/add.html',
        'apitemp/RobustART.noise.utils.html': 'api/noise/utils.html',
        'apitemp/RobustART.noise.utils.adv.html': 'api/noise/utils_adv.html',
        'apitemp/RobustART.noise.utils.imagenet_c.html': 'api/noise/utils_imagenet_c.html',
        'apitemp/RobustART.train.html': 'api/train.html',
        'apitemp/modules.html': 'api/modules.html',
        'apitemp/genindex.html': 'api/genindex.html',
        'apitemp/py-modindex.html': 'api/modindex.html',
        'apitemp/install_index.html': 'api/install_index.html',
        'apitemp/start_index.html': 'api/start_index.html',
        'apitemp/search.html': 'api/search.html',
    }
    
    # 生成普通页面
    for template_name, output_name in routes.items():
        try:
            template = env.get_template(template_name)
            html_content = template.render()
            html_content = fix_paths(html_content)
            
            output_path = DOCS_DIR / output_name
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"生成: {output_path}")
        except Exception as e:
            print(f"生成 {template_name} 时出错: {e}")
    
    # 生成 API 文档页面
    for template_name, output_name in api_routes.items():
        try:
            template = env.get_template(template_name)
            html_content = template.render()
            html_content = fix_paths(html_content)
            
            output_path = DOCS_DIR / output_name
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"生成: {output_path}")
        except Exception as e:
            print(f"生成 {template_name} 时出错: {e}")
    
    # 复制静态文件
    if STATIC_DIR.exists():
        static_output = DOCS_DIR / 'static'
        if static_output.exists():
            shutil.rmtree(static_output)
        shutil.copytree(STATIC_DIR, static_output)
        print(f"复制静态文件到: {static_output}")
        
        # 修复 CSS 文件中的路径
        css_files = list(static_output.rglob('*.css'))
        for css_file in css_files:
            try:
                with open(css_file, 'r', encoding='utf-8') as f:
                    css_content = f.read()
                
                # 处理 CSS 中的相对路径 url(../img/...) -> url(/static/img/...)
                css_content = css_content.replace('url(../img/', 'url(/static/img/')
                css_content = css_content.replace("url('../img/", "url('/static/img/")
                css_content = css_content.replace('url("../img/', 'url("/static/img/')
                css_content = css_content.replace('url(../fonts/', 'url(/static/fonts/')
                css_content = css_content.replace("url('../fonts/", "url('/static/fonts/")
                css_content = css_content.replace('url("../fonts/', 'url("/static/fonts/')
                
                # 如果有 base URL，添加 base URL
                if BASE_URL and BASE_URL != '':
                    css_content = css_content.replace('url(/static/', f'url({BASE_URL}/static/')
                
                with open(css_file, 'w', encoding='utf-8') as f:
                    f.write(css_content)
                print(f"已修复 CSS 路径: {css_file}")
            except Exception as e:
                print(f"修复 CSS 文件 {css_file} 时出错: {e}")
    
    # 创建 index.html 的根目录版本（重定向到 docs）
    # GitHub Pages 如果使用 docs 文件夹，不需要这个
    
    print("\n静态网站生成完成！")

if __name__ == '__main__':
    generate_static_site()

