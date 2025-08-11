import pymysql
import pandas as pd
'''
connection = pymysql.connect(
    host='111.59.117.249,3143',
    user='sa',
    password='2021!QAZ2wsx#EDC',
    database='F10BMS')
'''
columns = ["poNo", "CustID", "Remarks", "YZStockFlag", "AuditingFlag", "AuditingStatus", "AuditingPICFlag", "CostsID", "IsCreditAuditing", "IsCreditAuditResult", "PaidState", "LinkMan", "Phone", "OrderNo", "boneOrdNo", "bonePkgId", "boneOrdId", "CreateDate", "SendDate", "SendTime", "SendAddr", "WebName", "DeptNo", "SendFlag", "BillSts", "SalesID", "CreatorID", "PFlag", "SourceFlag", "SendID", "orderreninfo"]
df = pd.DataFrame(columns=columns)