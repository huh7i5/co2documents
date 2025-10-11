#!/bin/bash

# CO2技术可视化系统启动脚本

echo "=========================================="
echo "  CO2技术可视化系统 V3.0"
echo "=========================================="
echo ""

# 清理旧进程
echo "1. 清理旧进程..."
pkill -f "python src/api/visualization.py" 2>/dev/null
lsof -ti:3000 -ti:8088 2>/dev/null | xargs kill -9 2>/dev/null
sleep 1

# 启动后端API
echo "2. 启动后端API (端口 8088)..."
PORT=8088 python src/api/visualization.py > /tmp/api.log 2>&1 &
API_PID=$!
sleep 2

# 启动前端
echo "3. 启动前端服务 (端口 3000)..."
npm run dev > /tmp/vite.log 2>&1 &
VITE_PID=$!
sleep 3

# 检查状态
echo ""
echo "=========================================="
echo "  启动完成！"
echo "=========================================="
echo ""

if kill -0 $API_PID 2>/dev/null; then
    echo "✅ 后端API运行中 (PID: $API_PID)"
else
    echo "❌ 后端API启动失败"
fi

if kill -0 $VITE_PID 2>/dev/null; then
    echo "✅ 前端服务运行中 (PID: $VITE_PID)"
else
    echo "❌ 前端服务启动失败"
fi

echo ""
echo "访问地址："
echo "  🌐 新版Vue界面: http://localhost:3000/"
echo "  🌐 原版界面:     http://localhost:8088/"
echo ""
echo "查看日志："
echo "  tail -f /tmp/api.log"
echo "  tail -f /tmp/vite.log"
echo ""
echo "停止服务："
echo "  pkill -f 'python src/api/visualization.py'"
echo "  pkill -f 'vite'"
echo ""
