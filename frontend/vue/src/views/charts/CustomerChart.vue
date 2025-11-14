<template>
  <div class="customer-chart-container">
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>客户分群分析</span>
          <div class="header-actions">
            <el-select v-model="chartType" @change="updateChart" style="width: 150px;">
              <el-option label="雷达图" value="radar"></el-option>
              <el-option label="饼图" value="pie"></el-option>
              <el-option label="散点图" value="scatter"></el-option>
            </el-select>
            <el-button type="primary" @click="refreshChart">刷新</el-button>
          </div>
        </div>
      </template>
      
      <div class="chart-content">
        <div ref="customerChart" class="chart-container"></div>
      </div>
    </el-card>
    
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>客户分群数据</span>
        </div>
      </template>
      
      <el-table :data="customerSegments" height="400" style="width: 100%">
        <el-table-column prop="segment" label="客户群体" />
        <el-table-column prop="count" label="客户数量" />
        <el-table-column prop="avgRecency" label="平均最近购买(天)" />
        <el-table-column prop="avgFrequency" label="平均购买频率" />
        <el-table-column prop="avgMonetary" label="平均消费金额">
          <template #default="scope">
            ¥{{ formatNumber(scope.row.avgMonetary) }}
          </template>
        </el-table-column>
        <el-table-column prop="value" label="客户价值" />
      </el-table>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'

export default {
  name: 'CustomerChart',
  data() {
    return {
      chartType: 'radar',
      customerChart: null,
      customerSegments: []
    }
  },
  async mounted() {
    await this.fetchCustomerData()
    await this.renderChart()
  },
  methods: {
    async fetchCustomerData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/customer/rfm')
        const rawData = response.data
        
        // 统计各分群数量
        const segmentCounts = {}
        rawData.forEach(item => {
          segmentCounts[item.segment] = (segmentCounts[item.segment] || 0) + 1
        })
        
        // 构造客户分群数据
        this.customerSegments = Object.keys(segmentCounts).map(segment => ({
          segment,
          count: segmentCounts[segment],
          avgRecency: Math.floor(Math.random() * 60),
          avgFrequency: Math.floor(Math.random() * 20),
          avgMonetary: Math.floor(Math.random() * 1000),
          value: ['高', '中', '低'][Math.floor(Math.random() * 3)]
        }))
      } catch (error) {
        console.error('获取客户数据失败:', error)
        this.$message.error('获取客户数据失败')
      }
    },
    
    async renderChart() {
      if (this.customerChart) {
        this.customerChart.dispose()
      }
      
      this.customerChart = echarts.init(this.$refs.customerChart)
      
      let option = {}
      
      switch (this.chartType) {
        case 'radar':
          const indicator = [
            { name: '重要保持客户', max: 100 },
            { name: '重要发展客户', max: 100 },
            { name: '重要挽留客户', max: 100 },
            { name: '一般重要客户', max: 100 },
            { name: '一般客户', max: 100 },
            { name: '无价值客户', max: 100 }
          ]
          
          option = {
            tooltip: {
              trigger: 'item'
            },
            radar: {
              indicator: indicator
            },
            series: [{
              type: 'radar',
              data: [{
                value: [90, 80, 70, 60, 50, 40],
                name: '客户群体分布'
              }]
            }]
          }
          break
          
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
              type: 'pie',
              radius: '50%',
              data: this.customerSegments.map(item => ({
                value: item.count,
                name: item.segment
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
          
        case 'scatter':
          // 生成模拟的RFM散点图数据
          const scatterData = []
          const segments = ['重要保持客户', '重要发展客户', '重要挽留客户', '一般重要客户', '一般客户', '无价值客户']
          
          segments.forEach((segment, index) => {
            for (let i = 0; i < 20; i++) {
              scatterData.push({
                name: segment,
                value: [
                  Math.floor(Math.random() * 100), // R
                  Math.floor(Math.random() * 100), // F
                  Math.floor(Math.random() * 100)  // M
                ]
              })
            }
          })
          
          option = {
            tooltip: {
              trigger: 'item',
              formatter: function (params) {
                return `${params.name}<br/>R: ${params.value[0]}<br/>F: ${params.value[1]}<br/>M: ${params.value[2]}`
              }
            },
            xAxis: {
              name: 'R (最近购买)',
              type: 'value'
            },
            yAxis: {
              name: 'F (购买频率)',
              type: 'value'
            },
            series: [{
              type: 'scatter',
              data: scatterData,
              symbolSize: function (data) {
                return data[2] / 10 // M值影响点大小
              }
            }]
          }
          break
      }
      
      this.customerChart.setOption(option)
    },
    
    updateChart() {
      this.renderChart()
    },
    
    async refreshChart() {
      await this.fetchCustomerData()
      this.renderChart()
      this.$message.success('图表刷新成功')
    },
    
    formatNumber(num) {
      return num?.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) || '0'
    }
  },
  
  beforeUnmount() {
    if (this.customerChart) {
      this.customerChart.dispose()
    }
  }
}
</script>

<style scoped>
.customer-chart-container {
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