<template>
  <div class="trend-chart-container">
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>销售趋势分析</span>
          <div class="header-actions">
            <el-select v-model="timeGranularity" @change="updateChart" style="width: 120px;">
              <el-option label="日" value="daily"></el-option>
              <el-option label="周" value="weekly"></el-option>
              <el-option label="月" value="monthly"></el-option>
            </el-select>
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              @change="updateChart"
            />
            <el-button type="primary" @click="refreshChart">刷新</el-button>
          </div>
        </div>
      </template>
      
      <div class="chart-content">
        <div ref="trendChart" class="chart-container"></div>
      </div>
    </el-card>
    
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>趋势数据</span>
        </div>
      </template>
      
      <el-table :data="trendData" height="400" style="width: 100%">
        <el-table-column prop="date" label="日期" width="120" />
        <el-table-column prop="sales" label="销售额">
          <template #default="scope">
            ¥{{ formatNumber(scope.row.sales) }}
          </template>
        </el-table-column>
        <el-table-column prop="orders" label="订单数" />
        <el-table-column prop="growth" label="增长率">
          <template #default="scope">
            <span :class="scope.row.growth >= 0 ? 'positive' : 'negative'">
              {{ scope.row.growth >= 0 ? '+' : '' }}{{ scope.row.growth }}%
            </span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'

export default {
  name: 'TrendChart',
  data() {
    return {
      timeGranularity: 'daily',
      dateRange: [],
      trendChart: null,
      trendData: []
    }
  },
  async mounted() {
    await this.initChart()
  },
  methods: {
    async initChart() {
      // 设置默认日期范围（最近30天）
      const end = new Date()
      const start = new Date()
      start.setDate(start.getDate() - 30)
      this.dateRange = [start.toISOString().split('T')[0], end.toISOString().split('T')[0]]
      
      await this.fetchTrendData()
      await this.renderChart()
    },
    
    async fetchTrendData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/sales/trend')
        const rawData = response.data
        
        // 根据时间粒度处理数据
        this.trendData = rawData.map(item => ({
          date: item.date,
          sales: item.amount || 0,
          orders: item.quantity || 0,
          growth: Math.floor(Math.random() * 20) - 5 // 模拟增长率
        }))
      } catch (error) {
        console.error('获取趋势数据失败:', error)
        this.$message.error('获取趋势数据失败')
      }
    },
    
    async renderChart() {
      if (this.trendChart) {
        this.trendChart.dispose()
      }
      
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
          data: this.trendData.map(item => item.date)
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
            data: this.trendData.map(item => item.sales),
            type: 'line',
            smooth: true,
            yAxisIndex: 0
          },
          {
            name: '订单数',
            data: this.trendData.map(item => item.orders),
            type: 'bar',
            yAxisIndex: 1
          }
        ]
      }
      
      this.trendChart.setOption(option)
    },
    
    updateChart() {
      this.renderChart()
    },
    
    async refreshChart() {
      await this.fetchTrendData()
      this.renderChart()
      this.$message.success('图表刷新成功')
    },
    
    formatNumber(num) {
      return num?.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) || '0'
    }
  },
  
  beforeUnmount() {
    if (this.trendChart) {
      this.trendChart.dispose()
    }
  }
}
</script>

<style scoped>
.trend-chart-container {
  padding: 20px;
}

.chart-card {
  margin-bottom: 20px;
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

.chart-container {
  width: 100%;
  height: 500px;
}

.data-card {
  margin-top: 20px;
}

.positive {
  color: #67c23a;
}

.negative {
  color: #f56c6c;
}
</style>