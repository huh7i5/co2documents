<template>
  <div class="dashboard-view">
    <el-row :gutter="20">
      <el-col :span="6" v-for="stat in stats" :key="stat.title">
        <el-card class="stat-card" :body-style="{ padding: '20px' }">
          <el-statistic :value="stat.value">
            <template #title>
              <div style="display: inline-flex; align-items: center;">
                <el-icon style="margin-right: 4px" :size="16">
                  <component :is="stat.icon" />
                </el-icon>
                {{ stat.title }}
              </div>
            </template>
            <template #suffix>{{ stat.suffix }}</template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>技术分类分布</template>
          <div ref="categoryChart" style="height: 300px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>TRL成熟度分布</template>
          <div ref="trlChart" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, markRaw } from 'vue'
import { Document, FolderOpened, Grid, Star } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import axios from 'axios'

const stats = ref([
  { title: '技术总数', value: 120, icon: markRaw(Grid), suffix: '条' },
  { title: '文献数', value: 16, icon: markRaw(Document), suffix: '篇' },
  { title: '技术分类', value: 10, icon: markRaw(FolderOpened), suffix: '类' },
  { title: '平均TRL', value: 5, icon: markRaw(Star), suffix: '' }
])

const categoryChart = ref(null)
const trlChart = ref(null)

onMounted(async () => {
  const res = await axios.get('/api/statistics')
  initCharts(res.data)
})

function initCharts(data) {
  // 分类饼图
  const catChart = echarts.init(categoryChart.value)
  catChart.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: '60%',
      data: Object.entries(data.category_distribution).map(([name, value]) => ({ name, value }))
    }]
  })

  // TRL柱状图
  const tChart = echarts.init(trlChart.value)
  tChart.setOption({
    xAxis: { type: 'category', data: Object.keys(data.trl_distribution) },
    yAxis: { type: 'value' },
    series: [{ data: Object.values(data.trl_distribution), type: 'bar' }]
  })
}
</script>

<style scoped>
.stat-card {
  transition: transform 0.2s;
}
.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}
</style>
