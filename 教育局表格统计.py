from openpyxl import Workbook
from openpyxl.styles import Alignment
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
import os

# 创建工作簿对象，设置表头信息并保存
wb = Workbook()
ws = wb.active
ws.merge_cells('A1:D1')
cell = ws['A1']
cell.value = '教育系统各学校尚未支付生均公用经费情况统计表'
cell.alignment = Alignment(horizontal='center', vertical='center')
ws.merge_cells('A2:D2')
cell = ws['A2']
cell.value = '单位：元'
cell.alignment = Alignment(horizontal='right', vertical='center')
data_list = ['序号', '学校', '用途摘要', '金额']
ws.append(data_list)
border_style = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
for cell in ws[3]:
    cell.alignment = Alignment(horizontal='center', vertical='center')
wb.save('教育系统各学校2024年尚未支付生均公用经费情况统计表.xlsx')
wb.close()

# 读取数据，处理数据
folder_path = r'C:\\Users\Administrator\Desktop\待处理表格\\'
for root, dirs, files in os.walk(folder_path):
    for file in files:
        if file.endswith(".xlsx"):
            file_path = os.path.join(root, file)
            workbook = load_workbook(file_path)
            data_pd = pd.read_excel(file_path)
            try:
                start_row = data_pd[data_pd['Unnamed: 1'].notnull()].index[0]
                data_pd = data_pd[start_row:]
                new_header = data_pd.iloc[0]
                data_pd = data_pd[1:]
                data_pd.columns = new_header
                data_pd['金额'] = pd.to_numeric(data_pd['金额'], errors='coerce')
                # 获取最后一行的索引
                last_row_index = data_pd.index[-1]
                # 使用 at 方法将最后一行第一列的值改为'小计'
                data_pd.at[last_row_index, data_pd.columns[0]] = '小计'
            except IndexError:
                print("数据存在问题，无法按预期处理")
            # 加载已有的 Excel 文件
            workbook = load_workbook('教育系统各学校2024年尚未支付生均公用经费情况统计表.xlsx')
            sheet = workbook.active
            # 将数据逐行添加到现有 Excel 文件中
            data_pd.dropna(how='all')
            for index, row in data_pd.iterrows():
                sheet.append(list(row))
            max_row = sheet.max_row
            sheet.merge_cells(f'A{max_row}:B{max_row}')
            cell = sheet[f'A{max_row}']
            cell.value = '小计'
            cell.alignment = Alignment(horizontal='center', vertical='center')
            # 保存修改后的 Excel 文件
            workbook.save('教育系统各学校2024年尚未支付生均公用经费情况统计表.xlsx')
            # 从第四行开始合并单元格（跳过小计）
            prev_value = None
            start_merge_row = None
            for row in sheet.iter_rows(min_row=4):
                if row[0].value == '小计':
                    continue
                if prev_value is None:
                    prev_value = row[1].value
                    start_merge_row = row[1].row
                    start_row  = start_merge_row
                elif prev_value!= row[1].value:
                    sheet.merge_cells(start_row=start_merge_row, start_column=2, end_row=row[1].row - 1, end_column=2)
                    prev_value = row[1].value
                    start_merge_row = row[1].row
                    # 调整B列的宽度
                    cell_value = sheet[f'B{start_row}'].value
                    sheet[f'B{start_row}'].alignment = Alignment(horizontal='center', vertical='center')
                    column_letter = get_column_letter(sheet[f'B{start_row}'].column)
                    b_width = len(str(cell_value)) + 10
                    sheet.column_dimensions[column_letter].width = b_width
                    # 调整C列宽度
                    c_width_max = 0
                    for cell in sheet['C']:
                        if cell.value:
                            width = len(str(cell.value))
                            if width > c_width_max:
                                c_width_max = width
                                c_width = c_width_max + 30
                    sheet.column_dimensions['C'].width = c_width
            # 处理最后一组相同值的合并
            if start_merge_row is not None:
                sheet.merge_cells(start_row=start_merge_row, start_column=2, end_row=sheet.max_row - 1, end_column=2)
            workbook.save('教育系统各学校2024年尚未支付生均公用经费情况统计表.xlsx')
