import requests
from bs4 import BeautifulSoup
import pandas as pd
import random
import time
import json
from datetime import datetime, timedelta
import re

# 模拟用户代理列表
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15'
]

# 常见零食品类
SNACK_CATEGORIES = [
    '薯片', '坚果', '糖果', '巧克力', '饼干', 
    '膨化食品', '肉干', '果冻', '口香糖', '饮料'
]

# 常见零食名称
SNACK_NAMES = {
    '薯片': ['原味薯片', '烧烤味薯片', '番茄味薯片', '海苔味薯片', '麻辣薯片'],
    '坚果': ['开心果', '夏威夷果', '核桃仁', '腰果', '杏仁'],
    '糖果': ['大白兔奶糖', '阿尔卑斯糖', '棒棒糖', '软糖', '薄荷糖'],
    '巧克力': ['牛奶巧克力', '黑巧克力', '白巧克力', '夹心巧克力', '松露巧克力'],
    '饼干': ['苏打饼干', '曲奇饼干', '消化饼干', '夹心饼干', '威化饼'],
    '膨化食品': ['虾条', '爆米花', '玉米棒', '妙脆角', '雪饼'],
    '肉干': ['牛肉干', '猪肉脯', '鸡肉丝', '鱼片', '鸭脖'],
    '果冻': ['水果果冻', '布丁', '龟苓膏', '椰果', '爱玉'],
    '口香糖': ['木糖醇口香糖', '薄荷口香糖', '水果口香糖', '泡泡糖', '无糖口香糖'],
    '饮料': ['碳酸饮料', '果汁', '茶饮料', '功能饮料', '矿泉水']
}

# 常见地区
REGIONS = ['北京', '上海', '广州', '深圳', '杭州', '南京', '成都', '武汉', '西安', '长沙']

# 销售渠道
CHANNELS = ['线上', '线下']

def get_random_user_agent():
    """获取随机用户代理"""
    return random.choice(USER_AGENTS)

def scrape_product_data():
    """
    模拟爬取产品数据
    实际应用中可以爬取电商平台的商品信息
    """
    products = []
    product_id = 1
    
    for category in SNACK_CATEGORIES:
        for name in SNACK_NAMES[category]:
            # 随机价格和规格
            price = round(random.uniform(5.0, 50.0), 1)
            specifications = ['100g', '200g', '300g', '500g', '1kg']
            specification = random.choice(specifications)
            
            products.append({
                'id': product_id,
                'name': name,
                'category': category,
                'price': price,
                'specification': specification
            })
            product_id += 1
    
    return products

def generate_sales_data(num_records=1000):
    """
    生成销售数据
    """
    sales = []
    
    # 获取产品数据
    products = scrape_product_data()
    
    # 生成销售记录
    for i in range(num_records):
        # 随机选择产品
        product = random.choice(products)
        
        # 随机生成用户ID
        user_id = random.randint(1, 100)
        
        # 随机生成销售时间（最近30天内）
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        sale_time = start_date + timedelta(
            seconds=random.randint(0, int((end_date - start_date).total_seconds()))
        )
        
        # 随机生成数量和金额
        quantity = random.randint(1, 10)
        amount = round(product['price'] * quantity, 2)
        
        # 随机选择地区和渠道
        region = random.choice(REGIONS)
        channel = random.choice(CHANNELS)
        
        sales.append({
            'id': i + 1,
            'product_id': product['id'],
            'user_id': user_id,
            'sale_time': sale_time.strftime('%Y-%m-%d %H:%M:%S'),
            'quantity': quantity,
            'amount': amount,
            'channel': channel,
            'region': region
        })
    
    return sales, products

def scrape_customer_data():
    """
    生成客户数据
    """
    customers = []
    
    for i in range(100):
        # 随机生成性别和年龄
        gender = random.choice(['男', '女'])
        age = random.randint(18, 65)
        
        customers.append({
            'id': i + 1,
            'gender': gender,
            'age': age
        })
    
    return customers

def save_to_csv(data, filename):
    """保存数据到CSV文件"""
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False, encoding='utf-8-sig')

def main():
    """主函数"""
    print("开始爬取零食销售数据...")
    
    # 生成产品数据
    print("生成产品数据...")
    products = scrape_product_data()
    save_to_csv(products, 'products.csv')
    print(f"已生成 {len(products)} 条产品数据")
    
    # 生成销售数据
    print("生成销售数据...")
    sales, products = generate_sales_data(1000)
    save_to_csv(sales, 'sales.csv')
    print(f"已生成 {len(sales)} 条销售数据")
    
    # 生成客户数据
    print("生成客户数据...")
    customers = scrape_customer_data()
    save_to_csv(customers, 'customers.csv')
    print(f"已生成 {len(customers)} 条客户数据")
    
    print("数据爬取完成！")

if __name__ == "__main__":
    main()