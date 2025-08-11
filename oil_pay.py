import calendar
import os
import time

import pymssql
import pandas as pd

from datetime import datetime
from decimal import Decimal
import getpass
def sql_connect(sql):
    print('连接到mysql服务器...')
    db = pymssql.connect(host='219.159.91.50', port=3143, user='sa', password='2021!QAZ2wsx#EDC', database='F10BMS',
                         charset='GBK')
    print('连接上了!')
    cursor = db.cursor()
    cursor.execute(sql)
    result = cursor.fetchall()
    # 关闭游标
    cursor.close()
    db.close()
    return result

if __name__ == '__main__':
    s1= r"SELECT * from F10BMS23.dbo.Oil_Pay"
    r1 = sql_connect(s1)
    s2 =r"SELECT * from F10BMS.dbo.Oil_Pay "
    r2 = sql_connect(s2)
    r = r1.copy()
    r.extend(r2)
    data = pd.DataFrame(r,columns=['出库单号','出库日期','送货地址','收货人','收货电话','商品编码','商品名称','单位','销售数量','销售单价','销售金额'])
    data['收货人'] = data['收货人'].replace('朱工', '祝小云')
    grouped = data.groupby('收货人')
    folder_path = 'C:\\Users\\Administrator\\Desktop\\'
    for filename in os.listdir(folder_path):
        if filename.startswith('截止') and filename.endswith('（按人分表）.xlsx'):
            file_path = os.path.join(folder_path, filename)
            try:
                os.remove(file_path)
                print(f"已删除文件: {file_path}")
            except OSError as e:
                print(f"删除文件时出错: {file_path} - {e}")
    with pd.ExcelWriter('C:\\Users\\Administrator\\Desktop\\截止{}-石油六公司全明细（按人分表）.xlsx'.format(time.strftime("%Y-%m-%d",time.localtime())),engine='xlsxwriter') as writer:
        # 遍历每个分组，并将其写入不同的 sheet
        for name, group in grouped:
            group['销售数量'] = pd.to_numeric(group['销售数量'], errors='coerce')
            group['销售单价'] = pd.to_numeric(group['销售单价'], errors='coerce')
            group['销售金额'] = pd.to_numeric(group['销售金额'], errors='coerce')
            '''
            group['销售数量'] = group['销售数量'].apply(lambda x: '{:.2f}'.format(x))
            group['销售单价'] = group['销售单价'].apply(lambda x: '{:.2f}'.format(x))
            group['销售金额'] = group['销售金额'].apply(lambda x: '{:.2f}'.format(x))
            '''
            group.to_excel(writer, sheet_name=name,index=False)
