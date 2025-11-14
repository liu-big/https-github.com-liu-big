import sqlite3
import hashlib
from datetime import datetime

def init_db():
    """初始化数据库"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    ''')
    
    # 创建产品表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS product (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            specification TEXT
        )
    ''')
    
    # 创建客户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customer (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            gender TEXT,
            age INTEGER
        )
    ''')
    
    # 创建销售表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            sale_time TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            amount REAL NOT NULL,
            channel TEXT,
            region TEXT
        )
    ''')
    
    # 创建分析结果表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_result (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_type TEXT NOT NULL,
            result_data TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    
    conn.commit()
    
    # 创建默认管理员账户
    cursor.execute("SELECT * FROM user WHERE username = 'admin'")
    admin = cursor.fetchone()
    if not admin:
        # 使用简单哈希存储密码（实际应用中应使用更安全的方法）
        password_hash = hashlib.md5('admin123'.encode()).hexdigest()
        cursor.execute(
            "INSERT INTO user (username, password, role) VALUES (?, ?, ?)",
            ('admin', password_hash, 'admin')
        )
        conn.commit()
    
    conn.close()

def verify_user(username, password):
    """验证用户"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM user WHERE username = ?",
        (username,)
    )
    
    user = cursor.fetchone()
    conn.close()
    
    # 如果用户存在，验证密码
    if user:
        # 数据库中存储的是加密后的密码
        stored_password = user[2]
        # 使用werkzeug.security检查密码
        from werkzeug.security import check_password_hash
        if check_password_hash(stored_password, password):
            return user
    
    return None

# 产品相关操作
def get_products():
    """获取所有产品"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM product")
    products = cursor.fetchall()
    conn.close()
    
    # 转换为字典列表
    result = []
    for product in products:
        result.append({
            'id': product[0],
            'name': product[1],
            'category': product[2],
            'price': product[3],
            'specification': product[4]
        })
    
    return result

def add_product(name, category, price, specification):
    """添加产品"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO product (name, category, price, specification) VALUES (?, ?, ?, ?)",
        (name, category, price, specification)
    )
    conn.commit()
    conn.close()

def update_product(product_id, name, category, price, specification):
    """更新产品"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE product SET name=?, category=?, price=?, specification=? WHERE id=?",
        (name, category, price, specification, product_id)
    )
    conn.commit()
    conn.close()

def delete_product(product_id):
    """删除产品"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM product WHERE id=?", (product_id,))
    conn.commit()
    conn.close()

# 客户相关操作
def get_customers():
    """获取所有客户"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customer")
    customers = cursor.fetchall()
    conn.close()
    
    # 转换为字典列表
    result = []
    for customer in customers:
        result.append({
            'id': customer[0],
            'gender': customer[1],
            'age': customer[2]
        })
    
    return result

def add_customer(gender, age):
    """添加客户"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customer (gender, age) VALUES (?, ?)",
        (gender, age)
    )
    conn.commit()
    conn.close()

def update_customer(customer_id, gender, age):
    """更新客户"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE customer SET gender=?, age=? WHERE id=?",
        (gender, age, customer_id)
    )
    conn.commit()
    conn.close()

def delete_customer(customer_id):
    """删除客户"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customer WHERE id=?", (customer_id,))
    conn.commit()
    conn.close()

# 销售相关操作
def get_sales():
    """获取所有销售记录"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sales")
    sales = cursor.fetchall()
    conn.close()
    
    # 转换为字典列表
    result = []
    for sale in sales:
        result.append({
            'id': sale[0],
            'product_id': sale[1],
            'user_id': sale[2],
            'sale_time': sale[3],
            'quantity': sale[4],
            'amount': sale[5],
            'channel': sale[6],
            'region': sale[7]
        })
    
    return result

def add_sale(product_id, user_id, sale_time, quantity, amount, channel, region):
    """添加销售记录"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sales (product_id, user_id, sale_time, quantity, amount, channel, region) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (product_id, user_id, sale_time, quantity, amount, channel, region)
    )
    conn.commit()
    conn.close()

def update_sale(sale_id, product_id, user_id, sale_time, quantity, amount, channel, region):
    """更新销售记录"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE sales SET product_id=?, user_id=?, sale_time=?, quantity=?, amount=?, channel=?, region=? WHERE id=?",
        (product_id, user_id, sale_time, quantity, amount, channel, region, sale_id)
    )
    conn.commit()
    conn.close()

def delete_sale(sale_id):
    """删除销售记录"""
    conn = sqlite3.connect('snack_sales.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sales WHERE id=?", (sale_id,))
    conn.commit()
    conn.close()