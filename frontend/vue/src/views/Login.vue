<template>
  <div class="login-container">
    <div class="login-form">
      <h2>零食销售管理系统</h2>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="username">用户名</label>
          <input 
            type="text" 
            id="username" 
            v-model="loginForm.username" 
            placeholder="请输入用户名"
            required
          />
        </div>
        <div class="form-group">
          <label for="password">密码</label>
          <input 
            type="password" 
            id="password" 
            v-model="loginForm.password" 
            placeholder="请输入密码"
            required
          />
        </div>
        <button type="submit" class="login-button">登录</button>
        <div class="sample-data-section">
          <button type="button" @click="generateSampleData" class="sample-button">
            生成示例数据
          </button>
        </div>
      </form>
      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Login',
  data() {
    return {
      loginForm: {
        username: '',
        password: ''
      },
      errorMessage: ''
    }
  },
  methods: {
    async handleLogin() {
      try {
        const response = await axios.post('http://localhost:5000/api/login', {
          username: this.loginForm.username,
          password: this.loginForm.password
        })
        
        if (response.data.success) {
          // 保存用户信息到本地存储
          localStorage.setItem('user', JSON.stringify(response.data.user))
          this.$router.push('/dashboard')
        } else {
          this.errorMessage = response.data.message || '登录失败'
        }
      } catch (error) {
        this.errorMessage = error.response?.data?.message || '登录失败'
      }
    },
    async generateSampleData() {
      try {
        const response = await axios.post('http://localhost:5000/api/generate-sample-data')
        alert(`示例数据生成成功！\n商品: ${response.data.products} 条\n客户: ${response.data.customers} 条\n销售记录: ${response.data.sales} 条`)
      } catch (error) {
        this.errorMessage = error.response?.data?.error || '生成示例数据失败'
      }
    }
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f5f5f5;
}

.login-form {
  width: 100%;
  max-width: 400px;
  padding: 40px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.login-form h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
  color: #555;
}

.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 16px;
  box-sizing: border-box;
}

.login-button {
  width: 100%;
  padding: 12px;
  background-color: #409eff;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
  margin-top: 10px;
}

.login-button:hover {
  background-color: #337ecc;
}

.sample-button {
  width: 100%;
  padding: 12px;
  background-color: #67c23a;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
  margin-top: 10px;
}

.sample-button:hover {
  background-color: #5daf34;
}

.error-message {
  color: #f56c6c;
  text-align: center;
  margin-top: 15px;
}
</style>