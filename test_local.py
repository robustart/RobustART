#!/usr/bin/env python3
"""
本地测试服务器 - 用于测试 GitHub Pages 构建结果
"""
import http.server
import socketserver
import os
import sys
from pathlib import Path

PORT = 8000
DOCS_DIR = Path(__file__).parent / 'docs'

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # 处理路径
        original_path = self.path
        path = original_path.split('?')[0]  # 移除查询参数
        query = '?' + original_path.split('?', 1)[1] if '?' in original_path else ''
        
        # 如果访问根路径，重定向到 index.html
        if path == '/' or path == '':
            self.path = '/index.html' + query
        # 如果路径没有扩展名且不是静态资源，尝试添加 .html
        elif not path.startswith('/static/') and not path.startswith('/api/'):
            filename = path.split('/')[-1]
            # 如果文件名没有扩展名
            if filename and '.' not in filename:
                # 使用当前工作目录检查文件
                html_file = os.path.join(os.getcwd(), path.lstrip('/') + '.html')
                if os.path.exists(html_file):
                    self.path = path + '.html' + query
                else:
                    # 调试信息
                    sys.stderr.write(f"文件不存在: {html_file}\n")
        
        return super().do_GET()
    
    def end_headers(self):
        # 添加 CORS 头，允许本地访问
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def log_message(self, format, *args):
        # 简化日志输出
        sys.stderr.write("%s - - [%s] %s\n" %
                        (self.address_string(),
                         self.log_date_time_string(),
                         format%args))

def main():
    docs_path = DOCS_DIR.resolve()
    
    if not docs_path.exists():
        print(f"错误: {docs_path} 目录不存在")
        print("请先运行: python build_for_github_pages.py")
        return
    
    # 切换到 docs 目录
    original_dir = os.getcwd()
    try:
        os.chdir(docs_path)
        print(f"工作目录: {os.getcwd()}")
        print(f"index.html 存在: {Path('index.html').exists()}")
        
        # 使用 SimpleHTTPRequestHandler，因为我们已经切换到了 docs 目录
        Handler = MyHTTPRequestHandler
        
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            print(f"\n{'='*60}")
            print(f"本地测试服务器启动在 http://localhost:{PORT}")
            print(f"访问 http://localhost:{PORT}/index.html 查看网站")
            print(f"{'='*60}")
            print("按 Ctrl+C 停止服务器\n")
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n服务器已停止")
    finally:
        os.chdir(original_dir)

if __name__ == '__main__':
    main()

