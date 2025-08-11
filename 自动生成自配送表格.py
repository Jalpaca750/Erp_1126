import openpyxl
from openpyxl.styles import alignment,Font
wb = openpyxl.open(r"C:\Users\Administrator\Desktop\自送202301302014.xlsx")
list = ["单号","用户账号","商品名称","发货地址","收货人手机号","收货人姓名","签收"]
ws = wb.worksheets[0]
'''
ws.delete_cols(1)
ws.delete_cols(1)
ws.delete_cols(3)
ws.merge_cells(start_row=1,start_column=1,end_row=1,end_column=7)
if 'B' in ws.title :
    ws['A1'] = "2023年公安春节福利签收表（B礼包）                        2023.1.18"
elif 'A' in ws.title :
    ws['A1'] = "2023年公安春节福利签收表（A礼包）                        2023.1.18"
elif 'C' in ws.title:
    ws['A1'] = "2023年公安春节福利签收表（C礼包）                        2023.1.18"
ws.append(list)
'''

ws = wb.worksheets[0]
tittle_list = ['象山-雁山A','象山-雁山B','象山-雁山C','叠彩-灵川A','叠彩-灵川B','叠彩-灵川C','七星A','七星B','七星C','秀峰A','秀峰B','秀峰C','临桂A','临桂B','临桂C']
for i in tittle_list:
    wb.create_sheet(i)
for i in range(1,len(tittle_list)+1):
    ws = wb.worksheets[i]
    if 'B' in ws.title:
                ws['A1'] = "2023年公安春节福利签收表（B礼包）                        2023.1.30"
    elif 'A' in ws.title:
                ws['A1'] = "2023年公安春节福利签收表（A礼包）                        2023.1.30"
    elif 'C' in ws.title:
                ws['A1'] = "2023年公安春节福利签收表（C礼包）                        2023.1.30"
    alignment_style = alignment.Alignment(horizontal='center',vertical='center')
    font = Font('宋体',size=11)
    ws['A1'].font = font
    ws['A1'].alignment = alignment_style
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=7)
    ws.append(list)
    ws.row_dimensions[1].height = "26.0"
    ws.column_dimensions['G'].width = "13.3"
    ws.column_dimensions['A'].width = "16"
    ws.column_dimensions['B'].width = "8.3"
    ws.column_dimensions['C'].width = "18.5"
    ws.column_dimensions['D'].width = "54.4"
    ws.column_dimensions['E'].width = "13.5"
    ws.column_dimensions['F'].width = "10.5"
ws = wb.worksheets[0]
for i in range(1,ws.max_row+1):
    ws = wb.worksheets[0]
    data_list = []
    data_list.append(ws.cell(i, 1).value)
    data_list.append(ws.cell(i, 2).value)
    data_list.append(ws.cell(i, 3).value)
    data_list.append(ws.cell(i, 7).value)
    data_list.append(ws.cell(i, 8).value)
    data_list.append(ws.cell(i, 9).value)
    if (ws.cell(i,6).value == "叠彩区" or  ws.cell(i,6).value == "灵川县" ) and  "A" in ws.cell(i,3).value:
            ws = wb['叠彩-灵川A']
            ws.append(data_list)
    elif (ws.cell(i,6).value == "叠彩区" or  ws.cell(i,6).value == "灵川县") and "B" in ws.cell(i,3).value :
            ws = wb['叠彩-灵川B']
            ws.append(data_list)
    elif (ws.cell(i,6).value == "叠彩区" or  ws.cell(i,6).value == "灵川县" ) and  "C" in ws.cell(i,3).value:
            ws = wb['叠彩-灵川C']
            ws.append(data_list)
    elif (ws.cell(i,6).value == "象山区" or  ws.cell(i,6).value == "雁山区") and "A" in ws.cell(i,3).value :
            ws = wb['象山-雁山A']
            ws.append(data_list)
    elif (ws.cell(i,6).value == "象山区" or  ws.cell(i,6).value == "雁山区") and "B" in ws.cell(i,3).value :
            ws = wb['象山-雁山B']
            ws.append(data_list)
    elif ws.cell(i, 6).value == "七星区" and "A" in ws.cell(i, 3).value:
            ws = wb['七星A']
            ws.append(data_list)
    elif ws.cell(i,6).value == "七星区" and  "B" in ws.cell(i,3).value :
            ws = wb['七星B']
            ws.append(data_list)
    elif ws.cell(i, 6).value == "秀峰区" and "A" in ws.cell(i, 3).value:
            ws = wb['秀峰A']
            ws.append(data_list)
    elif ws.cell(i,6).value == "秀峰区" and  "B" in ws.cell(i,3).value :
            ws = wb['秀峰B']
            ws.append(data_list)
    elif ws.cell(i, 6).value == "临桂区" and "A" in ws.cell(i, 3).value:
            ws = wb['临桂A']
            ws.append(data_list)
    elif ws.cell(i,6).value == "临桂区" and  "B" in ws.cell(i,3).value :
            ws = wb['临桂B']
            ws.append(data_list)

for i in wb.sheetnames:
    if i == '总':
        continue
    else:
        ws = wb[i]
        if ws.max_row < 3 :
            wb.remove(ws)



'''
ws.delete_cols(3)
ws.delete_cols(3)
ws.delete_cols(3)
'''
wb.save(r'C:\Users\Administrator\Desktop\自送202301302014(1).xlsx')
wb.close()
