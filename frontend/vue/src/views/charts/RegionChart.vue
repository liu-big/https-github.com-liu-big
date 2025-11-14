<template>
  <div class="region-chart-container">
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>区域销售分布</span>
          <div class="header-actions">
            <el-select v-model="chartType" @change="updateChart" style="width: 150px;">
              <el-option label="柱状图" value="bar"></el-option>
              <el-option label="地图" value="map"></el-option>
            </el-select>
            <el-button type="primary" @click="refreshChart">刷新</el-button>
          </div>
        </div>
      </template>
      
      <div class="chart-content">
        <div ref="regionChart" class="chart-container"></div>
      </div>
    </el-card>
    
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>区域销售数据</span>
        </div>
      </template>
      
      <el-table :data="regionData" height="400" style="width: 100%">
        <el-table-column prop="region" label="区域" />
        <el-table-column prop="sales" label="销售额">
          <template #default="scope">
            ¥{{ formatNumber(scope.row.sales) }}
          </template>
        </el-table-column>
        <el-table-column prop="orders" label="订单数" />
        <el-table-column prop="ratio" label="占比">
          <template #default="scope">
            {{ scope.row.ratio }}%
          </template>
        </el-table-column>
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
  name: 'RegionChart',
  data() {
    return {
      chartType: 'bar',
      regionChart: null,
      regionData: []
    }
  },
  async mounted() {
    await this.fetchRegionData()
    await this.renderChart()
  },
  methods: {
    async fetchRegionData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/region/distribution')
        const rawData = response.data
        
        this.regionData = rawData.map(item => ({
          region: item.region,
          sales: item.amount,
          orders: item.quantity,
          ratio: ((item.amount / rawData.reduce((sum, i) => sum + i.amount, 0)) * 100).toFixed(2),
          growth: Math.floor(Math.random() * 30) - 5 // 模拟增长率
        }))
      } catch (error) {
        console.error('获取区域数据失败:', error)
        this.$message.error('获取区域数据失败')
      }
    },
    
    async renderChart() {
      if (this.regionChart) {
        this.regionChart.dispose()
      }
      
      this.regionChart = echarts.init(this.$refs.regionChart)
      
      let option = {}
      
      switch (this.chartType) {
        case 'bar':
          option = {
            tooltip: {
              trigger: 'axis'
            },
            xAxis: {
              type: 'category',
              data: this.regionData.map(item => item.region)
            },
            yAxis: {
              type: 'value',
              name: '销售额'
            },
            series: [{
              data: this.regionData.map(item => item.sales),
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
          
        case 'map':
          // 由于没有实际的地图数据，这里使用一个简单的替代方案
          option = {
            tooltip: {
              trigger: 'item'
            },
            series: [{
              type: 'pie',
              radius: '50%',
              data: this.regionData.map(item => ({
                value: item.sales,
                name: item.region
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
      }
      
      this.regionChart.setOption(option)
    },
    
    updateChart() {
      this.renderChart()
    },
    
    async refreshChart() {
      await this.fetchRegionData()
      this.renderChart()
      this.$message.success('图表刷新成功')
    },
    
    formatNumber(num) {
      return num?.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) || '0'
    }
  },
  
  beforeUnmount() {
    if (this.regionChart) {
      this.regionChart.dispose()
    }
  }
}
</script>

<style scoped>
.region-chart-container {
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