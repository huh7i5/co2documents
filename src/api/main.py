"""
FastAPI主应用
提供Web API和管理界面
"""
import os
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from . import schemas
from ..config import settings
from ..database import operations as db_ops
from ..llm.extractor import TechnologyExtractor

# 创建FastAPI应用
app = FastAPI(
    title="CO2技术文献信息提取系统",
    description="从CO2化学转化技术学术文献中自动提取技术参数",
    version="1.0.0",
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化数据库
db_ops.init_db()

# 初始化提取器（延迟加载）
_extractor = None


def get_extractor() -> TechnologyExtractor:
    """获取提取器实例"""
    global _extractor
    if _extractor is None:
        _extractor = TechnologyExtractor()
    return _extractor


@app.get("/", response_class=HTMLResponse)
async def index():
    """主页"""
    html_file = Path(__file__).parent.parent / "web" / "templates" / "index.html"

    if html_file.exists():
        with open(html_file, "r", encoding="utf-8") as f:
            return f.read()
    else:
        return """
        <html>
            <head><title>CO2技术文献信息提取系统</title></head>
            <body>
                <h1>CO2技术文献信息提取系统</h1>
                <p>API正在运行中...</p>
                <p>访问 <a href="/docs">/docs</a> 查看API文档</p>
            </body>
        </html>
        """


@app.get("/api/technologies", response_model=schemas.TechnologyList)
async def get_technologies(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = None
):
    """
    获取技术列表

    - **skip**: 跳过的记录数
    - **limit**: 返回的最大记录数
    - **category**: 可选的分类过滤
    """
    try:
        technologies = db_ops.get_all_technologies(
            skip=skip,
            limit=limit,
            category=category
        )

        return schemas.TechnologyList(
            total=len(technologies),
            technologies=technologies
        )

    except Exception as e:
        logger.error(f"获取技术列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/technologies/{tech_id}", response_model=schemas.Technology)
async def get_technology(tech_id: int):
    """获取单个技术信息"""
    try:
        tech = db_ops.get_technology_by_id(tech_id)

        if not tech:
            raise HTTPException(status_code=404, detail="技术信息不存在")

        return tech

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取技术信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/technologies/{tech_id}")
async def delete_technology(tech_id: int):
    """删除技术信息"""
    try:
        success = db_ops.delete_technology(tech_id)

        if not success:
            raise HTTPException(status_code=404, detail="技术信息不存在")

        return {"success": True, "message": "删除成功"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除技术信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/statistics", response_model=schemas.Statistics)
async def get_statistics():
    """获取统计信息"""
    try:
        stats = db_ops.get_statistics()
        return stats

    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/upload", response_model=schemas.UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    上传PDF文件

    - **file**: PDF文件
    """
    try:
        # 检查文件类型
        if not file.filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail="只支持PDF文件")

        # 保存文件
        file_path = Path(settings.papers_dir) / file.filename

        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        logger.info(f"文件上传成功: {file.filename}")

        return schemas.UploadResponse(
            success=True,
            message="文件上传成功",
            filename=file.filename
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文件上传失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/process/{filename}", response_model=schemas.ProcessResponse)
async def process_file(filename: str):
    """
    处理PDF文件并提取技术信息

    - **filename**: PDF文件名
    """
    try:
        # 检查文件是否存在
        file_path = Path(settings.papers_dir) / filename

        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")

        # 提取技术信息
        logger.info(f"开始处理文件: {filename}")
        extractor = get_extractor()
        technologies = extractor.extract_from_pdf(str(file_path))

        # 保存到数据库
        saved_count = 0
        for tech_data in technologies:
            result = db_ops.save_technology(tech_data)
            if result:
                saved_count += 1

        logger.info(f"处理完成: {filename}, 保存{saved_count}条记录")

        return schemas.ProcessResponse(
            success=True,
            message=f"处理完成，提取{saved_count}个技术信息",
            technologies_count=saved_count,
            technologies=technologies
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"文件处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/papers", response_model=schemas.PaperList)
async def get_papers():
    """获取所有PDF文件列表"""
    try:
        papers_dir = Path(settings.papers_dir)

        if not papers_dir.exists():
            return schemas.PaperList(total=0, papers=[])

        papers = []
        for pdf_file in papers_dir.glob("*.pdf"):
            stat = pdf_file.stat()
            papers.append(
                schemas.PaperInfo(
                    filename=pdf_file.name,
                    file_path=str(pdf_file),
                    file_size=stat.st_size,
                )
            )

        # 按修改时间排序
        papers.sort(key=lambda x: x.filename, reverse=True)

        return schemas.PaperList(total=len(papers), papers=papers)

    except Exception as e:
        logger.error(f"获取文件列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/export")
async def export_excel():
    """导出所有技术信息为Excel文件"""
    try:
        file_path = db_ops.export_to_excel()

        if not file_path or not Path(file_path).exists():
            raise HTTPException(status_code=500, detail="导出失败")

        return FileResponse(
            path=file_path,
            filename=Path(file_path).name,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"导出Excel失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "message": "服务运行正常"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host=settings.host,
        port=settings.web_port,
        reload=True
    )
