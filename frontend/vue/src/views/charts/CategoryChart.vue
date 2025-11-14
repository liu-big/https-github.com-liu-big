<template>
  <div class="category-chart-container">
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>品类销售分布</span>
          <div class="header-actions">
            <el-select v-model="chartType" @change="updateChart" style="width: 150px;">
              <el-option label="饼图" value="pie"></el-option>
              <el-option label="环形图" value="ring"></el-option>
              <el-option label="柱状图" value="bar"></el-option>
            </el-select>
            <el-button type="primary" @click="refreshChart">刷新</el-button>
          </div>
        </div>
      </template>
      
      <div class="chart-content">
        <div ref="categoryChart" class="chart-container"></div>
      </div>
    </el-card>
    
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>品类销售数据</span>
        </div>
      </template>
      
      <el-table :data="categoryData" height="400" style="width: 100%">
        <el-table-column prop="category" label="商品品类" />
        <el-table-column prop="sales" label="销售额">
          <template #default="scope">
            ¥{{ formatNumber(scope.row.sales) }}
          </template>
        </el-table-column>
        <el-table-column prop="ratio" label="占比">
          <template #default="scope">
            {{ scope.row.ratio }}%
          </template>
        </el-table-column>
        <el-table-column prop="orders" label="订单数" />
      </el-table>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'

export default {
  name: 'CategoryChart',
  data() {
    return {
      chartType: 'pie',
      categoryChart: null,
      categoryData: []
    }
  },
  async mounted() {
    await this.fetchCategoryData()
    await this.renderChart()
  },
  methods: {
    async fetchCategoryData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/category/ratio')
        const rawData = response.data
        
        this.categoryData = rawData.map(item => ({
          category: item.category,
          sales: item.amount,
          ratio: ((item.amount / rawData.reduce((sum, i) => sum + i.amount, 0)) * 100).toFixed(2),
          orders: Math.floor(Math.random() * 1000) // 模拟订单数
        }))
      } catch (error) {
        console.error('获取品类数据失败:', error)
        this.$message.error('获取品类数据失败')
      }
    },
    
    async renderChart() {
      if (this.categoryChart) {
        this.categoryChart.dispose()
      }
      
      this.categoryChart = echarts.init(this.$refs.categoryChart)
      
      let option = {}
      
      switch (this.chartType) {
        case 'pie':
          option = {
            tooltip: {
              trigger: 'item'
            },
            legend: {
              orient: 'vertical',
              left: 'left'
            },
            series: [{
              name: '品类销售',
              type: 'pie',
              radius: '50%',
              data: this.categoryData.map(item => ({
                value: item.sales,
                name: item.category
              })),
              emphasis: {
                itemStyle: {
                  shadowBlur: 10,
                  shadowOffsetX: 0,
                  shadowColor: 'rgba(0, 0, 0, 0.5)'
                }
              }
            }]
          }
          break
          
        case 'ring':
          option = {
            tooltip: {
              trigger: 'item'
            },
            legend: {
              orient: 'vertical',
              left: 'left'
            },
            series: [{
              name: '品类销售',
              type: 'pie',
              radius: ['40%', '70%'],
              data: this.categoryData.map(item => ({
                value: item.sales,
                name: item.category
              })),
              emphasis: {
                itemStyle: {
                  shadowBlur: 10,
                  shadowOffsetX: 0,
                  shadowColor: 'rgba(0, 0, 0, 0.5)'
                }
              }
            }]
          }
          break
          
        case 'bar':
          option = {
            tooltip: {
              trigger: 'axis'
            },
            xAxis: {
              type: 'category',
              data: this.categoryData.map(item => item.category)
            },
            yAxis: {
              type: 'value',
              name: '销售额'
            },
            series: [{
              data: this.categoryData.map(item => item.sales),
              type: 'bar',
              itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: '#83bff6' },
                  { offset: 0.5, color: '#188df0' },
                  { offset: 1, color: '#188df0' }
                ])
              }
            }]
          }
          break
      }
      
      this.categoryChart.setOption(option)
    },
    
    updateChart() {
      this.renderChart()
    },
    
    async refreshChart() {
      await this.fetchCategoryData()
      this.renderChart()
      this.$message.success('图表刷新成功')
    },
    
    formatNumber(num) {
      return num?.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) || '0'
    }
  },
  
  beforeUnmount() {
    if (this.categoryChart) {
      this.categoryChart.dispose()
    }
  }
}
</script>

<style scoped>
.category-chart-container {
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
</style>