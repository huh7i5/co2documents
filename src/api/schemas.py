"""
FastAPI数据模型（Schemas）
定义API请求和响应的数据结构
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class TechnologyBase(BaseModel):
    """技术信息基础模型"""
    name: str = Field(..., description="技术名称")
    category: Optional[str] = Field(None, description="技术分类")
    subcategory: Optional[str] = Field(None, description="技术子分类")
    description: Optional[str] = Field(None, description="技术描述")


class TechnologyCreate(TechnologyBase):
    """创建技术信息的模型"""
    trl: Optional[int] = Field(None, description="技术成熟度等级")
    reaction_temperature: Optional[str] = Field(None, description="反应温度")
    reaction_pressure: Optional[str] = Field(None, description="反应压力")
    catalyst: Optional[str] = Field(None, description="催化剂")
    conversion_rate: Optional[str] = Field(None, description="转化率")
    selectivity: Optional[str] = Field(None, description="选择性")

    capex: Optional[str] = Field(None, description="资本支出")
    opex: Optional[str] = Field(None, description="运营支出")
    product_price: Optional[str] = Field(None, description="产品价格")
    break_even: Optional[str] = Field(None, description="盈亏平衡点")
    payback_period: Optional[str] = Field(None, description="投资回收期")

    co2_consumed: Optional[str] = Field(None, description="CO2消耗量")
    co2_emitted: Optional[str] = Field(None, description="CO2排放量")
    net_reduction: Optional[str] = Field(None, description="净减排量")
    carbon_footprint: Optional[str] = Field(None, description="碳足迹")

    source_title: Optional[str] = Field(None, description="文献标题")
    source_authors: Optional[str] = Field(None, description="作者列表")
    source_year: Optional[int] = Field(None, description="发表年份")
    source_journal: Optional[str] = Field(None, description="期刊名称")
    source_doi: Optional[str] = Field(None, description="DOI")
    source_file: Optional[str] = Field(None, description="源文件名")

    raw_extraction: Optional[Dict[str, Any]] = Field(None, description="原始提取数据")
    confidence_score: Optional[float] = Field(None, description="置信度分数")
    notes: Optional[str] = Field(None, description="备注")


class Technology(TechnologyCreate):
    """技术信息完整模型（包含数据库字段）"""
    id: int
    verified: bool = False
    extraction_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TechnologyList(BaseModel):
    """技术信息列表响应"""
    total: int
    technologies: List[Technology]


class Statistics(BaseModel):
    """统计信息模型"""
    total_technologies: int = Field(..., description="技术总数")
    total_sources: int = Field(..., description="文献总数")
    average_confidence: float = Field(..., description="平均置信度")
    category_distribution: Dict[str, int] = Field(..., description="分类分布")


class ProcessResponse(BaseModel):
    """处理响应模型"""
    success: bool
    message: str
    technologies_count: int = 0
    technologies: List[Dict[str, Any]] = []


class UploadResponse(BaseModel):
    """上传响应模型"""
    success: bool
    message: str
    filename: str


class ExportResponse(BaseModel):
    """导出响应模型"""
    success: bool
    message: str
    file_path: Optional[str] = None


class PaperInfo(BaseModel):
    """PDF文件信息模型"""
    filename: str
    file_path: str
    file_size: int
    upload_time: Optional[str] = None


class PaperList(BaseModel):
    """PDF文件列表响应"""
    total: int
    papers: List[PaperInfo]
