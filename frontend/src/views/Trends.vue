<template>
  <div class="trends-view">
    <el-card class="header-card">
      <h2><el-icon><DataLine /></el-icon> 技术发展趋势分析</h2>
      <p>基于文献时间分析CO2技术的发展趋势</p>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>技术发展时间线</span>
              <el-radio-group v-model="timeRange" size="small">
                <el-radio-button label="all">全部</el-radio-button>
                <el-radio-button label="recent5">近5年</el-radio-button>
                <el-radio-button label="recent3">近3年</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="timelineChart" style="height: 400px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>各技术分类发展趋势</template>
          <div ref="categoryTrendChart" style="height: 350px;"></div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>TRL成熟度变化</template>
          <div ref="trlTrendChart" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>技术热点词云</template>
          <div ref="wordCloudChart" style="height: 300px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>研究热点分析</template>
          <el-table :data="hotTopics" stripe>
            <el-table-column type="index" label="排名" width="80" />
            <el-table-column prop="topic" label="研究主题" />
            <el-table-column prop="papers" label="文献数" width="100" align="center">
              <template #default="{ row }">
                <el-tag type="success">{{ row.papers }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="trend" label="趋势" width="150">
              <template #default="{ row }">
                <el-tag :type="row.trend === '上升' ? 'success' : 'info'">
                  {{ row.trend }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="latest" label="最新文献" width="150" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { DataLine } from '@element-plus/icons-vue'
import * as echarts from 'echarts'

const timeRange = ref('all')
const hotTopics = ref([
  { topic: 'CO2电催化还原', papers: 19, trend: '上升', latest: '2024-05' },
  { topic: '催化加氢制甲醇', papers: 25, trend: '上升', latest: '2024-03' },
  { topic: '光催化CO2转化', papers: 11, trend: '稳定', latest: '2024-02' },
  { topic: '化学链气化', papers: 3, trend: '上升', latest: '2023-12' },
  { topic: '矿化固定技术', papers: 1, trend: '新兴', latest: '2024-01' }
])

let timelineChart = ref(null)
let categoryTrendChart = ref(null)
let trlTrendChart = ref(null)
let wordCloudChart = ref(null)

let timelineChartInstance = null
let categoryTrendChartInstance = null
let trlTrendChartInstance = null
let wordCloudChartInstance = null

onMounted(() => {
  initTimelineChart()
  initCategoryTrendChart()
  initTrlTrendChart()
  initWordCloudChart()
})

onUnmounted(() => {
  timelineChartInstance?.dispose()
  categoryTrendChartInstance?.dispose()
  trlTrendChartInstance?.dispose()
  wordCloudChartInstance?.dispose()
})

watch(timeRange, () => {
  initTimelineChart()
})

function initTimelineChart() {
  timelineChartInstance = echarts.init(timelineChart.value)
  const years = ['2019', '2020', '2021', '2022', '2023', '2024']
  const option = {
    title: {
      text: 'CO2技术文献发表趋势',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['文献总数', '技术数量'],
      bottom: 10
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: years
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '文献总数',
        type: 'line',
        data: [5, 8, 12, 18, 25, 35],
        smooth: true,
        itemStyle: { color: '#5470c6' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(84, 112, 198, 0.3)' },
            { offset: 1, color: 'rgba(84, 112, 198, 0.1)' }
          ])
        }
      },
      {
        name: '技术数量',
        type: 'line',
        data: [12, 20, 28, 42, 65, 120],
        smooth: true,
        itemStyle: { color: '#91cc75' },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(145, 204, 117, 0.3)' },
            { offset: 1, color: 'rgba(145, 204, 117, 0.1)' }
          ])
        }
      }
    ]
  }
  timelineChartInstance.setOption(option)
}

function initCategoryTrendChart() {
  categoryTrendChartInstance = echarts.init(categoryTrendChart.value)
  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['CO2化学转化', '催化加氢', '电催化还原', '光催化转化'],
      bottom: 10
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['2020', '2021', '2022', '2023', '2024']
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: 'CO2化学转化',
        type: 'line',
        data: [15, 22, 30, 40, 54],
        smooth: true
      },
      {
        name: '催化加氢',
        type: 'line',
        data: [8, 12, 16, 20, 25],
        smooth: true
      },
      {
        name: '电催化还原',
        type: 'line',
        data: [5, 8, 12, 16, 19],
        smooth: true
      },
      {
        name: '光催化转化',
        type: 'line',
        data: [3, 5, 7, 9, 11],
        smooth: true
      }
    ]
  }
  categoryTrendChartInstance.setOption(option)
}

function initTrlTrendChart() {
  trlTrendChartInstance = echarts.init(trlTrendChart.value)
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    legend: {
      data: ['TRL 1-3', 'TRL 4-6', 'TRL 7-9'],
      bottom: 10
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['2020', '2021', '2022', '2023', '2024']
    },
    yAxis: {
      type: 'value',
      name: '技术数量'
    },
    series: [
      {
        name: 'TRL 1-3',
        type: 'bar',
        stack: 'total',
        data: [8, 12, 15, 18, 10],
        itemStyle: { color: '#ff6b6b' }
      },
      {
        name: 'TRL 4-6',
        type: 'bar',
        stack: 'total',
        data: [20, 35, 50, 70, 85],
        itemStyle: { color: '#ffa726' }
      },
      {
        name: 'TRL 7-9',
        type: 'bar',
        stack: 'total',
        data: [5, 8, 12, 18, 25],
        itemStyle: { color: '#66bb6a' }
      }
    ]
  }
  trlTrendChartInstance.setOption(option)
}

function initWordCloudChart() {
  wordCloudChartInstance = echarts.init(wordCloudChart.value)
  const keywords = [
    { name: 'CO2还原', value: 89 },
    { name: '催化剂', value: 76 },
    { name: '甲醇合成', value: 65 },
    { name: '电催化', value: 58 },
    { name: '光催化', value: 45 },
    { name: '加氢反应', value: 42 },
    { name: '选择性', value: 38 },
    { name: '转化率', value: 35 },
    { name: '铜基催化剂', value: 32 },
    { name: '质子交换膜', value: 28 },
    { name: '太阳能', value: 25 },
    { name: '工业化', value: 22 },
    { name: '成本', value: 20 }
  ]

  const option = {
    tooltip: {
      formatter: '{b}: {c}'
    },
    series: [{
      type: 'wordCloud',
      sizeRange: [14, 60],
      rotationRange: [0, 0],
      shape: 'circle',
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'bold',
        color: function() {
          const colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452'];
          return colors[Math.floor(Math.random() * colors.length)];
        }
      },
      data: keywords
    }]
  }
  wordCloudChartInstance.setOption(option)
}
</script>

<style scoped>
.trends-view {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.header-card h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 8px 0;
}

.header-card p {
  margin: 0;
  opacity: 0.9;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
