#!/usr/bin/env python3
"""
完整的构建脚本：导出数据、生成静态 HTML、转换 API 调用
"""
import subprocess
import sys
from pathlib import Path

def run_script(script_name):
    """运行 Python 脚本"""
    print(f"\n{'='*60}")
    print(f"运行: {script_name}")
    print(f"{'='*60}\n")
    result = subprocess.run([sys.executable, script_name], capture_output=False)
    if result.returncode != 0:
        print(f"错误: {script_name} 执行失败")
        return False
    return True

def main():
    """主构建流程"""
    print("开始构建 GitHub Pages 静态网站...")
    
    # 1. 导出数据
    if not run_script('export_data.py'):
        return
    
    # 2. 生成静态 HTML
    if not run_script('generate_static.py'):
        return
    
    # 3. 转换 API 调用
    if not run_script('convert_to_static.py'):
        return
    
    # 4. 创建 .nojekyll 文件
    docs_dir = Path('docs')
    nojekyll = docs_dir / '.nojekyll'
    nojekyll.touch()
    print(f"\n创建: {nojekyll}")
    
    # 5. 确保 data.json 在正确的位置
    data_json = Path('docs/data.json')
    if not data_json.exists():
        print("警告: data.json 不存在")
    else:
        print(f"数据文件: {data_json} ({data_json.stat().st_size} 字节)")
    
    print("\n" + "="*60)
    print("构建完成！")
    print("="*60)
    print("\n下一步:")
    print("1. 将 docs/ 目录的内容推送到 GitHub")
    print("2. 在 GitHub 仓库设置中启用 GitHub Pages")
    print("3. 选择 'docs' 文件夹作为源")

if __name__ == '__main__':
    main()

