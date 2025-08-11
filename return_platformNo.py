import pymssql
import pandas as pd
def remove_duplicates_and_save(file_path):
    try:
        # 读取 Excel 文件
        excel_file = pd.ExcelFile(file_path)

        # 获取所有表名
        sheet_names = excel_file.sheet_names

        # 创建一个字典用于存储每个工作表处理后的数据
        result_dict = {}
        for sheet_name in sheet_names:
            # 获取指定工作表中的数据
            df = excel_file.parse(sheet_name)

            # 删除完全重复的行，保留唯一值
            df = df.drop_duplicates()

            # 将处理后的数据存入字典
            result_dict[sheet_name] = df
        # 生成新的文件路径
        import os
        file_dir, file_name = os.path.split(file_path)
        file_base, file_ext = os.path.splitext(file_name)
        new_file_name = f"{file_base}_new{file_ext}"
        new_file_path = os.path.join(file_dir, new_file_name)

        # 检查新文件是否已存在，如果存在则删除
        if os.path.exists(new_file_path):
            os.remove(new_file_path)

        # 将处理后的数据保存到新的 Excel 文件中
        with pd.ExcelWriter(new_file_path) as writer:
            for sheet_name, df in result_dict.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)

        print(f"处理完成，新文件已保存至: {new_file_path}")
        return new_file_path
    except Exception as e:
        print(f"处理过程中出现错误: {e}")
        return None

def sql_connect(sql):
    try:
        db = pymssql.connect(host='111.59.117.249', port=3143, user='sa', password='2021!QAZ2wsx#EDC', database='F10BMS',
                             charset='GBK')
        cursor = db.cursor()
        cursor.execute(sql)
        db.commit()
        # 提交事务
        db.commit()
        print("SQL 语句执行成功")
    except pymssql.Error as e:
        # 回滚事务
            db.rollback()
            print(f"执行 SQL 语句时出现数据库错误: {e}")
    except Exception as e:
            print(f"执行 SQL 语句时出现其他错误: {e}")
    finally:
        if db:
            # 关闭数据库连接
            db.close()

if __name__ == '__main__':
    file_path = input("请输入文件路径：")
    #file_path = r'C:\Users\Administrator\Desktop\待回填单号.xlsx'
    new_file_path = remove_duplicates_and_save(file_path)
    if new_file_path:
        try:
            df = pd.read_excel(new_file_path)
            for index, row in df.iterrows():
                remarks_new = str(row["填入信息"])
                stockno_new = str(row["出库单号"])
                # 修正 SQL 语句，添加单引号
                sql = f'UPDATE F10BMS.dbo.sms_stock SET remarks = remarks + \'{remarks_new}\' WHERE stockno = \'{stockno_new}\''
                sql_connect(sql)
                print(f'{row["出库单号"]} 已更新')
        except Exception as e:
            print(f"处理 Excel 数据时出现错误: {e}")