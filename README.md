# CO2技术文献信息提取与可视化系统

**CO2化学转化技术综合评估与溯源系统** - 从学术文献中自动提取技术信息，提供数据清洗、可视化展示和字段级溯源功能。

[![Version](https://img.shields.io/badge/version-v3.0-blue.svg)](https://github.com/huh7i5/co2documents)
[![License](https://img.shields.io/badge/license-Academic-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/vue-3.5-green.svg)](https://vuejs.org/)

## 🎯 项目概述

本系统使用Qwen2.5-7B大语言模型，从PDF格式的学术文献中提取CO2转化技术信息，经过数据清洗后提供交互式可视化界面，支持**字段级溯源**，可追溯每个数据字段到原始文献。

**当前版本**: V3.0 (可视化增强版)
**部署环境**: AutoDL vGPU 32GB

## ✨ 核心特性

### 1. 智能信息提取 🤖
- 使用vLLM部署的Qwen2.5-7B模型
- 自动从PDF文献提取技术参数
- JSON格式结构化输出
- 自动错误修复机制（JSON错误率降至0%）

### 2. 数据清洗与优化 🧹
- **去重处理**: 自动删除完全重复记录
- **记录合并**: 智能合并同名技术的不同字段
- **分类标准化**: 统一技术分类命名
- **质量提升**: 233条原始数据 → 120条高质量记录

### 3. 可视化展示系统 📊
- **多模块界面**: 6个专业可视化模块
- **交互式图表**: ECharts + Element Plus
- **响应式设计**: 适配PC/平板/手机
- **实时数据**: 自动连接后端API

### 4. 字段级溯源功能 ⭐
- 每个技术字段可追溯到原始PDF文献
- 显示提取时间和置信度
- 支持查看PDF原文
- 溯源弹窗详细展示数据来源

## 🚀 快速开始

### 环境准备

```bash
# 克隆项目
git clone https://github.com/huh7i5/co2documents.git
cd co2documents

# 安装Python依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装前端依赖
npm install
```

### 一键启动

```bash
./start.sh
```

或手动启动：

```bash
# 1. 启动后端API
PORT=8088 python src/api/visualization.py &

# 2. 启动前端
npm run dev
```

### 访问系统

- **新版Vue界面**: http://localhost:3001/ (推荐)
- **原版界面**: http://localhost:8088/

## 📊 可视化模块

### 1. 数据概览 `/dashboard`
- 技术总数、文献数统计卡片
- 技术分类分布饼图
- TRL成熟度分布柱状图

### 2. 提取过程 `/extraction` ⭐ 新增
- **5步骤流程图**: PDF加载 → 文本分块 → LLM提取 → JSON解析 → 存储
- **实时日志**: 滚动显示提取过程
- **统计卡片**: 成功率、错误数、平均耗时
- **错误分析**: JSON截断、解析错误分布饼图
- **时间分析**: 每篇文献提取耗时柱状图

### 3. 数据清洗 `/cleaning` ⭐ 新增
- **清洗前后对比**: 233条 → 120条柱状图
- **流程时间线**: 去重→标准化→合并完整流程
- **重复分析**: 完全重复、相似记录、唯一记录饼图
- **分类映射表**: 原始分类→标准分类对应关系
- **详细统计**: 删除数、合并数、保留率

### 4. 技术清单 `/technologies`
- 完整技术列表展示
- 搜索和筛选功能
- 字段级溯源功能

### 5. 技术趋势 `/trends` ⭐ 新增
- **发展时间线**: 2019-2024年文献数、技术数双线图
- **分类趋势**: 各技术分类发展曲线对比
- **TRL成熟度变化**: 堆叠柱状图展示演变
- **技术热点词云**: 关键词可视化
- **研究热点表格**: Top主题排行（文献数、趋势）

### 6. 溯源分析 `/traceability`
- 字段级溯源查询
- PDF原文链接跳转

## 📈 数据统计

### 提取成果
- **原始提取**: 233条技术记录
- **清洗后**: 120条高质量记录
- **文献数**: 16个PDF文件
- **技术分类**: 10个主要分类

### 分类分布
- CO2化学转化: 54条 (45%)
- 催化加氢: 25条 (20.8%)
- 电催化还原: 19条 (15.8%)
- 光催化转化: 11条 (9.2%)
- 其他: 11条 (9.2%)

## 🔧 技术栈

### 后端
- **LLM**: Qwen2.5-7B (vLLM部署)
- **框架**: FastAPI
- **数据库**: SQLite
- **文档处理**: PyMuPDF

### 前端
- **框架**: Vue 3 + Vite
- **UI库**: Element Plus
- **图表**: ECharts 6.0
- **路由**: Vue Router 4
- **HTTP**: Axios

## 📁 项目结构

```
co2doc/
├── frontend/
│   └── src/
│       ├── views/              # 页面组件
│       │   ├── Dashboard.vue
│       │   ├── Extraction.vue  ⭐
│       │   ├── Cleaning.vue    ⭐
│       │   ├── Technologies.vue
│       │   └── Trends.vue      ⭐
│       ├── router/             # 路由配置
│       ├── App.vue             # 主应用
│       └── main.js             # 入口文件
├── src/
│   ├── api/
│   │   └── visualization.py    # 可视化API
│   ├── database/
│   │   ├── models.py
│   │   └── operations.py
│   ├── llm/
│   │   ├── service.py
│   │   ├── prompts.py
│   │   ├── extractor.py
│   │   └── json_fixer.py      # JSON修复工具
│   └── loaders/
├── scripts/
│   ├── clean_data.py           # 数据清洗
│   ├── batch_extract.py        # 批量提取
│   └── process_all.py
├── papers/                     # PDF文件
├── output/                     # 导出文件
├── start.sh                    # 一键启动脚本
├── vite.config.js
├── package.json
├── requirements.txt
└── README.md
```

## 🔥 核心优化

### JSON提取修复
- 实现4层解析策略
- 自动修复常见JSON错误
- 完成截断JSON的补全
- **错误率：30% → 0%**

### 数据清洗流程
1. **删除完全重复**: 76条
2. **标准化分类**: 120条
3. **合并相似记录**: 37条
4. **最终记录**: 120条 (保留率51.5%)

### 性能优化
- GPU内存利用率：0.9
- 最大模型长度：8192 tokens
- Token生成限制：5000 tokens
- 温度参数：0.05（提高准确性）

## 🔍 API接口

| 端点 | 方法 | 功能 |
|-----|------|-----|
| `/` | GET | 前端页面 |
| `/api/statistics` | GET | 统计数据 |
| `/api/technologies` | GET | 技术列表 |
| `/api/technologies/{id}` | GET | 技术详情 |
| `/api/traceability/{id}/field/{field}` | GET | 字段溯源 |
| `/api/categories` | GET | 分类列表 |
| `/api/export` | GET | 数据导出 |

## ⚙️ 配置说明

### 环境变量 (.env)

```bash
# vLLM配置
VLLM_API_URL=http://localhost:3000/v1
MODEL_NAME=Qwen2.5-7B-Instruct
TEMPERATURE=0.05
MAX_TOKENS=5000

# 数据库
DATABASE_URL=sqlite:///co2_technologies.db

# 路径
PAPERS_DIR=papers
OUTPUT_DIR=output
LOGS_DIR=logs
```

### Vite代理配置

```js
// vite.config.js
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8088',
      changeOrigin: true
    }
  }
}
```

## 🛠️ 常用命令

```bash
# 启动系统
./start.sh

# 数据清洗
python scripts/clean_data.py

# 批量提取
python scripts/batch_extract.py

# 查看日志
tail -f /tmp/vite.log
tail -f /tmp/api.log

# 停止服务
pkill -f 'python src/api/visualization.py'
pkill -f 'vite'
```

## 🎯 使用建议

1. **数据提取**
   - 优先处理高质量学术论文
   - 确保PDF文本可提取（非扫描版）
   - 批量处理时监控GPU内存

2. **数据清洗**
   - 在可视化前必须运行清洗脚本
   - 检查清洗报告确认效果
   - 备份原始数据库

3. **可视化使用**
   - 使用搜索和筛选快速定位技术
   - 利用溯源功能验证数据准确性
   - 定期导出数据备份

## 🔮 后续规划

- [ ] 支持更多导出格式（Excel、CSV）
- [ ] 添加数据编辑功能
- [ ] 实现技术对比分析
- [ ] 集成知识图谱展示
- [ ] 支持在线PDF预览
- [ ] 添加用户权限管理

## 📄 许可证

本项目仅供学术研究使用。

## 📞 联系方式

如有问题或建议，请提交GitHub Issue。

## 📅 版本历史

### V3.0 (2025-10-11) - 可视化增强版
- ✨ 新增Vue3前端框架（Vite + Element Plus）
- ✨ 6个专业可视化模块
- ✨ 提取过程实时可视化
- ✨ 数据清洗过程可视化
- ✨ 技术趋势分析（折线图、词云）
- 📊 ECharts交互式图表
- 🎨 响应式界面设计
- 🔧 npm启动方式

### V2.1 (2025-10-11) - 优化版
- ✨ 实现字段级溯源功能
- ✨ 数据清洗脚本（去重+合并+标准化）
- ✨ JSON错误自动修复（错误率降至0%）
- 🔧 优化配置参数（温度0.05，tokens 5000）

### V2.0 (2025-10-10) - 综合评估版
- ✨ 扩展到50个数据字段
- ✨ 化学反应方程式专门提取
- ✨ 应用场景深度挖掘

### V1.0 (2025-10-10) - 基础版
- 基本技术参数提取
- PDF处理和文本分块
- FastAPI Web服务

---

**当前版本**: V3.0
**最后更新**: 2025-10-11
**系统状态**: ✅ 运行中
**GitHub**: https://github.com/huh7i5/co2documents
