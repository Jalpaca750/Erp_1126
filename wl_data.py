import os
import re
import pymssql
import openpyxl
from openpyxl import Workbook


def getdata(sql, start_date, end_date):
    try:
        print('连接到数据库服务器...')
        db = pymssql.connect(
            host='219.159.91.50', port=3143, user='sa', password='2021!QAZ2wsx#EDC',
            database='YiWms', charset='GBK'
        )
        print('连接成功!')
        cursor = db.cursor()
        cursor.execute(sql, (start_date, end_date))
        result = cursor.fetchall()
        return result
    except pymssql.Error as e:
        print(f'数据库错误: {e}')
        exit()
    finally:
        cursor.close()
        db.close()


def get_excel(result, start_date, end_date):
    # 清理旧文件（删除所有以"物流数据"开头的xlsx文件）
    for filename in os.listdir('.'):
        if filename.startswith('物流数据') and filename.endswith('.xlsx'):
            try:
                os.remove(filename)
                print(f"已删除旧文件：{filename}")
            except Exception as e:
                print(f"删除文件失败：{e}")

    # 生成带日期的新文件名
    new_filename = f'物流数据{start_date}至{end_date}.xlsx'

    # 加载模板或创建新工作簿
    try:
        wb = openpyxl.load_workbook('空表/物流数据.xlsx')
    except FileNotFoundError:
        print("模板文件不存在，创建新工作簿。")
        wb = Workbook()

    ws = wb.active
    headers = ['出库单号', '送货日期', '客户名称', '送货地址', '送货线路', '配送方式', '司机', '送货员',
               '体积', '重量', '件数', '金额', '销售员']

    # 处理表头逻辑
    if ws.max_row == 1 and not ws['A1'].value:  # 覆盖空行
        for col_idx, header in enumerate(headers, 1):
            ws.cell(row=1, column=col_idx, value=header)
    elif ws.max_row == 0:  # 全新工作表
        ws.append(headers)

    # 追加数据
    for row in result:
        ws.append(row)

    # 保存新文件
    wb.save(new_filename)
    wb.close()
    print(f"文件已保存为：{new_filename}")


if __name__ == '__main__':
    date_pattern = re.compile(r'^\d{4}-\d{2}-\d{2}$')

    # 获取日期输入并验证格式
    startDate = input('请输入开始日期（格式：YYYY-MM-DD）: ')
    while not date_pattern.match(startDate):
        print("日期格式错误！")
        startDate = input('请重新输入开始日期（格式：YYYY-MM-DD）: ')

    endDate = input('请输入结束日期（格式：YYYY-MM-DD）: ')
    while not date_pattern.match(endDate):
        print("日期格式错误！")
        endDate = input('请重新输入结束日期（格式：YYYY-MM-DD）: ')

    sql = """
    SELECT 
        W.stockBillNo, W.shipDate, W.customerName, W.receiverAddress, 
        W.lineName, W.logisticsName, W.driverName, W.deliveryName, 
        W.totalVolumn, W.grossWeight, W.totalQty, W.totalFee, S.salesName  
    FROM 
        dbo.WMS_ShipDetail_V AS W 
    LEFT JOIN 
        dbo.SAD_Stock_V AS S 
    ON 
        W.stockBillNo = S.billNo 
    WHERE 
        W.shipdate BETWEEN %s AND %s
    """

    try:
        result = getdata(sql, startDate, endDate)
        get_excel(result, startDate, endDate)
    except Exception as e:
        print(f"发生错误: {e}")
    input('按回车键退出...')