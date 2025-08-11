import openpyxl
import pymssql
def sql_connect(sql):
    print('连接到mysql服务器...')
    db = pymssql.connect(host='117.141.38.189', port=3143, user='sa', password='2021!QAZ2wsx#EDC', database='F10BMS',
                         charset='GBK')
    print('连接上了!')
    cursor = db.cursor()
    cursor.execute(sql)
    result = cursor.fetchall()
    # 关闭游标
    cursor.close()
    db.close()
    return result
def 未对开票细处理(result,num):
    wb = openpyxl.open(r'工资数据\未对账明细.xlsx')
    ws1 = wb.worksheets[0]
    data_list = ["出库单号","出库日期","客户名称","销售部门","销售员","销售金额","未开票金额","状态"]
    ws1.append(data_list)
    for data in result :
        if data[1].startswith(num):
            pass
        elif data[6] == 0 :
            pass
        else:
            ws1.append(data)
    for i in range(1,ws1.max_row) :
        if ws1.cell(i,ws1.max_column).value != "部分开票":
            ws1.cell(i,ws1.max_column).value = "未对账"
    wb.save("输出文件\未开票明细.xlsx")
    wb.close()
def 未对账明细处理(result,num):
    wb = openpyxl.open("输出文件/未开票明细.xlsx")
    ws = wb.worksheets[1]
    data_list = ["出库单号","出库日期","客户名称","销售部门","销售员","销售金额","未开票金额","状态"]
    ws.append(data_list)
    for row in result :
        if row[1].startswith(num):
            pass
        else:
            ws.append(row)
            ws.cell(ws.max_row,8).value = "已对账未开票"
    wb.worksheets[0].title = "未对账或部分对账"
    wb.worksheets[1].title = '已对账未开票'
    wb.save("输出文件\未开票明细.xlsx")
    wb.close()
if __name__ == '__main__':
    num = input("请输入当前年月,例如:2022-03:")
    result = sql_connect(r"SELECT [StockNo],[CreateDate],[CustName],[PopedomName],[Sales],[Amt],[RemIAmt],[StsName]FROM [F10BMS].[dbo].[SMS_Stock_V] WHERE  BillSts < 30 AND BillSts > 10  ")
    未对开票细处理(result,num)
    result = sql_connect(r"SELECT [StockNo],[CreateDate],[CustName],[PopedomName],[Sales],[Amt],[RemIAmt]  FROM [F10BMS].[dbo].[Joe_Invoice] WHERE RemIAmt = 0 ")
    未对账明细处理(result,num)