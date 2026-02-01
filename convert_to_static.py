#!/usr/bin/env python3
"""
将生成的 HTML 文件添加静态数据加载脚本
"""
from pathlib import Path

# 与 generate_static.py 中的 BASE_URL 保持一致
BASE_URL = '/Robust-ART'

def add_static_scripts(html_file: Path):
    """在 HTML 文件中添加静态数据加载脚本"""
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已经添加了脚本
    if 'data-loader.js' in content and 'api-patch.js' in content:
        return  # 已经处理过
    
    # 添加脚本标签（使用 base URL）
    scripts = f'''    <script src="{BASE_URL}/static/js/data-loader.js"></script>
    <script src="{BASE_URL}/static/js/api-patch.js"></script>'''
    
    # 在 </body> 之前添加
    if '</body>' in content:
        content = content.replace('</body>', f'{scripts}\n</body>')
    elif '</html>' in content:
        content = content.replace('</html>', f'{scripts}\n</html>')
    else:
        # 如果没有 body 标签，在文件末尾添加
        content += f'\n{scripts}\n'
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"已添加静态脚本: {html_file}")

def process_all_html():
    """处理 docs 目录下的所有 HTML 文件"""
    docs_dir = Path('docs')
    if not docs_dir.exists():
        print("docs 目录不存在，请先运行 generate_static.py")
        return
    
    html_files = list(docs_dir.rglob('*.html'))
    for html_file in html_files:
        # 检查是否包含 API 调用
        with open(html_file, 'r', encoding='utf-8') as f:
            if '/api/' in f.read():
                add_static_scripts(html_file)
    
    print(f"已处理 {len(html_files)} 个 HTML 文件")

if __name__ == '__main__':
    process_all_html()

