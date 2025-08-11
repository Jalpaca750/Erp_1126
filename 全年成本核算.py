import calendar
import decimal
import locale
import os
import re
import time
import matplotlib.pyplot as plt
import pymssql
import pandas as pd
from datetime import datetime,date,timedelta
from decimal import Decimal
import getpass
from _decimal import ROUND_HALF_UP
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import pyodbc


def sql_connect(sql):
    db = pymssql.connect(host='111.59.117.249', port=3143, user='sa', password='2021!QAZ2wsx#EDC', database='F10BMS',
                         charset='GBK')
    cursor = db.cursor()
    cursor.execute(sql)
    result = cursor.fetchall()
    cursor.close()
    db.close()
    return result


def purchase_orders(): #取出2024年全年的采购数据
    pms_order_select = 'SELECT StockNo,ItemNo,ItemName,CreateDate,SQty,Price,TaxFlag FROM F10BMS.dbo.PMS_StockDtl_V WHERE CreateDate between \'2024-01-01\' AND \'2024-12-31\' AND BillSts >= 20 '
    pms_order_result = sql_connect(pms_order_select)
    pms_order_df = pd.DataFrame(pms_order_result, columns=['StockNo','ItemNo', 'ItemName', 'CreateDate', 'SQty', 'Price', 'TaxFlag'])
    # 确保 CreateDate 列是 datetime 类型
    pms_order_df['CreateDate'] = pd.to_datetime(pms_order_df['CreateDate'])
    # 添加 period 列，将 CreateDate 转换为年月格式
    pms_order_df['Period'] = pms_order_df['CreateDate'].apply(lambda x: x.strftime('%Y%m'))
    return pms_order_df

def Cst_Price():
    sql = 'SELECT ItemNo,itemName,Period,MsQty,MePrice from F10BMS.dbo.Cst_Price_V '
    result = sql_connect(sql)
    df = pd.DataFrame(result, columns=['ItemNo', 'itemName', 'Period', 'MsQty','MePrice'])
    return df

if __name__ == "__main__":
    result = purchase_orders()
    #先计算单个商品的采购总金额
    result['TotalAmount'] = result['SQty'] * result['Price']
    # 按商品编码和年月进行分组，并计算每个组的总金额
    grouped = result.groupby(['ItemNo', 'Period'])['TotalAmount'].sum()
    # 用总金额除以总数量，得到每个商品的平均价格，如果遇到总数量为0的情况，用0填充
    average_price = grouped / result.groupby(['ItemNo', 'Period'])['SQty'].sum().replace(0, 1)
    # 重置索引，以便后续操作
    average_price = average_price.reset_index()
    # 按照Period分组，回填算出的商品平均单价
    result = result.merge(average_price.rename(columns={0: 'MePrice'}), on=['ItemNo', 'Period'])
    # 确保结果按照 ItemNo 和 Period 索引保留唯一值
    result_only = result.drop_duplicates(subset=['ItemNo', 'Period'])
    result_only.set_index(['ItemNo', 'Period'], inplace=True)

    cst_price_df = Cst_Price()
    # 将 ItemNo 和 Period 设为索引
    cst_price_df.set_index(['ItemNo', 'Period'], inplace=True)
    # 在 cst_price_df 中查找 MePrice 并更新
    cst_price_df['MePrice'] = result_only['MePrice'].combine_first(cst_price_df['MePrice'])
    # 重置索引，恢复原始状态
    cst_price_df.reset_index(inplace=True)
    result_only.reset_index(inplace=True)
    sql_salesdtl = 'SELECT * FROM F10BMS.dbo.J_Sales_Report WHERE CreateDate between \'2024-01-01\' AND \'2024-12-31\''
    result_salesdtl = sql_connect(sql_salesdtl)
    salesdtl_df = pd.DataFrame(result_salesdtl, columns=['StockNo','CreateDate','CustName','Company','Department','Group','Sales','一级分类','二级分类','三级分类','ItemID','ItemNo','ItemName','SQty','Price','Amt','MEPrice','仓库'])
    del salesdtl_df['仓库']
    # 确保 CreateDate 列是 datetime 类型
    salesdtl_df['CreateDate'] = pd.to_datetime(salesdtl_df['CreateDate'])
    # 添加 period 列，将 CreateDate 转换为年月格式
    salesdtl_df['Period'] = salesdtl_df['CreateDate'].apply(lambda x: x.strftime('%Y%m'))
    # 将 ItemNo 和 Period 设为索引
    cst_price_df.set_index(['ItemNo', 'Period'], inplace=True)
    salesdtl_df.set_index(['ItemNo', 'Period'], inplace=True)

    # 使用 update 方法更新 MEPrice 列，不删除重复项
    salesdtl_df['MEPrice'] = cst_price_df['MePrice']

    # 重置索引，恢复原始状态
    salesdtl_df.reset_index(inplace=True)