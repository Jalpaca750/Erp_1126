import pandas as pd
import time
import numpy as np


def process_sales_data_row_by_row(input_path, output_path):
    """逐行处理销售数据并在S列输出计算结果，与R列对比"""
    start_time = time.time()

    # 读取CSV文件
    print("正在读取数据...")
    try:
        df = pd.read_csv(input_path, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(input_path, encoding='gbk')

    # 确保所有需要的列都存在
    required_columns = [
        "销售金额", "发票金额", "收款金额", "超期天数",
        "客户名称", "业务员名称", "免收金额", "销售发票单号"
    ]
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        raise ValueError(f"缺少必要列: {missing_cols}")

    # 添加结果列
    if len(df.columns) < 19:
        for _ in range(19 - len(df.columns)):
            df[f'新增列{_}'] = np.nan
    df.insert(18, 'S列计算结果', np.nan)

    # 缓存分组结果以提高性能
    print("正在缓存分组数据...")
    sum_sales_by_client = df.groupby('客户名称')['销售金额'].sum().to_dict()
    sum_invoice_by_invoice_no = df.groupby('销售发票单号')['发票金额'].sum().to_dict()
    count_client_overdue = df.groupby(['客户名称', '超期天数']).size().to_dict()
    sum_invoice_by_client = df.groupby('客户名称')['发票金额'].sum().to_dict()

    # 逐行计算
    print("正在逐行计算...")
    total_rows = len(df)
    for idx, row in df.iterrows():
        if idx % 10000 == 0:
            print(f"已处理 {idx}/{total_rows} 行")

        client = row['客户名称']
        invoice_no = row['销售发票单号']
        overdue_days = row['超期天数']

        # 获取分组结果
        sum_d_by_c = sum_sales_by_client.get(client, 0)
        sum_e_by_b = sum_invoice_by_invoice_no.get(invoice_no, 0)
        count_c_o = count_client_overdue.get((client, overdue_days), 0)
        sum_e_by_c = sum_invoice_by_client.get(client, 0)

        # 实现Excel公式的IFS逻辑
        result = None

        # 条件1: AND(销售金额=发票金额, 收款金额=发票金额, SUMIF(C:C,C2,D:D)=收款金额)
        if (row['销售金额'] == row['发票金额'] and
                row['收款金额'] == row['发票金额'] and
                sum_d_by_c == row['收款金额']):
            result = row['收款金额']

        # 条件2: SUMIF(B:B,B2,E:E)=收款金额+超期天数
        elif sum_e_by_b == (row['收款金额'] + row['超期天数']):
            if row['收款金额'] != 0 and count_c_o != 0:
                result = row['收款金额'] * (row['发票金额'] / row['收款金额']) - (row['超期天数'] / count_c_o)
            else:
                result = np.nan

        # 条件3: SUMIF(B:B,B2,E:E)<>收款金额+超期天数
        elif sum_e_by_b != (row['收款金额'] + row['超期天数']):
            if sum_e_by_c != 0:
                result = row['收款金额'] * (row['发票金额'] / sum_e_by_c)
            else:
                result = np.nan

        # 写入计算结果
        df.at[idx, 'S列计算结果'] = result

    # 与R列(索引17)对比
    print("正在进行结果对比...")
    tolerance = 1e-6
    df['计算结果与R列差异'] = np.where(
        np.isclose(df.iloc[:, 17], df['S列计算结果'], atol=tolerance, equal_nan=True),
        '一致',
        df.apply(lambda row: f'差异:{abs(row.iloc[17] - row["S列计算结果"]):.6f}', axis=1)
    )

    # 保存结果到CSV
    print(f"正在保存结果到 {output_path}...")
    df.to_csv(output_path, index=False, encoding='utf-8-sig')

    # 计算差异统计
    total_rows = len(df)
    match_count = (df['计算结果与R列差异'] == '一致').sum()
    mismatch_count = total_rows - match_count

    execution_time = time.time() - start_time
    print(f"处理完成！总耗时: {execution_time:.2f} 秒")
    print(f"结果已输出到S列，与R列对比结果:")
    print(f"  - 总记录数: {total_rows}")
    print(f"  - 匹配数: {match_count} ({match_count / total_rows * 100:.2f}%)")
    print(f"  - 不匹配数: {mismatch_count} ({mismatch_count / total_rows * 100:.2f}%)")

    return df


# 使用示例
if __name__ == "__main__":
    input_path = r'C:\Users\Administrator\Desktop\收款明细2025-06-27 正确版.csv'
    output_path = r'C:\Users\Administrator\Desktop\收款明细2025-06-27 验证版.csv'

    try:
        result_df = process_sales_data_row_by_row(input_path, output_path)
        print("\n数据处理结果预览:")
        print(result_df[['销售发票单号', '客户名称', '收款金额', 'S列计算结果', '计算结果与R列差异']].head())
    except Exception as e:
        print(f"处理过程中出错: {str(e)}")