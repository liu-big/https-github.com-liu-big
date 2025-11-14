import pandas as pd
import json

def calculate_daily_sales(df):
    """
    计算日均销量
    """
    # 确保sale_time是datetime类型
    df['sale_time'] = pd.to_datetime(df['sale_time'])
    
    # 按日期分组计算销量
    daily_sales = df.groupby(df['sale_time'].dt.date).agg({
        'quantity': 'sum',
        'amount': 'sum'
    }).reset_index()
    
    # 重命名列
    daily_sales.columns = ['date', 'quantity', 'amount']
    
    # 转换日期格式
    daily_sales['date'] = daily_sales['date'].astype(str)
    
    return daily_sales.to_dict('records')

def category_sales_ratio(df):
    """
    计算品类占比
    """
    # 需要关联商品信息获取品类
    # 先连接product表获取category信息
    # 这里我们假设df已经包含了category列
    
    if 'category' not in df.columns:
        # 如果没有category列，使用默认值
        df['category'] = '未知品类'
    
    category_sales = df.groupby('category').agg({
        'amount': 'sum'
    }).reset_index()
    
    # 计算占比
    total_amount = category_sales['amount'].sum()
    category_sales['ratio'] = category_sales['amount'] / total_amount * 100
    
    return category_sales.to_dict('records')

def region_sales_distribution(df):
    """
    计算区域销售额分布
    """
    region_sales = df.groupby('region').agg({
        'amount': 'sum',
        'quantity': 'sum'
    }).reset_index()
    
    return region_sales.to_dict('records')

def get_top_products(df, top_n=5):
    """
    获取销量前N的商品
    """
    product_sales = df.groupby('product_id').agg({
        'quantity': 'sum',
        'amount': 'sum'
    }).reset_index()
    
    # 按销量排序
    top_products = product_sales.nlargest(top_n, 'quantity')
    
    return top_products.to_dict('records')

def analyze_customer_age_groups(df):
    """
    分析客户年龄组分布
    """
    # 这里需要连接customer表获取age信息
    # 假设df中已经包含了age列
    
    if 'age' not in df.columns:
        # 如果没有age列，创建默认值
        df['age'] = 30
    
    # 按年龄组分组
    bins = [0, 18, 25, 35, 45, 55, 100]
    labels = ['0-18', '19-25', '26-35', '36-45', '46-55', '55+']
    df['age_group'] = pd.cut(df['age'], bins=bins, labels=labels, right=False)
    
    age_group_sales = df.groupby('age_group').agg({
        'amount': 'sum',
        'user_id': 'count'
    }).reset_index()
    
    age_group_sales.columns = ['age_group', 'amount', 'count']
    
    return age_group_sales.to_dict('records')