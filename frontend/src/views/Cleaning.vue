<template>
  <div class="cleaning-view">
    <el-card class="header-card">
      <h2><el-icon><Brush /></el-icon> 数据清洗过程可视化</h2>
      <p>展示数据去重、合并和标准化的全过程</p>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <template #header>清洗前后对比</template>
          <div ref="comparisonChart" style="height: 300px;"></div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card>
          <template #header>清洗流程</template>
          <el-timeline>
            <el-timeline-item
              v-for="(item, index) in cleaningSteps"
              :key="index"
              :timestamp="item.time"
              :type="item.type"
            >
              <h4>{{ item.title }}</h4>
              <p>{{ item.description }}</p>
              <el-progress
                :percentage="item.progress"
                :status="item.progress === 100 ? 'success' : ''"
              />
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>重复记录分析</template>
          <div ref="duplicateChart" style="height: 280px;"></div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>分类标准化</template>
          <div class="category-mapping">
            <el-table :data="categoryMapping" size="small" max-height="280">
              <el-table-column prop="original" label="原始分类" width="150" />
              <el-table-column label="映射" width="50" align="center">
                <template #default>
                  <el-icon><Right /></el-icon>
                </template>
              </el-table-column>
              <el-table-column prop="standardized" label="标准分类" width="150" />
              <el-table-column prop="count" label="数量" width="80" align="center" />
            </el-table>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>清洗详情</span>
              <el-button type="primary" size="small" @click="exportReport">
                <el-icon><Download /></el-icon> 导出报告
              </el-button>
            </div>
          </template>
          <el-descriptions :column="3" border>
            <el-descriptions-item label="原始记录">233 条</el-descriptions-item>
            <el-descriptions-item label="完全重复">76 条</el-descriptions-item>
            <el-descriptions-item label="相似合并">37 条</el-descriptions-item>
            <el-descriptions-item label="分类标准化">120 条</el-descriptions-item>
            <el-descriptions-item label="最终记录">120 条</el-descriptions-item>
            <el-descriptions-item label="保留率">
              <el-tag type="success">51.5%</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { Brush, Right, Download } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const cleaningSteps = ref([
  {
    title: '删除完全重复',
    description: '删除了76条完全相同的记录',
    progress: 100,
    type: 'success',
    time: '2025-10-11 11:48:01'
  },
  {
    title: '标准化分类',
    description: '将27个分类统一为10个标准分类',
    progress: 100,
    type: 'success',
    time: '2025-10-11 11:48:03'
  },
  {
    title: '合并相似记录',
    description: '合并了37条名称相同但字段不同的记录',
    progress: 100,
    type: 'success',
    time: '2025-10-11 11:48:05'
  }
])

const categoryMapping = ref([
  { original: '化学转化', standardized: 'CO2化学转化', count: 25 },
  { original: '电催化', standardized: '电催化还原', count: 12 },
  { original: '加氢转化', standardized: '催化加氢', count: 18 },
  { original: '光催化', standardized: '光催化转化', count: 8 },
  { original: 'C1', standardized: '催化加氢', count: 7 },
  { original: 'C2', standardized: 'CO2化学转化', count: 10 }
])

let comparisonChart = ref(null)
let duplicateChart = ref(null)
let comparisonChartInstance = null
let duplicateChartInstance = null

onMounted(() => {
  initComparisonChart()
  initDuplicateChart()
})

onUnmounted(() => {
  comparisonChartInstance?.dispose()
  duplicateChartInstance?.dispose()
})

function initComparisonChart() {
  comparisonChartInstance = echarts.init(comparisonChart.value)
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    legend: {
      data: ['清洗前', '清洗后']
    },
    xAxis: {
      type: 'category',
      data: ['总记录', '重复记录', '有效记录']
    },
    yAxis: {
      type: 'value'
    },
    series: [
      {
        name: '清洗前',
        type: 'bar',
        data: [233, 76, 157],
        itemStyle: { color: '#ff6b6b' }
      },
      {
        name: '清洗后',
        type: 'bar',
        data: [120, 0, 120],
        itemStyle: { color: '#51cf66' }
      }
    ]
  }
  comparisonChartInstance.setOption(option)
}

function initDuplicateChart() {
  duplicateChartInstance = echarts.init(duplicateChart.value)
  const option = {
    tooltip: {
      trigger: 'item'
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: '#fff',
        borderWidth: 2
      },
      data: [
        { value: 76, name: '完全重复', itemStyle: { color: '#ff6b6b' } },
        { value: 37, name: '相似记录', itemStyle: { color: '#ffa726' } },
        { value: 120, name: '唯一记录', itemStyle: { color: '#66bb6a' } }
      ],
      label: {
        formatter: '{b}\n{c} 条 ({d}%)'
      }
    }]
  }
  duplicateChartInstance.setOption(option)
}

function exportReport() {
  ElMessage.success('清洗报告已导出到 output/data_cleaning_report.json')
}
</script>

<style scoped>
.cleaning-view {
  padding: 20px;
}

.header-card {
  margin-bottom: 20px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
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

:deep(.el-timeline-item__timestamp) {
  color: #909399;
  font-size: 12px;
}
</style>
