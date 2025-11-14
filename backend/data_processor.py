import pandas as pd
import numpy as np
from datetime import datetime
from scipy import stats

def handle_missing_values(df):
    """
    处理缺失值
    1. 数值型用均值填充
    2. 分类型用众数填充
    """
    df_processed = df.copy()
    
    for column in df_processed.columns:
        if df_processed[column].isnull().sum() > 0:
            if df_processed[column].dtype in ['int64', 'float64']:
                # 数值型用均值填充
                mean_value = df_processed[column].mean()
                df_processed[column].fillna(mean_value, inplace=True)
            else:
                # 分类型用众数填充
                mode_value = df_processed[column].mode()
                if not mode_value.empty:
                    df_processed[column].fillna(mode_value[0], inplace=True)
                else:
                    df_processed[column].fillna('Unknown', inplace=True)
    
    return df_processed

def remove_outliers(df, column):
    """
    使用Z-score方法识别并处理异常值
    """
    df_processed = df.copy()
    
    # 计算Z-score
    z_scores = np.abs(stats.zscore(df_processed[column]))
    
    # 过滤掉Z-score大于3的异常值
    df_processed = df_processed[z_scores < 3]
    
    return df_processed

def standardize_data(df):
    """
    数据标准化
    1. 统一日期格式
    2. 区域名称编码
    """
    df_processed = df.copy()
    
    # 标准化日期格式
    date_columns = [col for col in df_processed.columns if 'date' in col.lower() or 'time' in col.lower()]
    for col in date_columns:
        try:
            df_processed[col] = pd.to_datetime(df_processed[col])
        except:
            pass  # 如果转换失败，保持原样
    
    # 标准化区域名称（示例）
    if 'region' in df_processed.columns:
        region_mapping = {
            '华东': 'EastChina',
            '华南': 'SouthChina',
            '华北': 'NorthChina',
            '华中': 'CentralChina',
            '西南': 'Southwest',
            '东北': 'Northeast',
            '西北': 'Northwest'
        }
        df_processed['region'] = df_processed['region'].replace(region_mapping)
    
    return df_processed

def process_sales_data(df):
    """
    处理销售数据的完整流程
    """
    # 处理缺失值
    df = handle_missing_values(df)
    
    # 处理异常值（针对金额和数量）
    if 'amount' in df.columns:
        df = remove_outliers(df, 'amount')
    
    if 'quantity' in df.columns:
        df = remove_outliers(df, 'quantity')
    
    # 数据标准化
    df = standardize_data(df)
    
    return df