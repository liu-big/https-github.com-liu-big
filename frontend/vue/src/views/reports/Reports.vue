<template>
  <div class="reports-container">
    <el-card class="reports-card">
      <template #header>
        <div class="card-header">
          <span>报告导出</span>
        </div>
      </template>
      
      <div class="reports-content">
        <!-- 报告类型选择 -->
        <el-row :gutter="20" class="report-types">
          <el-col :span="8">
            <el-card class="report-type-card" @click="selectReport('sales')">
              <div class="report-type-content">
                <el-icon class="report-icon"><TrendCharts /></el-icon>
                <h3>销售分析报告</h3>
                <p>包含销售趋势、品类分布、区域销售等核心指标</p>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="8">
            <el-card class="report-type-card" @click="selectReport('customer')">
              <div class="report-type-content">
                <el-icon class="report-icon"><User /></el-icon>
                <h3>客户分析报告</h3>
                <p>包含客户分群、活跃度、消费行为等分析结果</p>
              </div>
            </el-card>
          </el-col>
          
          <el-col :span="8">
            <el-card class="report-type-card" @click="selectReport('product')">
              <div class="report-type-content">
                <el-icon class="report-icon"><Goods /></el-icon>
                <h3>商品分析报告</h3>
                <p>包含热销商品、商品关联、库存周转等分析</p>
              </div>
            </el-card>
          </el-col>
        </el-row>
        
        <!-- 报告配置 -->
        <el-card class="config-card" v-if="selectedReport">
          <template #header>
            <div class="config-header">
              <span>{{ getReportTitle(selectedReport) }}配置</span>
            </div>
          </template>
          
          <el-form :model="reportConfig" label-width="120px" class="config-form">
            <el-form-item label="报告名称">
              <el-input v-model="reportConfig.name" :placeholder="getDefaultReportName()"></el-input>
            </el-form-item>
            
            <el-form-item label="时间范围">
              <el-date-picker
                v-model="reportConfig.startDate"
                type="date"
                placeholder="开始日期"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                style="width: 45%; margin-right: 10px;"
              />
              <el-date-picker
                v-model="reportConfig.endDate"
                type="date"
                placeholder="结束日期"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                style="width: 45%;"
              />
            </el-form-item>
            
            <el-form-item label="导出格式">
              <el-radio-group v-model="reportConfig.format">
                <el-radio label="pdf" value="pdf">PDF</el-radio>
                <el-radio label="excel" value="excel">Excel</el-radio>
                <el-radio label="word" value="word">Word</el-radio>
              </el-radio-group>
            </el-form-item>
            
            <el-form-item label="包含内容">
              <el-checkbox-group v-model="reportConfig.content">
                <el-checkbox label="charts" value="charts">图表</el-checkbox>
                <el-checkbox label="tables" value="tables">数据表格</el-checkbox>
                <el-checkbox label="summary" value="summary">分析摘要</el-checkbox>
                <el-checkbox label="recommendations" value="recommendations">优化建议</el-checkbox>
              </el-checkbox-group>
            </el-form-item>
            
            <el-form-item>
              <el-button type="primary" @click="generateReport" :loading="generating">
                {{ generating ? '生成中...' : '生成报告' }}
              </el-button>
              <el-button @click="resetConfig">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
        
        <!-- 生成历史 -->
        <el-card class="history-card">
          <template #header>
            <div class="history-header">
              <span>生成历史</span>
            </div>
          </template>
          
          <el-table :data="reportHistory" style="width: 100%">
            <el-table-column prop="name" label="报告名称" />
            <el-table-column prop="type" label="报告类型" />
            <el-table-column prop="date" label="生成时间" width="180" />
            <el-table-column prop="format" label="格式" width="80" />
            <el-table-column label="操作" width="150">
              <template #default="scope">
                <el-button size="small" type="primary" @click="downloadReport(scope.row)">下载</el-button>
                <el-button size="small" @click="viewReport(scope.row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </div>
    </el-card>
  </div>
</template>

<script>
import { TrendCharts, User, Goods } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'Reports',
  components: {
    TrendCharts,
    User,
    Goods
  },
  data() {
    return {
      selectedReport: '',
      reportConfig: {
        name: '',
        startDate: '',
        endDate: '',
        format: 'pdf',
        content: ['charts', 'tables', 'summary']
      },
      generating: false,
      reportHistory: [
        {
          id: 1,
          name: '2025年10月销售分析报告',
          type: '销售分析报告',
          date: '2025-10-31 15:30',
          format: 'pdf'
        },
        {
          id: 2,
          name: 'Q4客户分析报告',
          type: '客户分析报告',
          date: '2025-10-25 10:15',
          format: 'excel'
        },
        {
          id: 3,
          name: '商品关联分析报告',
          type: '商品分析报告',
          date: '2025-10-20 09:45',
          format: 'word'
        }
      ]
    }
  },
  methods: {
    selectReport(type) {
      this.selectedReport = type
      this.reportConfig.name = this.getDefaultReportName()
    },
    
    getReportTitle(type) {
      const titles = {
        sales: '销售分析报告',
        customer: '客户分析报告',
        product: '商品分析报告'
      }
      return titles[type] || ''
    },
    
    getDefaultReportName() {
      if (!this.selectedReport) return ''
      
      const now = new Date()
      const dateStr = `${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, '0')}${String(now.getDate()).padStart(2, '0')}`
      
      return `${this.getReportTitle(this.selectedReport)}_${dateStr}`
    },
    
    async generateReport() {
      if (!this.selectedReport) {
        this.$message.warning('请选择报告类型')
        return
      }
      
      this.generating = true
      
      try {
        // 调用后端API生成真实数据报告
        const response = await axios.post('http://localhost:5000/api/report/generate', {
          type: this.selectedReport,
          format: this.reportConfig.format,
          name: this.reportConfig.name || this.getDefaultReportName(),
          startDate: this.reportConfig.startDate,
          endDate: this.reportConfig.endDate,
          content: ['summary', 'charts', 'tables'] // 默认包含所有内容
        }, {
          responseType: 'blob' // 重要：设置响应类型为blob
        })
        
        // 创建下载链接
        const blob = new Blob([response.data], { 
          type: response.headers['content-type'] || 'application/octet-stream' 
        })
        const link = document.createElement('a')
        // 根据格式确定正确的文件扩展名
        let fileExtension = this.reportConfig.format;
        if (this.reportConfig.format === 'excel') {
          fileExtension = 'csv';
        } else if (this.reportConfig.format === 'word') {
          fileExtension = 'docx';
        }
        link.href = URL.createObjectURL(blob)
        link.download = `${this.reportConfig.name || this.getDefaultReportName()}.${fileExtension}`
        
        // 触发下载
        link.click()
        
        // 清理URL对象
        URL.revokeObjectURL(link.href)
        
        // 添加到历史记录
        const newReport = {
          id: this.reportHistory.length + 1,
          name: this.reportConfig.name || this.getDefaultReportName(),
          type: this.getReportTitle(this.selectedReport),
          date: new Date().toLocaleString('zh-CN'),
          format: this.reportConfig.format
        }
        
        this.reportHistory.unshift(newReport)
        
        this.$message.success('报告生成成功')
      } catch (error) {
        console.error('报告生成失败:', error)
        this.$message.error('报告生成失败: ' + (error.response?.data?.error || error.message))
      } finally {
        this.generating = false
      }
    },
    
    resetConfig() {
      this.reportConfig = {
        name: '',
        startDate: '',
        endDate: '',
        format: 'pdf',
        content: ['charts', 'tables', 'summary']
      }
    },
    
    async downloadReport(report) {
      try {
        // 根据报告格式调用后端API生成报告
        const response = await axios.post('http://localhost:5000/api/report/generate', {
          name: report.name,
          type: this.getReportTypeByName(report.type),
          startDate: '', // 历史报告没有日期范围
          endDate: '',
          format: report.format,
          content: ['summary', 'charts', 'tables']
        }, {
          responseType: 'blob' // 重要：设置响应类型为blob
        })
        
        // 创建下载链接
        const blob = new Blob([response.data], { 
          type: response.headers['content-type'] || 'application/octet-stream' 
        })
        const link = document.createElement('a')
        // 根据格式确定正确的文件扩展名
        let fileExtension = report.format;
        if (report.format === 'excel') {
          fileExtension = 'csv';
        } else if (report.format === 'word') {
          fileExtension = 'docx';
        }
        link.href = URL.createObjectURL(blob)
        link.download = `${report.name}.${fileExtension}`
        
        // 触发下载
        link.click()
        
        // 清理URL对象
        URL.revokeObjectURL(link.href)
        
        this.$message.success(`报告下载成功: ${report.name}`)
      } catch (error) {
        console.error('报告下载失败:', error)
        this.$message.error('报告下载失败: ' + (error.response?.data?.error || error.message))
      }
    },
    
    generatePDFContent(report) {
      // 生成简单的PDF内容（文本格式）
      let content = `零食销售分析报告\n`;
      content += `报告名称: ${report.name}\n`;
      content += `报告类型: ${report.type}\n`;
      content += `生成时间: ${new Date().toLocaleString('zh-CN')}\n\n`;
      
      if (report.content.includes('summary')) {
        content += `报告摘要:\n`;
        content += `  本报告分析了${report.startDate || '开始'}至${report.endDate || '至今'}期间的销售数据。\n\n`;
      }
      
      if (report.content.includes('charts')) {
        content += `图表数据:\n`;
        content += `  由于纯文本格式限制，图表无法在此显示。\n`;
        content += `  请查看系统中的可视化图表获取详细信息。\n\n`;
      }
      
      if (report.content.includes('tables')) {
        content += `详细数据:\n`;
        content += `  由于纯文本格式限制，表格数据无法在此完整显示。\n`;
        content += `  请导出为Excel格式获取完整的结构化数据。\n\n`;
      }
      
      content += `报告结束\n`;
      
      return content;
    },
    
    generateExcelContent(report) {
      let content = '';
      
      // 添加标题行
      content += `零食销售分析报告\n`;
      content += `报告名称,${report.name}\n`;
      content += `报告类型,${report.type}\n`;
      content += `生成时间,${new Date().toLocaleString('zh-CN')}\n`;
      content += `\n`;
      
      if (report.content.includes('summary')) {
        content += `报告摘要\n`;
        content += `分析期间,${report.startDate || '开始'}至${report.endDate || '至今'}\n`;
        content += `\n`;
      }
      
      if (report.content.includes('charts')) {
        content += `图表数据\n`;
        content += `图表类型,数据描述\n`;
        content += `销售趋势图,"由于CSV格式限制，图表无法在此显示，请查看系统中的可视化图表"\n`;
        content += `品类分布图,"请查看系统中的可视化图表获取详细信息"\n`;
        content += `\n`;
      }
      
      if (report.content.includes('tables')) {
        content += `详细数据\n`;
        content += `数据类型,描述\n`;
        content += `销售数据,"由于CSV格式限制，详细数据请在系统中查看"\n`;
        content += `客户数据,"请在系统中查看完整客户信息"\n`;
        content += `商品数据,"请在系统中查看完整商品信息"\n`;
        content += `\n`;
      }
      
      content += `报告结束\n`;
      
      return content;
    },
    
    generateWordContent(report) {
      let content = '';
      
      // 添加基本格式
      content += `\t\t\t\t零食销售分析报告\n\n`;
      content += `报告名称:\t${report.name}\n`;
      content += `报告类型:\t${report.type}\n`;
      content += `生成时间:\t${new Date().toLocaleString('zh-CN')}\n\n`;
      
      if (report.content.includes('summary')) {
        content += `┌────────────────────────────────────┐\n`;
        content += `│               报告摘要               │\n`;
        content += `└────────────────────────────────────┘\n`;
        content += `分析期间: ${report.startDate || '开始'}至${report.endDate || '至今'}\n\n`;
      }
      
      if (report.content.includes('charts')) {
        content += `┌────────────────────────────────────┐\n`;
        content += `│               图表数据               │\n`;
        content += `└────────────────────────────────────┘\n`;
        content += `由于纯文本格式限制，图表无法在此显示。\n`;
        content += `请查看系统中的可视化图表获取详细信息。\n\n`;
      }
      
      if (report.content.includes('tables')) {
        content += `┌────────────────────────────────────┐\n`;
        content += `│               详细数据               │\n`;
        content += `└────────────────────────────────────┘\n`;
        content += `由于纯文本格式限制，表格数据无法在此完整显示。\n`;
        content += `请导出为Excel格式获取完整的结构化数据。\n\n`;
      }
      
      content += `──────────────────────────────────────\n`;
      content += `\t\t\t\t报告结束\n`;
      
      return content;
    },
    
    generateTextContent(report) {
      // 生成纯文本格式报告
      return this.generateWordContent(report);
    },
    
    getReportTypeByName(reportName) {
      const reportTypes = {
        '销售分析报告': 'sales',
        '客户分析报告': 'customer',
        '商品分析报告': 'product'
      }
      return reportTypes[reportName] || 'sales'
    },
    
    viewReport(report) {
      this.$message.info(`查看报告: ${report.name}`)
      // 模拟查看过程
    }
  }
}
</script>

<style scoped>
.reports-container {
  padding: 20px;
}

.card-header {
  font-size: 18px;
  font-weight: bold;
  color: #333;
}

.report-types {
  margin-bottom: 30px;
}

.report-type-card {
  cursor: pointer;
  transition: all 0.3s;
  text-align: center;
}

.report-type-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.report-type-content {
  padding: 20px 10px;
}

.report-icon {
  font-size: 48px;
  margin-bottom: 15px;
  color: #409eff;
}

.config-card {
  margin-bottom: 30px;
}

.history-card {
  margin-top: 20px;
}

.config-form {
  max-width: 600px;
}
</style>