# 零食销售管理系统

一个基于 Python、SQLite、ECharts 和 Vue3 的零食销售管理系统，实现了销售数据的采集、处理、分析和可视化全流程。
<img width="2559" height="1248" alt="image" src="https://github.com/user-attachments/assets/8b4cc40d-980a-41dc-9a53-df30c8ec9168" />
<img width="2549" height="1251" alt="image" src="https://github.com/user-attachments/assets/2e18f325-f6e3-4cda-acb3-74b3790038b5" />
<img width="2526" height="1167" alt="image" src="https://github.com/user-attachments/assets/c2878d78-ff5e-4153-9440-9cf8ea17328e" />


## 系统架构

系统采用 "前端 - 后端 - 数据层" 三层架构：

- 前端：Vue3 + ECharts
- 后端：Python + Flask
- 数据库：SQLite

## 功能特性

### 数据管理
- 支持 CSV 文件导入销售数据
- 提供示例数据生成功能
- 完整的 CRUD 操作支持

### 数据分析
- 销售趋势分析
- 品类占比分析
- 区域销售分布分析
- 客户 RFM 分群分析
- 商品关联规则分析（Apriori 算法）

### 数据可视化
- 销量趋势折线图
- 品类占比饼图
- 区域销售分布柱状图
- 客户分群雷达图
- 商品关联网络图

## 技术栈

### 后端
- Flask：Web 框架
- SQLAlchemy：ORM 工具
- Pandas：数据处理
- Scikit-learn：机器学习算法（RFM 分群）
- SQLite：数据库

### 前端
- Vue3：前端框架
- Vue Router：路由管理
- ECharts：数据可视化
- Axios：HTTP 客户端

## 快速开始

### 后端服务

```bash
cd backend
pip install -r requirements.txt
python app.py
```

后端服务将运行在 http://localhost:5000

### 前端服务

```bash
cd frontend/vue
npm install
npm run dev
```

前端服务将运行在 http://localhost:3000

## 系统模块

### 1. 数据存储层（SQLite）
- user 表：存储系统用户信息
- product 表：零食商品信息
- sales 表：销售明细
- customer 表：客户信息
- analysis_result 表：存储预处理后的分析结果

### 2. 数据处理层（Python 核心算法模块）
- 数据清洗模块：处理缺失值、异常值、数据标准化
- 销售分析模块：计算核心指标
- 消费者偏好挖掘模块：RFM 模型和 Apriori 算法

### 3. 后端服务层（Flask）
- 用户认证接口
- 数据管理接口
- 分析接口
- 数据可视化接口

### 4. 前端层（Vue3 + ECharts）
- 登录页面
- 数据仪表盘
- 销售分析页面
- 客户管理页面
- 商品关联分析页面

## 默认账户

- 用户名：admin
- 密码：admin123

## 开发计划

1. 阶段 1：需求分析与设计
2. 阶段 2：核心模块开发
3. 阶段 3：算法与可视化开发
4. 阶段 4：集成与优化

## 测试方案

- 单元测试：验证各模块独立功能
- 集成测试：验证模块间交互
- 用户验收测试：验证实用性与美观性
