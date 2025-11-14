<template>
  <div class="app-wrapper">
    <!-- 侧边栏 -->
    <div class="sidebar" :class="{ 'sidebar-collapse': isCollapse }">
      <div class="sidebar-header">
        <h1 class="logo" v-if="!isCollapse">零食销售系统</h1>
        <h1 class="logo-mini" v-else>SNK</h1>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        class="sidebar-menu"
        :collapse="isCollapse"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
        unique-opened
        router
      >
        <el-menu-item index="/dashboard">
          <el-icon><Odometer /></el-icon>
          <template #title>仪表板</template>
        </el-menu-item>
        
        <el-sub-menu index="data">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>数据管理</span>
          </template>
          <el-menu-item index="/data/upload">数据上传</el-menu-item>
          <el-menu-item index="/data/list">数据列表</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="analysis">
          <template #title>
            <el-icon><DataAnalysis /></el-icon>
            <span>数据分析</span>
          </template>
          <el-menu-item index="/analysis/sales">销售分析</el-menu-item>
          <el-menu-item index="/analysis/customer">客户分析</el-menu-item>
          <el-menu-item index="/analysis/products">商品分析</el-menu-item>
        </el-sub-menu>
        
        <el-sub-menu index="visualization">
          <template #title>
            <el-icon><PieChart /></el-icon>
            <span>数据可视化</span>
          </template>
          <el-menu-item index="/charts/trend">趋势图表</el-menu-item>
          <el-menu-item index="/charts/category">品类分布</el-menu-item>
          <el-menu-item index="/charts/region">区域分布</el-menu-item>
          <el-menu-item index="/charts/customer">客户分群</el-menu-item>
          <el-menu-item index="/charts/association">关联分析</el-menu-item>
        </el-sub-menu>
        
        <el-menu-item index="/reports">
          <el-icon><Document /></el-icon>
          <template #title>报告导出</template>
        </el-menu-item>
      </el-menu>
    </div>
    
    <!-- 主内容区 -->
    <div class="main-container">
      <!-- 头部导航 -->
      <div class="navbar">
        <div class="navbar-left">
          <div class="hamburger" @click="toggleSidebar">
            <el-icon v-if="isCollapse"><Expand /></el-icon>
            <el-icon v-else><Fold /></el-icon>
          </div>
        </div>
        
        <div class="navbar-right">
          <div class="user-info">
            <el-dropdown @command="handleUserCommand">
              <span class="el-dropdown-link">
                {{ user.username }}<el-icon class="el-icon--right"><arrow-down /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人资料</el-dropdown-item>
                  <el-dropdown-item command="settings">设置</el-dropdown-item>
                  <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </div>
      
      <!-- 内容区域 -->
      <div class="app-main">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script>
import { Odometer, Document, DataAnalysis, PieChart, Fold, Expand, ArrowDown } from '@element-plus/icons-vue'

export default {
  name: 'Layout',
  components: {
    Odometer,
    Document,
    DataAnalysis,
    PieChart,
    Fold,
    Expand,
    ArrowDown
  },
  data() {
    return {
      isCollapse: false,
      user: {}
    }
  },
  computed: {
    activeMenu() {
      const route = this.$route
      const { meta, path } = route
      // if set path, the sidebar will highlight the path you set
      if (meta.activeMenu) {
        return meta.activeMenu
      }
      return path
    }
  },
  mounted() {
    const userStr = localStorage.getItem('user')
    if (userStr) {
      this.user = JSON.parse(userStr)
    }
  },
  methods: {
    toggleSidebar() {
      this.isCollapse = !this.isCollapse
    },
    
    handleUserCommand(command) {
      switch (command) {
        case 'logout':
          localStorage.removeItem('user')
          this.$router.push('/login')
          break
        case 'profile':
          this.$router.push('/profile')
          break
        case 'settings':
          this.$router.push('/settings')
          break
      }
    }
  }
}
</script>

<style scoped>
.app-wrapper {
  display: flex;
  height: 100vh;
  overflow: hidden;
  position: relative;
}

.sidebar {
  background-color: #304156;
  transition: width 0.28s;
  width: 210px;
  height: 100%;
  position: fixed;
  top: 0;
  bottom: 0;
  left: 0;
  z-index: 1001;
  overflow: hidden;
}

.sidebar.sidebar-collapse {
  width: 64px;
}

.sidebar-header {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #2d3d50;
  color: #fff;
}

.logo {
  font-size: 18px;
  font-weight: bold;
  margin: 0;
}

.logo-mini {
  font-size: 20px;
  font-weight: bold;
  margin: 0;
}

.sidebar-menu {
  border: none;
  height: calc(100% - 60px);
  overflow-y: auto;
}

.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  margin-left: 210px;
  transition: margin-left 0.28s;
}

.sidebar-collapse + .main-container {
  margin-left: 64px;
}

.navbar {
  height: 60px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  border-bottom: 1px solid #d8dce5;
}

.hamburger {
  font-size: 24px;
  cursor: pointer;
  color: #333;
}

.user-info {
  display: flex;
  align-items: center;
}

.el-dropdown-link {
  cursor: pointer;
  color: #333;
  display: flex;
  align-items: center;
}

.app-main {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background-color: #f0f2f5;
}
</style>