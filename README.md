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

---

## 🚀 快速参考卡

### **三步使用流程**

```
┌────────────────────────────────────────────────────────────┐
│  步骤1: 提取数据                                           │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│  📋 python scripts/process_all.py                         │
│  📝 从 papers/*.pdf 提取技术信息到数据库                   │
│  ⏱️  约10-30分钟（取决于PDF数量）                          │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│  步骤2: 清洗数据                                           │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│  🧹 python scripts/clean_data.py                          │
│  📊 去重、标准化、合并（233条 → 120条）                    │
│  ⏱️  约1-2分钟                                             │
└────────────────────────────────────────────────────────────┘
                           ▼
┌────────────────────────────────────────────────────────────┐
│  步骤3: 可视化展示                                         │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│  🔧 python src/api/visualization.py  (后端:8088)          │
│  🎨 npm run dev                       (前端:3000)          │
│  🌐 打开 http://localhost:3000                             │
└────────────────────────────────────────────────────────────┘
```

### **一键启动**（已有数据时）

```bash
./start.sh  # 自动启动后端+前端
```

### **核心文件位置**

| 文件/目录 | 说明 |
|----------|------|
| `papers/*.pdf` | 📄 PDF文献（输入） |
| `co2_technologies.db` | 💾 数据库（核心） |
| `output/*.json` | 📊 清洗报告 |
| `logs/*.log` | 📝 运行日志 |
| `frontend/src/views/` | 🎨 前端页面 |
| `src/api/visualization.py` | 🔧 后端API |

---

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

## 🚀 完整工作流程

### **系统架构说明** 🏗️

本系统采用**三层架构**：

```
┌─────────────────────────────────────────────────────────────┐
│  前端层 (Vue3)                                              │
│  ├─ 可视化界面 (Element Plus + ECharts)                    │
│  └─ http://localhost:3000                                   │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST API
┌──────────────────────▼──────────────────────────────────────┐
│  后端层 (FastAPI)                                           │
│  ├─ RESTful API 服务                                        │
│  ├─ 字段级溯源接口                                          │
│  └─ http://localhost:8088/api                               │
└──────────────────────┬──────────────────────────────────────┘
                       │ SQLite
┌──────────────────────▼──────────────────────────────────────┐
│  数据层 (SQLite + Files)                                    │
│  ├─ co2_technologies.db (清洗后数据)                        │
│  ├─ papers/*.pdf (原始PDF文献)                              │
│  └─ output/*.json (清洗报告)                                │
└─────────────────────────────────────────────────────────────┘
```

### **完整使用流程** 📋

#### **阶段一：数据提取** 🤖

使用大语言模型从 PDF 文献中提取技术信息

```bash
# 1. 将PDF文件放入papers/目录
cp your_papers.pdf papers/

# 2. 运行提取脚本
python scripts/process_all.py
```

**处理过程**：
- 📄 扫描 `papers/` 目录下的所有 PDF 文件
- 🤖 使用 Qwen2.5-7B 模型提取技术信息
- 💾 将数据保存到 `co2_technologies.db` 数据库
- 📝 生成日志文件 `logs/process_all.log`

**输出示例**：
```
处理完成！
总文件数: 16
成功: 16
失败: 0
提取技术总数: 233
```

---

#### **阶段二：数据清洗** 🧹

对提取的原始数据进行去重、标准化和合并

```bash
python scripts/clean_data.py
```

**清洗内容**：
- 🗑️ **去除重复**：删除完全相同的记录
- 📊 **标准化分类**：统一技术分类名称（如"电催化转化法" → "电催化还原"）
- 🔗 **合并记录**：合并同名技术的不同字段
- 📄 **生成报告**：输出清洗报告到 `output/data_cleaning_report_*.json`

**清洗效果**：
```
原始: 233 条 → 清洗后: 120 条
删除重复: 76 条
合并记录: 37 条
保留率: 51.5%
```

---

#### **阶段三：启动可视化系统** 🎨

需要同时启动**后端API服务**和**前端界面**

##### **步骤1：启动后端API服务**

后端 API 负责连接数据库并提供 RESTful 接口

```bash
# 启动FastAPI后端服务（默认端口8088）
python src/api/visualization.py

# 或指定端口
PORT=8088 python src/api/visualization.py
```

**服务启动后**：
```
INFO:     Uvicorn running on http://0.0.0.0:8088 (Press CTRL+C to quit)
```

**API端点**：
- `GET /api/statistics` - 获取统计数据
- `GET /api/technologies` - 获取技术列表
- `GET /api/technologies/{id}` - 获取技术详情
- `GET /api/traceability/{id}/field/{field}` - 字段溯源
- `GET /api/categories` - 获取分类列表
- `GET /api/export` - 导出数据

##### **步骤2：启动前端界面**

前端使用 Vue3 + Vite 构建

```bash
# 启动Vite开发服务器（默认端口3000）
npm run dev
```

**服务启动后**：
```
VITE v6.3.6  ready in 475 ms
➜  Local:   http://localhost:3000/
```

---

#### **访问系统** 🌐

浏览器打开以下地址：

- **Vue3前端界面**: http://localhost:3000 ⭐ 推荐
- **后端API文档**: http://localhost:8088/docs

---

### **一键启动脚本** ⚡

如果嫌麻烦，使用一键启动：

```bash
./start.sh
```

该脚本会自动：
1. 启动后端API服务（后台运行）
2. 启动前端Vite服务（后台运行）
3. 显示访问地址

---

### **环境准备**

首次使用需要安装依赖：

```bash
# 克隆项目
git clone https://github.com/huh7i5/co2documents.git
cd co2documents

# 安装Python依赖（推荐使用镜像源）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装前端依赖
npm install
```

**常见安装问题**:
- ❌ **vLLM安装失败**: 确认Python >= 3.10，使用 `pip install --upgrade pip` 后重试
- ❌ **PyMuPDF导入失败**: 导入名是 `fitz` 不是 `pymupdf`
- ❌ **npm安装慢**: 使用淘宝镜像 `npm install --registry=https://registry.npmmirror.com`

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
- **LLM**: Qwen2.5-7B (vLLM 0.11.0)
- **框架**: FastAPI 0.118 + Uvicorn 0.37
- **数据库**: SQLite + SQLAlchemy 2.0
- **文档处理**: PyMuPDF 1.26 + PyPDF 6.1
- **LLM工具**: LangChain 0.3 系列
- **日志**: Loguru 0.7
- **数据验证**: Pydantic 2.12

### 前端
- **框架**: Vue 3.5 + Vite 6.3
- **UI库**: Element Plus 2.11
- **图表**: ECharts 6.0
- **路由**: Vue Router 4.5
- **HTTP**: Axios 1.12

### Python依赖 (18个核心包)
- 🤖 **LLM**: vllm 0.11, transformers 4.57
- 🔗 **LangChain**: langchain 0.3, langchain-community, langchain-text-splitters
- 🌐 **Web**: fastapi 0.118, uvicorn 0.37, python-multipart
- 📄 **文档**: pymupdf 1.26, pypdf 6.1
- 📊 **数据**: pandas 2.0, openpyxl 3.1, sqlalchemy 2.0
- 🔧 **工具**: loguru 0.7, tqdm 4.66, python-dotenv 1.0
- ✅ **验证**: pydantic 2.12, pydantic-settings 2.0

### 系统要求
- ⚙️ **Python**: 3.10+
- ⚙️ **Node.js**: 16+
- 💾 **内存**: 16GB+ RAM
- 💽 **硬盘**: 10GB+ 可用空间
- 🎮 **GPU**: 8GB+ 显存（可选，用于模型推理）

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

## 🔄 数据流示意图

完整的数据处理流程：

```
┌─────────────┐
│   papers/   │  ← 放入PDF文献
│   *.pdf     │
└──────┬──────┘
       │
       │ python scripts/process_all.py
       │ (LLM提取)
       ▼
┌─────────────────────┐
│ co2_technologies.db │  ← 原始数据 (233条)
│  (原始数据)         │
└──────┬──────────────┘
       │
       │ python scripts/clean_data.py
       │ (去重+标准化+合并)
       ▼
┌─────────────────────┐
│ co2_technologies.db │  ← 清洗后数据 (120条)
│  (清洗后)           │
└──────┬──────────────┘
       │
       │ 后端API读取
       │
       ▼
┌─────────────────────┐
│  FastAPI Backend    │  ← python src/api/visualization.py
│  localhost:8088     │     提供RESTful API
└──────┬──────────────┘
       │
       │ HTTP请求
       │
       ▼
┌─────────────────────┐
│   Vue3 Frontend     │  ← npm run dev
│   localhost:3000    │     可视化展示
└─────────────────────┘
```

## 🛠️ 常用命令

```bash
# ========== 启动系统 ==========
./start.sh                              # 一键启动（推荐）

# 或手动启动
python src/api/visualization.py &      # 启动后端
npm run dev                             # 启动前端

# ========== 数据处理 ==========
python scripts/process_all.py          # 批量提取PDF
python scripts/clean_data.py           # 清洗数据

# ========== 查看日志 ==========
tail -f logs/process_all.log            # 提取日志
tail -f logs/data_cleaning.log          # 清洗日志
tail -f /tmp/vite.log                   # 前端日志
tail -f /tmp/api.log                    # 后端日志

# ========== 停止服务 ==========
pkill -f 'python src/api/visualization.py'  # 停止后端
pkill -f 'vite'                             # 停止前端

# ========== 数据库操作 ==========
sqlite3 co2_technologies.db "SELECT COUNT(*) FROM technologies"  # 查看记录数
sqlite3 co2_technologies.db ".schema technologies"               # 查看表结构

# ========== 其他 ==========
npm run build                           # 生产构建
python scripts/batch_extract.py        # 批量提取（旧版）
```

## ❓ 常见问题

### Q1: 为什么需要后端API服务？

**A**: 后端API服务（FastAPI）充当**数据库和前端之间的桥梁**：
- 🔗 连接 SQLite 数据库，读取技术数据
- 🌐 提供 RESTful API 接口供前端调用
- 🔍 实现字段级溯源功能
- 📊 处理数据统计和聚合
- 🔒 保护数据库不被前端直接访问

**类比**：就像餐厅的服务员，前端（顾客）不能直接去厨房（数据库）拿菜，必须通过服务员（后端API）点餐。

---

### Q2: 前端和后端必须同时启动吗？

**A**: **是的**，两者缺一不可：

| 服务 | 端口 | 作用 |
|-----|------|------|
| 后端API | 8088 | 提供数据接口 |
| 前端界面 | 3000 | 展示可视化界面 |

前端通过 Vite 代理（`vite.config.js`）将 `/api` 请求转发到后端 `http://localhost:8088`。

---

### Q3: 数据提取和清洗必须每次都运行吗？

**A**: **不需要**。只在以下情况运行：

| 场景 | 需要运行 |
|-----|---------|
| 📄 新增了PDF文件 | ✅ 运行 `process_all.py` |
| 🧹 数据质量差（重复多） | ✅ 运行 `clean_data.py` |
| 👀 只查看现有数据 | ❌ 直接启动前后端即可 |

---

### Q4: 如何验证系统是否正常运行？

**A**: 检查以下几点：

```bash
# 1. 检查后端API是否启动
curl http://localhost:8088/api/statistics

# 2. 检查前端是否启动
curl http://localhost:3000

# 3. 检查数据库是否有数据
sqlite3 co2_technologies.db "SELECT COUNT(*) FROM technologies"

# 4. 查看进程
ps aux | grep "visualization.py"
ps aux | grep "vite"
```

---

### Q5: 端口被占用怎么办？

**A**: 修改端口配置：

```bash
# 修改后端端口（默认8088）
PORT=9999 python src/api/visualization.py

# 修改前端端口（编辑 vite.config.js）
server: {
  port: 4000  # 改为其他端口
}
```

---

### Q6: 清洗后数据减少很多，正常吗？

**A**: **正常**。清洗的目的是提高数据质量：
- 原始数据：233条（含大量重复）
- 清洗后：120条（高质量记录）
- 保留率：51.5%

清洗会删除：
- ✂️ 完全重复的记录
- 🔗 合并同名技术的多个版本
- 🗑️ 低质量或不完整的记录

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
