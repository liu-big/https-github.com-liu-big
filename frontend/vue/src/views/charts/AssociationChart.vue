<template>
  <div class="association-chart-container">
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>商品关联分析</span>
          <div class="header-actions">
            <el-select v-model="chartType" @change="updateChart" style="width: 120px;">
              <el-option label="网络图" value="network"></el-option>
              <el-option label="桑基图" value="sankey"></el-option>
            </el-select>
            <el-button type="primary" @click="refreshChart">刷新</el-button>
          </div>
        </div>
      </template>
      
      <div class="chart-content">
        <div ref="associationChart" class="chart-container"></div>
      </div>
    </el-card>
    
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>关联规则数据</span>
        </div>
      </template>
      
      <el-table :data="associationRules" height="400" style="width: 100%">
        <el-table-column prop="antecedents" label="前提项">
          <template #default="scope">
            {{ scope.row.antecedents.join(', ') }}
          </template>
        </el-table-column>
        <el-table-column prop="consequents" label="结论项">
          <template #default="scope">
            {{ scope.row.consequents.join(', ') }}
          </template>
        </el-table-column>
        <el-table-column prop="support" label="支持度">
          <template #default="scope">
            {{ (scope.row.support * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column prop="confidence" label="置信度">
          <template #default="scope">
            {{ (scope.row.confidence * 100).toFixed(2) }}%
          </template>
        </el-table-column>
        <el-table-column prop="lift" label="提升度" />
      </el-table>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'

export default {
  name: 'AssociationChart',
  data() {
    return {
      chartType: 'network',
      associationChart: null,
      associationRules: []
    }
  },
  async mounted() {
    await this.fetchAssociationData()
    await this.renderChart()
  },
  methods: {
    async fetchAssociationData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/preference/association')
        this.associationRules = response.data
      } catch (error) {
        console.error('获取关联数据失败:', error)
        this.$message.error('获取关联数据失败')
      }
    },
    
    async renderChart() {
      if (this.associationChart) {
        this.associationChart.dispose()
      }
      
      this.associationChart = echarts.init(this.$refs.associationChart)
      
      let option = {}
      
      switch (this.chartType) {
        case 'graph':
          // 准备网络图数据
          const nodes = []
          const links = []
          const nodeSet = new Set()
          
          // 提取节点和连接
          this.associationRules.slice(0, 10).forEach((rule, index) => {
            const antecedent = rule.antecedents.join(', ')
            const consequent = rule.consequents.join(', ')
            
            if (!nodeSet.has(antecedent)) {
              nodes.push({ 
                id: antecedent, 
                name: antecedent, 
                symbolSize: 50 + rule.lift * 10,
                category: 0
              })
              nodeSet.add(antecedent)
            }
            
            if (!nodeSet.has(consequent)) {
              nodes.push({ 
                id: consequent, 
                name: consequent, 
                symbolSize: 40 + rule.lift * 10,
                category: 1
              })
              nodeSet.add(consequent)
            }
            
            links.push({
              source: antecedent,
              target: consequent,
              value: rule.lift
            })
          })
          
          option = {
            title: {
              text: '商品关联网络图'
            },
            tooltip: {
              formatter: '{b}: {c}'
            },
            legend: [{
              data: ['商品A', '商品B']
            }],
            series: [{
              type: 'graph',
              layout: 'force',
              animation: false,
              label: {
                show: true,
                position: 'right',
                formatter: '{b}'
              },
              draggable: true,
              roam: true,
              emphasis: {
                focus: 'adjacency'
              },
              edgeSymbol: ['circle', 'arrow'],
              edgeSymbolSize: [4, 10],
              data: nodes,
              links: links,
              categories: [
                { name: '商品A' },
                { name: '商品B' }
              ],
              force: {
                repulsion: 1000,
                edgeLength: 200
              },
              lineStyle: {
                color: 'source',
                curveness: 0.3
              }
            }]
          }
          break
          
        case 'sankey':
          // 准备桑基图数据
          const sankeyNodes = []
          const sankeyLinks = []
          const sankeyNodeSet = new Set()
          
          // 提取节点和连接
          this.associationRules.forEach((rule, index) => {
            const antecedent = rule.antecedents.join(', ')
            const consequent = rule.consequents.join(', ')
            
            if (!sankeyNodeSet.has(antecedent)) {
              sankeyNodes.push({ name: antecedent })
              sankeyNodeSet.add(antecedent)
            }
            
            if (!sankeyNodeSet.has(consequent)) {
              sankeyNodes.push({ name: consequent })
              sankeyNodeSet.add(consequent)
            }
            
            sankeyLinks.push({
              source: antecedent,
              target: consequent,
              value: rule.lift
            })
          })
          
          option = {
            title: {
              text: '商品关联桑基图'
            },
            tooltip: {
              trigger: 'item',
              triggerOn: 'mousemove'
            },
            series: [{
              type: 'sankey',
              layout: 'none',
              emphasis: {
                focus: 'adjacency'
              },
              data: sankeyNodes,
              links: sankeyLinks,
              lineStyle: {
                color: 'source',
                curveness: 0.5
              }
            }]
          }
          break
      }
      
      this.associationChart.setOption(option)
    },
    
    updateChart() {
      this.renderChart()
    },
    
    async refreshChart() {
      await this.fetchAssociationData()
      this.renderChart()
      this.$message.success('图表刷新成功')
    }
  },
  
  beforeUnmount() {
    if (this.associationChart) {
      this.associationChart.dispose()
    }
  }
}
</script>

<style scoped>
.association-chart-container {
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

.chart-container {
  width: 100%;
  height: 500px;
}
</style>