"""
CO2技术可视化系统 - 后端API
包含溯源功能
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from typing import List, Optional, Dict, Any
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel, Field

# 数据模型
class Technology(BaseModel):
    id: int
    name: str
    category: str
    subcategory: Optional[str] = None
    description: Optional[str] = None
    chemical_equation: Optional[str] = None
    reaction_mechanism: Optional[str] = None
    principle_description: Optional[str] = None
    trl: Optional[int] = None
    reaction_temperature: Optional[str] = None
    reaction_pressure: Optional[str] = None
    catalyst: Optional[str] = None
    conversion_rate: Optional[str] = None
    selectivity: Optional[str] = None
    application_scenario: Optional[str] = None
    research_status: Optional[str] = None
    technical_challenges: Optional[str] = None
    source_file: Optional[str] = None
    source_title: Optional[str] = None
    source_authors: Optional[str] = None
    source_year: Optional[int] = None
    extraction_date: Optional[datetime] = None
    confidence_score: Optional[float] = None

class TechnologyDetail(Technology):
    """详细技术信息，包含溯源数据"""
    traceability: Optional[Dict[str, Any]] = None

class Statistics(BaseModel):
    total_technologies: int
    total_sources: int
    total_categories: int
    category_distribution: Dict[str, int]
    trl_distribution: Dict[str, int]
    source_distribution: Dict[str, int]

class Traceability(BaseModel):
    """溯源信息"""
    field: str
    value: Any
    source: Dict[str, Any]

# 创建FastAPI应用
app = FastAPI(
    title="CO2技术可视化系统",
    description="支持技术溯源的可视化系统",
    version="1.0.0"
)

# 添加CORS支持
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据库连接
def get_db():
    conn = sqlite3.connect('co2_technologies.db')
    conn.row_factory = sqlite3.Row
    return conn

# API端点

@app.get("/")
async def read_root():
    """API根路径 - 重定向到文档"""
    return {
        "message": "CO2技术可视化系统 API",
        "version": "3.0",
        "frontend": "http://localhost:3000",
        "docs": "/docs",
        "endpoints": {
            "technologies": "/api/technologies",
            "statistics": "/api/statistics",
            "categories": "/api/categories",
            "traceability": "/api/traceability/{id}/field/{field}"
        }
    }

@app.get("/api/technologies", response_model=List[Technology])
async def get_technologies(
    category: Optional[str] = None,
    trl: Optional[int] = None,
    search: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0)
):
    """获取技术列表"""
    conn = get_db()
    cursor = conn.cursor()

    # 构建查询
    query = "SELECT * FROM technologies WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)

    if trl:
        query += " AND trl = ?"
        params.append(trl)

    if search:
        query += " AND (name LIKE ? OR description LIKE ? OR chemical_equation LIKE ?)"
        search_param = f"%{search}%"
        params.extend([search_param, search_param, search_param])

    query += f" LIMIT {limit} OFFSET {offset}"

    cursor.execute(query, params)
    rows = cursor.fetchall()

    technologies = []
    for row in rows:
        tech = dict(row)
        # 处理None值和空字符串
        for key in tech:
            if tech[key] is None or tech[key] == "":
                if key == 'trl':
                    tech[key] = None
                elif key == 'confidence_score':
                    tech[key] = None
                elif key == 'source_year':
                    tech[key] = None
                elif tech[key] is None:
                    tech[key] = ""
        technologies.append(Technology(**tech))

    conn.close()
    return technologies

@app.get("/api/technologies/{tech_id}", response_model=TechnologyDetail)
async def get_technology_detail(tech_id: int):
    """获取技术详情（包含溯源信息）"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM technologies WHERE id = ?", (tech_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Technology not found")

    tech = dict(row)

    # 添加溯源信息
    traceability = {
        "source_file": tech.get("source_file"),
        "extraction_date": tech.get("extraction_date"),
        "confidence_score": tech.get("confidence_score"),
        "source_metadata": {
            "title": tech.get("source_title"),
            "authors": tech.get("source_authors"),
            "year": tech.get("source_year"),
            "journal": tech.get("source_journal")
        },
        "fields": {}  # 字段级溯源
    }

    # 为每个非空字段添加溯源标记
    traceable_fields = [
        "name", "category", "chemical_equation", "trl",
        "reaction_temperature", "catalyst", "application_scenario"
    ]

    for field in traceable_fields:
        if tech.get(field):
            traceability["fields"][field] = {
                "value": tech.get(field),
                "source_file": tech.get("source_file"),
                "confidence": tech.get("confidence_score", 0.95),
                "extracted_at": tech.get("extraction_date")
            }

    tech["traceability"] = traceability

    conn.close()
    return TechnologyDetail(**tech)

@app.get("/api/statistics", response_model=Statistics)
async def get_statistics():
    """获取统计信息"""
    conn = get_db()
    cursor = conn.cursor()

    # 总数统计
    total_tech = cursor.execute("SELECT COUNT(*) FROM technologies").fetchone()[0]
    total_sources = cursor.execute("SELECT COUNT(DISTINCT source_file) FROM technologies").fetchone()[0]
    total_categories = cursor.execute("SELECT COUNT(DISTINCT category) FROM technologies").fetchone()[0]

    # 分类分布
    cursor.execute("""
        SELECT category, COUNT(*) as count
        FROM technologies
        GROUP BY category
        ORDER BY count DESC
    """)
    category_dist = {row[0]: row[1] for row in cursor.fetchall()}

    # TRL分布
    cursor.execute("""
        SELECT trl, COUNT(*) as count
        FROM technologies
        WHERE trl IS NOT NULL
        GROUP BY trl
        ORDER BY trl
    """)
    trl_dist = {str(row[0]): row[1] for row in cursor.fetchall()}

    # 源文件分布
    cursor.execute("""
        SELECT source_file, COUNT(*) as count
        FROM technologies
        GROUP BY source_file
        ORDER BY count DESC
        LIMIT 10
    """)
    source_dist = {row[0]: row[1] for row in cursor.fetchall()}

    conn.close()

    return Statistics(
        total_technologies=total_tech,
        total_sources=total_sources,
        total_categories=total_categories,
        category_distribution=category_dist,
        trl_distribution=trl_dist,
        source_distribution=source_dist
    )

@app.get("/api/traceability/{tech_id}/field/{field_name}", response_model=Traceability)
async def get_field_traceability(tech_id: int, field_name: str):
    """获取特定字段的溯源信息"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(f"""
        SELECT {field_name}, source_file, extraction_date,
               confidence_score, source_title, source_year
        FROM technologies
        WHERE id = ?
    """, (tech_id,))

    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Technology or field not found")

    result = dict(row)

    traceability = Traceability(
        field=field_name,
        value=result.get(field_name),
        source={
            "file": result.get("source_file"),
            "title": result.get("source_title"),
            "year": result.get("source_year"),
            "extracted_at": result.get("extraction_date"),
            "confidence": result.get("confidence_score", 0.95)
        }
    )

    conn.close()
    return traceability

@app.get("/api/categories")
async def get_categories():
    """获取所有分类"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT category, COUNT(*) as count
        FROM technologies
        GROUP BY category
        ORDER BY count DESC
    """)

    categories = [{"name": row[0], "count": row[1]} for row in cursor.fetchall()]

    conn.close()
    return categories

@app.get("/api/export")
async def export_data(format: str = "json"):
    """导出数据"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM technologies")
    rows = cursor.fetchall()

    technologies = [dict(row) for row in rows]

    conn.close()

    if format == "json":
        return technologies
    else:
        # 可以添加其他格式支持
        return {"message": "Format not supported", "data": technologies}

@app.get("/api/papers/{filename}")
async def get_paper(filename: str):
    """获取PDF文件（用于溯源查看）"""
    paper_path = Path(f"papers/{filename}")

    if not paper_path.exists():
        raise HTTPException(status_code=404, detail="Paper not found")

    return FileResponse(
        paper_path,
        media_type="application/pdf",
        filename=filename
    )

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.getenv("PORT", 8088))
    uvicorn.run(app, host="0.0.0.0", port=port)