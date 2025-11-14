import sqlite3
import pandas as pd
from datetime import datetime
import json
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
import os
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

# 注册中文字体（如果存在）
try:
    # 尝试注册微软雅黑字体以支持中文
    if os.path.exists("C:/Windows/Fonts/msyh.ttc"):
        pdfmetrics.registerFont(TTFont('MicrosoftYaHei', 'C:/Windows/Fonts/msyh.ttc'))
        DEFAULT_FONT = 'MicrosoftYaHei'
    else:
        DEFAULT_FONT = 'Helvetica'
except:
    DEFAULT_FONT = 'Helvetica'

def get_sales_data(start_date=None, end_date=None):
    """获取销售数据"""
    conn = sqlite3.connect('snack_sales.db')
    
    # 构建查询语句
    query = "SELECT * FROM sales"
    params = []
    
    if start_date and end_date:
        query += " WHERE sale_time BETWEEN ? AND ?"
        params.extend([start_date, end_date])
    
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    
    return df.to_dict('records')

def get_products_data():
    """获取产品数据"""
    conn = sqlite3.connect('snack_sales.db')
    df = pd.read_sql_query("SELECT * FROM product", conn)
    conn.close()
    
    return df.to_dict('records')

def get_customers_data():
    """获取客户数据"""
    conn = sqlite3.connect('snack_sales.db')
    df = pd.read_sql_query("SELECT * FROM customer", conn)
    conn.close()
    
    return df.to_dict('records')

def get_sales_trend_data(start_date=None, end_date=None):
    """获取销售趋势数据"""
    conn = sqlite3.connect('snack_sales.db')
    
    # 构建查询语句
    query = """
        SELECT DATE(sale_time) as date, 
               SUM(amount) as total_amount, 
               COUNT(*) as order_count
        FROM sales
    """
    params = []
    
    if start_date and end_date:
        query += " WHERE sale_time BETWEEN ? AND ?"
        params.extend([start_date, end_date])
    
    query += " GROUP BY DATE(sale_time) ORDER BY date"
    
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    
    return df.to_dict('records')

def get_category_sales_data():
    """获取品类销售数据"""
    conn = sqlite3.connect('snack_sales.db')
    
    query = """
        SELECT p.category, 
               SUM(s.amount) as total_amount,
               COUNT(*) as order_count
        FROM sales s
        JOIN product p ON s.product_id = p.id
        GROUP BY p.category
        ORDER BY total_amount DESC
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    return df.to_dict('records')

def get_top_products_data(limit=10):
    """获取热销产品数据"""
    conn = sqlite3.connect('snack_sales.db')
    
    query = """
        SELECT p.name, p.category,
               SUM(s.quantity) as total_quantity,
               SUM(s.amount) as total_amount
        FROM sales s
        JOIN product p ON s.product_id = p.id
        GROUP BY p.id, p.name, p.category
        ORDER BY total_amount DESC
        LIMIT ?
    """
    
    df = pd.read_sql_query(query, conn, params=[limit])
    conn.close()
    
    return df.to_dict('records')

def get_customer_analysis_data():
    """获取客户分析数据"""
    conn = sqlite3.connect('snack_sales.db')
    
    # 获取RFM分析结果
    query = "SELECT * FROM analysis_result WHERE analysis_type = 'rfm_segment' ORDER BY created_at DESC LIMIT 1"
    cursor = conn.execute(query)
    rfm_result = cursor.fetchone()
    
    conn.close()
    
    if rfm_result:
        return json.loads(rfm_result[2])  # result_data字段
    
    return []

def get_association_rules_data():
    """获取关联规则数据"""
    conn = sqlite3.connect('snack_sales.db')
    
    # 获取关联规则分析结果
    query = "SELECT * FROM analysis_result WHERE analysis_type = 'association_rules' ORDER BY created_at DESC LIMIT 1"
    cursor = conn.execute(query)
    association_result = cursor.fetchone()
    
    conn.close()
    
    if association_result:
        return json.loads(association_result[2])  # result_data字段
    
    return []

def generate_sales_report_data(start_date=None, end_date=None):
    """生成销售分析报告数据"""
    report_data = {
        'report_type': 'sales',
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'period': {
            'start_date': start_date,
            'end_date': end_date
        },
        'summary': {},
        'charts': {},
        'tables': {}
    }
    
    # 获取销售数据
    sales_data = get_sales_data(start_date, end_date)
    
    # 计算汇总信息
    total_sales = sum(sale['amount'] for sale in sales_data)
    total_orders = len(sales_data)
    avg_order_value = total_sales / total_orders if total_orders > 0 else 0
    
    report_data['summary'] = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'avg_order_value': avg_order_value
    }
    
    # 获取图表数据
    report_data['charts']['sales_trend'] = get_sales_trend_data(start_date, end_date)
    report_data['charts']['category_sales'] = get_category_sales_data()
    
    # 获取表格数据
    report_data['tables']['top_products'] = get_top_products_data(10)
    report_data['tables']['recent_sales'] = sales_data[-20:] if len(sales_data) > 20 else sales_data  # 最近20条记录
    
    return report_data

def generate_customer_report_data():
    """生成客户分析报告数据"""
    report_data = {
        'report_type': 'customer',
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'summary': {},
        'charts': {},
        'tables': {}
    }
    
    # 获取客户数据
    customers_data = get_customers_data()
    
    # 计算汇总信息
    total_customers = len(customers_data)
    
    report_data['summary'] = {
        'total_customers': total_customers
    }
    
    # 获取图表和表格数据
    report_data['charts']['customer_segments'] = get_customer_analysis_data()
    report_data['tables']['customers'] = customers_data[:20]  # 前20个客户
    
    return report_data

def generate_product_report_data():
    """生成商品分析报告数据"""
    report_data = {
        'report_type': 'product',
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'summary': {},
        'charts': {},
        'tables': {}
    }
    
    # 获取产品数据
    products_data = get_products_data()
    
    # 计算汇总信息
    total_products = len(products_data)
    
    report_data['summary'] = {
        'total_products': total_products
    }
    
    # 获取图表和表格数据
    report_data['charts']['association_rules'] = get_association_rules_data()
    report_data['tables']['top_products'] = get_top_products_data(20)
    report_data['tables']['products'] = products_data[:20]  # 前20个产品
    
    return report_data

def generate_pdf_report(report_data, report_type):
    """生成PDF格式的报告"""
    buffer = BytesIO()
    
    # 创建PDF文档
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    story = []
    
    # 获取样式
    styles = getSampleStyleSheet()
    if DEFAULT_FONT != 'Helvetica':
        styles['Title'].fontName = DEFAULT_FONT
        styles['Heading1'].fontName = DEFAULT_FONT
        styles['Normal'].fontName = DEFAULT_FONT
    
    # 添加标题
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=18,
        alignment=1,  # 居中
        spaceAfter=30
    )
    
    title = Paragraph("零食销售分析报告", title_style)
    story.append(title)
    
    # 添加报告信息
    info_style = ParagraphStyle(
        'Info',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=12
    )
    
    story.append(Paragraph(f"报告名称: {report_data.get('name', '未命名报告')}", info_style))
    story.append(Paragraph(f"报告类型: {report_type}", info_style))
    story.append(Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", info_style))
    
    if report_data.get('startDate') and report_data.get('endDate'):
        story.append(Paragraph(f"分析期间: {report_data['startDate']} 至 {report_data['endDate']}", info_style))
    
    story.append(Spacer(1, 20))
    
    # 添加摘要部分
    if 'summary' in report_data.get('content', []):
        summary_title = Paragraph("报告摘要", styles['Heading1'])
        story.append(summary_title)
        
        summary_text = """
        本报告基于系统中的销售数据进行了全面分析，涵盖了销售趋势、品类分布、客户行为等多个维度。
        通过数据可视化和统计分析，为业务决策提供有力支持。
        """
        story.append(Paragraph(summary_text, info_style))
        story.append(Spacer(1, 20))
    
    # 添加图表数据部分
    if 'charts' in report_data.get('content', []):
        charts_title = Paragraph("图表数据", styles['Heading1'])
        story.append(charts_title)
        
        # 这里可以添加实际的图表数据表格
        chart_data = [
            ['图表类型', '数据描述'],
            ['销售趋势图', '展示了选定时间范围内的销售金额和订单数量变化趋势'],
            ['品类分布图', '显示了各商品品类的销售占比情况'],
            ['客户分群图', '基于RFM模型对客户进行分群分析'],
            ['年龄分布图', '展示了客户年龄分布情况']
        ]
        
        chart_table = Table(chart_data, colWidths=[1.5*inch, 4*inch])
        chart_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), DEFAULT_FONT),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('FONTNAME', (0, 1), (-1, -1), DEFAULT_FONT),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(chart_table)
        story.append(Spacer(1, 20))
    
    # 添加表格数据部分
    if 'tables' in report_data.get('content', []):
        tables_title = Paragraph("详细数据", styles['Heading1'])
        story.append(tables_title)
        
        # 添加销售数据表格示例
        table_data = [
            ['数据类型', '数量'],
            ['商品总数', str(len(get_products_data()))],
            ['客户总数', str(len(get_customers_data()))],
            ['销售记录总数', str(len(get_sales_data(
                report_data.get('startDate'), 
                report_data.get('endDate')
            )))]
        ]
        
        data_table = Table(table_data, colWidths=[2*inch, 2*inch])
        data_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), DEFAULT_FONT),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('FONTNAME', (0, 1), (-1, -1), DEFAULT_FONT),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(data_table)
        story.append(Spacer(1, 20))
    
    # 构建PDF
    doc.build(story)
    
    # 获取PDF内容
    pdf_content = buffer.getvalue()
    buffer.close()
    
    return pdf_content

def generate_excel_report(report_data, report_type):
    """生成Excel格式的报告(CSV格式)"""
    import csv
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    
    # 写入报告基本信息
    writer.writerow(['零食销售分析报告'])
    writer.writerow([])  # 空行
    writer.writerow(['报告名称', report_data.get('name', '未命名报告')])
    writer.writerow(['报告类型', report_type])
    writer.writerow(['生成时间', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
    
    if report_data.get('startDate') and report_data.get('endDate'):
        writer.writerow(['分析期间', f"{report_data['startDate']} 至 {report_data['endDate']}"])
    
    writer.writerow([])  # 空行
    
    # 添加摘要部分
    if 'summary' in report_data.get('content', []):
        writer.writerow(['报告摘要'])
        writer.writerow(['内容', '描述'])
        writer.writerow(['分析概述', '本报告基于系统中的销售数据进行了全面分析，涵盖了销售趋势、品类分布、客户行为等多个维度。'])
        writer.writerow(['数据来源', '系统中的销售记录、商品信息和客户数据'])
        writer.writerow([])  # 空行
    
    # 添加图表数据部分
    if 'charts' in report_data.get('content', []):
        writer.writerow(['图表数据'])
        writer.writerow(['图表类型', '数据描述'])
        writer.writerow(['销售趋势图', '展示了选定时间范围内的销售金额和订单数量变化趋势'])
        writer.writerow(['品类分布图', '显示了各商品品类的销售占比情况'])
        writer.writerow(['客户分群图', '基于RFM模型对客户进行分群分析'])
        writer.writerow(['年龄分布图', '展示了客户年龄分布情况'])
        writer.writerow([])  # 空行
    
    # 添加表格数据部分
    if 'tables' in report_data.get('content', []):
        writer.writerow(['详细数据'])
        writer.writerow(['数据类型', '数量'])
        writer.writerow(['商品总数', len(get_products_data())])
        writer.writerow(['客户总数', len(get_customers_data())])
        writer.writerow(['销售记录总数', len(get_sales_data(
            report_data.get('startDate'), 
            report_data.get('endDate')
        ))])
        writer.writerow([])  # 空行
    
    writer.writerow(['报告结束'])
    
    # 获取CSV内容并添加UTF-8 BOM以支持中文
    csv_content = output.getvalue()
    output.close()
    
    # 添加UTF-8 BOM
    bom = '\ufeff'
    return bom + csv_content

def generate_word_report(report_data, report_type):
    """生成Word格式的报告"""
    # 创建Word文档
    document = Document()
    
    # 设置中文字体支持
    document.styles['Normal'].font.name = '宋体'
    document.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    # 添加标题
    title = document.add_heading('零食销售分析报告', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 添加报告基本信息
    document.add_paragraph()
    document.add_paragraph(f'报告名称：{report_data.get("name", "未命名报告")}')
    document.add_paragraph(f'报告类型：{report_type}')
    document.add_paragraph(f'生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    
    if report_data.get('startDate') and report_data.get('endDate'):
        document.add_paragraph(f'分析期间：{report_data["startDate"]} 至 {report_data["endDate"]}')
    
    document.add_paragraph()
    
    # 添加摘要部分
    if 'summary' in report_data.get('content', []):
        summary_heading = document.add_heading('报告摘要', level=1)
        summary_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        summary_para = document.add_paragraph()
        summary_para.add_run('本报告基于系统中的销售数据进行了全面分析，涵盖了销售趋势、品类分布、客户行为等多个维度。').bold = True
        document.add_paragraph('通过数据可视化和统计分析，为业务决策提供有力支持。')
        document.add_paragraph()
    
    # 添加图表数据部分
    if 'charts' in report_data.get('content', []):
        charts_heading = document.add_heading('图表数据', level=1)
        charts_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 销售趋势图
        document.add_heading('1. 销售趋势图', level=2)
        document.add_paragraph('展示了选定时间范围内的销售金额和订单数量变化趋势，可用于分析销售的季节性变化和增长趋势。')
        
        # 品类分布图
        document.add_heading('2. 品类分布图', level=2)
        document.add_paragraph('显示了各商品品类的销售占比情况，有助于了解热销品类和潜在增长点。')
        
        # 客户分群图
        document.add_heading('3. 客户分群图', level=2)
        document.add_paragraph('基于RFM模型对客户进行分群分析，识别高价值客户、潜在客户等不同客户群体。')
        
        # 年龄分布图
        document.add_heading('4. 年龄分布图', level=2)
        document.add_paragraph('展示了客户年龄分布情况，为精准营销策略提供数据支持。')
        
        document.add_paragraph()
    
    # 添加表格数据部分
    if 'tables' in report_data.get('content', []):
        tables_heading = document.add_heading('详细数据', level=1)
        tables_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 销售数据统计
        document.add_heading('1. 销售数据统计', level=2)
        document.add_paragraph(f'商品总数：{len(get_products_data())} 种')
        document.add_paragraph(f'客户总数：{len(get_customers_data())} 人')
        document.add_paragraph(f'销售记录总数：{len(get_sales_data(report_data.get("startDate"), report_data.get("endDate")))} 条')
        
        # 数据说明
        document.add_heading('2. 数据说明', level=2)
        document.add_paragraph('详细数据可通过系统界面查看，或导出为Excel格式进行进一步分析。')
        
        document.add_paragraph()
    
    # 添加结束语
    end_para = document.add_paragraph()
    end_para.add_run('报告结束').bold = True
    end_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 将文档保存到字节流
    buffer = BytesIO()
    document.save(buffer)
    buffer.seek(0)
    
    return buffer.getvalue()
