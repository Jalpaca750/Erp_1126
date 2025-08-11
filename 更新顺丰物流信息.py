import os
import getpass

import pymysql


import pandas as pd

import pandas as pd
from sqlalchemy import create_engine,text
sf_no_path = f'C:\\Users\\adlsc\\Desktop\\2.20-3.6，绿洲单号 (1).xlsx'
# 步骤1：读取Excel文件
df = pd.read_excel(sf_no_path, usecols=['客户订单号', '运单号'])
df = df.rename(columns={'客户订单号':'order_no','运单号':'tracking_number'})

# 步骤2：连接MySQL数据库
from sqlalchemy import create_engine, text

# 创建引擎
engine = create_engine('mysql+pymysql://fuli:X9yV7!kSqwyTeHso@39.99.217.158/fuli')

# 建立数据库连接
conn = engine.connect()

# 定义 SQL 语句
sql_statement = text('''
    CREATE TEMPORARY TABLE IF NOT EXISTS temp_sales_order (
        order_no VARCHAR(255),
        tracking_number VARCHAR(255)
    )
''')
# 执行 SQL 语句
conn.execute(sql_statement)
# 步骤4：导入数据到临时表
df.to_sql('temp_sales_order', con=engine, if_exists='replace', index=False)
# 步骤5：更新目标表
sql_update = text('''
    UPDATE sales_order  
    JOIN temp_sales_order  ON sales_order.order_no = temp_sales_order.order_no
    SET sales_order.tracking_number = temp_sales_order.tracking_number,sales_order.state = 3
''')
with engine.connect() as conn:
    conn.execute(sql_update)
    conn.commit()
