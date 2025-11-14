import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.cluster import KMeans
from collections import defaultdict
import json

def calculate_rfm(df):
    """
    计算RFM指标
    R (Recency): 最近消费时间
    F (Frequency): 消费频率
    M (Monetary): 消费金额
    """
    # 确保sale_time是datetime类型
    df['sale_time'] = pd.to_datetime(df['sale_time'])
    
    # 计算最新的交易日期
    snapshot_date = df['sale_time'].max() + pd.Timedelta(days=1)
    
    # 计算每个客户的RFM值
    rfm = df.groupby('user_id').agg({
        'sale_time': lambda x: (snapshot_date - x.max()).days,  # Recency
        'user_id': 'count',  # Frequency
        'amount': 'sum'  # Monetary
    })
    
    # 重命名列以避免冲突，并重置索引
    rfm.columns = ['recency', 'frequency', 'monetary']
    rfm = rfm.reset_index()
    
    return rfm

def rfm_segmentation(rfm_df):
    """
    RFM客户分群
    使用百分位数将每个维度分为高/中/低三级
    """
    # 复制数据避免修改原始数据
    rfm_df = rfm_df.copy()
    
    # 处理空数据或单个数据的情况
    if len(rfm_df) == 0:
        rfm_df['r_score'] = 0
        rfm_df['f_score'] = 0
        rfm_df['m_score'] = 0
        rfm_df['segment'] = '未知'
        return rfm_df
    
    # 如果只有一个客户，直接分配中等分数
    if len(rfm_df) == 1:
        rfm_df['r_score'] = 3
        rfm_df['f_score'] = 3
        rfm_df['m_score'] = 3
        rfm_df['segment'] = '一般客户'
        return rfm_df
    
    # 为每个维度打分（5分制）
    # 处理重复值的情况
    try:
        rfm_df['r_score'] = pd.qcut(rfm_df['recency'].rank(method='first'), 5, labels=[5, 4, 3, 2, 1]).astype(int)
        rfm_df['f_score'] = pd.qcut(rfm_df['frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
        rfm_df['m_score'] = pd.qcut(rfm_df['monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    except Exception as e:
        # 如果分位数计算失败，使用等距分割
        rfm_df['r_score'] = pd.cut(rfm_df['recency'], 5, labels=[5, 4, 3, 2, 1]).astype(int)
        rfm_df['f_score'] = pd.cut(rfm_df['frequency'], 5, labels=[1, 2, 3, 4, 5]).astype(int)
        rfm_df['m_score'] = pd.cut(rfm_df['monetary'], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    
    # 定义客户分群规则
    def segment_customer(row):
        r, f, m = row['r_score'], row['f_score'], row['m_score']
        
        if r >= 4 and f >= 4 and m >= 4:
            return '重要价值客户'
        elif r >= 4 and f < 4 and m >= 4:
            return '重要发展客户'
        elif r < 4 and f >= 4 and m >= 4:
            return '重要保持客户'
        elif r < 4 and f < 4 and m >= 4:
            return '重要挽留客户'
        elif r >= 4 and f >= 4 and m < 4:
            return '一般价值客户'
        elif r >= 4 and f < 4 and m < 4:
            return '一般发展客户'
        elif r < 4 and f >= 4 and m < 4:
            return '一般保持客户'
        else:
            return '一般挽留客户'
    
    rfm_df['segment'] = rfm_df.apply(segment_customer, axis=1)
    
    return rfm_df

def apriori_algorithm(df, min_support=0.05, min_confidence=0.5):
    """
    Apriori关联规则算法实现
    用于挖掘商品购买组合
    """
    # 准备数据：每个订单的商品列表
    if df.empty:
        return []
        
    basket = df.groupby(['user_id', 'product_id'])['quantity'].sum().unstack().fillna(0)
    
    # 转换为布尔矩阵（购买了标记为True，未购买标记为False）
    basket_bool = basket.applymap(lambda x: x > 0)
    
    # 计算支持度
    itemsets = {}
    single_items = []
    
    # 计算单项支持度
    for col in basket_bool.columns:
        support = basket_bool[col].mean()
        if support >= min_support:
            itemsets[frozenset([col])] = support
            single_items.append(col)
    
    # 计算关联规则
    association_rules = []
    
    # 对于每一对商品，计算关联规则
    for i in range(len(single_items)):
        for j in range(i+1, len(single_items)):
            item_a = single_items[i]
            item_b = single_items[j]
            
            # 计算联合支持度
            both_purchased = (basket_bool[item_a] & basket_bool[item_b]).mean()
            
            if both_purchased >= min_support:
                # 计算置信度 A->B
                confidence_ab = both_purchased / basket_bool[item_a].mean()
                
                # 计算置信度 B->A
                confidence_ba = both_purchased / basket_bool[item_b].mean()
                
                # 计算提升度 A->B
                lift_ab = confidence_ab / basket_bool[item_b].mean()
                
                # 计算提升度 B->A
                lift_ba = confidence_ba / basket_bool[item_a].mean()
                
                if confidence_ab >= min_confidence:
                    association_rules.append({
                        'antecedent': int(item_a),
                        'consequent': int(item_b),
                        'support': both_purchased,
                        'confidence': confidence_ab,
                        'lift': lift_ab
                    })
                
                if confidence_ba >= min_confidence:
                    association_rules.append({
                        'antecedent': int(item_b),
                        'consequent': int(item_a),
                        'support': both_purchased,
                        'confidence': confidence_ba,
                        'lift': lift_ba
                    })
    
    # 按提升度排序
    association_rules.sort(key=lambda x: x['lift'], reverse=True)
    
    return association_rules

def perform_customer_analysis(sales_df):
    """
    执行完整的客户分析
    """
    # 计算RFM
    rfm = calculate_rfm(sales_df)
    
    # 客户分群
    rfm_segments = rfm_segmentation(rfm)
    
    return rfm_segments.to_dict('records')

def perform_association_analysis(sales_df):
    """
    执行关联规则分析
    """
    # Apriori算法
    association_rules = apriori_algorithm(sales_df)
    
    # 转换为正确的格式
    result = []
    for rule in association_rules:
        result.append({
            'antecedents': [rule['antecedent']],
            'consequents': [rule['consequent']],
            'support': rule['support'],
            'confidence': rule['confidence'],
            'lift': rule['lift']
        })
    
    return result