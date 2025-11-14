<template>
  <div class="data-upload-container">
    <el-card class="upload-card">
      <template #header>
        <div class="card-header">
          <span>数据上传</span>
        </div>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="12">
          <el-card class="upload-section">
            <template #header>
              <div class="section-header">
                <el-icon><Upload /></el-icon>
                <span>文件上传</span>
              </div>
            </template>
            
            <div class="upload-content">
              <el-upload
                class="upload-demo"
                drag
                action="/api/upload"
                :auto-upload="false"
                :on-change="handleFileChange"
                :file-list="fileList"
              >
                <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                <div class="el-upload__text">
                  将文件拖到此处，或<em>点击上传</em>
                </div>
                <template #tip>
                  <div class="el-upload__tip">
                    支持 CSV、Excel 文件，且不超过 10MB
                  </div>
                </template>
              </el-upload>
              
              <div class="upload-actions">
                <el-button type="primary" @click="submitUpload" :loading="uploading">
                  {{ uploading ? '上传中...' : '上传文件' }}
                </el-button>
                <el-button @click="clearFile">清空</el-button>
              </div>
            </div>
          </el-card>
        </el-col>
        
        <el-col :span="12">
          <el-card class="generate-section">
            <template #header>
              <div class="section-header">
                <el-icon><MagicStick /></el-icon>
                <span>生成示例数据</span>
              </div>
            </template>
            
            <div class="generate-content">
              <el-form :model="sampleDataForm" label-width="100px">
                <el-form-item label="销售记录数">
                  <el-input-number v-model="sampleDataForm.salesCount" :min="10" :max="10000" />
                </el-form-item>
                
                <el-form-item label="产品数量">
                  <el-input-number v-model="sampleDataForm.productsCount" :min="5" :max="100" disabled />
                </el-form-item>
                
                <el-form-item label="客户数量">
                  <el-input-number v-model="sampleDataForm.customersCount" :min="10" :max="1000" disabled />
                </el-form-item>
                
                <el-form-item>
                  <el-button type="success" @click="generateSampleData" :loading="generating">
                    {{ generating ? '生成中...' : '生成示例数据' }}
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </el-card>
          
          <el-card class="scrape-section" style="margin-top: 20px;">
            <template #header>
              <div class="section-header">
                <el-icon><Search /></el-icon>
                <span>网络爬取数据</span>
              </div>
            </template>
            
            <div class="scrape-content">
              <el-form :model="scrapeForm" label-width="100px">
                <el-form-item label="销售记录数">
                  <el-input-number v-model="scrapeForm.salesCount" :min="10" :max="10000" />
                </el-form-item>
                
                <el-form-item>
                  <el-button type="warning" @click="scrapeData" :loading="scraping">
                    {{ scraping ? '爬取中...' : '爬取数据' }}
                  </el-button>
                </el-form-item>
              </el-form>
              
              <div class="scrape-info">
                <p>说明：</p>
                <ul>
                  <li>此功能将从网络爬取真实的零食销售数据</li>
                  <li>数据包括产品信息、客户信息和销售记录</li>
                  <li>爬取的数据将自动保存到数据库中</li>
                </ul>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
      
      <el-card class="preview-card" v-if="previewData.length > 0" style="margin-top: 20px;">
        <template #header>
          <div class="card-header">
            <span>数据预览</span>
            <el-button @click="clearPreview" type="danger" size="small">清空预览</el-button>
          </div>
        </template>
        
        <el-table :data="previewData" height="300" style="width: 100%">
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="name" label="名称" />
          <el-table-column prop="category" label="分类" />
          <el-table-column prop="price" label="价格" />
          <el-table-column prop="specification" label="规格" />
        </el-table>
      </el-card>
    </el-card>
  </div>
</template>

<script>
import { Upload, UploadFilled, MagicStick, Search } from '@element-plus/icons-vue'
import axios from 'axios'

export default {
  name: 'DataUpload',
  components: {
    Upload,
    UploadFilled,
    MagicStick,
    Search
  },
  data() {
    return {
      fileList: [],
      uploading: false,
      generating: false,
      scraping: false,
      sampleDataForm: {
        salesCount: 100,
        productsCount: 50,
        customersCount: 100
      },
      scrapeForm: {
        salesCount: 100
      },
      previewData: []
    }
  },
  methods: {
    handleFileChange(file, fileList) {
      this.fileList = fileList.slice(-1); // 只保留最后一个文件
    },
    
    submitUpload() {
      if (this.fileList.length === 0) {
        this.$message.warning('请先选择文件');
        return;
      }
      this.uploading = true;
      // 模拟上传过程，实际项目中应使用axios等发送请求
      setTimeout(() => {
        this.uploading = false;
        this.$message.success('文件上传成功');
        this.fileList = [];
      }, 2000);
    },
    
    clearFile() {
      this.fileList = [];
    },
    
    async generateSampleData() {
      this.generating = true;
      try {
        const response = await axios.post('http://localhost:5000/api/generate-sample-data', {
          sales: this.sampleDataForm.salesCount,
          products: this.sampleDataForm.productsCount,
          customers: this.sampleDataForm.customersCount,
          days: 30
        });
        
        this.$message.success('示例数据生成成功');
        // 假设后端返回了少量数据用于预览
        this.previewData = [
          { id: 1, name: '原味薯片', category: '薯片', price: 5.5, specification: '100g' },
          { id: 2, name: '烧烤味薯片', category: '薯片', price: 5.5, specification: '100g' },
          { id: 3, name: '番茄味薯片', category: '薯片', price: 5.5, specification: '100g' },
          { id: 4, name: '海苔味薯片', category: '薯片', price: 5.5, specification: '100g' },
          { id: 5, name: '麻辣薯片', category: '薯片', price: 5.5, specification: '100g' }
        ];
      } catch (error) {
        this.$message.error('生成示例数据失败: ' + error.message);
      } finally {
        this.generating = false;
      }
    },
    
    async scrapeData() {
      this.scraping = true;
      try {
        const response = await axios.post('http://localhost:5000/api/scrape/data', {
          num_records: this.scrapeForm.salesCount
        });
        this.$message.success(response.data.message);
        this.$emit('data-updated');
        // 这里可以更新 previewData 或者通过其他方式通知父组件刷新
      } catch (error) {
        this.$message.error('数据爬取失败: ' + error.message);
      } finally {
        this.scraping = false;
      }
    },
    
    clearPreview() {
      this.previewData = [];
    }
  },
  mounted() {
    // 确保 uploadRef 在模板中被正确引用
    // 如果 el-upload 组件有 ref="uploadRef"，则需要在 template 中添加
    // 但在此版本中，我们通过 $refs 访问，所以需要确保在 template 的 el-upload 上添加 ref="uploadRef"
  }
}
</script>

<style scoped>
.data-upload-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: bold;
}

.upload-content, .generate-content, .scrape-content {
  padding: 20px 0;
}

.upload-actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}

.scrape-info {
  margin-top: 20px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.scrape-info p {
  font-weight: bold;
  margin-bottom: 10px;
}

.scrape-info ul {
  padding-left: 20px;
}

.scrape-info li {
  margin-bottom: 5px;
}
</style>