def all_payment(connection=None):
    """获取全部回款数据"""
    logger.info("开始获取回款数据...")
    start_time = time.time()

    # 查询老账套数据
    select_09 = r'SELECT * FROM F10BMS23.dbo.Sales_Salary_Dtl_100'
    result_09 = sql_connect(select_09, is_query=True, connection=connection)

    # 处理老账套数据
    start_date = datetime.strptime('2023-10-01', '%Y-%m-%d')
    result_09 = process_old_account_data(
        result_09, 8, start_date, 0, invoice_no_idx=1, pay_no_idx=2
    )

    # 处理客户名称中的平台标识
    for idx, row in enumerate(result_09):
        new_custname = process_plantform_name(row[12])
        if new_custname != row[12]:
            result_09[idx] = row[:12] + (new_custname,) + row[13:]

    # 查询新账套数据
    select_10 = r'SELECT * FROM F10BMS.dbo.Sales_Salary_Dtl_100'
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

    # 预计算常用的分组统计量，避免重复计算
    data['出库单销售金额总和'] = data.groupby('销售出库单号')['销售金额'].transform('sum')
    data['发票金额总和'] = data.groupby('销售发票单号')['发票金额'].transform('sum')
    data['收款单收款金额总和'] = data.groupby('销售收款单号')['收款金额'].transform('sum')
    data['发票收款组合金额总和'] = data.groupby(['销售收款单号', '销售发票单号'])['发票金额'].transform('sum')
    data['收款单计数'] = data.groupby('销售收款单号')['销售收款单号'].transform('count')
    data['出库收款组合销售金额总和'] = data.groupby(['销售出库单号', '销售收款单号'])['销售金额'].transform('sum')

    # 条件一：列对应出库单号的出库总金额 等于列对应发票总金额
    condition_1 = data['出库单销售金额总和'] == data['发票金额总和']

    # 条件二：列对应发票单号的发票总金额等于单行收款单金额与免收金额之和
    condition_2 = data['收款单收款金额总和'] + data['免收金额'] == data['销售金额']

    # 条件三：列对应发票单号的发票总金额与单行收款单金额 不相等
    condition_3 = data['发票金额总和'] != data['收款金额'] + data['免收金额']

    # 条件四：同一发票、同一收款单条件下的发票金额求和 等于 收款金额+免收金额
    condition_4 = data['发票金额总和'] == data['收款金额'] + data['免收金额']

    # 计算实际回款金额
    data['实际回款金额'] = pd.Series(dtype='object')  # 初始化列

    # 同时满足条件一、条件二
    data.loc[condition_1 & condition_2, '实际回款金额'] = data.loc[condition_1 & condition_2, '收款金额']

    # 满足条件三的情况，使用安全除法
    def calculate_case3(row):
        if row['发票收款组合金额总和'] == 0:
            return Decimal(0)
        if row['收款单计数'] == 0:
            return safe_divide(row['收款金额'] * row['发票金额'], row['发票收款组合金额总和'])
        return safe_divide(row['收款金额'] * row['发票金额'], row['发票收款组合金额总和']) - \
            safe_divide(row['免收金额'], row['收款单计数'])

    data.loc[condition_3, '实际回款金额'] = data[condition_3].apply(calculate_case3, axis=1)

    # 满足条件四的情况，使用安全除法
    def calculate_case4(row):
        if row['收款金额'] == 0:
            return Decimal(0)
        if row['收款单计数'] == 0:
            return row['发票金额'] - row['免收金额']
        return row['发票金额'] - safe_divide(row['免收金额'], row['收款单计数'])

    data.loc[condition_4, '实际回款金额'] = data[condition_4].apply(calculate_case4, axis=1)

    # 计算实际回款毛利，使用安全除法
    def calculate_gross_profit(row):
        if row['出库收款组合销售金额总和'] == 0:
            return Decimal(0)
        return safe_divide(row['销售毛利'] * row['实际回款金额'], row['出库收款组合销售金额总和'])

    data['实际回款毛利'] = data.apply(calculate_gross_profit, axis=1)

    # 检查并记录有问题的数据
    zero_invoice_sum = (data['发票收款组合金额总和'] == 0).sum()
    zero_payment_count = (data['收款单计数'] == 0).sum()
    zero_receipt_amount = (data['收款金额'] == 0).sum()
    zero_sales_sum = (data['出库收款组合销售金额总和'] == 0).sum()

    if zero_invoice_sum > 0:
        logger.warning(f"发现 {zero_invoice_sum} 条发票收款组合金额总和为零的记录")
    if zero_payment_count > 0:
        logger.warning(f"发现 {zero_payment_count} 条收款单计数为零的记录")
    if zero_receipt_amount > 0:
        logger.warning(f"发现 {zero_receipt_amount} 条收款金额为零的记录")
    if zero_sales_sum > 0:
        logger.warning(f"发现 {zero_sales_sum} 条销售金额为零的记录")

    # 清理临时列
    temp_columns = ['出库单销售金额总和', '发票金额总和', '收款单收款金额总和',
                    '发票收款组合金额总和', '收款单计数', '出库收款组合销售金额总和']
    data = data.drop(columns=temp_columns)

    logger.info(f"回款数据处理完成，耗时: {time.time() - start_time:.2f}秒")
    return data