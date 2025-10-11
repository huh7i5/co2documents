<template>
  <div class="technologies-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <h2>🔬 技术清单与溯源</h2>
          <el-tag type="info">共 {{ total }} 条技术记录</el-tag>
        </div>
      </template>

      <!-- 搜索和筛选 -->
      <el-row :gutter="20" class="search-bar">
        <el-col :span="8">
          <el-input
            v-model="searchQuery"
            placeholder="搜索技术名称、描述..."
            clearable
            @clear="handleSearch"
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </el-col>
        <el-col :span="6">
          <el-select v-model="selectedCategory" placeholder="选择分类" clearable @change="handleSearch">
            <el-option label="全部分类" value=""></el-option>
            <el-option v-for="cat in categories" :key="cat.name" :label="`${cat.name} (${cat.count})`" :value="cat.name"></el-option>
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="selectedTRL" placeholder="选择TRL" clearable @change="handleSearch">
            <el-option label="全部TRL" value=""></el-option>
            <el-option v-for="i in 9" :key="i" :label="`TRL ${i}`" :value="i"></el-option>
          </el-select>
        </el-col>
        <el-col :span="4">
          <el-button type="primary" @click="handleSearch" :icon="Search">搜索</el-button>
        </el-col>
      </el-row>

      <!-- 技术列表 -->
      <el-table
        :data="technologies"
        style="width: 100%; margin-top: 20px"
        v-loading="loading"
        stripe
        @row-click="showDetail"
      >
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="技术名称" width="200" show-overflow-tooltip />
        <el-table-column prop="category" label="分类" width="150" />
        <el-table-column prop="chemical_equation" label="化学方程式" show-overflow-tooltip />
        <el-table-column prop="trl" label="TRL" width="80" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.trl" :type="getTRLType(row.trl)">{{ row.trl }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="source_file" label="来源文件" width="150" show-overflow-tooltip />
        <el-table-column label="操作" width="150" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click.stop="showDetail(row)">详情</el-button>
            <el-button size="small" type="info" @click.stop="showTraceability(row)">溯源</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSearch"
        @current-change="handleSearch"
        style="margin-top: 20px; justify-content: center"
      />
    </el-card>

    <!-- 技术详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="技术详情" width="70%" :close-on-click-modal="false">
      <el-descriptions v-if="selectedTech" :column="2" border>
        <el-descriptions-item label="ID">{{ selectedTech.id }}</el-descriptions-item>
        <el-descriptions-item label="技术名称">{{ selectedTech.name }}</el-descriptions-item>
        <el-descriptions-item label="分类">{{ selectedTech.category }}</el-descriptions-item>
        <el-descriptions-item label="子分类">{{ selectedTech.subcategory || '-' }}</el-descriptions-item>
        <el-descriptions-item label="TRL" :span="2">
          <el-tag v-if="selectedTech.trl" :type="getTRLType(selectedTech.trl)">{{ selectedTech.trl }}</el-tag>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="化学方程式" :span="2">{{ selectedTech.chemical_equation || '-' }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ selectedTech.description || '-' }}</el-descriptions-item>
        <el-descriptions-item label="反应温度">{{ selectedTech.reaction_temperature || '-' }}</el-descriptions-item>
        <el-descriptions-item label="反应压力">{{ selectedTech.reaction_pressure || '-' }}</el-descriptions-item>
        <el-descriptions-item label="催化剂">{{ selectedTech.catalyst || '-' }}</el-descriptions-item>
        <el-descriptions-item label="转化率">{{ selectedTech.conversion_rate || '-' }}</el-descriptions-item>
        <el-descriptions-item label="选择性">{{ selectedTech.selectivity || '-' }}</el-descriptions-item>
        <el-descriptions-item label="应用场景" :span="2">{{ selectedTech.application_scenario || '-' }}</el-descriptions-item>
        <el-descriptions-item label="研究状态" :span="2">{{ selectedTech.research_status || '-' }}</el-descriptions-item>
        <el-descriptions-item label="技术挑战" :span="2">{{ selectedTech.technical_challenges || '-' }}</el-descriptions-item>
        <el-descriptions-item label="来源文件">{{ selectedTech.source_file || '-' }}</el-descriptions-item>
        <el-descriptions-item label="来源标题">{{ selectedTech.source_title || '-' }}</el-descriptions-item>
        <el-descriptions-item label="提取时间">{{ formatDate(selectedTech.extraction_date) }}</el-descriptions-item>
        <el-descriptions-item label="置信度">{{ selectedTech.confidence_score || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 溯源对话框 -->
    <el-dialog v-model="traceDialogVisible" title="字段级溯源" width="60%" :close-on-click-modal="false">
      <div v-if="selectedTech">
        <el-alert title="溯源说明" type="info" :closable="false" style="margin-bottom: 20px">
          点击字段可查看该字段的详细溯源信息
        </el-alert>

        <el-table :data="traceableFields" style="width: 100%" stripe>
          <el-table-column prop="field" label="字段名" width="200" />
          <el-table-column prop="value" label="字段值" show-overflow-tooltip />
          <el-table-column label="操作" width="150" align="center">
            <template #default="{ row }">
              <el-button size="small" type="primary" @click="showFieldTrace(row.field)">查看溯源</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 字段溯源详情 -->
      <el-dialog v-model="fieldTraceDialogVisible" :title="`字段溯源: ${currentField}`" width="500px" append-to-body>
        <el-descriptions v-if="fieldTraceData" :column="1" border>
          <el-descriptions-item label="字段值">{{ fieldTraceData.value || '-' }}</el-descriptions-item>
          <el-descriptions-item label="来源文件">{{ fieldTraceData.source.file || '-' }}</el-descriptions-item>
          <el-descriptions-item label="来源标题">{{ fieldTraceData.source.title || '-' }}</el-descriptions-item>
          <el-descriptions-item label="发表年份">{{ fieldTraceData.source.year || '-' }}</el-descriptions-item>
          <el-descriptions-item label="提取时间">{{ formatDate(fieldTraceData.source.extracted_at) }}</el-descriptions-item>
          <el-descriptions-item label="置信度">
            <el-progress :percentage="(fieldTraceData.source.confidence * 100) || 0" />
          </el-descriptions-item>
        </el-descriptions>
      </el-dialog>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const technologies = ref([])
const categories = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const searchQuery = ref('')
const selectedCategory = ref('')
const selectedTRL = ref('')

const detailDialogVisible = ref(false)
const traceDialogVisible = ref(false)
const fieldTraceDialogVisible = ref(false)
const selectedTech = ref(null)
const traceableFields = ref([])
const fieldTraceData = ref(null)
const currentField = ref('')

// 获取技术列表
const fetchTechnologies = async () => {
  loading.value = true
  try {
    const params = {
      limit: pageSize.value,
      offset: (currentPage.value - 1) * pageSize.value
    }
    if (searchQuery.value) params.search = searchQuery.value
    if (selectedCategory.value) params.category = selectedCategory.value
    if (selectedTRL.value) params.trl = selectedTRL.value

    const response = await axios.get('/api/technologies', { params })
    technologies.value = response.data

    // 获取总数
    const statsResponse = await axios.get('/api/statistics')
    total.value = statsResponse.data.total_technologies
  } catch (error) {
    ElMessage.error('获取技术列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 获取分类列表
const fetchCategories = async () => {
  try {
    const response = await axios.get('/api/categories')
    categories.value = response.data
  } catch (error) {
    console.error('获取分类失败', error)
  }
}

// 搜索
const handleSearch = () => {
  currentPage.value = 1
  fetchTechnologies()
}

// 显示详情
const showDetail = (row) => {
  selectedTech.value = row
  detailDialogVisible.value = true
}

// 显示溯源
const showTraceability = async (row) => {
  selectedTech.value = row

  // 构建可溯源字段列表
  const fields = ['name', 'category', 'chemical_equation', 'trl', 'reaction_temperature', 'catalyst', 'application_scenario']
  traceableFields.value = fields
    .filter(field => row[field])
    .map(field => ({
      field: field,
      value: row[field],
      label: getFieldLabel(field)
    }))

  traceDialogVisible.value = true
}

// 显示字段溯源
const showFieldTrace = async (field) => {
  currentField.value = getFieldLabel(field)
  try {
    const response = await axios.get(`/api/traceability/${selectedTech.value.id}/field/${field}`)
    fieldTraceData.value = response.data
    fieldTraceDialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取溯源信息失败')
    console.error(error)
  }
}

// 获取字段标签
const getFieldLabel = (field) => {
  const labels = {
    name: '技术名称',
    category: '分类',
    chemical_equation: '化学方程式',
    trl: 'TRL成熟度',
    reaction_temperature: '反应温度',
    catalyst: '催化剂',
    application_scenario: '应用场景'
  }
  return labels[field] || field
}

// 获取TRL类型
const getTRLType = (trl) => {
  if (trl >= 7) return 'success'
  if (trl >= 4) return 'warning'
  return 'info'
}

// 格式化日期
const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchTechnologies()
  fetchCategories()
})
</script>

<style scoped>
.technologies-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-bar {
  margin-bottom: 20px;
}

.el-table {
  cursor: pointer;
}

.el-table :deep(.el-table__row:hover) {
  background-color: #f5f7fa;
}
</style>
