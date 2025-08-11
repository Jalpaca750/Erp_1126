import pymssql
import calendar
import decimal
import os
import time
import pandas as pd
from datetime import datetime, date, timedelta
import getpass
from _decimal import ROUND_HALF_UP, getcontext
import logging
import numpy as np
from decimal import Decimal, getcontext
# 账龄区间
AGE_RANGES = [
    (lambda x: x <= 0, '账期内'),
    (lambda x: 0 < x < 31, '0-30天'),
    (lambda x: 31 <= x <= 60, '31-60天'),
    (lambda x: 61 <= x <= 90, '61-90天'),
    (lambda x: 91 <= x <= 120, '91-120天'),
    (lambda x: 121 <= x <= 180, '121-180天'),
    (lambda x: 181 <= x <= 360, '181-360天'),
    (lambda x: x >= 361, '361天以上')
]
def c_date(days):
    """根据超期天数判断账龄"""
    for condition, age_group in AGE_RANGES:
        if condition(days):
            return age_group
    return '未知'

# 模拟数据
sales_path = 'C:\\Users\\Administrator\\Desktop\\销售明细2025-06-20.xlsx'
pay_path = 'C:\\Users\\Administrator\\Desktop\\6月回款.xlsx'
def generate_ar_summary(sales, payment):
    """生成应收汇总表"""
    # 读取Excel文件
    data_sales = sales
    data_pay = payment
    cloumns = ['出库单号','应收金额','客户名称','出库日期','销售员','账期','应收款日期','超期天数','账龄']
    data = pd.DataFrame(columns=cloumns)
    # 按出库单号汇总销售金额，并保留其他关键信息
    grouped_data_sales = data_sales.groupby('出库单号').agg({
        '金额': 'sum',                  # 汇总每个出库单的金额
        '客户名称': 'first',            # 保留第一个客户名称（假设同一出库单客户相同）
        '创建日期': 'first',            # 保留第一个出库日期
        '销售员': 'first',              # 保留第一个销售员
        '账期': 'first'                 # 保留第一个账期
    }).reset_index()
    grouped_data_pay = data_pay.groupby('StockNo').agg({
        '实际回款金额':'sum',                  # 汇总每个出库单的金额
    }).reset_index()
    data = grouped_data_sales[~grouped_data_sales['出库单号'].str.contains('LS', na=False)]
    # 将创建日期转换为当月最后一天（保持date类型）
    data['创建日期_new'] = pd.to_datetime(data['创建日期']).apply(lambda x: x + pd.tseries.offsets.MonthEnd(0)).dt.date
    data['创建日期_new'] = pd.to_datetime(data['创建日期_new'])
    data['应收日期'] = (data['创建日期_new'] + pd.to_timedelta(data['账期'], unit='D')).dt.date
    del data['创建日期_new']
    # 计算超期天数（当前日期 - 应收日期）
    today = date.today()  # 获取当前日期（年月日）
    data['超期天数'] = (pd.to_datetime(today) - pd.to_datetime(data['应收日期'])).dt.days
    # 计算账龄
    data['账龄'] = data['超期天数'].apply(c_date)
    # 合并销售数据与回款数据（按出库单号关联）
    # 假设回款数据的“StockNo”对应销售数据的“出库单号”，若列名不同需修改
    data_merged = pd.merge(
        data,
        grouped_data_pay,
        left_on='出库单号',  # 销售数据的单号列
        right_on='StockNo',  # 回款数据的单号列
        how='left'          # 保留所有销售数据，未回款的填充为0
    )
    # 计算应收金额（销售金额 - 实际回款金额，未回款的按0计算）
    data_merged['实际回款金额'] = data_merged['实际回款金额'].fillna(0)  # 填充未回款的记录
    data_merged['金额'].apply(convert_to_decimal)
    data_merged['应收金额'] =  (data_merged['金额'] - data_merged['实际回款金额']).apply(lambda x: f"{x:.2f}")
    del data_merged['实际回款金额']
    # 删除应收金额为0的行
    data_final = data_merged[data_merged['应收金额'] != 0].copy()
    # 可选：删除中间列（如不需要保留StockNo、原始金额列）
    data_final = data_final.drop(columns=['StockNo', '金额'], errors='ignore')
    return data_final