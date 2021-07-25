# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.

from flask import Flask, render_template, request, abort, jsonify
import re
import json
from sqlitedict import SqliteDict
import os

import shutil

import psutil
import subprocess

app = Flask(__name__)



# ----------------API后端----------------------
"""
全局工具
"""
# 上一次请求的网络数据初始值
last_network_data = -1
# 持久化存储数据库，修改storage会自动保存
storage = SqliteDict('./database.sqlite', autocommit=True)

#返回成功信息
def success(info):
    return jsonify({'info':info})

#返回错误信息,HTTP 400 Bad Request
def error(info):
    return jsonify({'error':info}),400

"""
注册不同路由api
"""
# 接收前端消息
@app.route('/api/getinfo/', methods=['POST'])
def get_info():
    prepared_info = {'NAME': "Jiakai Wang", 'TIME': "0831"}
    # 接收前端发来的json数据
    data = request.json
    info = data['querry']
    # 检查信息是否正确
    if info in ['NAME', 'TIME']:
        return jsonify({info : prepared_info[info]})
    else:
        return error('请求的信息有误'), 400





# ----------------页面----------------------
# homepage主页
@app.route('/')
def index():
    return render_template('index.html')

# contactpage联系我们
@app.route('/contact')
def contact():
    return render_template('contact.html')
# source page资源下载
@app.route('/source')
def source():
    return render_template('source.html')
# results page已有结果展示
@app.route('/results')
def results():
    return render_template('results.html')
# results page已有结果分数据集
@app.route('/results/dataset0')
def results_dataset0():
    return render_template('dataset0.html')
# results page已有结果分数据集
@app.route('/results/dataset1')
def results_dataset1():
    return render_template('dataset1.html')


# ----------------启动服务器----------------------
if __name__ == '__main__':
    app.run(debug=True)  # 开启debug模式后修改文件内容能够自动重启服务器

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
