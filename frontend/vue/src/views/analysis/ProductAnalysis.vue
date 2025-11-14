<template>
  <div class="product-analysis-container">
    <el-card class="analysis-card">
      <template #header>
        <div class="card-header">
          <span>商品分析</span>
          <div class="header-actions">
            <el-select v-model="analysisType" @change="refreshData" style="width: 150px;">
              <el-option label="关联规则" value="association"></el-option>
              <el-option label="桑基图" value="sankey"></el-option>
            </el-select>
            <el-button type="primary" @click="refreshData">刷新</el-button>
          </div>
        </div>
      </template>
      
      <div class="analysis-content">
        <el-tabs v-model="activeTab" type="card" @tab-change="handleTabChange">
          <el-tab-pane label="关联网络图" name="network">
            <el-row :gutter="20" class="charts-row">
              <el-col :span="24">
                <el-card class="chart-card">
                  <template #header>
                    <div class="chart-header">
                      <span>商品关联网络图</span>
                    </div>
                  </template>
                  <div ref="associationChart" class="chart-container" v-show="chartVisible"></div>
                </el-card>
              </el-col>
            </el-row>
            
            <!-- 添加关联规则统计信息 -->
            <el-row :gutter="20" class="stats-row">
              <el-col :span="8">
                <el-card class="stat-card">
                  <div class="stat-content">
                    <div class="stat-value">{{ associationData.length }}</div>
                    <div class="stat-label">关联规则总数</div>
                  </div>
                </el-card>
              </el-col>
              <el-col :span="8">
                <el-card class="stat-card">
                  <div class="stat-content">
                    <div class="stat-value">{{ getAvgLift() }}</div>
                    <div class="stat-label">平均提升度</div>
                  </div>
                </el-card>
              </el-col>
              <el-col :span="8">
                <el-card class="stat-card">
                  <div class="stat-content">
                    <div class="stat-value">{{ getHighConfidenceCount() }}</div>
                    <div class="stat-label">高置信度规则</div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </el-tab-pane>
          
          <el-tab-pane label="关联规则列表" name="rules">
            <el-card class="rules-card">
              <template #header>
                <div class="rules-header">
                  <span>关联规则详情</span>
                </div>
              </template>
              <el-table :data="associationRules" height="400" style="width: 100%">
                <el-table-column prop="antecedents_names" label="前提项" />
                <el-table-column prop="consequents_names" label="结论项" />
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
                <el-table-column prop="lift" label="提升度">
                  <template #default="scope">
                    {{ scope.row.lift.toFixed(2) }}
                  </template>
                </el-table-column>
              </el-table>
            </el-card>
          </el-tab-pane>
        </el-tabs>
      </div>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'

export default {
  name: 'ProductAnalysis',
  data() {
    return {
      analysisType: 'association',
      activeTab: 'network',
      associationData: [],
      associationRules: [],
      associationChart: null,
      chartVisible: true,
      products: []
    }
  },
  async mounted() {
    // 获取商品数据用于关联规则显示
    await this.fetchProducts()
    await this.fetchProductData()
    // 使用setTimeout确保DOM完全渲染后再初始化图表
    setTimeout(async () => {
      await this.renderAssociationChart()
    }, 100)
  },
  methods: {
    async fetchProducts() {
      try {
        const response = await axios.get('http://localhost:5000/api/products')
        this.products = response.data
      } catch (error) {
        console.error('获取商品数据失败:', error)
        this.$message.error('获取商品数据失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async fetchProductData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/preference/association')
        this.associationData = response.data
        
        // 处理关联规则数据，添加商品名称
        this.associationRules = this.associationData.map(rule => {
          const antecedents_names = rule.antecedents.map(id => {
            const product = this.products.find(p => p.id === id)
            return product ? product.name : `商品${id}`
          }).join(', ')
          
          const consequents_names = rule.consequents.map(id => {
            const product = this.products.find(p => p.id === id)
            return product ? product.name : `商品${id}`
          }).join(', ')
          
          return {
            ...rule,
            antecedents_names,
            consequents_names
          }
        })
      } catch (error) {
        console.error('获取商品数据失败:', error)
        this.$message.error('获取商品数据失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    getAvgLift() {
      if (!this.associationData || this.associationData.length === 0) return 0
      const totalLift = this.associationData.reduce((sum, rule) => sum + rule.lift, 0)
      return (totalLift / this.associationData.length).toFixed(2)
    },
    
    getHighConfidenceCount() {
      if (!this.associationData || this.associationData.length === 0) return 0
      return this.associationData.filter(rule => rule.confidence >= 0.8).length
    },
    
    async renderAssociationChart() {
      try {
        // 控制图表显示以确保DOM已更新
        this.chartVisible = false
        await this.$nextTick()
        this.chartVisible = true
        await this.$nextTick()
        
        // 等待DOM更新完成
        await new Promise(resolve => setTimeout(resolve, 50))
        
        if (this.associationChart) {
          this.associationChart.dispose()
        }
        
        // 确保DOM元素存在且可见后再初始化图表
        if (this.$refs.associationChart) {
          this.associationChart = echarts.init(this.$refs.associationChart)
          
          // 使用实际数据而不是示例数据
          if (this.associationData && this.associationData.length > 0) {
            // 准备节点和连线数据
            const nodes = []
            const links = []
            const nodeSet = new Set()
            const categories = [
              { name: '先行项' },
              { name: '后续项' }
            ]
            
            // 提取节点和连接
            this.associationData.slice(0, 15).forEach((rule, index) => {
              // 获取商品名称
              const antecedentNames = rule.antecedents.map(id => {
                const product = this.products.find(p => p.id === id)
                return product ? product.name : `商品${id}`
              })
              
              const consequentNames = rule.consequents.map(id => {
                const product = this.products.find(p => p.id === id)
                return product ? product.name : `商品${id}`
              })
              
              const antecedent = antecedentNames.join(', ')
              const consequent = consequentNames.join(', ')
              
              if (!nodeSet.has(antecedent)) {
                nodes.push({ 
                  id: antecedent, 
                  name: antecedent, 
                  symbolSize: 30 + rule.lift * 10,
                  category: 0
                })
                nodeSet.add(antecedent)
              }
              
              if (!nodeSet.has(consequent)) {
                nodes.push({ 
                  id: consequent, 
                  name: consequent, 
                  symbolSize: 30 + rule.lift * 10,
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
            
            const option = {
              title: {
                text: '商品关联网络图',
                left: 'center'
              },
              tooltip: {
                formatter: function(params) {
                  if (params.dataType === 'node') {
                    return `${params.name}`
                  } else {
                    return `${params.source} → ${params.target}<br/>提升度: ${params.value.toFixed(2)}`
                  }
                }
              },
              legend: [{
                data: ['先行项', '后续项']
              }],
              series: [{
                type: 'graph',
                layout: 'force',
                animation: true,
                label: {
                  show: true,
                  position: 'right',
                  formatter: '{b}',
                  fontSize: 12
                },
                draggable: true,
                roam: true,
                emphasis: {
                  focus: 'adjacency',
                  lineStyle: {
                    width: 10
                  }
                },
                edgeSymbol: ['circle', 'arrow'],
                edgeSymbolSize: [4, 10],
                data: nodes,
                links: links,
                categories: categories,
                force: {
                  repulsion: 100,
                  gravity: 0.1,
                  edgeLength: 200,
                  layoutAnimation: true
                },
                lineStyle: {
                  color: 'source',
                  curveness: 0.3
                }
              }]
            }
            
            this.associationChart.setOption(option)
          } else {
            // 如果没有数据，显示示例数据
            const nodes = []
            const links = []
            const categories = [
              { name: '商品A' },
              { name: '商品B' },
              { name: '商品C' }
            ]
            
            // 添加节点
            nodes.push({ 
              id: '商品A', 
              name: '商品A', 
              symbolSize: 50,
              category: 0
            })
            
            nodes.push({ 
              id: '商品B', 
              name: '商品B', 
              symbolSize: 40,
              category: 1
            })
            
            nodes.push({ 
              id: '商品C', 
              name: '商品C', 
              symbolSize: 30,
              category: 2
            })
            
            // 添加连线
            links.push({
              source: '商品A',
              target: '商品B',
              value: 0.8
            })
            
            links.push({
              source: '商品B',
              target: '商品C',
              value: 0.6
            })
            
            const option = {
              title: {
                text: '商品关联网络图（示例数据）',
                left: 'center'
              },
              tooltip: {
                formatter: '{b}: {c}'
              },
              legend: [{
                data: ['商品A', '商品B', '商品C']
              }],
              series: [{
                type: 'graph',
                layout: 'force',
                animation: false,
                label: {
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
                categories: categories,
                force: {
                  repulsion: 200
                },
                lineStyle: {
                  color: 'source',
                  curveness: 0.3
                }
              }]
            }
            
            this.associationChart.setOption(option)
          }
        }
      } catch (error) {
        console.error('渲染关联图表失败:', error)
        this.$message.error('渲染关联图表失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    async refreshData() {
      await this.fetchProducts()
      await this.fetchProductData()
      // 使用setTimeout确保DOM完全渲染后再初始化图表
      setTimeout(async () => {
        await this.renderAssociationChart()
      }, 100)
      this.$message.success('数据刷新成功')
    },
    
    async handleTabChange(tabName) {
      if (tabName === 'network') {
        // 切换到网络图标签时重新渲染图表
        await this.renderAssociationChart()
      }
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
.product-analysis-container {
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
  height: 500px;
}

.rules-card {
  margin-top: 20px;
}

.rules-header {
  font-weight: bold;
}

.stats-row {
  margin-top: 20px;
}

.stat-card {
  text-align: center;
}

.stat-content {
  padding: 20px 0;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-top: 5px;
}
</style>