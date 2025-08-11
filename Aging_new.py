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

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
# 数据库连接配置
DB_CONFIG = {
    'host': '219.159.91.50',
    'port': 3143,
    'user': 'sa',
    'password': '2021!QAZ2wsx#EDC',
    'database': 'F10BMS',
    'charset': 'GBK'
}
# 平台列表
PLATFORM_LIST = [
    "OS3", "OJ3", "LZ2", "ON5", "XNY5", "OZ5", "QXJD", "DJ10得力建行", "DJ6", "HK8", "DJ5", "DJ10", "OG2",
    "OT2.5", "QX2", "DZ5", "OSL5.5", "ODN7.5", "OT5", "GD8", "OXJ5", "ZHY3", "OYS5", "QXNW7", "LZJD6",
    "OND7", "OZG2", "CGJ5", "CGJ4", "QXZDK7", "DLJC5", "CGKLP8", "NSD8", "DLXYK4", "DLLG5", "QXJW5", "YZH5",
    "OZCX4", "QXPF5", "CGKLPDT8", "GRJD", "OZ3", "DLDT10", "OZJ3", "OCX5", "DLJC6"
]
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
# 连接池管理
class DBConnection:
    def __init__(self, config):
        self.config = config
        self.connection = None

    def connect(self):
        if not self.connection:
            try:
                self.connection = pymssql.connect(**self.config)
                logger.info("数据库连接成功")
            except Exception as e:
                logger.error(f"数据库连接失败: {str(e)}")
                raise
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.info("数据库连接已关闭")
# 数据库连接实例
db_conn = DBConnection(DB_CONFIG)
def format_decimal(value):
    """格式化Decimal类型，保留6位小数"""
    if isinstance(value, Decimal):
        return value.quantize(Decimal('0.000000'), rounding=ROUND_HALF_UP)
    return value
def safe_to_decimal(value):
    """安全地将值转换为Decimal类型，处理无效值"""
    try:
        if value is None or pd.isna(value):
            return Decimal('0.00')
        # 移除可能的货币符号和千位分隔符
        clean_value = str(value).replace('¥', '').replace(',', '')
        return Decimal(clean_value)
    except (ValueError, TypeError, decimal.InvalidOperation) as e:
        logger.warning(f"无法将 '{value}' 转换为Decimal: {str(e)}")
        return Decimal('0.00')
def safe_to_date(value):
    """安全地将值转换为日期类型，处理无效值"""
    try:
        if value is None or pd.isna(value):
            return None
        if isinstance(value, str):
            # 尝试常见的日期格式
            for fmt in ('%Y-%m-%d', '%Y/%m/%d', '%Y%m%d'):
                try:
                    return datetime.strptime(value, fmt).date()
                except ValueError:
                    continue
            # 如果所有格式都失败，尝试pandas的自动解析
            return pd.to_datetime(value).date()
        elif isinstance(value, datetime):
            return value.date()
        elif isinstance(value, date):
            return value
        return None
    except Exception as e:
        logger.warning(f"无法将 '{value}' 转换为日期: {str(e)}")
        return None
def sql_connect(sql, is_query=True, connection=None):
    """执行SQL查询或更新操作"""
    start_time = time.time()
    logger.info(f"执行SQL: {sql[:100]}..." if len(sql) > 100 else sql)
    # 使用提供的连接或创建新连接
    conn = connection if connection else db_conn.connect()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        if is_query:
            result = cursor.fetchall()
            cursor.close()
            logger.info(f"查询完成，耗时: {time.time() - start_time:.2f}秒")
            return result
        else:
            conn.commit()  # 提交事务
            cursor.close()
            logger.info(f"更新完成，耗时: {time.time() - start_time:.2f}秒")
            return None
    except Exception as e:
        logger.error(f"SQL执行错误: {str(e)}")
        if not connection:  # 如果是独立连接，发生错误时关闭
            db_conn.close()
        raise
    finally:
        if not connection:  # 如果是独立连接，执行完后关闭
            db_conn.close()
def process_plantform_name(cust_name):
    """处理客户名称中的平台标识"""
    if not isinstance(cust_name, str):
        return cust_name
    for platform in PLATFORM_LIST:
        if platform in cust_name:
            return cust_name.replace(platform, "平台")
    return cust_name
def process_sales_old_account_data(data, date_col_idx, start_date, stock_no_idx, invoice_no_idx=None):
    """
    专门处理销售数据中的老账套数据，替换单号前缀

    与回款数据处理不同，销售数据处理仅调整符合日期范围的记录，
    不执行基于收款单号的发票号统一调整（因为销售表通常不包含收款单号）
    """
    end_date = datetime(2024,1,18)

    # 将数据转换为DataFrame便于处理
    columns = ['出库单号ID', '出库单号', '创建日期', '行业', '客户名称', '公司', '部门', '小组', '销售员', '一级分类',
               '二级分类',
               '三级分类',
               '商品ID', '商品编码', '商品名称', '数量', '单价', '金额', '成本单价', '发货仓库', '账期']
    df = pd.DataFrame(data, columns=columns)

    # 转换日期列
    df['创建日期'] = pd.to_datetime(df['创建日期'], errors='coerce')

    # 标记需要调整的记录（符合日期范围）
    mask = (df['创建日期'] >= start_date) & (df['创建日期'] <= end_date)

    # 调整出库单号
    if stock_no_idx is not None:
        df.loc[mask, '出库单号'] = df.loc[mask, '出库单号'].apply(
            lambda x: x.replace('XT', 'BT') if 'XT' in str(x) else x
        )
    '''
    # 调整发票单号（仅调整符合日期范围的记录）
    if invoice_no_idx is not None:
        df.loc[mask & df['销售发票单号'].str.contains('XF', na=False), '销售发票单号'] = df.loc[
            mask & df['销售发票单号'].str.contains('XF', na=False), '销售发票单号'
        ].apply(lambda x: x.replace('XF', 'BF'))
    '''

    # 转回元组列表返回
    return [tuple(row) for row in df.values]
def process_old_account_data(data, date_col_idx, start_date, stock_no_idx,
                             invoice_no_idx=None, pay_no_idx=None,
                             modify_invoice=True, modify_payment=True,
                             check_out_date=True,  # 是否检查出库日期
                             check_invoice_date=True,  # 是否检查发票日期
                             check_payment_date=True,  # 是否检查收款日期
                             independent_modify=True  # 独立修改标志
                             ):
    """
    处理老账套数据，支持完全独立判断与修改各单据类型
    """
    end_date = datetime(2024,1,18)

    # 将数据转换为DataFrame便于处理
    columns = ['销售出库单号', '销售发票单号', '销售收款单号', '销售金额', '发票金额', '收款金额', '销售成本',
               '销售毛利', '出库日期', '收款日期', '回款周期', '超期天数', '客户名称', '业务员名称', '免收金额']
    df = pd.DataFrame(data, columns=columns)

    # 转换日期列
    df['出库日期'] = pd.to_datetime(df['出库日期'], errors='coerce')
    df['收款日期'] = pd.to_datetime(df['收款日期'], errors='coerce')

    # 从发票单号提取日期信息
    if check_invoice_date and invoice_no_idx is not None:
        def extract_invoice_date(invoice_no):
            if not isinstance(invoice_no, str) or len(invoice_no) < 12 or 'XF' not in invoice_no:
                return pd.NaT
            date_str = invoice_no[invoice_no.index('XF') + 2: invoice_no.index('XF') + 8]
            try:
                # 解析YYMMDD格式的日期
                year = int(date_str[:2]) + 2000  # 假设年份是2000+
                month = int(date_str[2:4])
                day = int(date_str[4:6])
                return datetime(year, month, day)
            except:
                return pd.NaT

        df['发票日期'] = df['销售发票单号'].apply(extract_invoice_date)
    else:
        df['发票日期'] = pd.NaT

    # 独立判断每个日期条件
    mask_out = pd.Series([False] * len(df))
    mask_invoice = pd.Series([False] * len(df))
    mask_payment = pd.Series([False] * len(df))

    if check_out_date:
        mask_out = (df['出库日期'] >= start_date) & (df['出库日期'] <= end_date)

    if check_invoice_date and invoice_no_idx is not None:
        mask_invoice = (df['发票日期'] >= start_date) & (df['发票日期'] <= end_date)

    if check_payment_date:
        mask_payment = (df['收款日期'] >= start_date) & (df['收款日期'] <= end_date)

    # 定义通用的单号替换函数
    def replace_prefix(series, old_prefix, new_prefix):
        return series.apply(
            lambda x: x.replace(old_prefix, new_prefix) if isinstance(x, str) and old_prefix in x else x)

    # 调整出库单号（仅当出库日期在范围内时）
    if stock_no_idx is not None and check_out_date:
        df.loc[mask_out, '销售出库单号'] = replace_prefix(df.loc[mask_out, '销售出库单号'], 'XT', 'BT')

    # 调整发票单号（仅当发票日期在范围内时）
    if invoice_no_idx is not None and modify_invoice and check_invoice_date:
        # 先调整符合日期范围的记录
        mask_xf = mask_invoice & df['销售发票单号'].str.contains('XF', na=False)
        df.loc[mask_xf, '销售发票单号'] = replace_prefix(df.loc[mask_xf, '销售发票单号'], 'XF', 'BF')

        # 关联调整（可选）
        if pay_no_idx is not None and not independent_modify:
            # 创建收款单号到调整后发票号的映射
            payment_to_invoice = df.loc[
                mask_invoice & df['销售发票单号'].str.contains('BF', na=False),
                ['销售收款单号', '销售发票单号']
            ].drop_duplicates().set_index('销售收款单号')['销售发票单号'].to_dict()

            # 找出所有需要更新的记录（无论发票日期是否在范围内）
            mask_need_update = (
                    df['销售收款单号'].isin(payment_to_invoice) &
                    df['销售发票单号'].str.contains('XF', na=False)
            )

            # 使用映射批量更新发票号
            df.loc[mask_need_update, '销售发票单号'] = df.loc[mask_need_update, '销售收款单号'].map(payment_to_invoice)

    # 调整收款单号（仅当收款日期在范围内时）
    if pay_no_idx is not None and modify_payment and check_payment_date:
        mask_ar = mask_payment & df['销售收款单号'].str.contains('AR', na=False)
        df.loc[mask_ar, '销售收款单号'] = replace_prefix(df.loc[mask_ar, '销售收款单号'], 'AR', 'BR')
    #删除多余的列
    df = df.drop(columns=['发票日期'])
    # 转回元组列表返回
    return [tuple(row) for row in df.values]

def get_month_range(date):
    """获取指定月份的最后一天"""
    _, last_day = calendar.monthrange(date.year, date.month)
    return date.replace(day=last_day)
def safe_divide(numerator, denominator, default=0):
    """安全除法函数，支持标量和Series类型"""
    try:
        # 处理Series类型
        if isinstance(numerator, pd.Series) or isinstance(denominator, pd.Series):
            # 将Series转换为Decimal类型的Series
            num_series = numerator.apply(lambda x: safe_to_decimal(x))
            den_series = denominator.apply(lambda x: safe_to_decimal(x))

            # 使用向量化操作计算结果
            result = num_series / den_series

            # 处理除零情况
            result = result.fillna(Decimal(default))

            # 确保结果是Decimal类型的Series
            return result.apply(lambda x: x if not pd.isna(x) else Decimal(default))

        # 处理标量类型
        numerator = safe_to_decimal(numerator)
        denominator = safe_to_decimal(denominator)

        if denominator == 0:
            return Decimal(default)

        return numerator / denominator

    except ZeroDivisionError:  # 修正异常类型
        return Decimal(default)
    except Exception as e:
        logger.warning(f"除法操作失败: {str(e)}")
        return Decimal(default)
def c_date(days):
    """根据超期天数判断账龄"""
    for condition, age_group in AGE_RANGES:
        if condition(days):
            return age_group
    return '未知'
def execute_payment_operations(connection=None):
    """执行付款操作"""
    logger.info("开始执行付款操作...")
    start_time = time.time()
    try:
        # 定义要查询和操作的模式列表
        schemas = ['F10BMS23.dbo', 'F10BMS.dbo']
        # 对每个模式执行查询和处理
        for schema in schemas:
            logger.info(f"开始处理模式: {schema}")
            # 查询符合条件的PaymentNo
            query = f"""
            SELECT p.PaymentNo
            FROM {schema}.[SMS_Payment] p
            LEFT JOIN {schema}.[SMS_PaymentEx] e 
              ON p.PaymentNo = e.PaymentNo
            WHERE 
              p.PaymentNo LIKE '%-1%'
              AND e.PaymentNo IS NULL;
            """
            results = sql_connect(query, is_query=True, connection=connection)
            if not results:
                logger.info(f"在模式 {schema} 中未找到符合条件的PaymentNo")
                continue
            # 处理每个查询结果
            for row in results:
                payment_no = row[0]
                # 提取前缀（假设格式为xxx-yyy，前缀为xxx）
                prefix = payment_no.rsplit('-', 1)[0]
                # 只插入到当前查询的模式中
                insert_query = f"""
                INSERT INTO {schema}.[SMS_PaymentEx]
                ([PaymentId],[PaymentNo],[InvoiceId],[StockId],[OrderId],[ARQty],[ARAmt],[ARDiscount],[PaidDate],[CreateTime])
                SELECT 
                    REPLACE(NEWID(),'-','') as PaymentId,
                    '{payment_no}',
                    InvoiceId,
                    StockId,
                    OrderId,
                    0-ARQty,
                    0-ARAmt,
                    ARDiscount,
                    PaidDate,
                    GETDATE() as CreateTime
                FROM {schema}.[SMS_PaymentEx] 
                WHERE PaymentNo LIKE '{prefix}%';
                """
                # 执行插入操作
                sql_connect(insert_query, is_query=False, connection=connection)
                logger.info(f"成功将PaymentNo: {payment_no}插入到模式 {schema}")
    except pymssql.Error as e:
        logger.error(f"数据库操作错误: {str(e)}")
    except Exception as e:
        logger.error(f"发生未知错误: {str(e)}")
    logger.info(f"付款操作完成，耗时: {time.time() - start_time:.2f}秒")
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
    grouped_data_pay = data_pay.groupby('销售出库单号').agg({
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
        right_on='销售出库单号',  # 回款数据的单号列
        how='left'          # 保留所有销售数据，未回款的填充为0
    )
    # 计算应收金额（销售金额 - 实际回款金额，未回款的按0计算）
    # 将实际回款金额列转换为Decimal类型，并填充NaN值
    data_merged['实际回款金额'] = data_merged['实际回款金额'].apply(
        lambda x: Decimal(str(x)) if pd.notna(x) else Decimal('0')
    )
    data_merged['应收金额'] =  (data_merged['金额'] - data_merged['实际回款金额']).apply(lambda x: f"{x:.2f}")
    del data_merged['实际回款金额']
    # 删除应收金额为0的行
    data_final = data_merged[data_merged['应收金额'] != 0].copy()
    # 可选：删除中间列（如不需要保留StockNo、原始金额列）
    data_final = data_final.drop(columns=['销售出库单号', '金额'], errors='ignore')
    return data_final
def generate_age_analysis_table(ar_summary):
    """
    从应收汇总表生成账龄分析表，表头为客户名称、销售员、账期（按组分列）、汇总（按客户）
    """
    if ar_summary.empty:
        return pd.DataFrame(columns=['客户名称', '销售员', '账期内', '0-30天', '31-60天',
                                     '61-90天', '91-120天', '121-180天', '181-360天',
                                     '361天以上', '合计'])

    # 定义账龄分组顺序（与AGE_RANGES一致）
    age_groups = ['账期内', '0-30天', '31-60天', '61-90天', '91-120天',
                  '121-180天', '181-360天', '361天以上']

    # 按客户名称、销售员和账龄分组汇总应收金额
    grouped = ar_summary.groupby(['客户名称', '销售员', '账龄'])['应收金额'].sum().reset_index()

    # 创建透视表，将账龄转换为列
    pivot_table = grouped.pivot_table(
        index=['客户名称', '销售员'],
        columns='账龄',
        values='应收金额',
        fill_value=0
    ).reset_index()

    # 调整列顺序，确保账龄列按指定顺序排列
    pivot_table = pivot_table[['客户名称', '销售员'] + age_groups]

    # 计算每个客户的合计金额
    pivot_table['合计'] = pivot_table[age_groups].sum(axis=1)

    # 格式化金额为两位小数
    for col in age_groups + ['合计']:
        pivot_table[col] = pivot_table[col].apply(
            lambda x: Decimal(x).quantize(Decimal('0.00'))
        )

    return pivot_table
def calculate_value_vectorized(df):
    """
    向量化实现Excel公式计算，使用业务字段名替代列标识
    """
    # 预计算所有需要的聚合值
    # 1. 计算销售收款单号分组的销售金额总和 (对应SUMIF(C:C,C2,D:D))
    sum_sales_by_receipt = df.groupby('销售收款单号')['销售金额'].transform('sum').apply(safe_to_decimal)

    # 2. 计算销售发票单号分组的发票金额总和 (对应SUMIF($B$2:$B$149516,B2,$E$2:$E$149516))
    sum_invoice_by_invoice_no = df.groupby('销售发票单号')['发票金额'].transform('sum').apply(safe_to_decimal)

    # 3. 计算销售收款单号和免收金额同时匹配的计数 (对应COUNTIFS($C$2:$C$149516,C2,$O$2:$O$149516,O2))
    count_receipt_free = df.groupby(['销售收款单号', '免收金额'])['销售收款单号'].transform('count').apply(safe_to_decimal)

    # 4. 计算销售收款单号分组的发票金额总和 (对应SUMIFS($E$2:$E$149516,$C$2:$C$149516,C2))
    sum_invoice_by_receipt = df.groupby('销售收款单号')['发票金额'].transform('sum').apply(safe_to_decimal)

    # 创建结果列
    df['实际回款金额'] = np.nan

    # 条件1: AND(销售金额=发票金额,收款金额=发票金额,SUMIF(销售收款单号,当前销售收款单号,销售金额)=收款金额)
    mask1 = (df['销售金额'] == df['发票金额']) & (df['收款金额'] == df['发票金额']) & (
                sum_sales_by_receipt == df['收款金额'])
    df.loc[mask1, '实际回款金额'] = df['收款金额']

    # 条件2: SUMIF(销售发票单号,当前销售发票单号,发票金额)=收款金额+免收金额
    mask2 = (sum_invoice_by_invoice_no == df['收款金额'] + df['免收金额']) & (~mask1)
    df.loc[mask2, '实际回款金额'] = df['收款金额'] * (df['发票金额'] / df['收款金额']) - (
                df['免收金额'] / count_receipt_free)
    # 条件3: SUMIF(销售发票单号,当前销售发票单号,发票金额)<>(收款金额+免收金额)
    mask3 = (sum_invoice_by_invoice_no != df['收款金额'] + df['免收金额']) & (~mask1) & (~mask2)
    # 条件3安全计算：处理sum_invoice_by_receipt为0的情况
    safe_sum_invoice = sum_invoice_by_receipt.apply(lambda x: safe_to_decimal(x)).replace(0, 0.000001).apply(
        safe_to_decimal)
    df.loc[mask3, '实际回款金额'] = df['收款金额'] * (df['发票金额'] / safe_sum_invoice )
    # 处理除零问题
    df['实际回款金额'] = df['实际回款金额'].fillna(0)
    # 最终处理：保留6位小数并处理可能的NaN
    df['实际回款金额'] = df['实际回款金额'].apply(lambda x: format_decimal(x) if not pd.isna(x) else Decimal('0.000000'))
    # 计算各条件覆盖的行数
    total_rows = len(df)
    mask1_rows = mask1.sum()
    mask2_rows = mask2.sum()
    mask3_rows = mask3.sum()

    logging.info(f"条件1覆盖行数: {mask1_rows} ({mask1_rows / total_rows:.2%})")
    logging.info(f"条件2覆盖行数: {mask2_rows} ({mask2_rows / total_rows:.2%})")
    logging.info(f"条件3覆盖行数: {mask3_rows} ({mask3_rows / total_rows:.2%})")

    return df
def calculate_actual_profit(data):
    """
    正确实现公式：实际回款毛利 = 实际回款金额 × (当前行销售金额 / SUMIFS(销售金额, 销售出库单号, 当前销售出库单号, 销售收款单号, 当前销售收款单号))
    """
    # 检查必要列
    required_columns = ['销售出库单号', '销售收款单号', '销售金额', '实际回款金额']
    for col in required_columns:
        if col not in data.columns:
            raise ValueError(f"缺少必要列: {col}")

    # 数据类型标准化
    numeric_cols = ['销售金额', '实际回款金额','销售毛利']
    for col in numeric_cols:
        data[col] = pd.to_numeric(data[col], errors='coerce').fillna(0)

    # 设置Decimal精度
    getcontext().prec = 6

    # 计算分组销售金额总和（SUMIFS逻辑）
    grouped_sales = data.groupby(['销售出库单号', '销售收款单号'])['销售金额'].transform('sum')

    # 计算实际回款毛利
    data['实际回款毛利'] = data['销售毛利'] * (data['实际回款金额'] / grouped_sales)
    data['实际回款毛利'] = data['实际回款毛利'].apply(lambda x: format_decimal(x) if not pd.isna(x) else Decimal('0.000000'))
    return data
def all_payment(connection=None):
    """获取全部回款数据"""
    logger.info("开始获取回款数据...")
    start_time = time.time()
    # 查询老账套数据
    select_09 =  f"SELECT * FROM F10BMS23.dbo.Sales_Salary_Dtl_100"
    result_09 = sql_connect(select_09, is_query=True, connection=connection)

    # 处理老账套数据
    start_date = datetime.strptime('2023-10-01', '%Y-%m-%d')
    result_09 = process_old_account_data(
        result_09,
        date_col_idx=8,
        start_date=start_date,
        stock_no_idx=0,
        invoice_no_idx=1,
        pay_no_idx=2,
        check_out_date=True,  # 检查出库日期
        check_invoice_date=True,  # 检查发票日期
        check_payment_date=True,  # 检查收款日期
        independent_modify=True  # 完全独立修改
    )

    # 处理客户名称中的平台标识
    for idx, row in enumerate(result_09):
        new_custname = process_plantform_name(row[12])
        if new_custname != row[12]:
            result_09[idx] = row[:12] + (new_custname,) + row[13:]

    # 查询新账套数据
    select_10 = f"SELECT * FROM F10BMS.dbo.Sales_Salary_Dtl_100"
    result_10 = sql_connect(select_10, is_query=True, connection=connection)

    # 合并数据
    r = result_10 + result_09

    # 转换为DataFrame
    columns = ['销售出库单号', '销售发票单号', '销售收款单号', '销售金额', '发票金额', '收款金额', '销售成本',
               '销售毛利', '出库日期', '收款日期', '回款周期', '超期天数', '客户名称', '业务员名称', '免收金额']
    data = pd.DataFrame(r, columns=columns)

    # 转换金额列为Decimal类型
    amount_cols = ['销售金额', '发票金额', '收款金额', '销售成本', '销售毛利', '免收金额']
    for col in amount_cols:
        data[col] = data[col].apply(safe_to_decimal)

    # 计算实际回款金额
    logger.info("计算实际回款金额...")
    calculate_value = calculate_value_vectorized(data)
    #calculate_actual = calculate_actual_profit(calculate_value)
    return calculate_value
def all_sales(connection=None):
    """获取全部销售数据（包含账期列）"""
    logger.info("开始获取销售数据...")
    start_time = time.time()
    # 查询新账套数据（假设J_Sales_Report包含账期列）
    s_10 = r"SELECT * FROM F10BMS.dbo.J_Sales_Report"
    data_10 = sql_connect(s_10, is_query=True, connection=connection)
    # 查询老账套数据
    s_09 = r"SELECT * FROM F10BMS23.dbo.J_Sales_Report"
    data_09 = sql_connect(s_09, is_query=True, connection=connection)
    # 处理老账套数据
    start_date = datetime.strptime('2023-10-01', '%Y-%m-%d')
    data_09 = process_sales_old_account_data(
        data_09, 2, start_date, 1,
        invoice_no_idx=1  # 销售发票单号在第2列（索引1）
    )
    # 处理客户名称中的平台标识
    for idx, row in enumerate(data_09):
        new_custname = process_plantform_name(row[2])
        if new_custname != row[2]:
            data_09[idx] = row[:2] + (new_custname,) + row[3:]
    # 合并数据
    r = data_09 + data_10
    # 转换为DataFrame（新增'账期'列）
    columns = ['出库单号ID', '出库单号', '创建日期', '行业', '客户名称', '公司', '部门', '小组', '销售员', '一级分类',
               '二级分类',
               '三级分类',
               '商品ID', '商品编码', '商品名称', '数量', '单价', '金额', '成本单价', '发货仓库', '账期']
    data = pd.DataFrame(r, columns=columns)
    # 转换金额和数量列为数值类型
    numeric_cols = ['数量', '单价', '金额', '成本单价', '账期']
    for col in numeric_cols:
        data[col] = data[col].apply(safe_to_decimal)
    # 转换账期列为整数
    data['账期'] = data['账期'].apply(lambda x: int(x) if not pd.isna(x) else 0)
    # 调整成本单价（非直发仓×1.025）
    logger.info("调整成本单价...")
    data.loc[data['发货仓库'] != '直发仓', '成本单价'] *= Decimal('1.025')
    # 计算成本金额和毛利
    logger.info("计算成本金额和毛利...")
    data['成本金额'] = data['数量'] * data['成本单价']
    data['毛利'] = data['金额'] - data['成本金额']
    # 计算毛利率
    '''
    logger.info("计算毛利率...")
    data['毛利率'] = safe_divide(data['毛利'], data['金额'])
    data['毛利率'] = data['毛利率'].apply(lambda x: '{:.2%}'.format(x))
    data['毛利率'] = data['毛利率'].replace('100.00%', '100%')
    data['毛利率'] = data['毛利率'].replace('0.00%', '0%')
    '''
    # 删除不需要的列
    del data['发货仓库']
    del data['出库单号ID']
    logger.info(f"销售数据处理完成，耗时: {time.time() - start_time:.2f}秒")
    return data

def main():
    """主函数"""
    logger.info("程序开始执行...")
    start_time = time.time()
    username = getpass.getuser()
    now = time.strftime('%Y-%m-%d %X')
    now1 = time.strftime('%Y-%m-%d')
    logger.info(f'开始取出所有数据,当前时间是{now}')
    # 使用同一个数据库连接
    connection = db_conn.connect()
    try:
        # 执行付款操作
        execute_payment_operations(connection)
        # 获取销售和回款数据
        sales = all_sales(connection)
        sales = sales.applymap(format_decimal)
        payment = all_payment(connection)
        payment = payment.applymap(format_decimal)
        #计算回款毛利
        payment = calculate_actual_profit(payment)
        # 关闭数据库连接
        db_conn.close()
        # 生成应收汇总表
        ar_summary = generate_ar_summary(payment=payment, sales=sales)
        # 生成账龄分析表
        #age_analysis_table = generate_age_analysis_table(ar_summary)
        # 计算总耗时
        cost_time = round(time.time() - start_time, 2)
        logger.info(f'所有数据处理完毕,耗时{cost_time}秒')
        # 保存结果
        output_dir = os.path.join('F:', '数据集合')
        os.makedirs(output_dir, exist_ok=True)
        sales.to_csv(os.path.join(output_dir, f'销售明细{now1}.csv'), index=False, encoding='utf-8-sig')
        payment.to_csv(os.path.join(output_dir, f'收款明细{now1}.csv'), index=False, encoding='utf-8-sig')
        ar_summary.to_csv(os.path.join(output_dir, f'应收汇总表{now1}.csv'), index=False, encoding='utf-8-sig')
        #age_analysis_table.to_csv(os.path.join(output_dir, f'账龄分析表{now1}.csv'), index=False, encoding='utf-8-sig')
        logger.info(f"所有结果已保存至: {output_dir}")
    except Exception as e:
        logger.error(f"程序执行过程中发生错误: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
    finally:
        # 确保关闭数据库连接
        if connection and connection:
            db_conn.close()
        logger.info("程序执行完毕")

if __name__ == '__main__':
    main()