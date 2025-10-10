"""
数据库模型定义
使用SQLAlchemy定义Technology表
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Text, JSON, Boolean, DateTime
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Technology(Base):
    """CO2转化技术表"""

    __tablename__ = "technologies"

    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)

    # 基本信息
    name = Column(String(255), nullable=False, comment="技术名称")
    category = Column(String(100), comment="技术分类")
    subcategory = Column(String(100), comment="技术子分类")
    description = Column(Text, comment="技术描述")

    # 技术原理 (新增)
    chemical_equation = Column(Text, comment="化学反应方程式")
    reaction_mechanism = Column(Text, comment="反应机理描述")
    principle_description = Column(Text, comment="技术原理简述")

    # 技术参数
    trl = Column(Integer, comment="技术成熟度等级(1-9)")
    reaction_temperature = Column(String(100), comment="反应温度")
    reaction_pressure = Column(String(100), comment="反应压力")
    catalyst = Column(String(255), comment="催化剂")
    conversion_rate = Column(String(100), comment="转化率")
    selectivity = Column(String(100), comment="选择性")

    # 经济性参数
    capex = Column(String(100), comment="资本支出(CAPEX)")
    opex = Column(String(100), comment="运营支出(OPEX)")
    product_price = Column(String(100), comment="产品价格")
    break_even = Column(String(100), comment="盈亏平衡点")
    payback_period = Column(String(100), comment="投资回收期")

    # 环境效益
    co2_consumed = Column(String(100), comment="CO2消耗量")
    co2_emitted = Column(String(100), comment="CO2排放量")
    net_reduction = Column(String(100), comment="净减排量")
    carbon_footprint = Column(String(100), comment="碳足迹")

    # 效果场景 (新增)
    application_effect = Column(Text, comment="技术实施效果")
    service_provided = Column(Text, comment="提供的服务类型")
    target_industry = Column(String(500), comment="适用行业/领域")
    application_scenario = Column(Text, comment="应用场景描述")

    # 技术现状 (新增)
    research_status = Column(Text, comment="最新研究现状")
    engineering_status = Column(Text, comment="工程化现状")
    demonstration_projects = Column(Text, comment="示范项目信息")
    commercialization_level = Column(String(100), comment="商业化程度")

    # 技术趋势 (新增)
    policy_orientation = Column(Text, comment="政策导向")
    development_trend = Column(Text, comment="发展趋势预测")
    technology_roadmap = Column(Text, comment="技术路线演进")

    # 关键问题 (新增)
    technical_challenges = Column(Text, comment="关键科技难题")
    engineering_bottlenecks = Column(Text, comment="工程瓶颈")
    policy_barriers = Column(Text, comment="政策障碍")
    market_mechanism_issues = Column(Text, comment="市场机制问题")
    resource_allocation_challenges = Column(Text, comment="资源配置挑战")

    # 文献信息
    source_title = Column(String(500), comment="文献标题")
    source_authors = Column(Text, comment="作者列表")
    source_year = Column(Integer, comment="发表年份")
    source_journal = Column(String(255), comment="期刊名称")
    source_doi = Column(String(255), comment="DOI")
    source_file = Column(String(255), comment="源文件名")

    # 元数据
    raw_extraction = Column(JSON, comment="原始提取数据(JSON)")
    confidence_score = Column(Float, comment="置信度分数(0-1)")
    verified = Column(Boolean, default=False, comment="是否已验证")
    notes = Column(Text, comment="备注")
    extraction_date = Column(DateTime, default=datetime.utcnow, comment="提取日期")

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="更新时间"
    )

    def __repr__(self):
        return f"<Technology(id={self.id}, name='{self.name}', category='{self.category}')>"

    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "subcategory": self.subcategory,
            "description": self.description,
            # 技术原理
            "chemical_equation": self.chemical_equation,
            "reaction_mechanism": self.reaction_mechanism,
            "principle_description": self.principle_description,
            # 技术参数
            "trl": self.trl,
            "reaction_temperature": self.reaction_temperature,
            "reaction_pressure": self.reaction_pressure,
            "catalyst": self.catalyst,
            "conversion_rate": self.conversion_rate,
            "selectivity": self.selectivity,
            # 经济性
            "capex": self.capex,
            "opex": self.opex,
            "product_price": self.product_price,
            "break_even": self.break_even,
            "payback_period": self.payback_period,
            # 环境效益
            "co2_consumed": self.co2_consumed,
            "co2_emitted": self.co2_emitted,
            "net_reduction": self.net_reduction,
            "carbon_footprint": self.carbon_footprint,
            # 效果场景
            "application_effect": self.application_effect,
            "service_provided": self.service_provided,
            "target_industry": self.target_industry,
            "application_scenario": self.application_scenario,
            # 技术现状
            "research_status": self.research_status,
            "engineering_status": self.engineering_status,
            "demonstration_projects": self.demonstration_projects,
            "commercialization_level": self.commercialization_level,
            # 技术趋势
            "policy_orientation": self.policy_orientation,
            "development_trend": self.development_trend,
            "technology_roadmap": self.technology_roadmap,
            # 关键问题
            "technical_challenges": self.technical_challenges,
            "engineering_bottlenecks": self.engineering_bottlenecks,
            "policy_barriers": self.policy_barriers,
            "market_mechanism_issues": self.market_mechanism_issues,
            "resource_allocation_challenges": self.resource_allocation_challenges,
            # 文献信息
            "source_title": self.source_title,
            "source_authors": self.source_authors,
            "source_year": self.source_year,
            "source_journal": self.source_journal,
            "source_doi": self.source_doi,
            "source_file": self.source_file,
            # 元数据
            "raw_extraction": self.raw_extraction,
            "confidence_score": self.confidence_score,
            "verified": self.verified,
            "notes": self.notes,
            "extraction_date": self.extraction_date.isoformat() if self.extraction_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
