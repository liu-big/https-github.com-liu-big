import sqlite3
import pandas as pd
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from datetime import datetime, timedelta
import json
import os
from sales_analysis import calculate_daily_sales, category_sales_ratio, region_sales_distribution, get_top_products, analyze_customer_age_groups
from analyzer import perform_customer_analysis, perform_association_analysis
from scraper import generate_sales_data, scrape_product_data, scrape_customer_data
from models import init_db, verify_user, add_product, get_products, update_product, delete_product, add_customer, get_customers, update_customer, delete_customer, add_sale, get_sales, update_sale, delete_sale
from report_generator import generate_sales_report_data, generate_customer_report_data, generate_product_report_data

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 初始化数据库
init_db()

@app.route('/api/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    user = verify_user(username, password)
    if user:
        return jsonify({
            'success': True,
            'user': {
                'id': user[0],
                'username': user[1],
                'role': user[3]
            }
        })
    else:
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401

@app.route('/api/dashboard/stats')
def dashboard_stats():
    """获取仪表板统计数据"""
    try:
        conn = sqlite3.connect('snack_sales.db')
        
        # 获取销售总额
        total_sales_cursor = conn.execute("SELECT SUM(amount) FROM sales")
        total_sales = total_sales_cursor.fetchone()[0] or 0
        
        # 获取订单总数
        total_orders_cursor = conn.execute("SELECT COUNT(*) FROM sales")
        total_orders = total_orders_cursor.fetchone()[0]
        
        # 获取客户总数
        total_customers_cursor = conn.execute("SELECT COUNT(*) FROM customer")
        total_customers = total_customers_cursor.fetchone()[0]
        
        # 获取热销商品
        top_products_df = pd.read_sql_query("""
            SELECT product_id, SUM(quantity) as total_quantity, SUM(amount) as total_amount
            FROM sales 
            GROUP BY product_id 
            ORDER BY total_amount DESC 
            LIMIT 5
        """, conn)
        
        conn.close()
        
        # 计算增长率（模拟）
        growth_rate = round((total_sales / 10000) * 100, 2)
        
        return jsonify({
            'totalSales': total_sales,
            'totalOrders': total_orders,
            'totalCustomers': total_customers,
            'growthRate': growth_rate,
            'topProducts': top_products_df.to_dict('records')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/report/generate', methods=['POST'])
def generate_report():
    """生成报告"""
    try:
        data = request.get_json()
        report_type = data.get('type')
        format_type = data.get('format', 'pdf')
        start_date = data.get('startDate')
        end_date = data.get('endDate')
        
        # 生成报告数据
        chinese_name = data.get('name', f'销售分析报告_{datetime.now().strftime("%Y%m%d")}')
        # 使用英文文件名避免编码问题，添加时间戳确保唯一性
        english_filename = f'snack_sales_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
        report_data = {
            'name': chinese_name,
            'type': report_type,
            'startDate': start_date,
            'endDate': end_date,
            'content': data.get('content', ['charts', 'tables', 'summary']),
            'generated_at': datetime.now().isoformat()
        }
        
        if format_type == 'pdf':
            # 生成PDF报告
            from report_generator import generate_pdf_report
            pdf_content = generate_pdf_report(report_data, report_type)
            # 使用英文文件名避免编码问题
            return Response(
                pdf_content,
                mimetype='application/pdf',
                headers={
                    'Content-Disposition': f'attachment; filename="{english_filename}.pdf"'
                }
            )
        elif format_type == 'excel':
            # 生成Excel报告 (CSV格式)
            from report_generator import generate_excel_report
            csv_content = generate_excel_report(report_data, report_type)
            # 使用英文文件名避免编码问题
            return Response(
                csv_content,
                mimetype='text/csv',
                headers={
                    'Content-Disposition': f'attachment; filename="{english_filename}.csv"'
                }
            )
        elif format_type == 'word':
            # 生成Word报告
            from report_generator import generate_word_report
            word_content = generate_word_report(report_data, report_type)
            # 使用英文文件名避免编码问题
            return Response(
                word_content,
                mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                headers={
                    'Content-Disposition': f'attachment; filename="{english_filename}.docx"'
                }
            )
        else:
            # 返回JSON格式的报告数据
            return jsonify({
                'success': True,
                'data': report_data
            })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/report/download', methods=['POST'])
def download_report():
    """下载报告"""
    try:
        data = request.get_json()
        report_data = data.get('report_data')
        format_type = data.get('format', 'pdf')
        
        # 这里应该根据format_type生成相应的文件内容
        # 现在我们只是返回数据，让前端处理文件生成
        return jsonify({
            'success': True,
            'report_data': report_data,
            'format': format_type
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products', methods=['GET'])
def products():
    """获取所有商品"""
    try:
        products_list = get_products()
        return jsonify(products_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products', methods=['POST'])
def add_product_route():
    """添加商品"""
    try:
        data = request.get_json()
        name = data.get('name')
        category = data.get('category')
        price = data.get('price')
        specification = data.get('specification')
        
        add_product(name, category, price, specification)
        return jsonify({'message': '商品添加成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product_route(product_id):
    """更新商品"""
    try:
        data = request.get_json()
        name = data.get('name')
        category = data.get('category')
        price = data.get('price')
        specification = data.get('specification')
        
        update_product(product_id, name, category, price, specification)
        return jsonify({'message': '商品更新成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product_route(product_id):
    """删除商品"""
    try:
        delete_product(product_id)
        return jsonify({'message': '商品删除成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers', methods=['GET'])
def customers():
    """获取所有客户"""
    try:
        customers_list = get_customers()
        return jsonify(customers_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers', methods=['POST'])
def add_customer_route():
    """添加客户"""
    try:
        data = request.get_json()
        gender = data.get('gender')
        age = data.get('age')
        
        add_customer(gender, age)
        return jsonify({'message': '客户添加成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers/<int:customer_id>', methods=['PUT'])
def update_customer_route(customer_id):
    """更新客户"""
    try:
        data = request.get_json()
        gender = data.get('gender')
        age = data.get('age')
        
        update_customer(customer_id, gender, age)
        return jsonify({'message': '客户更新成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/customers/<int:customer_id>', methods=['DELETE'])
def delete_customer_route(customer_id):
    """删除客户"""
    try:
        delete_customer(customer_id)
        return jsonify({'message': '客户删除成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sales', methods=['GET'])
def sales():
    """获取所有销售记录"""
    try:
        sales_list = get_sales()
        return jsonify(sales_list)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sales', methods=['POST'])
def add_sale_route():
    """添加销售记录"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        user_id = data.get('user_id')
        sale_time = data.get('sale_time')
        quantity = data.get('quantity')
        amount = data.get('amount')
        channel = data.get('channel')
        region = data.get('region')
        
        add_sale(product_id, user_id, sale_time, quantity, amount, channel, region)
        return jsonify({'message': '销售记录添加成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sales/<int:sale_id>', methods=['PUT'])
def update_sale_route(sale_id):
    """更新销售记录"""
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        user_id = data.get('user_id')
        sale_time = data.get('sale_time')
        quantity = data.get('quantity')
        amount = data.get('amount')
        channel = data.get('channel')
        region = data.get('region')
        
        update_sale(sale_id, product_id, user_id, sale_time, quantity, amount, channel, region)
        return jsonify({'message': '销售记录更新成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sales/<int:sale_id>', methods=['DELETE'])
def delete_sale_route(sale_id):
    """删除销售记录"""
    try:
        delete_sale(sale_id)
        return jsonify({'message': '销售记录删除成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/sales/trend')
def sales_trend():
    """获取销量趋势数据"""
    try:
        conn = sqlite3.connect('snack_sales.db')
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        trend_data = calculate_daily_sales(df)
        
        return jsonify(trend_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/category/ratio')
def category_ratio():
    """获取品类占比数据"""
    try:
        conn = sqlite3.connect('snack_sales.db')
        df = pd.read_sql_query("""
            SELECT s.*, p.category 
            FROM sales s 
            JOIN product p ON s.product_id = p.id
        """, conn)
        conn.close()
        
        ratio_data = category_sales_ratio(df)
        
        return jsonify(ratio_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/region/distribution')
def region_distribution():
    """获取区域销售分布数据"""
    try:
        conn = sqlite3.connect('snack_sales.db')
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        distribution_data = region_sales_distribution(df)
        
        return jsonify(distribution_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/product/top')
def top_products():
    """获取热销商品数据"""
    try:
        conn = sqlite3.connect('snack_sales.db')
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        top_data = get_top_products(df)
        
        # 关联商品信息
        conn = sqlite3.connect('snack_sales.db')
        products_df = pd.read_sql_query("SELECT * FROM product", conn)
        conn.close()
        
        # 合并数据
        top_df = pd.DataFrame(top_data)
        result_df = top_df.merge(products_df, left_on='product_id', right_on='id', how='left')
        
        return jsonify(result_df.to_dict('records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/customer/age')
def customer_age_analysis():
    """获取客户年龄组分析数据"""
    try:
        conn = sqlite3.connect('snack_sales.db')
        df = pd.read_sql_query("""
            SELECT s.*, c.age 
            FROM sales s 
            JOIN customer c ON s.user_id = c.id
        """, conn)
        conn.close()
        
        age_data = analyze_customer_age_groups(df)
        
        return jsonify(age_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/customer/rfm')
def customer_rfm():
    """获取RFM客户分群结果"""
    try:
        print("开始RFM分析...")
        conn = sqlite3.connect('snack_sales.db')
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        print(f"读取到销售数据: {len(df)} 条")
        
        # 确保数据不为空
        if df.empty:
            print("销售数据为空")
            return jsonify([]), 200
            
        print("开始执行客户分析...")
        rfm_data = perform_customer_analysis(df)
        print(f"RFM分析完成，结果数量: {len(rfm_data)}")
        
        return jsonify(rfm_data)
    
    except Exception as e:
        import traceback
        error_msg = f"RFM分析错误: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)  # 添加调试信息
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/preference/association')
def preference_association():
    """获取商品关联分析数据"""
    try:
        conn = sqlite3.connect('snack_sales.db')
        df = pd.read_sql_query("SELECT * FROM sales", conn)
        conn.close()
        
        association_data = perform_association_analysis(df)
        
        return jsonify(association_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/scrape/data', methods=['POST'])
def scrape_data():
    """爬取并生成新的销售数据"""
    try:
        # 获取请求参数
        data = request.get_json()
        num_records = data.get('num_records', 100)
        
        # 生成新数据
        sales, products = generate_sales_data(num_records)
        customers = scrape_customer_data()
        
        # 保存到数据库
        conn = sqlite3.connect('snack_sales.db')
        
        # 插入产品数据
        for product in products:
            conn.execute("""
                INSERT OR REPLACE INTO product (id, name, category, price, specification) 
                VALUES (?, ?, ?, ?, ?)
            """, (product['id'], product['name'], product['category'], product['price'], product['specification']))
        
        # 插入客户数据
        for customer in customers:
            conn.execute("""
                INSERT OR REPLACE INTO customer (id, gender, age) 
                VALUES (?, ?, ?)
            """, (customer['id'], customer['gender'], customer['age']))
        
        # 插入销售数据
        for sale in sales:
            conn.execute("""
                INSERT OR REPLACE INTO sales 
                (id, product_id, user_id, sale_time, quantity, amount, channel, region) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (sale['id'], sale['product_id'], sale['user_id'], sale['sale_time'], 
                  sale['quantity'], sale['amount'], sale['channel'], sale['region']))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': f'数据爬取成功，新增 {len(sales)} 条销售记录',
            'sales_count': len(sales),
            'products_count': len(products),
            'customers_count': len(customers)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)