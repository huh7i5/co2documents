# 快速启动指南

## 问题诊断

浏览器显示空白页可能的原因：
1. Vue应用没有正确挂载
2. 浏览器控制台有JavaScript错误
3. 路由配置问题

## 临时解决方案

### 方式1：使用原有可视化系统（推荐）

```bash
# 启动后端API
PORT=8088 python src/api/visualization.py &

# 直接访问
http://localhost:8088/
```

这个版本已完全可用，包含：
- 技术列表展示
- 搜索和筛选功能
- 统计图表
- 字段级溯源功能

### 方式2：调试Vue应用

1. **打开浏览器开发者工具**
   - 按 F12
   - 切换到 Console 标签
   - 查看是否有红色错误信息

2. **检查Network标签**
   - 看main.js是否正确加载（状态200）
   - 看App.vue是否正确加载

3. **常见问题修复**

如果看到"Cannot find module"错误：
```bash
rm -rf node_modules package-lock.json
npm install
```

如果看到路由错误：
```bash
# 检查所有Vue文件是否存在
ls -la frontend/src/views/
```

## 完整的启动步骤

```bash
# 1. 确保在项目根目录
cd /root/co2doc

# 2. 启动后端
PORT=8088 python src/api/visualization.py &

# 3. 方式A: 访问原版（稳定）
# 浏览器打开: http://localhost:8088/

# 4. 方式B: 启动新版Vue（开发中）
npm run dev
# 浏览器打开: http://localhost:3000/
# 如果空白，按F12查看Console错误
```

## 推荐方案

**当前建议使用端口8088的原版系统**，它包含所有核心功能且运行稳定。

新版Vue界面需要进一步调试才能完全可用。

## 端口说明

- **8088** - 原版可视化系统（HTML+Bootstrap+ECharts）✅ 推荐
- **3000** - 新版Vue3系统（开发中）⚠️ 需调试
