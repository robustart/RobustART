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
#send email
import smtplib
from email.mime.text import MIMEText
from email.header import Header

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sqlalchemy.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Item(db.Model):
    __tablename__ = 'leaderboard'
    # 'Family', 'Architecture', 'Weight', 'Params(M)', 'Conv Params(M)', 'Flops(G)', 'Clean Acc', 'FGSM-(1-ASR)-8/255', 'FGSM-(1-ASR)-2/255', 'FGSM-(1-ASR)-0.5/255', 'PGD-Linf-8/255', 'PGD-Linf-2/255', 'PGD-Linf-0.5/255'
    id = db.Column(db.Integer, primary_key=True)
    Family = db.Column(db.String)
    Architecture = db.Column(db.String)
    Weight = db.Column(db.String)
    Params = db.Column(db.Float)
    Conv_Params = db.Column(db.Float)
    Flops = db.Column(db.Float)
    Clean_Acc = db.Column(db.Float)
    FGSM_8 = db.Column(db.Float)
    FGSM_2 = db.Column(db.Float)
    FGSM_0_5 = db.Column(db.Float)
    PGDLi_8 = db.Column(db.Float)
    PGDLi_2 = db.Column(db.Float)
    PGDLi_0_5 = db.Column(db.Float)
    AutoAttackLi_8 = db.Column(db.Float)
    AutoAttackLi_2 = db.Column(db.Float)
    AutoAttackLi_0_5 = db.Column(db.Float)
    MIMLi_8 = db.Column(db.Float)
    MIMLi_2 = db.Column(db.Float)
    MIMLi_0_5 = db.Column(db.Float)
    PGDL2_8 = db.Column(db.Float)
    PGDL2_2 = db.Column(db.Float)
    PGDL2_0_5 = db.Column(db.Float)
    DDNL2_8 = db.Column(db.Float)
    DDNL2_2 = db.Column(db.Float)
    DDNL2_0_5 = db.Column(db.Float)
    PGDL1_8 = db.Column(db.Float)
    PGDL1_2 = db.Column(db.Float)
    PGDL1_0_5 = db.Column(db.Float)
    CWL2_8 = db.Column(db.Float)
    CWL2_2 = db.Column(db.Float)
    CWL2_0_5 = db.Column(db.Float)
    ImageNet_A_acu = db.Column(db.Float)
    ImageNet_A_rms = db.Column(db.Float)
    ImageNet_A_aupra = db.Column(db.Float)
    ImageNet_O_fpr95 = db.Column(db.Float)
    ImageNet_O_auroc = db.Column(db.Float)
    ImageNet_O_aupr = db.Column(db.Float)
    ImageNet_P_nmfp = db.Column(db.Float)
    ImageNet_C_mce = db.Column(db.Float)
    ImageNet_S_resize_pbi = db.Column(db.Float)
    ImageNet_S_resize_pna = db.Column(db.Float)
    ImageNet_S_resize_pbo = db.Column(db.Float)
    ImageNet_S_resize_pha = db.Column(db.Float)
    ImageNet_S_resize_pcu = db.Column(db.Float)
    ImageNet_S_resize_pla = db.Column(db.Float)
    ImageNet_S_resize_one = db.Column(db.Float)
    ImageNet_S_resize_obi = db.Column(db.Float)
    ImageNet_S_resize_oar = db.Column(db.Float)
    ImageNet_S_resize_ocu = db.Column(db.Float)
    ImageNet_S_resize_ola = db.Column(db.Float)
    ImageNet_S_decoder_p = db.Column(db.Float)
    ImageNet_S_decoder_o = db.Column(db.Float)
    ImageNet_S_decoder_f = db.Column(db.Float)
    ImageNet_S_nstd = db.Column(db.Float)

    def to_dict(self, keys=None):
        if keys:
            return { key: getattr(self, key) for key in keys }
        else:
            return {
                'Architecture': self.Architecture,
                'Weight': self.Weight,
                'Params': self.Params,
                'Conv_Params': self.Conv_Params,
                'Flops': self.Flops,
                'Clean_Acc': self.Clean_Acc,
                'FGSM_8': self.FGSM_8,
                'FGSM_2': self.FGSM_2,
                'FGSM_0_5': self.FGSM_0_5,
                'ImageNet_A_acu': self.ImageNet_A_acu,
                'ImageNet_O_aupr': self.ImageNet_O_aupr,
                'ImageNet_P_nmfp': self.ImageNet_P_nmfp,
                'ImageNet_C_mce': self.ImageNet_C_mce,
                'ImageNet_S_nstd': self.ImageNet_S_nstd
            }


with app.app_context():
    db.create_all()

DEFAULT_KEYS = ['Architecture', 'Weight', 'Params', 'Conv_Params', 'Flops', 'Clean_Acc']
COMMOM_KEYS = ['FGSM_8', 'ImageNet_A_acu', 'ImageNet_O_aupr', 'ImageNet_P_nmfp', 'ImageNet_C_mce', 'ImageNet_S_nstd']
FGSM_NOISE = ['FGSM_8', 'FGSM_2', 'FGSM_0_5']

@app.route('/api/data')
def data():
    query = Item.query

    # search filter
    search = request.args.get('search[value]')
    if search:
        query = query.filter(db.or_(
            Item.Architecture.like(f'%{search}%'),
            Item.Email.like(f'%{search}%')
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
        if col_name not in ['Architecture', 'Weight', 'Params']:
            col_name = 'Architecture'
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
    #print(len([item.to_dict() for item in query]))
    #print(Item.query.count())
    #print([item.to_dict() for item in query][0])
    # response

    data = [item.to_dict() for item in query]
    for idx in range(len(data)):
        for key,item in data[idx].items():
            #print(type(item))
            if type(item) is float:
                item = round(item, 3)
                data[idx][key] = item
    #for idx in range(len(data)):
    #    for key in list(data[idx].keys()):
    #        data[idx][key+'aa'] = data[idx].pop(key)
    #print(data)

    return {
        'data': data,
        'recordsFiltered': total_filtered,
        'recordsTotal': Item.query.count(),
        'draw': request.args.get('draw', type=int),
    }

@app.route('/api/select_data', methods=['POST'])
def select_data():
    query = Item.query

    # search filter
    print(request.json)
    search = request.args.get('search[value]')
    if search:
        query = query.filter(db.or_(
            Item.Architecture.like(f'%{search}%'),
            Item.Weight.like(f'%{search}%')
        ))

    if request.json['arch']:

        condition = [Item.Architecture.like(f'{content}') for content in request.json['arch'] ]
        query = query.filter(db.or_(
            *condition
        ))

    if request.json['weight']:
        condition = [Item.Weight.like(f'%{content}%') for content in request.json['weight'] ]
        query = query.filter(db.or_(
            *condition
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
        if col_name not in ['Architecture', 'Weight', 'Params']:
            col_name = 'Architecture'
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
    if request.json['noise']:
        from sqlalchemy.inspection import inspect
        col_names = [ col.name for col in inspect(Item).columns ]
        showing_names = []
        for col_name in col_names:
            for noise in request.json['noise']:
                if col_name.startswith(noise):
                    showing_names.append(col_name)
        keys = DEFAULT_KEYS + showing_names
    else:
        keys = DEFAULT_KEYS + COMMOM_KEYS

    # response

    data = [item.to_dict(keys=keys) for item in query]
    for idx in range(len(data)):
        for key,item in data[idx].items():
            #print(type(item))
            if type(item) is float:
                item = round(item, 3)
                data[idx][key] = item
    print(data)
    return {
        'data': data,
        'recordsFiltered': total_filtered,
        'recordsTotal': Item.query.count(),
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
    return jsonify({'error':info})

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

@app.route('/api/sendmail', methods=['POST'])
def send_mail():
    data = request.json
    name = data['name']
    namemail = data['sender']
    subject = data['subject']
    message = data['message']
    sender = "robustart@yeah.net"
    #print(sender)


    # receivers = 'robustart.contact@gmail.com'  # TBD

    receivers = 'robustart@yeah.net'
    # 三个参数：第一个为文本内容，第二个 plain 设置文本格式，第三个 utf-8 设置编码
    info = MIMEText(message, "plain", "utf-8")
    info['From'] = sender
    info['To'] =  receivers
    info['Subject'] = subject + "from " + name + " : " + namemail

    username = 'robustart@yeah.net'
    password = 'UBFCABNJJNLKRZWI' #授权码
    #print(info)
    try:
        smtpObj = smtplib.SMTP_SSL('smtp.yeah.net')
        print("1")
        smtpObj.login(username, password)
        print("2")
        smtpObj.sendmail(sender, receivers, info.as_string())
        print("send successfully.")
        return success("Send email successfully!")
    except smtplib.SMTPException:
        print("Error: can not sent")
        return error("Sorry, something wrong, can not send!")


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
@app.route('/results1')
def results_dataset0():
    return render_template('server_table1.html')
# results page已有结果分数据集
@app.route('/results2')
def results_dataset1():
    return render_template('server_table2.html')

@app.route('/elements')
def elements():
    return render_template('elements.html')

############api 页面#################
@app.route('/api')
def api_start():
    return render_template('apitemp/index.html')
@app.route('/api/main')
def api_main():
    return render_template('apitemp/RobustART.html')
@app.route('/api/metrics')
def api_metric():
    return render_template('apitemp/RobustART.metrics.html')
@app.route('/api/model')
def api_model():
    return render_template('apitemp/RobustART.model.html')
@app.route('/api/noise')
def api_noise():
    return render_template('apitemp/RobustART.noise.html')
@app.route('/api/noise/add')
def api_noise_add():
    return render_template('apitemp/RobustART.noise.add_noise.html')
@app.route('/api/noise/utils')
def api_noise_utils():
    return render_template('apitemp/RobustART.noise.utils.html')
@app.route('/api/noise/utils_adv')
def api_noise_utils_adv():
    return render_template('apitemp/RobustART.noise.utils.adv.html')
@app.route('/api/noise/utils_imagenetc')
def api_noise_utils_imagenetc():
    return render_template('apitemp/RobustART.noise.utils.imagenet_c.html')
@app.route('/api/train')
def api_train():
    return render_template('apitemp/RobustART.train.html')
@app.route('/api/modules')
def api_modules():
    return render_template('apitemp/modules.html')
@app.route('/api/genindex')
def api_genindex():
    return render_template('apitemp/genindex.html')
@app.route('/api/modindex')
def api_modindex():
    return render_template('apitemp/py-modindex.html')
@app.route('/api/install_index')
def api_insindex():
    return render_template('apitemp/install_index.html')
@app.route('/api/start_index')
def api_startindex():
    return render_template('apitemp/start_index.html')
@app.route('/api/search')
def api_search():
    return render_template('apitemp/search.html')
# ----------------启动服务器----------------------
if __name__ == '__main__':
    app.run(debug=True)  # 开启debug模式后修改文件内容能够自动重启服务器

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
