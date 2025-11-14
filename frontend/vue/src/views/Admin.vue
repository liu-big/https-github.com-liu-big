<template>
  <div class="admin-container">
    <header class="admin-header">
      <h1>零食销售管理系统 - 管理面板</h1>
      <div class="user-info">
        <span>管理员: {{ user.username }}</span>
        <button @click="logout" class="logout-btn">退出</button>
      </div>
    </header>
    
    <div class="admin-content">
      <!-- 侧边栏导航 -->
      <nav class="sidebar">
        <ul>
          <li 
            v-for="item in menuItems" 
            :key="item.key"
            :class="{ active: activeTab === item.key }"
            @click="activeTab = item.key"
          >
            {{ item.label }}
          </li>
        </ul>
      </nav>
      
      <!-- 主内容区 -->
      <main class="main-content">
        <!-- 客户分群分析 -->
        <div v-if="activeTab === 'rfm'" class="analysis-section">
          <h2>客户分群分析 (RFM)</h2>
          <div ref="rfmChart" class="chart"></div>
          
          <div class="data-table">
            <h3>客户分群详情</h3>
            <table>
              <thead>
                <tr>
                  <th>客户ID</th>
                  <th>最近购买(天)</th>
                  <th>购买频率</th>
                  <th>消费金额</th>
                  <th>客户群体</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="customer in rfmData" :key="customer.user_id">
                  <td>{{ customer.user_id }}</td>
                  <td>{{ customer.recency }}</td>
                  <td>{{ customer.frequency }}</td>
                  <td>¥{{ customer.monetary }}</td>
                  <td>{{ customer.segment }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        
        <!-- 商品关联分析 -->
        <div v-if="activeTab === 'association'" class="analysis-section">
          <h2>商品关联分析 (Apriori)</h2>
          <div ref="associationChart" class="chart"></div>
          
          <div class="data-table">
            <h3>关联规则详情</h3>
            <table>
              <thead>
                <tr>
                  <th>前件商品</th>
                  <th>后件商品</th>
                  <th>支持度</th>
                  <th>置信度</th>
                  <th>提升度</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(rule, index) in associationData" :key="index">
                  <td>{{ rule.antecedent }}</td>
                  <td>{{ rule.consequent }}</td>
                  <td>{{ rule.support.toFixed(4) }}</td>
                  <td>{{ rule.confidence.toFixed(4) }}</td>
                  <td>{{ rule.lift.toFixed(4) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        
        <!-- 数据上传 -->
        <div v-if="activeTab === 'upload'" class="upload-section">
          <h2>数据上传</h2>
          <div class="upload-form">
            <input 
              type="file" 
              ref="fileInput" 
              accept=".csv" 
              @change="handleFileSelect"
            />
            <button @click="uploadData" :disabled="!selectedFile">
              上传数据
            </button>
          </div>
          <div v-if="uploadMessage" class="upload-message">
            {{ uploadMessage }}
          </div>
        </div>
      </main>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import * as echarts from 'echarts'

export default {
  name: 'Admin',
  data() {
    return {
      user: {},
      activeTab: 'rfm',
      menuItems: [
        { key: 'rfm', label: '客户分群分析' },
        { key: 'association', label: '商品关联分析' },
        { key: 'upload', label: '数据上传' }
      ],
      selectedFile: null,
      uploadMessage: '',
      rfmData: [],
      associationData: [],
      rfmChart: null,
      associationChart: null
    }
  },
  async mounted() {
    // 获取用户信息
    const userStr = localStorage.getItem('user')
    if (userStr) {
      this.user = JSON.parse(userStr)
    } else {
      this.$router.push('/login')
      return
    }
    
    // 加载默认分析数据
    await this.loadRFMData()
  },
  methods: {
    logout() {
      localStorage.removeItem('user')
      this.$router.push('/login')
    },
    
    async loadRFMData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/customer/rfm')
        this.rfmData = response.data
        
        // 渲染RFM图表
        await this.renderRFMChart()
      } catch (error) {
        console.error('获取RFM数据失败:', error)
      }
    },
    
    async loadAssociationData() {
      try {
        const response = await axios.get('http://localhost:5000/api/analysis/preference/association')
        this.associationData = response.data
        
        // 渲染关联图表
        await this.renderAssociationChart()
      } catch (error) {
        console.error('获取关联规则数据失败:', error)
      }
    },
    
    async renderRFMChart() {
      if (this.rfmChart) {
        this.rfmChart.dispose()
      }
      
      this.rfmChart = echarts.init(this.$refs.rfmChart)
      
      // 统计各分群数量
      const segmentCounts = {}
      this.rfmData.forEach(item => {
        segmentCounts[item.segment] = (segmentCounts[item.segment] || 0) + 1
      })
      
      const option = {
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
          data: Object.keys(segmentCounts).map(key => ({
            value: segmentCounts[key],
            name: key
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
      
      this.rfmChart.setOption(option)
    },
    
    async renderAssociationChart() {
      if (this.associationChart) {
        this.associationChart.dispose()
      }
      
      this.associationChart = echarts.init(this.$refs.associationChart)
      
      // 准备网络图数据
      const nodes = []
      const links = []
      const nodeSet = new Set()
      
      // 收集节点和连接
      this.associationData.slice(0, 10).forEach((rule, index) => {
        nodeSet.add(rule.antecedent)
        nodeSet.add(rule.consequent)
        
        links.push({
          source: rule.antecedent,
          target: rule.consequent,
          value: rule.lift
        })
      })
      
      // 创建节点
      Array.from(nodeSet).forEach(node => {
        nodes.push({
          name: node,
          symbolSize: 30,
          itemStyle: {
            color: '#409eff'
          }
        })
      })
      
      const option = {
        tooltip: {},
        animationDurationUpdate: 1500,
        animationEasingUpdate: 'quinticInOut',
        series: [{
          type: 'graph',
          layout: 'force',
          symbolSize: 50,
          roam: true,
          label: {
            show: true
          },
          edgeSymbol: ['circle', 'arrow'],
          edgeSymbolSize: [4, 10],
          edgeLabel: {
            fontSize: 20
          },
          data: nodes,
          links: links,
          lineStyle: {
            opacity: 0.9,
            width: 2,
            curveness: 0
          },
          force: {
            repulsion: 100
          }
        }]
      }
      
      this.associationChart.setOption(option)
    },
    
    handleFileSelect(event) {
      this.selectedFile = event.target.files[0]
    },
    
    async uploadData() {
      if (!this.selectedFile) {
        this.uploadMessage = '请选择文件'
        return
      }
      
      const formData = new FormData()
      formData.append('file', this.selectedFile)
      
      try {
        const response = await axios.post('http://localhost:5000/api/upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        
        this.uploadMessage = `上传成功！共处理 ${response.data.rows} 行数据`
        this.$refs.fileInput.value = ''
        this.selectedFile = null
      } catch (error) {
        this.uploadMessage = error.response?.data?.error || '上传失败'
      }
    }
  },
  
  watch: {
    activeTab(newTab) {
      if (newTab === 'rfm' && this.rfmData.length === 0) {
        this.loadRFMData()
      } else if (newTab === 'association' && this.associationData.length === 0) {
        this.loadAssociationData()
      }
    }
  },
  
  beforeUnmount() {
    // 销毁图表实例
    if (this.rfmChart) {
      this.rfmChart.dispose()
    }
    if (this.associationChart) {
      this.associationChart.dispose()
    }
  }
}
</script>

<style scoped>
.admin-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background-color: #409eff;
  color: white;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.logout-btn {
  padding: 8px 16px;
  background-color: #fff;
  color: #409eff;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.logout-btn:hover {
  background-color: #f2f2f2;
}

.admin-content {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.sidebar {
  width: 200px;
  background-color: #f5f5f5;
  border-right: 1px solid #ddd;
}

.sidebar ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.sidebar li {
  padding: 15px 20px;
  cursor: pointer;
  border-bottom: 1px solid #ddd;
  transition: background-color 0.3s;
}

.sidebar li:hover {
  background-color: #e0e0e0;
}

.sidebar li.active {
  background-color: #409eff;
  color: white;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.analysis-section,
.upload-section {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.analysis-section h2,
.upload-section h2 {
  margin-top: 0;
  color: #333;
}

.chart {
  width: 100%;
  height: 400px;
  margin-bottom: 30px;
}

.data-table {
  margin-top: 30px;
}

.data-table h3 {
  margin-bottom: 15px;
  color: #333;
}

.data-table table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.data-table th {
  background-color: #f8f9fa;
  font-weight: bold;
}

.upload-form {
  display: flex;
  gap: 15px;
  align-items: center;
  margin-bottom: 20px;
}

.upload-form input[type="file"] {
  flex: 1;
}

.upload-form button {
  padding: 10px 20px;
  background-color: #409eff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.upload-form button:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}

.upload-message {
  padding: 10px;
  border-radius: 4px;
  background-color: #f0f9ff;
  color: #409eff;
  border: 1px solid #409eff;
}
</style>