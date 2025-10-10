# CO2技术文献信息提取系统

从CO2化学转化技术学术文献中自动提取技术参数，包括反应条件、经济性数据、环境效益等，存入数据库并提供Web界面查看和导出。

## 项目概述

本系统使用Qwen2.5-14B大语言模型和LangChain框架，自动从PDF格式的学术文献中提取CO2转化技术的关键信息，并提供友好的Web界面进行管理和数据导出。

**GitHub**: https://github.com/huh7i5/co2documents.git

**部署环境**: AutoDL vGPU 32GB

## 技术栈

- **LLM**: Qwen2.5-14B (vLLM部署)
- **框架**: LangChain
- **Web**: FastAPI + HTML/JavaScript
- **数据库**: SQLite
- **文档处理**: PyMuPDF + LangChain DocumentLoaders

## 项目结构

```
co2documents/
├── src/
│   ├── config.py                 # 配置管理
│   ├── database/
│   │   ├── models.py             # 数据模型
│   │   └── operations.py         # 数据库操作
│   ├── loaders/
│   │   ├── pdf_loader.py         # PDF加载器
│   │   └── text_splitter.py      # 文本分块
│   ├── llm/
│   │   ├── service.py            # vLLM服务
│   │   ├── prompts.py            # Prompt模板
│   │   └── extractor.py          # 信息提取
│   ├── api/
│   │   ├── main.py               # FastAPI主应用
│   │   └── schemas.py            # API数据模型
│   └── web/
│       └── templates/            # HTML模板
├── papers/                       # PDF文件目录
├── output/                       # 导出文件目录
├── logs/                         # 日志目录
├── scripts/
│   ├── start_web.sh             # 启动Web服务
│   ├── process_all.py           # 批量处理脚本
│   └── download_model.py        # 模型下载脚本
├── requirements.txt
├── .env.example
└── README.md
```

## 功能特性

### 核心功能

- ✅ PDF文档上传（支持拖拽）
- ✅ 自动文本提取和智能分块
- ✅ LLM自动信息提取
- ✅ 结构化数据存储
- ✅ Web界面管理
- ✅ Excel数据导出
- ✅ 实时统计信息

### 提取的技术参数

#### 基本信息
- 技术名称、分类、描述
- 技术成熟度等级（TRL 1-9）

#### 技术参数
- 反应温度、压力
- 催化剂
- 转化率、选择性

#### 经济性参数
- 资本支出（CAPEX）
- 运营支出（OPEX）
- 产品价格
- 投资回收期

#### 环境效益
- CO2消耗量
- CO2排放量
- 净减排量
- 碳足迹

#### 文献信息
- 标题、作者、年份
- 期刊、DOI
- 源文件名

## 安装部署

### 1. 克隆项目

```bash
cd /root/autodl-tmp
git clone https://github.com/huh7i5/co2documents.git
cd co2documents
```

### 2. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. 下载模型

```bash
# 安装modelscope
pip install modelscope

# 下载Qwen2.5-14B模型
python scripts/download_model.py
```

模型将下载到 `/root/autodl-tmp/models/Qwen2.5-14B-Instruct`

### 5. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，确保模型路径正确：

```bash
MODEL_PATH=/root/autodl-tmp/models/Qwen2.5-14B-Instruct
```

### 6. 初始化数据库

```bash
python -c "from src.database.operations import init_db; init_db()"
```

### 7. 启动Web服务

```bash
bash scripts/start_web.sh
```

或者使用Python直接启动：

```bash
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8080 --reload
```

### 8. 配置AutoDL自定义服务

1. 在AutoDL控制台点击"自定义服务"
2. 添加服务端口：`8080`
3. 获取公网访问地址
4. 在浏览器访问公网地址

## 使用方法

### Web界面使用

1. **上传PDF文件**
   - 点击上传区域或拖拽PDF文件
   - 支持批量上传

2. **处理文件**
   - 在文件列表中点击"处理"按钮
   - 等待提取完成（1-3分钟/篇）

3. **查看结果**
   - 在技术信息表格中查看提取结果
   - 查看统计信息卡片

4. **导出数据**
   - 点击"导出Excel"按钮
   - 下载包含所有字段的Excel文件

### 批量处理脚本

如果有大量PDF文件需要处理，可以使用批量处理脚本：

```bash
# 将PDF文件放入papers/目录
cp /path/to/pdfs/*.pdf papers/

# 运行批量处理
python scripts/process_all.py
```

### API使用

系统提供RESTful API，可以通过编程方式访问。访问 `http://your-url/docs` 查看完整API文档。

主要API端点：

- `GET /api/technologies` - 获取技术列表
- `GET /api/statistics` - 获取统计信息
- `POST /api/upload` - 上传PDF文件
- `POST /api/process/{filename}` - 处理PDF文件
- `GET /api/export` - 导出Excel
- `GET /api/papers` - 获取PDF文件列表

## 配置说明

### 环境变量 (.env)

```bash
# LLM配置
MODEL_PATH=/root/autodl-tmp/models/Qwen2.5-14B-Instruct
TEMPERATURE=0.1                    # 生成温度（0-1）
MAX_TOKENS=3000                    # 最大生成token数

# Web配置
WEB_PORT=8080                      # Web服务端口
HOST=0.0.0.0                       # 监听地址

# 数据库
DATABASE_URL=sqlite:///co2_technologies.db

# 路径
PAPERS_DIR=papers                  # PDF存放目录
OUTPUT_DIR=output                  # 导出文件目录
LOGS_DIR=logs                      # 日志目录
```

### 文本分块参数

在 `src/config.py` 中可以调整文本分块参数：

```python
chunk_size: int = 4000            # 分块大小
chunk_overlap: int = 200          # 重叠大小
```

## 性能说明

- **GPU要求**: vGPU 32GB (AutoDL)
- **模型加载时间**: 1-2分钟（首次）
- **单篇PDF处理时间**: 1-3分钟（取决于页数）
- **并发处理**: 支持，但受GPU内存限制
- **数据库**: SQLite适合单机使用，后续可切换PostgreSQL

## 注意事项

1. **首次运行**
   - 模型加载需要1-2分钟
   - 确保有足够的GPU内存

2. **PDF质量**
   - 支持标准PDF格式
   - 扫描版PDF需要OCR预处理
   - 建议文献质量较高的学术论文

3. **提取准确性**
   - 依赖于文献中信息的完整性
   - 置信度分数可作为参考
   - 建议人工复核关键数据

4. **资源管理**
   - 处理完成后不自动关机
   - 长时间不使用建议手动关闭服务
   - 定期清理output目录下的导出文件

## 故障排查

### 模型加载失败

```bash
# 检查模型路径
ls /root/autodl-tmp/models/Qwen2.5-14B-Instruct

# 检查GPU
nvidia-smi

# 查看日志
tail -f logs/*.log
```

### 数据库错误

```bash
# 重新初始化数据库
rm co2_technologies.db
python -c "from src.database.operations import init_db; init_db()"
```

### Web服务无法访问

```bash
# 检查端口
netstat -tlnp | grep 8080

# 检查防火墙
# AutoDL需要在控制台配置自定义服务
```

## 扩展功能

系统预留了扩展接口，后续可添加：

- ⏳ 自动从学术数据库爬取论文
- ⏳ 定时任务自动处理新文献
- ⏳ 更多数据可视化功能
- ⏳ 多模型对比
- ⏳ 用户管理系统

## 开发说明

### 添加新的提取字段

1. 在 `src/database/models.py` 中添加字段
2. 在 `src/llm/prompts.py` 中更新Prompt
3. 在 `src/api/schemas.py` 中更新Schema
4. 重新初始化数据库

### 自定义Prompt

编辑 `src/llm/prompts.py` 中的 `EXTRACTION_USER_PROMPT` 来自定义提取逻辑。

### 更换LLM模型

修改 `src/llm/service.py` 中的模型加载代码，支持其他兼容vLLM的模型。

## 许可证

本项目仅供学术研究使用。

## 联系方式

如有问题或建议，请提交GitHub Issue。

---

**最后更新**: 2025-10-10
