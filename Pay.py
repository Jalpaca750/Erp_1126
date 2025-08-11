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
def 工资数据(result,Month):
    wb = openpyxl.open(r'工资数据\工资数据.xlsx')
    ws1 = wb.worksheets[0]
    ws2 = wb.worksheets[1]
    PaymentNo = ''
    data_list = ['', '出库单号', '发票单号', '收款单号', '销售金额', '发票金额', '回款金额', '销售成本', '销售毛利', '出库日期', '回款日期', '回款周期', '超期天数',
                 '客户名称',
                 '销售员', '免收金额', '实际回款金额', '实际回款毛利', ]  # '出库日期','回款日期','回款周期','超期天数','客户名称','销售员','实际回款金额','实际回款毛利'
    data_list1 = []
    for data in result:
        ns = data[9]
        if not data[9].startswith(Month):
            pass
        else:
            ws1.append(data)
    ws1.insert_rows(0)
    row = ws1.max_row
    column = ws1.max_column
    for i in range(1, column + 3):
        ws1.cell(1, i).value = data_list[i]
    ws1.cell(1, column + 1).value = '实际回款金额'
    ws1.cell(1, column + 2).value = '实际回款毛利'
    row1 = ws1.max_row
    column1 = ws1.max_column
    for i in range(2, row1 + 1):
        ws1.cell(i,
                 column1 - 1).value = '=IFS(AND(D{}=E{},F{}=E{},SUMIF(C:C,C{},D:D)=F{}),F{},SUMIF($B$2:$B${},B{},$E$2:$E${})=F{}+O{},F{}*(E{}/F{})-(O{}/COUNTIFS($C$2:$C${},C{},$o$2:$o${},O{})),SUMIF($B$2:$B${},B{},$E$2:$E${})>(F{}+O{}),F{}*(E{}/SUMIFS($E$2:$E${},$B$2:$B${},B{},$C$2:$C${},C{}))-(O{}/COUNTIFS($C$2:$C${},C{},$o$2:$o${},O{})))'.format(
            i, i, i, i, i, i, i, row1, i, row1, i, i, i, i, i, i, row1, i, row1, i, row1, i, row1, i, i, i, i, row1,
            row1,
            i, row1, i, i, row1, i, row1, i)
        ws1.cell(i, column1).value = '=H{}*(P{}/SUMIFS($D$2:$D${},$A$2:$A${},A{},$C$2:$C${},C{}))'.format(i, i, row1,
                                                                                                          row1,
                                                                                                          i, row1, i)
    wb.save("输出文件\工资数据.xlsx")
    wb.close()
if __name__ == '__main__':
    result = sql_connect(r"SELECT * FROM F10BMS.dbo.Sales_Salary_Dtl_100")
    Month = input("请输入当前月份,例如:2022-03:")
    工资数据(result,Month)
    print('{}工资数据处理完毕'.format(Month))