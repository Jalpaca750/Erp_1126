import datetime
import getpass
import os

import pandas as pd
import pymysql
from Aging_new import e_mali_send

conn = pymysql.connect(
    host="39.99.217.158",
    user="fuli",
    password="X9yV7!kSqwyTeHso",
    database="fuli"
    # charset='utf8mb4'  # 推荐使用utf8mb4字符集
)
username = getpass.getuser()
def mysql(select):

    # 创建一个cursor对象
    cursor = conn.cursor()

    # 执行SQL查询
    cursor.execute(select)

    # 获取查询结果
    results = cursor.fetchall()
    return results
def to_excel_self(df,filename): #自有物流的表格
    try:
        if df.empty:
            pass
        else:
            with pd.ExcelWriter(f'C:\\Users\\{username}\\Desktop\\{filename}{now_str}.xlsx') as writer:
                for district in df['县/区'].unique():
                    district_df = df[df['县/区'] == district]
                    district_df.to_excel(writer, sheet_name=district, index=False)
            filepath = f'C:\\Users\\{username}\\Desktop\\{filename}{now_str}.xlsx'
            return filepath
    except Exception as e:
        print(f"发生异常：{e}")
def to_excel_sf(df,filename): #顺丰/自提表格
    try:
        if df.empty:
            pass
        else:
            with pd.ExcelWriter(f'C:\\Users\\{username}\\Desktop\\{filename}{now_str}.xlsx') as writer:
                    df.to_excel(writer, sheet_name=filename, index=False)
            filepath = f'C:\\Users\\{username}\\Desktop\\{filename}{now_str}.xlsx'
            return filepath
    except Exception as e:
        print(f"发生异常：{e}")
if __name__ == '__main__':
    now = datetime.datetime.now()
    now_str  = now.strftime('%Y%m%d%X').replace(":","")
    print(f'开始取出所有待处理的订单,当前时间:{now}')
    print('开始查找桌面是否有之前的表格')
    #-----先把之前的文件清除-----
    keywords = ["套餐", "自提"]
    directory = f'C:\\USERS\\{username}\\Desktop\\'
    # 获取当前目录下所有文件
    files = os.listdir(directory)
    # 遍历所有文件，找到符合条件的文件并删除
    for file in files:
        for keyword in keywords:
            if keyword in file:
                file_path = os.path.join(directory, file)
                if not os.path.isfile(file_path):
                    print(f"文件不存在: {file_path}")
                    continue
                try:
                    os.remove(file_path)
                    print(f"已删除文件: {file_path}")
                except Exception as e:
                    print(f"删除文件失败: {file_path} ({e})")
    columns = ["账号","订单号","商品名称","收货人","联系电话","省","市","县/区","地址","物流方式","状态","订单创建时间","物流单号","备注","取出状态"]
    print('----开始处理自有物流配送的单据----')
    #--------开始自有物流配送单据处理---------
    #取出所有需要配送的物流订单号
    select_wl = r"SELECT username,order_no,item_name,receiver,phone,province,city,district,address,shipping_type,state,create_time,tracking_number,remarks,remarks_1 From sales_order_V WHERE  state = 2 AND shipping_type = 1 AND remarks_1 is null "
    result_wl = mysql(select_wl)
    df_wl = pd.DataFrame(result_wl,columns=columns)
    pattern = r'公安局|公安|大队|支队|分局|公安.*局|义宁路6号|义宁路六号|三多路1号|三多路一号|派出.*所'

    #取出自有物流配送的A套餐
    self_df_a = df_wl[(df_wl['商品名称'] == "套餐A") &
                     (df_wl['市'] == "桂林市") &
                     (~df_wl['县/区'].str.contains("县|雁山区") | df_wl['县/区'].str.contains("灵川县")) &
                     (df_wl['地址'].str.contains(pattern))]
    #取出自有物流配送的B套餐
    self_df_b = df_wl[(df_wl['商品名称'] == "套餐B") &
                     (df_wl['市'] == "桂林市") &
                     (~df_wl['县/区'].str.contains("县|雁山区") | df_wl['县/区'].str.contains("灵川县")) &
                     (df_wl['地址'].str.contains(pattern))]
    #把取出的套餐输出成EXCEL表格
    file_name_self_a = '自有物流配送A套餐'
    file_name_self_b = '自有物流配送B套餐'
    file_path_self_a = to_excel_self(self_df_a,file_name_self_a)
    file_path_self_b = to_excel_self(self_df_b,file_name_self_b)
    filepaths = []
    filepaths.append(file_path_self_a)
    filepaths.append(file_path_self_b)
    #e_mali_send('adlscmage@hotmail.com','Zjy20120106','57655316@qq.com',f'桂林市公安局2024年春节福利配送清单{now}',filepaths)
    print('---自有物流配送单据处理完毕---')

    print('---开始处理顺丰配送的单据---')
    #-------开始顺丰的单据处理---------
    #取出顺丰配送的A套餐
    sf_df_a = df_wl[(df_wl['商品名称'] == "套餐A")  & ~df_wl['订单号'].isin(self_df_a['订单号'])]
    #取出顺丰配送的B套餐
    sf_df_b = df_wl[(df_wl['商品名称'] == "套餐B")  & ~df_wl['订单号'].isin(self_df_b['订单号'])]
    #把取出的顺丰配送的数据输出到EXCEL
    filename_sf_a = '2024公安福利顺丰配送清单A套餐'
    filename_sf_b = '2024公安福利顺丰配送清单B套餐'
    file_path_sf_a = to_excel_sf(sf_df_a,filename_sf_a)
    file_path_sf_b = to_excel_sf(sf_df_b,filename_sf_b)
    #把EXCEL 通过邮件发送给顺丰相关人
    filepaths = []
    filepaths.append(file_path_sf_a)
    filepaths.append(file_path_sf_b)
    #e_mali_send('adlscmage@hotmail.com','Zjy20120106','57655316@qq.com',f'桂林市公安局2024年春节福利配送清单{now}',filepaths)
    print('---自有物流配送单据处理完毕---')


    print('---开始处理自提的单据---')
    #------开始自提单据处理-------
    select_zt = r"SELECT username,order_no,item_name,receiver,phone,shipping_type,state,create_time,remarks From sales_order_V WHERE  state = 2 AND shipping_type = 2 AND remarks_1 is null "
    result_zt = mysql(select_zt)
    columns_zt = ["账号","订单号","商品名称","收货人","联系电话","物流方式","状态","订单创建时间","备注"]
    df_zt = pd.DataFrame(result_zt,columns=columns_zt)
    df_zt = df_zt.sort_values(by='账号')
    #自提单据取出并保存成EXCEL
    file_name_zt = '桂林市公安局2024年春节福利自提清单'
    file_path_zt  = to_excel_sf(df_zt,file_name_zt)
    filepaths = [file_path_zt]
    #把自提单表格发送给小唐
    #e_mali_send('adlscmage@hotmail.com','Zjy20120106','2694137357@qq.com',f'桂林市公安局2024年春节福利自提清单截至{now}',filepaths)
    print('---自提单据处理完毕---')


    print('---开始更新数据库,给已取出的单据标记为1---')

    #更新数据库,把已取出的单据做上标记,标记为1,否则null
    try:
        with conn.cursor() as cursor:
            sf_a = sf_df_a['订单号'].to_list()
            sf_b = sf_df_b['订单号'].to_list()
            sf = sf_a + sf_b
            self_a = self_df_a['订单号'].to_list()
            self_b = self_df_b['订单号'].to_list()
            self = self_a + self_b
            zt = df_zt['订单号'].to_list()
            # 执行更新操作
            if len(sf) != 0 :
                order_list = sf
                values = ','.join(['%s'] * len(order_list))
                sql = r"UPDATE sales_order SET remarks_1 = '顺丰配送' WHERE order_no IN ({})".format(values)
                cursor.execute(sql,order_list)
                affected_rows = cursor.rowcount
                print(f"更新成功，受影响的行数：{affected_rows}")
            if len(self) != 0:
                order_list = self
                values = ','.join(['%s'] * len(order_list))
                sql = r"UPDATE sales_order SET remarks_1 = '物流配送' WHERE order_no IN ({})".format(values)
                cursor.execute(sql, order_list)
                affected_rows = cursor.rowcount
                print(f"更新成功，受影响的行数：{affected_rows}")
            if len(zt) != 0 :
                order_list = zt
                values = ','.join(['%s'] * len(order_list))
                sql = r"UPDATE sales_order SET remarks_1 = '自提' WHERE order_no IN ({})".format(values)
                cursor.execute(sql, order_list)
            # 获取受影响的行数
                affected_rows = cursor.rowcount
                print(f"更新成功，受影响的行数：{affected_rows}")

        # 提交事务
        conn.commit()
        with conn.cursor() as cursor:
            order_list = sf+self+zt
            values = ','.join(['%s'] * len(order_list))
            sql = r"SELECT * FROM sales_order WHERE order_no IN ({})".format(values)
            cursor.execute(sql,order_list)
            updated_rows = cursor.fetchall()
            print("已更新的行:")
            for row in updated_rows:
                print(row)
    except Exception as e:
        print(f"更新失败: {str(e)}")
        # 回滚事务
        conn.rollback()
    finally:
        # 关闭数据库连接
        conn.close()

    end_time =  datetime.datetime.now()
    cost_second = "{:.2f}".format((end_time - now).total_seconds())
    print(f'---处理完毕,总共耗时{cost_second}秒---')
    #测试提交2.0