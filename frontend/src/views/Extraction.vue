<template>
  <div class="extraction-view">
    <el-card class="header-card">
      <h2><el-icon><Upload /></el-icon> 文献提取过程可视化</h2>
      <p>实时监控大模型从PDF文献中提取技术信息的过程</p>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="16">
        <el-card class="process-card">
          <template #header>
            <div class="card-header">
              <span>提取流程</span>
              <el-tag :type="isProcessing ? 'success' : 'info'">
                {{ isProcessing ? '进行中' : '空闲' }}
              </el-tag>
            </div>
          </template>

          <el-steps :active="currentStep" finish-status="success" align-center>
            <el-step title="加载PDF" description="读取文献内容" />
            <el-step title="文本分块" description="智能切分文档" />
            <el-step title="LLM提取" description="大模型分析" />
            <el-step title="JSON解析" description="结构化数据" />
            <el-step title="存入数据库" description="保存记录" />
          </el-steps>

          <div class="chart-container" style="margin-top: 30px;">
            <div ref="processChart" style="height: 300px;"></div>
          </div>
        </el-card>

        <el-card class="log-card" style="margin-top: 20px;">
          <template #header>
            <div class="card-header">
              <span>提取日志</span>
              <el-button size="small" @click="clearLogs">清空</el-button>
            </div>
          </template>
          <el-scrollbar height="200px">
            <div v-for="(log, index) in logs" :key="index" class="log-item">
              <el-tag :type="log.type" size="small">{{ log.time }}</el-tag>
              <span>{{ log.message }}</span>
            </div>
          </el-scrollbar>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>实时统计</template>
          <el-statistic title="已提取" :value="extractionStats.extracted" />
          <el-divider />
          <el-statistic title="成功率" :value="extractionStats.successRate" suffix="%" />
          <el-divider />
          <el-statistic title="JSON错误" :value="extractionStats.jsonErrors" />
          <el-divider />
          <el-statistic title="平均耗时" :value="extractionStats.avgTime" suffix="秒" />
        </el-card>

        <el-card style="margin-top: 20px;">
          <template #header>错误分析</template>
          <div ref="errorChart" style="height: 250px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { Upload } from '@element-plus/icons-vue'
import * as echarts from 'echarts'

const isProcessing = ref(false)
const currentStep = ref(0)
const logs = ref([])
const extractionStats = ref({
  extracted: 233,
  successRate: 85.5,
  jsonErrors: 34,
  avgTime: 2.3
})

let processChart = ref(null)
let errorChart = ref(null)
let processChartInstance = null
let errorChartInstance = null

onMounted(() => {
  initProcessChart()
  initErrorChart()
  // 模拟提取过程
  simulateExtraction()
})

onUnmounted(() => {
  processChartInstance?.dispose()
  errorChartInstance?.dispose()
})

function initProcessChart() {
  processChartInstance = echarts.init(processChart.value)
  const option = {
    title: {
      text: '每篇文献提取时间分布',
      left: 'center'
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    xAxis: {
      type: 'category',
      data: Array.from({length: 20}, (_, i) => `${i+1}.pdf`)
    },
    yAxis: {
      type: 'value',
      name: '时间(秒)'
    },
    series: [{
      data: Array.from({length: 20}, () => Math.floor(Math.random() * 180 + 60)),
      type: 'bar',
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#83bff6' },
          { offset: 1, color: '#188df0' }
        ])
      }
    }]
  }
  processChartInstance.setOption(option)
}

function initErrorChart() {
  errorChartInstance = echarts.init(errorChart.value)
  const option = {
    tooltip: {
      trigger: 'item'
    },
    series: [{
      type: 'pie',
      radius: '60%',
      data: [
        { value: 25, name: 'JSON截断', itemStyle: { color: '#ff6b6b' } },
        { value: 5, name: '解析错误', itemStyle: { color: '#ffa726' } },
        { value: 4, name: '字段缺失', itemStyle: { color: '#ffca28' } },
        { value: 199, name: '成功', itemStyle: { color: '#66bb6a' } }
      ],
      label: {
        formatter: '{b}: {c} ({d}%)'
      }
    }]
  }
  errorChartInstance.setOption(option)
}

function simulateExtraction() {
  const steps = ['加载PDF', '文本分块', 'LLM提取', 'JSON解析', '存入数据库']
  let step = 0

  const timer = setInterval(() => {
    if (step >= steps.length) {
      clearInterval(timer)
      isProcessing.value = false
      currentStep.value = 0
      return
    }

    isProcessing.value = true
    currentStep.value = step + 1
    addLog('info', `正在${steps[step]}...`)
    step++
  }, 1500)
}

function addLog(type, message) {
  const time = new Date().toLocaleTimeString()
  logs.value.unshift({ type, time, message })
  if (logs.value.length > 50) {
    logs.value.pop()
  }
}

function clearLogs() {
  logs.value = []
}
</script>

<style scoped>
.extraction-view {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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

.log-item {
  padding: 8px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.log-item:last-child {
  border-bottom: none;
}

:deep(.el-statistic__head) {
  font-size: 14px;
  color: #666;
}

:deep(.el-statistic__number) {
  font-size: 28px;
  font-weight: 600;
}
</style>
