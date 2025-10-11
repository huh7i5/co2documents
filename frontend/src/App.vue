<template>
  <el-container class="layout-container">
    <el-header class="header">
      <div class="header-left">
        <el-icon :size="28" style="margin-right: 12px;">
          <DataAnalysis />
        </el-icon>
        <h1>CO2技术智能分析系统</h1>
      </div>
      <div class="header-right">
        <el-badge :value="stats.total" class="item">
          <el-button type="primary" :icon="markRaw(Coin)" circle />
        </el-badge>
        <span class="version">V3.0</span>
      </div>
    </el-header>

    <el-container>
      <el-aside width="200px" class="sidebar">
        <el-menu
          :default-active="$route.path"
          router
          class="menu"
          background-color="#001529"
          text-color="#fff"
          active-text-color="#1890ff"
        >
          <el-menu-item index="/dashboard">
            <el-icon><TrendCharts /></el-icon>
            <span>数据概览</span>
          </el-menu-item>
          <el-menu-item index="/extraction">
            <el-icon><Upload /></el-icon>
            <span>提取过程</span>
          </el-menu-item>
          <el-menu-item index="/cleaning">
            <el-icon><Brush /></el-icon>
            <span>数据清洗</span>
          </el-menu-item>
          <el-menu-item index="/technologies">
            <el-icon><Grid /></el-icon>
            <span>技术清单</span>
          </el-menu-item>
          <el-menu-item index="/trends">
            <el-icon><DataLine /></el-icon>
            <span>技术趋势</span>
          </el-menu-item>
          <el-menu-item index="/traceability">
            <el-icon><Connection /></el-icon>
            <span>溯源分析</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, onMounted, markRaw } from 'vue'
import { Coin, DataAnalysis, TrendCharts, Upload, Brush, Grid, DataLine, Connection } from '@element-plus/icons-vue'
import axios from 'axios'

const stats = ref({
  total: 120
})

onMounted(async () => {
  console.log('App mounted successfully')
  try {
    const res = await axios.get('/api/statistics')
    stats.value.total = res.data.total_technologies
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
  background: #f0f2f5;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 24px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

.header-left {
  display: flex;
  align-items: center;
}

.header-left h1 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.version {
  font-size: 12px;
  opacity: 0.8;
}

.sidebar {
  background: #001529;
  box-shadow: 2px 0 8px rgba(0,0,0,0.15);
}

.menu {
  border: none;
}

.main-content {
  padding: 20px;
  background: #f0f2f5;
  overflow-y: auto;
}
</style>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}
</style>
