<template>
  <div class="sales-analysis-container">
    <el-card class="analysis-card">
      <template #header>
        <div class="card-header">
          <span>销售分析</span>
          <div class="header-actions">
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              @change="refreshData"
            />
            <el-button type="primary" @click="refreshData">刷新</el-button>
          </div>
        </div>
      </template>
      
      <div class="analysis-content">
        <!-- 销售指标 -->
        <el-row :gutter="20" class="metrics-row">
          <el-col :span="6">
            <el-card class="metric-card">
              <div class="metric-content">
                <div class="metric-label">总销售额</div>
                <div class="metric-value">¥{{ formatNumber(salesData.totalAmount) }}</div>
                <div class="metric-change positive">↑ 12.5%</div>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="6">
            <el-card class="metric-card">
              <div class="metric-content">
                <div class="metric-label">订单总数</div>
                <div class="metric-value">{{ salesData.totalOrders }}</div>
                <div class="metric-change positive">↑ 8.3%</div>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="6">
            <el-card class="metric-card">
              <div class="metric-content">
                <div class="metric-label">客单价</div>
                <div class="metric-value">¥{{ formatNumber(salesData.avgOrderValue) }}</div>
                <div class="metric-change negative">↓ 2.1%</div>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="6">
            <el-card class="metric-card">
              <div class="metric-content">
                <div class="metric-label">商品总数</div>
                <div class="metric-value">{{ salesData.totalProducts }}</div>
                <div class="metric-change positive">↑ 5.7%</div>
              </div>
            </el-card>
          </el-col>
        </el-row>
        
        <!-- 图表区域 -->
        <el-row :gutter="20" class="charts-row">
          <el-col :span="16">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <span>销售趋势</span>
                </div>
              </template>
              <div ref="trendChart" class="chart-container" v-show="chartsVisible.trend"></div>
            </el-card>
          </el-col>
          
          <el-col :span="8">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <span>品类分布</span>
                </div>
              </template>
              <div ref="categoryChart" class="chart-container" v-show="chartsVisible.category"></div>
            </el-card>
          </el-col>
        </el-row>
        
        <!-- 数据表格 -->
        <el-card class="data-card">
          <template #header>
            <div class="data-header">
              <span>销售明细</span>
            </div>
          </template>
          
          <el-table :data="salesData.details" height="400" style="width: 100%">
            <el-table-column prop="id" label="订单ID" width="80" />
            <el-table-column prop="product" label="商品名称" />
            <el-table-column prop="category" label="品类" width="120" />
            <el-table-column prop="quantity" label="数量" width="80" />
            <el-table-column prop="amount" label="金额" width="100">
              <template #default="scope">
                ¥{{ formatNumber(scope.row.amount) }}
              </template>
            </el-table-column>
            <el-table-column prop="sale_time" label="销售时间" width="180" />
            <el-table-column prop="channel" label="渠道" width="80" />
            <el-table-column prop="region" label="地区" width="80" />
          </el-table>
        </el-card>
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'

export default {
  name: 'SalesAnalysis',
  data() {
    return {
      dateRange: [],
      trendChart: null,
      categoryChart: null,
      chartsVisible: {
        trend: true,
        category: true
      },
      salesData: {
        totalAmount: 0,
        totalOrders: 0,
        avgOrderValue: 0,
        totalProducts: 0,
        details: []
      }
    }
  },
  async mounted() {
    // 设置默认日期范围（最近30天）
    const end = new Date()
    const start = new Date()
    start.setDate(start.getDate() - 30)
    this.dateRange = [start.toISOString().split('T')[0], end.toISOString().split('T')[0]]
    
    await this.fetchSalesData()
    // 使用setTimeout确保DOM完全渲染后再初始化图表
    setTimeout(async () => {
      await this.renderTrendChart()
      await this.renderCategoryChart()
    }, 100)
  },
  methods: {
    async fetchSalesData() {
      try {
        // 获取销售数据
        const salesResponse = await axios.get('http://localhost:5000/api/sales')
        const sales = salesResponse.data
        
        // 获取产品数据
        const productsResponse = await axios.get('http://localhost:5000/api/products')
        const products = productsResponse.data
        
        // 合并数据
        const salesWithProductInfo = sales.map(sale => {
          const product = products.find(p => p.id === sale.product_id) || {}
          return {
            ...sale,
            product: product.name || '未知商品',
            category: product.category || '未知品类'
          }
        })
        
        // 计算统计指标
        this.salesData = {
          totalAmount: salesWithProductInfo.reduce((sum, sale) => sum + sale.amount, 0),
          totalOrders: salesWithProductInfo.length,
          avgOrderValue: salesWithProductInfo.length ? 
            salesWithProductInfo.reduce((sum, sale) => sum + sale.amount, 0) / salesWithProductInfo.length : 0,
          totalProducts: [...new Set(salesWithProductInfo.map(sale => sale.product_id))].length,
          details: salesWithProductInfo
        }
      } catch (error) {
        console.error('获取销售数据失败:', error)
        this.$message.error('获取销售数据失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async renderTrendChart() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/sales/trend')
        const data = response.data
        
        // 控制图表显示以确保DOM已更新
        this.chartsVisible.trend = false
        await this.$nextTick()
        this.chartsVisible.trend = true
        await this.$nextTick()
        
        // 等待DOM更新完成
        await new Promise(resolve => setTimeout(resolve, 50))
        
        if (this.trendChart) {
          this.trendChart.dispose()
        }
        
        // 确保DOM元素存在且可见后再初始化图表
        if (this.$refs.trendChart) {
          this.trendChart = echarts.init(this.$refs.trendChart)
          
          const option = {
            tooltip: {
              trigger: 'axis'
            },
            legend: {
              data: ['销售额', '订单数']
            },
            xAxis: {
              type: 'category',
              data: data.map(item => item.date)
            },
            yAxis: [
              {
                type: 'value',
                name: '销售额',
                position: 'left'
              },
              {
                type: 'value',
                name: '订单数',
                position: 'right'
              }
            ],
            series: [
              {
                name: '销售额',
                data: data.map(item => item.amount),
                type: 'line',
                smooth: true,
                yAxisIndex: 0
              },
              {
                name: '订单数',
                data: data.map(item => item.quantity),
                type: 'bar',
                yAxisIndex: 1
              }
            ]
          }
          
          this.trendChart.setOption(option)
        }
      } catch (error) {
        console.error('获取销售趋势数据失败:', error)
        this.$message.error('获取销售趋势数据失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async renderCategoryChart() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/category/ratio')
        const data = response.data
        
        // 控制图表显示以确保DOM已更新
        this.chartsVisible.category = false
        await this.$nextTick()
        this.chartsVisible.category = true
        await this.$nextTick()
        
        // 等待DOM更新完成
        await new Promise(resolve => setTimeout(resolve, 50))
        
        if (this.categoryChart) {
          this.categoryChart.dispose()
        }
        
        // 确保DOM元素存在且可见后再初始化图表
        if (this.$refs.categoryChart) {
          this.categoryChart = echarts.init(this.$refs.categoryChart)
          
          const option = {
            tooltip: {
              trigger: 'item'
            },
            legend: {
              top: 'bottom'
            },
            series: [
              {
                name: '品类分布',
                type: 'pie',
                radius: ['40%', '70%'],
                data: data.map(item => ({
                  name: item.category,
                  value: item.amount
                })),
                emphasis: {
                  itemStyle: {
                    shadowBlur: 10,
                    shadowOffsetX: 0,
                    shadowColor: 'rgba(0, 0, 0, 0.5)'
                  }
                }
              }
            ]
          }
          
          this.categoryChart.setOption(option)
        }
      } catch (error) {
        console.error('获取品类占比数据失败:', error)
        this.$message.error('获取品类占比数据失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async refreshData() {
      await this.fetchSalesData()
      // 使用setTimeout确保DOM完全渲染后再初始化图表
      setTimeout(async () => {
        await this.renderTrendChart()
        await this.renderCategoryChart()
      }, 100)
      this.$message.success('数据刷新成功')
    },
    
    formatNumber(num) {
      return num?.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) || '0'
    }
  },
  
  beforeUnmount() {
    if (this.trendChart) {
      this.trendChart.dispose()
    }
    if (this.categoryChart) {
      this.categoryChart.dispose()
    }
  }
}
</script>

<style scoped>
.sales-analysis-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.metrics-row {
  margin-bottom: 20px;
}

.metric-card {
  height: 120px;
}

.metric-content {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  height: 100%;
}

.metric-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 5px;
}

.metric-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.metric-change {
  font-size: 12px;
}

.positive {
  color: #67c23a;
}

.negative {
  color: #f56c6c;
}

.charts-row {
  margin-bottom: 20px;
}

.chart-card {
  margin-bottom: 20px;
}

.chart-header {
  font-weight: bold;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.data-card {
  margin-top: 20px;
}

.data-header {
  font-weight: bold;
}
</style>