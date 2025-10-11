# CO2技术可视化系统 - 快速开始

## 🚀 新版启动方式（推荐）

### 1. 启动后端API服务

```bash
cd /root/co2doc
PORT=8088 python src/api/visualization.py &
```

### 2. 启动前端开发服务器

```bash
npm run dev
```

访问：**http://localhost:3000/**

## 📊 新版可视化模块

### 1. 数据概览 (Dashboard)
- 技术总数、文献数统计卡
- 技术分类分布饼图
- TRL成熟度分布柱状图

### 2. 提取过程 (Extraction) ⭐ 新增
- **实时提取流程**：5步骤可视化展示
- **提取日志**：实时显示提取过程
- **统计信息**：成功率、错误数、平均耗时
- **错误分析**：JSON截断、解析错误分布
- **时间分析**：每篇文献提取耗时

### 3. 数据清洗 (Cleaning) ⭐ 新增
- **清洗前后对比**：数据量变化柱状图
- **清洗流程时间线**：去重→标准化→合并
- **重复记录分析**：饼图展示重复类型
- **分类标准化表格**：原始分类→标准分类映射
- **清洗详情**：完整数据报告

### 4. 技术清单 (Technologies)
- 原有可视化系统（端口8088）
- 技术列表、搜索、筛选
- 字段级溯源功能

### 5. 技术趋势 (Trends) ⭐ 新增
- **发展时间线**：文献数、技术数逐年增长
- **分类趋势**：各技术分类发展曲线
- **TRL成熟度变化**：堆叠柱状图
- **技术热点词云**：关键词可视化
- **研究热点表格**：热门主题排行

### 6. 溯源分析 (Traceability)
- 集成在技术清单中
- 字段级溯源查询

## 🛠️ npm 命令

```bash
# 开发模式（热更新）
npm run dev

# 构建生产版本
npm run build

# 预览生产版本
npm run preview

# 自定义端口
npm run serve
```

## 🔧 技术栈升级

### 前端框架
- **Vue 3** - 组合式API
- **Vite** - 极速构建工具
- **Element Plus** - UI组件库
- **ECharts** - 图表库
- **Vue Router** - 路由管理

### 开发优势
- ⚡ 热模块替换（HMR）
- 📦 按需加载
- 🎨 组件化开发
- 🔄 响应式数据绑定

## 📁 项目结构

```
co2doc/
├── frontend/
│   └── src/
│       ├── views/           # 页面组件
│       │   ├── Dashboard.vue
│       │   ├── Extraction.vue  ⭐ 新增
│       │   ├── Cleaning.vue    ⭐ 新增
│       │   ├── Technologies.vue
│       │   └── Trends.vue      ⭐ 新增
│       ├── router/          # 路由配置
│       ├── App.vue          # 主应用
│       └── main.js          # 入口文件
├── src/api/                 # 后端API
├── index.html               # HTML入口
├── vite.config.js           # Vite配置
└── package.json             # npm配置
```

## 🌐 端口说明

- **3000** - 前端开发服务器（Vite）
- **8088** - 后端API服务器（FastAPI）

前端通过代理访问后端API，无需跨域配置。

## ⚙️ 配置说明

### Vite 代理配置

已配置API代理到后端：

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

## 🎯 可视化功能对比

| 功能模块 | 旧版 | 新版 |
|---------|------|------|
| 数据概览 | ✅ | ✅ 优化 |
| 技术列表 | ✅ | ✅ |
| 溯源功能 | ✅ | ✅ |
| 提取过程可视化 | ❌ | ⭐ 新增 |
| 清洗过程可视化 | ❌ | ⭐ 新增 |
| 技术趋势分析 | ❌ | ⭐ 新增 |
| 热点词云 | ❌ | ⭐ 新增 |
| 组件化开发 | ❌ | ✅ |
| 热更新 | ❌ | ✅ |

## 📝 使用建议

1. **开发阶段**：使用 `npm run dev` 实时预览
2. **生产部署**：使用 `npm run build` 构建静态文件
3. **数据刷新**：后端API自动读取最新数据
4. **扩展功能**：在 `frontend/src/views/` 添加新页面

## 🔍 故障排查

### 前端无法启动
```bash
# 检查npm
npm --version

# 重新安装依赖
rm -rf node_modules package-lock.json
npm install
```

### API无法访问
```bash
# 检查后端服务
ps aux | grep visualization.py

# 重启后端
pkill -f visualization.py
PORT=8088 python src/api/visualization.py &
```

### 端口被占用
```bash
# 修改前端端口
vite --port 3001

# 或修改 vite.config.js
```

---

**当前版本**: V3.0
**启动方式**: `npm run dev`
**访问地址**: http://localhost:3000/
