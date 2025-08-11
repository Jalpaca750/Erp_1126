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
def 实时回款(result):
    # work by Joe
    # 回款毛利获取
    # coding=utf8
    import openpyxl
    wb = openpyxl.open(r'工资数据\实时回款.xlsx')
    ws1 = wb.worksheets[0]
    ws2 = wb.worksheets[1]
    PaymentNo = ''
    data_list = ['', '出库单号', '发票单号', '收款单号', '销售金额', '发票金额', '回款金额', '销售成本', '销售毛利', '出库日期', '回款日期', '回款周期', '超期天数',
                 '客户名称', '销售员', '免收金额', '实际回款金额',
                 '实际回款毛利', ]
    for data in result:
        ws1.append(data)
    ws1.insert_rows(0)
    row = ws1.max_row
    column = ws1.max_column
    for i in range(1, column + 1):
        ws1.cell(1, i).value = data_list[i]
    ws1.cell(1, column + 1).value = '实际回款金额'
    ws1.cell(1, column + 2).value = '实际回款毛利'
    row1 = ws1.max_row
    column1 = ws1.max_column
    for i in range(2, row1 + 1):
        ws1.cell(i,
                 column1 - 1).value = '=IFS(AND(D{}=E{},F{}=E{},D{}=SUMIF(C:C,C{},F:F)),F{},SUMIF($B$2:$B${},B{},$E$2:$E${})=F{}+O{},F{}*(E{}/F{})-(O{}/COUNTIFS($C$2:$C${},C{},$o$2:$o${},O{})),SUMIF($B$2:$B${},B{},$E$2:$E${})>(F{}+O{}),F{}*(E{}/SUMIFS($E$2:$E${},$B$2:$B${},B{},$C$2:$C${},C{}))-(O{}/COUNTIFS($C$2:$C${},C{},$o$2:$o${},O{})))'.format(
            i, i, i, i, i, i, i, row1, i, row1, i, i, i, i, i, i, row1, i, row1, i, row1, i, row1, i, i, i, i, row1,
            row1, i, row1, i, i, row1, i, row1,
            i)
        ws1.cell(i, column1).value = '=H{}*(P{}/SUMIFS($D$2:$D${},$A$2:$A${},A{},$C$2:$C${},C{}))'.format(i, i, row1,
                                                                                                          row1, i, row1,
                                                                                                          i)
    wb.save("输出文件\实时回款.xlsx")
    wb.close()
def all_payment(result):
    wb = openpyxl.open(r'工资数据\工资数据.xlsx')
    ws1 = wb.worksheets[0]
    ws2 = wb.worksheets[1]
    PaymentNo = ''
    data_list = ['', '出库单号', '发票单号', '收款单号', '销售金额', '发票金额', '回款金额', '销售成本', '销售毛利', '出库日期', '回款日期', '回款周期', '超期天数',
                 '客户名称', '销售员', '实际回款金额', '实际回款毛利']  # '出库日期','回款日期','回款周期','超期天数','客户名称','销售员','实际回款金额','实际回款毛利'
    data_list1 = []
    for data in result:
        ws1.append(data)
    ws1.insert_rows(0)
    row = ws1.max_row
    column = ws1.max_column
    for i in range(1, column + 1):
        ws1.cell(1, i).value = data_list[i]
    ws1.cell(1, column + 1).value = '实际回款金额'
    ws1.cell(1, column + 2).value = '实际回款毛利'
    row1 = ws1.max_row
    column1 = ws1.max_column
    for i in range(2, row1 + 1):
        ws1.cell(i, column1 - 1).value = '=D{}*(F{}/SUMIF($C$2:$C${},C{},$D$2:$D${}))'.format(i, i, row1, i,
                                                                                              row1)  # =D2*(F2/SUMIF($C$2:$C$30000,C2,$D$2:$D$30000))
        ws1.cell(i, column1).value = '=H{}*(P{}/SUMIFS($D$2:$D${},$A$2:$A${},A{},$C$2:$C${},C{}))'.format(i, i, row1,
                                                                                                          row1, i, row1,
                                                                                                        i)
    wb.save("输出文件\全部回款.xlsx")
    wb.close()
def Aging(result,num):
    wb = openpyxl.open(r'工资数据\账龄分析表.xlsx')
    ws3 = wb.worksheets[2]
    # 全部回款结束
    ws1 = wb.worksheets[0]
    ws2 = wb.worksheets[1]
    data_list1 = ['客户名称', '销售员', '出库日期', '账期', '出库金额', '出库单号', '当前日期', '超期天数', '账期状态', '回款金额', '回款日期', '回款天数', '超期天数']
    data_list2 = []
    ws1.append(data_list1)
    for data in result:
        ws1.append(data)
    # ------把出库日期全部变为当月的最后一天---------
    for row in ws1:
        if row[2].value == '出库日期':
            continue
        if row[2].value[5:7] in ('01', '03', '05', '07', '08', '10', '12') and row[3].value != 0:
            SS = row[3].value
            row[2].value = row[2].value[:-2] + '31'
        elif row[2].value[5:7] not in ('01', '02', '03', '05', '07', '08', '10', '12') and row[3].value != 0:
            row[2].value = row[2].value[:-2] + '30'
        elif row[2].value[5:7] in ('02'):
            row[2].value = row[2].value[:-2] + '28'
        else:
            row[2].value = row[2].value
    # ----------完成处理-----------
    row1 = ws1.max_row
    column1 = ws1.max_column
    for i in range(2, row1 + 1):
        # ws1.cell(i, column1 - 6).value = datetime.date.today()-datetime.timedelta(days=num)
        ws1.cell(i, column1 - 6).value = num
        ws1.cell(i, column1 - 5).value = "=G{}-C{}".format(i, i)
        ws1.cell(i,
                 column1 - 4).value = '=IFS(M{}<=0,"账期内",AND(30>=M{},M{}>=1),"超期1-30天",AND(60>=M{},M{}>30),"超期30-60天",AND(90>=M{},M{}>60),"超期60-90天",AND(120>=M{},M{}>90),"超期90-120天",AND(150>=M{},M{}>120),"超期120-150天",AND(180>=M{},M{}>150),"超期150-180天",AND(360>=M{},M{}>180),"超期180-360天",M{}>360,"超期360天以上")'.format(
            i, i, i, i, i, i, i, i, i, i, i, i, i, i, i, i)
        ws1.cell(i, column1 - 3).value = r"=SUMIFS(Sheet3!P:P,Sheet3!A:A,F{})".format(i)
        ws1.cell(i, column1 - 2).value = r"=IFERROR(VLOOKUP(F{},Sheet3!$A:$P,10,0),0)".format(i)
        ws1.cell(i, column1 - 1).value = r"=IF(K{} <> 0, K{} - C{}, 0)".format(i, i, i)
        ws1.cell(i, column1).value = r"=IF(L{}=0,G{}-C{}-(D{}-30),0)".format(i, i, i, i)
    for row in ws1:
        data_list2.append(row[0].value)
    data_list3 = list(set(data_list2))
    data_list4 = ['客户名称', '销售员', '账期', '账期内', '1-30天', '31-60天', '61-90天', '91-120天', '121-150天', '151-180天',
                  '181-360天', '361天以上', '总欠款']
    ws2.append(data_list4)
    for i in data_list3:
        if i == '客户资料':
            continue
        ws2.append([i])
    row = ws2.max_row
    column = ws2.max_column
    for i in range(2, row + 1):
        ws2.cell(i, column - 11).value = '=VLOOKUP(A{},Sheet2!A:G,2,FALSE)'.format(i)
        ws2.cell(i, column - 10).value = '=VLOOKUP(A{},Sheet2!A:G,4,FALSE)'.format(i)
        ws2.cell(i,
                 column - 9).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"账期内")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"账期内")'.format(
            i, i)
        ws2.cell(i,
                 column - 8).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期1-30天")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期1-30天")'.format(
            i, i)
        ws2.cell(i,
                 column - 7).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期30-60天")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期30-60天")'.format(
            i, i)
        ws2.cell(i,
                 column - 6).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期60-90天")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期60-90天")'.format(
            i, i)
        ws2.cell(i,
                 column - 5).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期90-120天")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期90-120天")'.format(
            i, i)
        ws2.cell(i,
                 column - 4).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期120-150天")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期120-150天")'.format(
            i, i)
        ws2.cell(i,
                 column - 3).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期150-180天")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期150-180天")'.format(
            i, i)
        ws2.cell(i,
                 column - 2).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期180-360天")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期180-360天")'.format(
            i, i)
        ws2.cell(i,
                 column - 1).value = '=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!I:I,"超期360天以上")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!I:I,"超期360天以上")'.format(
            i, i)
        ws2.cell(i, column).value = '=SUM(D{}:L{})'.format(i, i)
    ws1.sheet_state = 'hidden'
    ws3.sheet_state = 'hidden'
    wb.save("输出文件\账龄分析表.xlsx")
    wb.close()
def customer():
    wb1 = openpyxl.load_workbook('输出文件/账龄分析表.xlsx')
    wb2 = openpyxl.open(r'输出文件/应收明细.xlsx')
    ws1 = wb1.worksheets[0]
    ws2 = wb2.worksheets[0]
    # 复制整张表
    max_row = ws1.max_row  # 最大行数
    max_column = ws1.max_column  # 最大列数
    data_list = []
    data_list2 = []
    for value in ws1['A']:
        if value.value == "客户名称":
            continue
        data_list.append(value.value)
    data_list2 = list(set(data_list))
    for i in data_list2:
        if i == '客户资料':
            continue
        ws2.append([i])
    wb2.save('输出文件\应收明细.xlsx')
    wb2.close()
def copy():
    import openpyxl
    # 读取数据
    wb1 = openpyxl.load_workbook('输出文件/账龄分析表.xlsx')
    wb2 = openpyxl.load_workbook('输出文件/应收明细.xlsx')
    wb3 = openpyxl.load_workbook('输出文件/实时回款.xlsx')
    wb2.create_sheet('Sheet4')
    s1 = wb1['Sheet1']
    s2 = wb2["Sheet2"]
    s3 = wb3["Sheet1"]
    s4 = wb2["Sheet3"]
    s5 = wb1['Sheet2']
    s6 = wb2['Sheet4']
    max_row = s1.max_row  # 最大行数
    max_column = s1.max_column  # 最大列数
    max_row1 = s3.max_row  # 最大行数
    max_column1 = s3.max_column  # 最大列数
    max_row2 = s5.max_row
    max_column2 = s5.max_column
    data_list = []
    for m in range(1, max_row + 1):
        for n in range(1, max_column + 1):
            s2.cell(m, n).value = s1.cell(m, n).value
    for m in range(1, max_row1 + 1):
        for n in range(1, max_column1 + 1):
            s4.cell(m, n).value = s3.cell(m, n).value
    for m in range(1, max_row2 + 1):
        for n in range(1, max_column2 + 1):
            s6.cell(m, n).value = s5.cell(m, n).value
    wb2.save('应收明细.xlsx')  # 保存数据
    wb1.close()  # 关闭excel
    wb2.close()
def 应收明细表头():
    wb = openpyxl.open(r"工资数据\应收明细.xlsx")
    ws = wb.worksheets[0]
    # 开始处理表头
    data_list = ['客户名称', '业务员', '账期', '账款时间']
    ws.insert_rows(1, 3)
    ws.merge_cells('A1:A3')
    ws['A1'] = data_list[0]
    ws.merge_cells('B1:B3')
    ws['B1'] = data_list[1]
    ws.merge_cells('C1:C3')
    ws['C1'] = data_list[2]
    ws.merge_cells('D1:S1')
    ws['D1'] = data_list[3]
    ws.cell(row=2, column=4).value = '2021年'
    ws.merge_cells('D2:O2')
    ws.cell(row=2, column=16).value = '2022年'
    ws.merge_cells('P2:AA2')
    ws.cell(row=2, column=28).value = '一年以上'
    ws.cell(row=2, column=29).value = '两年以上'
    ws.merge_cells('AB2:AB3')
    ws.merge_cells('AC2:AC3')
    max_row = ws.max_row  # 最大行数
    max_column = ws.max_column  # 最大列数
    for i in range(1, 13):
        ws.cell(row=3, column=i + 3).value = str(i) + '月'
    for i in range(1, 13):
        ws.cell(row=3, column=i + 15).value = str(i) + '月'
    ws.cell(row=1, column=max_column + 1).value = '合计欠款'
    ws.merge_cells('AD1:AD3')
    # 表头处理完毕
    wb.save('输出文件\应收明细.xlsx')
    wb.close()
def 应收明细赋值():
    wb = openpyxl.open(r"输出文件/应收明细.xlsx")
    ws = wb.worksheets[0]
    max_row = ws.max_row  # 最大行数
    max_column = ws.max_column  # 最大列数
    for m in range(4, max_row + 1):
        ws.cell(m, 2).value = "=vlookup(A{},Sheet2!A:C,2,0)".format(m)
        ws.cell(m, 3).value = "=vlookup(A{},Sheet2!A:D,4,0)".format(m)
        ws.cell(m,
                4).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-01*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-01*")'.format(
            m, m)
        ws.cell(m,
                5).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-02*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-02*")'.format(
            m, m)
        ws.cell(m,
                6).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-03*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-03*")'.format(
            m, m)
        ws.cell(m,
                7).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-04*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-04*")'.format(
            m, m)
        ws.cell(m,
                8).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C, "*2021-05*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-05*")'.format(
            m, m)
        ws.cell(m,
                9).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C, "*2021-06*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-06*")'.format(
            m, m)
        ws.cell(m,
                10).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-07*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-07*")'.format(
            m, m)
        ws.cell(m,
                11).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-08*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-08*")'.format(
            m, m)
        ws.cell(m,
                12).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-09*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-09*")'.format(
            m, m)
        ws.cell(m,
                13).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-10*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-10*")'.format(
            m, m)
        ws.cell(m,
                14).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-11*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-11*")'.format(
            m, m)
        ws.cell(m,
                15).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2021-12*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2021-12*")'.format(
            m, m)
        ws.cell(m,
                16).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-01*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-01*")'.format(
            m, m)
        ws.cell(m,
                17).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-02*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-02*")'.format(
            m, m)
        ws.cell(m,
                18).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-03*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-03*")'.format(
            m, m)
        ws.cell(m,
                19).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-04*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-04*")'.format(
            m, m)
        ws.cell(m,
                20).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-05*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-05*")'.format(
            m, m)
        ws.cell(m,
                21).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-06*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-06*")'.format(
            m, m)
        ws.cell(m,
                22).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-07*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-07*")'.format(
            m, m)
        ws.cell(m,
                23).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-08*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-08*")'.format(
            m, m)
        ws.cell(m,
                24).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-09*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-09*")'.format(
            m, m)
        ws.cell(m,
                25).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-10*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-10*")'.format(
            m, m)
        ws.cell(m,
                26).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-11*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-11*")'.format(
            m, m)
        ws.cell(m,
                27).value = r'=SUMIFS(Sheet2!E:E,Sheet2!A:A,A{},Sheet2!C:C,"*2022-12*")-SUMIFS(Sheet2!J:J,Sheet2!A:A,A{},Sheet2!C:C,"*2022-12*")'.format(
            m, m)

        max_column = ws.max_column
        ws.cell(m, max_column).value = "=sum(D{}:Q{})".format(m, m)
    from openpyxl.styles import Alignment

    alignment = Alignment(horizontal="center", vertical="center")
    for m in range(1, max_row + 1):
        for n in range(1, max_column + 1):
            ws.cell(m, n).alignment = alignment
    wb.save(r"输出文件\应收明细.xlsx")
    wb.close()

if __name__ == '__main__':
    sql = r"SELECT * FROM F10BMS.dbo.Sales_Salary_Dtl_100"
    result = sql_connect(sql)
    实时回款(result)
    all_payment(result)
    result1 = sql_connect(r'SELECT * FROM F10BMS.dbo.Aging')
    num = input('请输入一个日期,格式是xxxx-xx-xx:')
    Aging(result1,num)
    '''
    应收明细表头()
    '''
    customer()
    copy()
    '''
    应收明细赋值()
    '''
    print('应收明细表格处理完毕.....')

