import pandas as pd
import pymysql
while True:
    # 连接到 MySQL 数据库
    conn = pymysql.connect(
        host="39.99.217.158",
        user="fuli",
        password="X9yV7!kSqwyTeHso",
        database="fuli")

    try:
        with conn.cursor() as cursor:
            # 输入查询关键词
            keyword = input("请输入查询关键词：")
            # 执行查询操作
            cursor.execute(
                "SELECT * FROM sales_order_V WHERE "
                "username LIKE %s OR "
                "order_no LIKE %s OR "
                "item_name LIKE %s OR "
                "receiver LIKE %s OR "
                "phone LIKE %s OR "
                "province LIKE %s OR "
                "city LIKE %s OR "
                "district LIKE %s OR "
                "address LIKE %s OR "
                "shipping_type LIKE %s OR "
                "state LIKE %s OR "
                "create_time LIKE %s OR "
                "tracking_number LIKE %s OR "
                "remarks LIKE %s OR "
                "remarks_1 LIKE %s",
                (f"%{keyword}%",) * 15  # 重复14次关键词构成元组
            )
            results = cursor.fetchall()
            columns = ['用户账号','订单号','套餐名称','收货人','收货电话','省/自治区','市','地区/县','地址','配送方式','订单状态','下单时间','物流单号','订单备注','物流方式']
            result = pd.DataFrame(results,columns=columns)
            if not result.empty:
                print("查询结果:")
                pd.set_option('display.max_columns', None)
                print(result)
            else:
                print("未找到匹配的结果。")

    except Exception as e:
        print(f"查询失败: {str(e)}")
'''
    finally:
        # 关闭数据库连接
        conn.close()
'''