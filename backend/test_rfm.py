import pandas as pd
import sqlite3
from analyzer import perform_customer_analysis

# 连接数据库并读取数据
conn = sqlite3.connect('snack_sales.db')
df = pd.read_sql_query("SELECT * FROM sales", conn)
conn.close()

print(f"读取到销售数据: {len(df)} 条")
print("前5条数据:")
print(df.head())

# 执行RFM分析
try:
    rfm_data = perform_customer_analysis(df)
    print(f"RFM分析完成，结果数量: {len(rfm_data)}")
    print("前3条结果:")
    for i, item in enumerate(rfm_data[:3]):
        print(f"  {i+1}. {item}")
except Exception as e:
    import traceback
    print(f"RFM分析出错: {str(e)}")
    print(traceback.format_exc())