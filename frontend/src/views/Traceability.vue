<template>
  <div class="traceability-container">
    <el-card>
      <template #header>
        <h2>🔍 溯源分析</h2>
      </template>

      <el-alert
        title="溯源功能已集成"
        type="success"
        description="溯源功能已完全集成到【技术清单】页面中。请前往技术清单页面查看完整的技术列表和字段级溯源功能。"
        :closable="false"
        show-icon
      />

      <div style="margin-top: 30px; text-align: center">
        <el-button type="primary" size="large" @click="goToTechnologies">
          前往技术清单
        </el-button>
      </div>

      <el-divider />

      <div class="info-section">
        <h3>📌 溯源功能说明</h3>
        <el-timeline>
          <el-timeline-item timestamp="步骤 1" placement="top">
            <p>在【技术清单】页面浏览所有技术记录</p>
          </el-timeline-item>
          <el-timeline-item timestamp="步骤 2" placement="top">
            <p>点击表格中的【溯源】按钮查看该技术的可溯源字段</p>
          </el-timeline-item>
          <el-timeline-item timestamp="步骤 3" placement="top">
            <p>选择具体字段查看详细溯源信息（来源文件、置信度等）</p>
          </el-timeline-item>
        </el-timeline>
      </div>

      <el-divider />

      <div class="stats-section">
        <h3>📊 系统统计</h3>
        <el-row :gutter="20" v-loading="loading">
          <el-col :span="8">
            <el-statistic title="技术总数" :value="stats.total_technologies" />
          </el-col>
          <el-col :span="8">
            <el-statistic title="文献数" :value="stats.total_sources" />
          </el-col>
          <el-col :span="8">
            <el-statistic title="技术分类" :value="stats.total_categories" />
          </el-col>
        </el-row>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const loading = ref(false)
const stats = ref({
  total_technologies: 0,
  total_sources: 0,
  total_categories: 0
})

const goToTechnologies = () => {
  router.push('/technologies')
}

const fetchStats = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/statistics')
    stats.value = response.data
  } catch (error) {
    console.error('获取统计失败', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.traceability-container {
  padding: 20px;
}

.info-section,
.stats-section {
  margin-top: 30px;
}

h3 {
  margin-bottom: 20px;
  color: #409eff;
}
</style>
