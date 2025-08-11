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
    db = pymssql.connect(host='111.59.117.249', port=3143, user='sa', password='2021!QAZ2wsx#EDC', database='F10BMS',
                         charset='GBK')
    print('连接上了!')
    cursor = db.cursor()
    cursor.execute(sql)
    result = cursor.fetchall()
    # 关闭游标
    cursor.close()
    db.close()
    return result
import pandas as pd
import xlsxwriter
import os


import pandas as pd
import xlsxwriter
import os


import pandas as pd
import xlsxwriter
import os


def split_data_by_category_and_date(data):
    # 确保出库日期列是日期类型
    data['出库日期'] = pd.to_datetime(data['出库日期'])
    # 提取年月信息
    data['年月'] = data['出库日期'].dt.strftime('%Y-%m')
    # 定义分类规则
    target_categories = ['版纸', '打印/复印配件', '兼容粉盒', '兼容鼓/粉组件', '兼容鼓架', '兼容墨水', '兼容碳粉/粉筒', '兼容硒鼓', '油墨', '原装粉盒', '原装墨盒', '原装硒鼓','维修OA']
    # 按照分类规则拆分数据
    data_target = data[data['三级分类'].isin(target_categories)]
    data_others = data[~data['三级分类'].isin(target_categories)]
    # 为目标分类按年月分组并计算销售总金额
    target_grouped = data_target.groupby('年月').agg(销售总金额=('销售金额','sum')).reset_index()
    # 为其他分类按年月分组并计算销售总金额
    others_grouped = data_others.groupby('年月').agg(销售总金额=('销售金额','sum')).reset_index()
    # 获取桌面路径
    desktop_path = os.path.join(os.path.expanduser("~"), 'Desktop')
    # 构建完整的文件路径
    file_path = os.path.join(desktop_path, '逸夫小学采购按月分表.xlsx')
    # 检查文件是否存在，如果存在则删除
    if os.path.exists(file_path):
        os.remove(file_path)
    # 创建一个 Excel 工作簿
    writer = pd.ExcelWriter(file_path, engine='xlsxwriter')
    # 写入目标分类的明细数据
    data_target.to_excel(writer, sheet_name='逸夫小学销售对账表-OA耗材明细', index=False)
    # 获取目标分类的工作表
    target_detail_sheet = writer.sheets['逸夫小学销售对账表-OA耗材明细']
    # 将销售数量、销售单价、销售金额列设置为数字格式
    format_num = writer.book.add_format({'num_format': '#,##0.00'})
    target_detail_sheet.set_column('L:N', None, format_num)
    # 写入目标分类的汇总数据
    target_grouped.to_excel(writer, sheet_name='逸夫小学销售对账表-OA耗材汇总', index=False)
    target_summary_sheet = writer.sheets['逸夫小学销售对账表-OA耗材汇总']
    target_summary_sheet.set_column('B:B', None, format_num)  # 假设销售总金额在 B 列
    # 写入其他分类的明细数据
    data_others.to_excel(writer, sheet_name='逸夫小学销售对账表-办公用品明细', index=False)
    others_detail_sheet = writer.sheets['逸夫小学销售对账表-办公用品明细']
    others_detail_sheet.set_column('L:N', None, format_num)
    # 写入其他分类的汇总数据
    others_grouped.to_excel(writer, sheet_name='逸夫小学销售对账表-办公用品汇总', index=False)
    others_summary_sheet = writer.sheets['逸夫小学销售对账表-办公用品汇总']
    others_summary_sheet.set_column('B:B', None, format_num)
    # 保存工作簿
    writer.save()

if __name__ == '__main__':
    s2 = r"SELECT * from F10BMS.dbo.Yf_pay "
    r2 = sql_connect(s2)
    data = pd.DataFrame(r2, columns=['出库单号', '出库日期', '送货地址', '收货人', '收货电话', '一级分类', '二级分类',
                                     '三级分类', '商品编码', '商品名称',
                                     '单位', '销售数量', '销售单价', '销售金额'])
    split_data_by_category_and_date(data)

