<template>
  <div class="dashboard-container">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#409eff"><Money /></el-icon>
            <div class="stat-info">
              <div class="stat-label">总销售额</div>
              <div class="stat-value">¥{{ formatNumber(dashboardStats.totalSales) }}</div>
              <div class="stat-change positive">↑ {{ dashboardStats.growthRate }}%</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#67c23a"><Document /></el-icon>
            <div class="stat-info">
              <div class="stat-label">订单总数</div>
              <div class="stat-value">{{ dashboardStats.totalOrders }}</div>
              <div class="stat-change positive">↑ 12.5%</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#e6a23c"><User /></el-icon>
            <div class="stat-info">
              <div class="stat-label">客户总数</div>
              <div class="stat-value">{{ dashboardStats.totalCustomers }}</div>
              <div class="stat-change positive">↑ 8.3%</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#f56c6c"><DataAnalysis /></el-icon>
            <div class="stat-info">
              <div class="stat-label">转化率</div>
              <div class="stat-value">24.5%</div>
              <div class="stat-change negative">↓ 2.1%</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="charts-row">
      <el-col :span="16">
        <el-card class="chart-card">
          <template #header>
            <div class="chart-header">
              <span>近期销售趋势</span>
            </div>
          </template>
          <div ref="trendChart" class="chart-container" v-if="trendChartVisible"></div>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card class="chart-card">
          <template #header>
            <div class="chart-header">
              <span>品类占比</span>
            </div>
          </template>
          <div ref="categoryChart" class="chart-container" v-if="categoryChartVisible"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="bottom-row">
      <el-col :span="16">
        <el-card class="products-card">
          <template #header>
            <div class="products-header">
              <span>热销商品</span>
            </div>
          </template>
          
          <el-table :data="topProducts" style="width: 100%">
            <el-table-column prop="rank" label="排名" width="60" />
            <el-table-column prop="name" label="商品名称" />
            <el-table-column prop="category" label="品类" width="100" />
            <el-table-column prop="amount" label="销售额" width="120">
              <template #default="scope">
                ¥{{ formatNumber(scope.row.amount) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card class="activities-card">
          <template #header>
            <div class="activities-header">
              <span>最新动态</span>
            </div>
          </template>
          
          <el-timeline>
            <el-timeline-item
              v-for="(activity, index) in activities"
              :key="index"
              :timestamp="activity.timestamp"
              :color="activity.color"
            >
              {{ activity.content }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'
import { Money, Document, User, DataAnalysis } from '@element-plus/icons-vue'

export default {
  name: 'Dashboard',
  components: {
    Money,
    Document,
    User,
    DataAnalysis
  },
  data() {
    return {
      dashboardStats: {
        totalSales: 0,
        totalOrders: 0,
        totalCustomers: 0,
        growthRate: 0
      },
      topProducts: [],
      activities: [
        {
          content: '系统已成功生成示例数据',
          timestamp: '2025-11-07',
          color: '#0bbd87'
        },
        {
          content: '新版本V1.2.0已发布，优化了数据处理性能',
          timestamp: '2025-11-05',
          color: '#409eff'
        },
        {
          content: 'RFM客户分群算法已完成更新',
          timestamp: '2025-11-01',
          color: '#e4e7ed'
        },
        {
          content: '系统初始化完成',
          timestamp: '2025-10-30',
          color: '#e4e7ed'
        }
      ],
      trendChart: null,
      categoryChart: null,
      trendChartVisible: true,
      categoryChartVisible: true
    }
  },
  async mounted() {
    await this.fetchDashboardData()
    await this.renderTrendChart()
    await this.renderCategoryChart()
  },
  methods: {
    async fetchDashboardData() {
      try {
        // 获取仪表板统计数据
        const statsResponse = await axios.get('http://localhost:5000/api/dashboard/stats')
        this.dashboardStats = {
          totalSales: statsResponse.data.totalSales || 0,
          totalOrders: statsResponse.data.totalOrders || 0,
          totalCustomers: statsResponse.data.totalCustomers || 1250, // 模拟数据
          growthRate: statsResponse.data.growthRate || 12.5 // 模拟数据
        }
        
        // 获取热销商品
        const topProducts = statsResponse.data.topProducts || []
        this.topProducts = topProducts.map((product, index) => ({
          rank: index + 1,
          name: `商品${product.product_id}`,
          category: ['零食', '饮料', '糖果', '糕点'][index % 4] || '其他',
          amount: product.total_amount
        }))
      } catch (error) {
        console.error('获取仪表板数据失败:', error)
        this.$message.error('获取仪表板数据失败')
      }
    },
    
    async renderTrendChart() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/sales/trend')
        const data = response.data
        
        // 控制图表显示
        this.trendChartVisible = false
        await this.$nextTick()
        this.trendChartVisible = true
        await this.$nextTick()
        
        if (this.trendChart) {
          this.trendChart.dispose()
        }
        
        this.trendChart = echarts.init(this.$refs.trendChart)
        
        const option = {
          tooltip: {
            trigger: 'axis'
          },
          xAxis: {
            type: 'category',
            data: data.map(item => item.date)
          },
          yAxis: {
            type: 'value',
            name: '销售额'
          },
          series: [{
            data: data.map(item => item.amount),
            type: 'line',
            smooth: true,
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(64, 158, 255, 0.8)' },
                { offset: 1, color: 'rgba(64, 158, 255, 0.1)' }
              ])
            },
            itemStyle: {
              color: '#409eff'
            }
          }]
        }
        
        this.trendChart.setOption(option)
      } catch (error) {
        console.error('获取销售趋势数据失败:', error)
      }
    },
    
    async renderCategoryChart() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/category/ratio')
        const data = response.data
        
        // 控制图表显示
        this.categoryChartVisible = false
        await this.$nextTick()
        this.categoryChartVisible = true
        await this.$nextTick()
        
        if (this.categoryChart) {
          this.categoryChart.dispose()
        }
        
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
              name: '品类占比',
              type: 'pie',
              radius: ['40%', '70%'],
              data: data.map(item => ({
                name: item.category,
                value: item.ratio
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
      } catch (error) {
        console.error('获取品类占比数据失败:', error)
      }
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
.dashboard-container {
  padding: 20px;
  background-color: #f5f7fa;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  height: 120px;
}

.stat-content {
  display: flex;
  align-items: center;
  height: 100%;
}

.stat-icon {
  font-size: 40px;
  margin-right: 20px;
}

.stat-info {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 5px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.stat-change {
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

.products-card {
  margin-bottom: 20px;
}

.products-header {
  font-weight: bold;
}

.activities-card {
  margin-bottom: 20px;
}

.activities-header {
  font-weight: bold;
}
</style>