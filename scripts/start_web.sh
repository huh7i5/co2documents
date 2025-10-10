#!/bin/bash

# 启动Web服务脚本

echo "正在启动CO2技术文献信息提取系统..."

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "错误: 未找到虚拟环境，请先运行 python -m venv venv"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "警告: 未找到.env文件，使用默认配置"
    cp .env.example .env
fi

# 启动服务
echo "启动FastAPI服务..."
python -m uvicorn src.api.main:app \
    --host 0.0.0.0 \
    --port 8080 \
    --reload \
    --log-level info

echo "服务已停止"
