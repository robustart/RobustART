# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.

from flask import Flask, render_template, request, abort, jsonify
from flask_sqlalchemy import SQLAlchemy
import re
import json
from sqlitedict import SqliteDict
import os

import shutil

import psutil
import subprocess

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), index=True)
    age = db.Column(db.Integer, index=True)
    address = db.Column(db.String(256))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))

    def to_dict(self):
        return {
            'name': self.name,
            'age': self.age,
            'address': self.address,
            'phone': self.phone,
            'email': self.email
        }

db.create_all()

@app.route('/api/data')
def data():
    query = User.query

    # search filter
    search = request.args.get('search[value]')
    if search:
        query = query.filter(db.or_(
            User.name.like(f'%{search}%'),
            User.email.like(f'%{search}%')
        ))
    total_filtered = query.count()

    # sorting
    order = []
    i = 0
    while True:
        col_index = request.args.get(f'order[{i}][column]')
        if col_index is None:
            break
        col_name = request.args.get(f'columns[{col_index}][data]')
        if col_name not in ['name', 'age', 'email']:
            col_name = 'name'
        descending = request.args.get(f'order[{i}][dir]') == 'desc'
        col = getattr(User, col_name)
        if descending:
            col = col.desc()
        order.append(col)
        i += 1
    if order:
        query = query.order_by(*order)

    # pagination
    start = request.args.get('start', type=int)
    length = request.args.get('length', type=int)
    query = query.offset(start).limit(length)

    print(len([user.to_dict() for user in query]))
    print(User.query.count())
    print([user.to_dict() for user in query][0])
    # response
    return {
        'data': [user.to_dict() for user in query],
        'recordsFiltered': total_filtered,
        'recordsTotal': User.query.count(),
        'draw': request.args.get('draw', type=int),
    }

@app.route('/api/select_data', methods=['POST'])
def select_data():
    query = User.query

    # search filter
    print(request.json)
    search = request.args.get('search[value]')
    if search:
        query = query.filter(db.or_(
            User.name.like(f'%{search}%'),
            User.email.like(f'%{search}%')
        ))

    condition = [User.name.like(content) for content in request.json['tests'] ]
    if request.json['tests']:
        query = query.filter(db.or_(
            *condition
        ))

    total_filtered = query.count()
    print(total_filtered)

    # sorting
    order = []
    i = 0
    while True:
        col_index = request.args.get(f'order[{i}][column]')
        if col_index is None:
            break
        col_name = request.args.get(f'columns[{col_index}][data]')
        if col_name not in ['name', 'age', 'email']:
            col_name = 'name'
        descending = request.args.get(f'order[{i}][dir]') == 'desc'
        col = getattr(User, col_name)
        if descending:
            col = col.desc()
        order.append(col)
        i += 1
    if order:
        query = query.order_by(*order)

    # pagination
    start = request.args.get('start', type=int)
    length = request.args.get('length', type=int)
    query = query.offset(start).limit(length)

    # response
    return {
        'data': [user.to_dict() for user in query],
        'recordsFiltered': total_filtered,
        'recordsTotal': User.query.count(),
        'draw': request.args.get('draw', type=int),
    }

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
    return render_template('server_table.html')
# results page已有结果分数据集
@app.route('/results/dataset0')
def results_dataset0():
    return render_template('dataset0.html')
# results page已有结果分数据集
@app.route('/results/dataset1')
def results_dataset1():
    return render_template('dataset1.html')

@app.route('/elements')
def elements():
    return render_template('elements.html')

# ----------------启动服务器----------------------
if __name__ == '__main__':
    app.run(debug=True, host="10.4.236.81", port=1235)  # 开启debug模式后修改文件内容能够自动重启服务器

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
