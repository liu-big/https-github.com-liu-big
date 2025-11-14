<template>
  <div class="customer-analysis-container">
    <el-card class="analysis-card">
      <template #header>
        <div class="card-header">
          <span>客户分析</span>
          <el-button type="primary" @click="refreshData">刷新</el-button>
        </div>
      </template>
      
      <div class="analysis-content">
        <el-row :gutter="20" class="charts-row">
          <el-col :span="12">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <span>客户分群</span>
                </div>
              </template>
              <div ref="segmentChart" class="chart-container" v-show="chartsVisible.segment"></div>
            </el-card>
          </el-col>
          
          <el-col :span="12">
            <el-card class="chart-card">
              <template #header>
                <div class="chart-header">
                  <span>年龄分布</span>
                </div>
              </template>
              <div ref="ageChart" class="chart-container" v-show="chartsVisible.age"></div>
            </el-card>
          </el-col>
        </el-row>
        
        <el-card class="data-card">
          <template #header>
            <div class="data-header">
              <span>客户数据</span>
            </div>
          </template>
          
          <el-table :data="customerData" height="400" style="width: 100%">
            <el-table-column prop="id" label="客户ID" width="80" />
            <el-table-column prop="gender" label="性别" width="80" />
            <el-table-column prop="age" label="年龄" width="80" />
            <el-table-column prop="segment" label="客户分群" width="120" />
            <el-table-column prop="recency" label="最近购买(天)" width="120" />
            <el-table-column prop="frequency" label="购买频率" width="100" />
            <el-table-column prop="monetary" label="消费金额" width="100">
              <template #default="scope">
                ¥{{ formatNumber(scope.row.monetary) }}
              </template>
            </el-table-column>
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
  name: 'CustomerAnalysis',
  data() {
    return {
      segmentChart: null,
      ageChart: null,
      chartsVisible: {
        segment: true,
        age: true
      },
      customerData: []
    }
  },
  async mounted() {
    await this.fetchCustomerData()
    // 使用setTimeout确保DOM完全渲染后再初始化图表
    setTimeout(async () => {
      await this.renderSegmentChart()
      await this.renderAgeChart()
    }, 100)
  },
  methods: {
    async fetchCustomerData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/customer/rfm')
        this.customerData = response.data
      } catch (error) {
        console.error('获取客户数据失败:', error)
        this.$message.error('获取客户数据失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async renderSegmentChart() {
      try {
        // 控制图表显示以确保DOM已更新
        this.chartsVisible.segment = false
        await this.$nextTick()
        this.chartsVisible.segment = true
        await this.$nextTick()
        
        // 等待DOM更新完成
        await new Promise(resolve => setTimeout(resolve, 50))
        
        if (this.segmentChart) {
          this.segmentChart.dispose()
        }
        
        // 确保DOM元素存在且可见后再初始化图表
        if (this.$refs.segmentChart) {
          this.segmentChart = echarts.init(this.$refs.segmentChart)
          
          // 统计各分群客户数量
          const segmentCounts = {}
          this.customerData.forEach(customer => {
            const segment = customer.segment || '未知'
            segmentCounts[segment] = (segmentCounts[segment] || 0) + 1
          })
          
          const option = {
            title: {
              text: '客户分群分布',
              left: 'center'
            },
            tooltip: {
              trigger: 'item'
            },
            legend: {
              top: 'bottom'
            },
            series: [
              {
                name: '客户分群',
                type: 'pie',
                radius: ['40%', '70%'],
                data: Object.keys(segmentCounts).map(segment => ({
                  name: segment,
                  value: segmentCounts[segment]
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
          
          this.segmentChart.setOption(option)
        }
      } catch (error) {
        console.error('渲染客户分群图表失败:', error)
        this.$message.error('渲染客户分群图表失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async renderAgeChart() {
      try {
        // 控制图表显示以确保DOM已更新
        this.chartsVisible.age = false
        await this.$nextTick()
        this.chartsVisible.age = true
        await this.$nextTick()
        
        // 等待DOM更新完成
        await new Promise(resolve => setTimeout(resolve, 50))
        
        if (this.ageChart) {
          this.ageChart.dispose()
        }
        
        // 确保DOM元素存在且可见后再初始化图表
        if (this.$refs.ageChart) {
          this.ageChart = echarts.init(this.$refs.ageChart)
          
          // 按年龄分组统计
          const ageGroups = {
            '18-25': 0,
            '26-35': 0,
            '36-45': 0,
            '46-55': 0,
            '55+': 0
          }
          
          this.customerData.forEach(customer => {
            const age = customer.age
            if (age >= 18 && age <= 25) {
              ageGroups['18-25']++
            } else if (age >= 26 && age <= 35) {
              ageGroups['26-35']++
            } else if (age >= 36 && age <= 45) {
              ageGroups['36-45']++
            } else if (age >= 46 && age <= 55) {
              ageGroups['46-55']++
            } else if (age > 55) {
              ageGroups['55+']++
            }
          })
          
          const option = {
            title: {
              text: '客户年龄分布',
              left: 'center'
            },
            tooltip: {
              trigger: 'axis'
            },
            grid: {
              left: '3%',
              right: '4%',
              bottom: '3%',
              containLabel: true
            },
            xAxis: {
              type: 'category',
              data: Object.keys(ageGroups),
              axisTick: {
                alignWithLabel: true
              }
            },
            yAxis: {
              type: 'value',
              name: '客户数量'
            },
            series: [{
              name: '客户数量',
              data: Object.values(ageGroups),
              type: 'bar',
              barWidth: '60%',
              itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: '#83bff6' },
                  { offset: 0.5, color: '#188df0' },
                  { offset: 1, color: '#188df0' }
                ])
              },
              emphasis: {
                itemStyle: {
                  color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: '#2378f7' },
                    { offset: 0.7, color: '#2378f7' },
                    { offset: 1, color: '#83bff6' }
                  ])
                }
              }
            }]
          }
          
          this.ageChart.setOption(option)
        }
      } catch (error) {
        console.error('渲染年龄分布图表失败:', error)
        this.$message.error('渲染年龄分布图表失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async refreshData() {
      await this.fetchCustomerData()
      // 使用setTimeout确保DOM完全渲染后再初始化图表
      setTimeout(async () => {
        await this.renderSegmentChart()
        await this.renderAgeChart()
      }, 100)
      this.$message.success('数据刷新成功')
    },
    
    formatNumber(num) {
      return num?.toLocaleString('zh-CN', { maximumFractionDigits: 2 }) || '0'
    }
  },
  
  beforeUnmount() {
    if (this.segmentChart) {
      this.segmentChart.dispose()
    }
    if (this.ageChart) {
      this.ageChart.dispose()
    }
  }
}
</script>

<style scoped>
.customer-analysis-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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