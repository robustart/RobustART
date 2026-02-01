#!/usr/bin/env python3
"""
导出数据库数据为 JSON 文件，用于 GitHub Pages 静态网站
"""
import json
import sqlite3
from pathlib import Path

def export_data_to_json():
    """从 SQLite 数据库导出所有数据为 JSON"""
    # 连接数据库
    db_path = 'sqlalchemy.db'
    if not Path(db_path).exists():
        print(f"数据库文件 {db_path} 不存在")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 获取所有数据
    cursor.execute("SELECT * FROM leaderboard")
    columns = [description[0] for description in cursor.description]
    rows = cursor.fetchall()
    
    # 转换为字典列表
    data = []
    for row in rows:
        row_dict = {}
        for i, col in enumerate(columns):
            value = row[i]
            # 处理 float 类型，保留3位小数
            if isinstance(value, float):
                value = round(value, 3)
            row_dict[col] = value
        data.append(row_dict)
    
    # 保存为 JSON
    output_path = Path('docs/data.json')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"已导出 {len(data)} 条记录到 {output_path}")
    
    # 也创建一个包含所有可能字段的完整数据文件
    # 用于前端筛选
    conn.close()
    return data

if __name__ == '__main__':
    export_data_to_json()

