import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Layout from '../views/Layout.vue'

// 仪表板相关页面
const Dashboard = () => import('../views/Dashboard.vue')

// 数据管理相关页面
const DataUpload = () => import('../views/data/DataUpload.vue')
const DataList = () => import('../views/data/DataList.vue')

// 分析相关页面
const SalesAnalysis = () => import('../views/analysis/SalesAnalysis.vue')
const CustomerAnalysis = () => import('../views/analysis/CustomerAnalysis.vue')
const ProductAnalysis = () => import('../views/analysis/ProductAnalysis.vue')

// 可视化相关页面
const TrendChart = () => import('../views/charts/TrendChart.vue')
const CategoryChart = () => import('../views/charts/CategoryChart.vue')
const RegionChart = () => import('../views/charts/RegionChart.vue')
const CustomerChart = () => import('../views/charts/CustomerChart.vue')
const AssociationChart = () => import('../views/charts/AssociationChart.vue')

// 报告页面
const Reports = () => import('../views/reports/Reports.vue')

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/app',
    name: 'Layout',
    component: Layout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '/dashboard',
        name: 'Dashboard',
        component: Dashboard,
        meta: { title: '仪表板', icon: 'dashboard' }
      },
      {
        path: '/data/upload',
        name: 'DataUpload',
        component: DataUpload,
        meta: { title: '数据上传', icon: 'upload' }
      },
      {
        path: '/data/list',
        name: 'DataList',
        component: DataList,
        meta: { title: '数据列表', icon: 'list' }
      },
      {
        path: '/analysis/sales',
        name: 'SalesAnalysis',
        component: SalesAnalysis,
        meta: { title: '销售分析', icon: 'analysis' }
      },
      {
        path: '/analysis/customer',
        name: 'CustomerAnalysis',
        component: CustomerAnalysis,
        meta: { title: '客户分析', icon: 'customer' }
      },
      {
        path: '/analysis/products',
        name: 'ProductAnalysis',
        component: ProductAnalysis,
        meta: { title: '商品分析', icon: 'product' }
      },
      {
        path: '/charts/trend',
        name: 'TrendChart',
        component: TrendChart,
        meta: { title: '趋势图表', icon: 'trend' }
      },
      {
        path: '/charts/category',
        name: 'CategoryChart',
        component: CategoryChart,
        meta: { title: '品类分布', icon: 'category' }
      },
      {
        path: '/charts/region',
        name: 'RegionChart',
        component: RegionChart,
        meta: { title: '区域分布', icon: 'region' }
      },
      {
        path: '/charts/customer',
        name: 'CustomerChart',
        component: CustomerChart,
        meta: { title: '客户分群', icon: 'customer' }
      },
      {
        path: '/charts/association',
        name: 'AssociationChart',
        component: AssociationChart,
        meta: { title: '关联分析', icon: 'association' }
      },
      {
        path: '/reports',
        name: 'Reports',
        component: Reports,
        meta: { title: '报告导出', icon: 'report' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const user = localStorage.getItem('user')
  
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!user) {
      next({
        path: '/login',
        query: { redirect: to.fullPath }
      })
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router