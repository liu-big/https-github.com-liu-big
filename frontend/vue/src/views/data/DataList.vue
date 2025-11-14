<template>
  <div class="data-list-container">
    <el-card class="data-card">
      <template #header>
        <div class="card-header">
          <span>数据列表</span>
          <div class="header-actions">
            <el-button type="primary" @click="refreshData">刷新</el-button>
            <el-button type="danger" @click="deleteSelected" :disabled="selectedRows.length === 0">删除选中</el-button>
          </div>
        </div>
      </template>
      
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="商品数据" name="products">
          <el-table 
            :data="productsData" 
            style="width: 100%" 
            height="500"
            @selection-change="handleProductSelectionChange"
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="name" label="商品名称" />
            <el-table-column prop="category" label="品类" />
            <el-table-column prop="price" label="价格">
              <template #default="scope">
                ¥{{ scope.row.price }}
              </template>
            </el-table-column>
            <el-table-column prop="specification" label="规格" />
            <el-table-column label="操作" width="150">
              <template #default="scope">
                <el-button size="small" @click="editProduct(scope.row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteProduct(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        
        <el-tab-pane label="客户数据" name="customers">
          <el-table 
            :data="customersData" 
            style="width: 100%" 
            height="500"
            @selection-change="handleCustomerSelectionChange"
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="gender" label="性别" />
            <el-table-column prop="age" label="年龄" />
            <el-table-column label="操作" width="150">
              <template #default="scope">
                <el-button size="small" @click="editCustomer(scope.row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteCustomer(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        
        <el-tab-pane label="销售数据" name="sales">
          <el-table 
            :data="salesData" 
            style="width: 100%" 
            height="500"
            @selection-change="handleSalesSelectionChange"
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="product_id" label="商品ID" />
            <el-table-column prop="user_id" label="客户ID" />
            <el-table-column prop="sale_time" label="销售时间" />
            <el-table-column prop="quantity" label="数量" />
            <el-table-column prop="amount" label="金额">
              <template #default="scope">
                ¥{{ scope.row.amount }}
              </template>
            </el-table-column>
            <el-table-column prop="channel" label="渠道" />
            <el-table-column prop="region" label="地区" />
            <el-table-column label="操作" width="150">
              <template #default="scope">
                <el-button size="small" @click="editSale(scope.row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteSale(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
      
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="totalItems"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 商品编辑对话框 -->
    <el-dialog v-model="productDialogVisible" :title="productForm.id ? '编辑商品' : '添加商品'" width="500px">
      <el-form :model="productForm" label-width="80px">
        <el-form-item label="商品名称">
          <el-input v-model="productForm.name" />
        </el-form-item>
        <el-form-item label="品类">
          <el-input v-model="productForm.category" />
        </el-form-item>
        <el-form-item label="价格">
          <el-input-number v-model="productForm.price" :precision="2" :step="0.1" />
        </el-form-item>
        <el-form-item label="规格">
          <el-input v-model="productForm.specification" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="productDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveProduct">保存</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 客户编辑对话框 -->
    <el-dialog v-model="customerDialogVisible" :title="customerForm.id ? '编辑客户' : '添加客户'" width="500px">
      <el-form :model="customerForm" label-width="80px">
        <el-form-item label="性别">
          <el-select v-model="customerForm.gender">
            <el-option label="男" value="男" />
            <el-option label="女" value="女" />
          </el-select>
        </el-form-item>
        <el-form-item label="年龄">
          <el-input-number v-model="customerForm.age" :min="1" :max="120" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="customerDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveCustomer">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'DataList',
  data() {
    return {
      activeTab: 'products',
      currentPage: 1,
      pageSize: 20,
      totalItems: 0,
      selectedRows: [],
      
      // 商品数据
      productsData: [],
      productDialogVisible: false,
      productForm: {
        id: null,
        name: '',
        category: '',
        price: 0,
        specification: ''
      },
      
      // 客户数据
      customersData: [],
      customerDialogVisible: false,
      customerForm: {
        id: null,
        gender: '男',
        age: 18
      },
      
      // 销售数据
      salesData: []
    }
  },
  async mounted() {
    await this.loadData()
  },
  methods: {
    async loadData() {
      try {
        // 获取商品数据
        const productsResponse = await axios.get('/api/products')
        this.productsData = productsResponse.data
        
        // 获取客户数据
        const customersResponse = await axios.get('/api/customers')
        this.customersData = customersResponse.data
        
        // 获取销售数据
        const salesResponse = await axios.get('/api/sales')
        this.salesData = salesResponse.data
        
        this.totalItems = this[`${this.activeTab}Data`].length
      } catch (error) {
        console.error('获取数据失败:', error)
        this.$message.error('获取数据失败')
      }
    },
    
    handleTabChange(tab) {
      this.currentPage = 1
      this.selectedRows = []
      this.totalItems = this[`${tab}Data`].length
    },
    
    handleSizeChange(val) {
      this.pageSize = val
    },
    
    handleCurrentChange(val) {
      this.currentPage = val
    },
    
    handleProductSelectionChange(selection) {
      this.selectedRows = selection
    },
    
    handleCustomerSelectionChange(selection) {
      this.selectedRows = selection
    },
    
    handleSalesSelectionChange(selection) {
      this.selectedRows = selection
    },
    
    editProduct(row) {
      this.productForm = { ...row }
      this.productDialogVisible = true
    },
    
    editCustomer(row) {
      this.customerForm = { ...row }
      this.customerDialogVisible = true
    },
    
    editSale(row) {
      // 销售记录编辑功能
      this.$message.info('销售记录编辑功能待实现')
    },
    
    async saveProduct() {
      try {
        if (this.productForm.id) {
          // 更新商品
          await axios.put(`/api/products/${this.productForm.id}`, this.productForm)
        } else {
          // 创建商品
          await axios.post('/api/products', this.productForm)
        }
        
        this.productDialogVisible = false
        this.$message.success('操作成功')
        await this.loadData()
      } catch (error) {
        console.error('保存商品失败:', error)
        this.$message.error('保存商品失败')
      }
    },
    
    async saveCustomer() {
      try {
        if (this.customerForm.id) {
          // 更新客户
          await axios.put(`/api/customers/${this.customerForm.id}`, this.customerForm)
        } else {
          // 创建客户
          await axios.post('/api/customers', this.customerForm)
        }
        
        this.customerDialogVisible = false
        this.$message.success('操作成功')
        await this.loadData()
      } catch (error) {
        console.error('保存客户失败:', error)
        this.$message.error('保存客户失败')
      }
    },
    
    deleteProduct(row) {
      this.$confirm('确定要删除该商品吗?', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await axios.delete(`/api/products/${row.id}`)
          this.$message.success('删除成功')
          await this.loadData()
        } catch (error) {
          console.error('删除商品失败:', error)
          this.$message.error('删除商品失败')
        }
      }).catch(() => {
        // 用户取消删除
      })
    },
    
    deleteCustomer(row) {
      this.$confirm('确定要删除该客户吗?', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await axios.delete(`/api/customers/${row.id}`)
          this.$message.success('删除成功')
          await this.loadData()
        } catch (error) {
          console.error('删除客户失败:', error)
          this.$message.error('删除客户失败')
        }
      }).catch(() => {
        // 用户取消删除
      })
    },
    
    deleteSale(row) {
      this.$confirm('确定要删除该销售记录吗?', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await axios.delete(`/api/sales/${row.id}`)
          this.$message.success('删除成功')
          await this.loadData()
        } catch (error) {
          console.error('删除销售记录失败:', error)
          this.$message.error('删除销售记录失败')
        }
      }).catch(() => {
        // 用户取消删除
      })
    },
    
    deleteSelected() {
      this.$confirm(`确定要删除选中的 ${this.selectedRows.length} 条记录吗?`, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          const deletePromises = this.selectedRows.map(row => {
            switch (this.activeTab) {
              case 'products':
                return axios.delete(`/api/products/${row.id}`)
              case 'customers':
                return axios.delete(`/api/customers/${row.id}`)
              case 'sales':
                return axios.delete(`/api/sales/${row.id}`)
            }
          })
          
          await Promise.all(deletePromises)
          this.$message.success('删除成功')
          await this.loadData()
        } catch (error) {
          console.error('批量删除失败:', error)
          this.$message.error('批量删除失败')
        }
      }).catch(() => {
        // 用户取消删除
      })
    },
    
    async refreshData() {
      await this.loadData()
      this.$message.success('数据刷新成功')
    }
  }
}
</script>

<style scoped>
.data-list-container {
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

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>