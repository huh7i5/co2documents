"""
数据库操作模块
提供数据库CRUD操作和数据导出功能
"""
from contextlib import contextmanager
from typing import List, Dict, Optional
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, Session
from loguru import logger

from .models import Base, Technology
from ..config import settings


# 创建数据库引擎
engine = create_engine(settings.database_url, echo=False)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """初始化数据库，创建所有表"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("数据库初始化成功")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise


@contextmanager
def get_db() -> Session:
    """
    获取数据库会话的上下文管理器

    使用示例:
        with get_db() as db:
            # 执行数据库操作
            pass
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"数据库操作失败: {e}")
        raise
    finally:
        db.close()


def save_technology(tech_data: Dict) -> Optional[Technology]:
    """
    保存技术信息到数据库

    Args:
        tech_data: 技术信息字典

    Returns:
        保存的Technology对象，失败返回None
    """
    try:
        with get_db() as db:
            tech = Technology(**tech_data)
            db.add(tech)
            db.flush()
            db.refresh(tech)
            logger.info(f"保存技术信息成功: {tech.name} (ID: {tech.id})")
            return tech
    except Exception as e:
        logger.error(f"保存技术信息失败: {e}")
        return None


def get_all_technologies(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None
) -> List[Technology]:
    """
    获取所有技术列表

    Args:
        skip: 跳过的记录数
        limit: 返回的最大记录数
        category: 可选的分类过滤

    Returns:
        Technology对象列表
    """
    try:
        with get_db() as db:
            query = db.query(Technology)

            if category:
                query = query.filter(Technology.category == category)

            technologies = query.order_by(
                Technology.created_at.desc()
            ).offset(skip).limit(limit).all()

            return technologies
    except Exception as e:
        logger.error(f"获取技术列表失败: {e}")
        return []


def get_technology_by_id(tech_id: int) -> Optional[Technology]:
    """
    根据ID获取技术信息

    Args:
        tech_id: 技术ID

    Returns:
        Technology对象，不存在返回None
    """
    try:
        with get_db() as db:
            tech = db.query(Technology).filter(Technology.id == tech_id).first()
            return tech
    except Exception as e:
        logger.error(f"获取技术信息失败: {e}")
        return None


def delete_technology(tech_id: int) -> bool:
    """
    删除技术信息

    Args:
        tech_id: 技术ID

    Returns:
        是否删除成功
    """
    try:
        with get_db() as db:
            tech = db.query(Technology).filter(Technology.id == tech_id).first()
            if tech:
                db.delete(tech)
                logger.info(f"删除技术信息成功: {tech.name} (ID: {tech_id})")
                return True
            return False
    except Exception as e:
        logger.error(f"删除技术信息失败: {e}")
        return False


def export_to_excel(output_path: str = None) -> str:
    """
    导出所有技术信息到Excel文件

    Args:
        output_path: 输出文件路径，不指定则使用默认路径

    Returns:
        导出文件的路径
    """
    try:
        # 获取所有技术数据
        technologies = get_all_technologies(limit=10000)

        if not technologies:
            logger.warning("没有数据可导出")
            return None

        # 转换为字典列表
        data = [tech.to_dict() for tech in technologies]

        # 创建DataFrame
        df = pd.DataFrame(data)

        # 设置列顺序
        columns_order = [
            "id", "name", "category", "subcategory", "description",
            "trl", "reaction_temperature", "reaction_pressure", "catalyst",
            "conversion_rate", "selectivity",
            "capex", "opex", "product_price", "break_even", "payback_period",
            "co2_consumed", "co2_emitted", "net_reduction", "carbon_footprint",
            "source_title", "source_authors", "source_year", "source_journal",
            "source_doi", "source_file",
            "confidence_score", "verified", "notes",
            "extraction_date", "created_at", "updated_at"
        ]

        # 只保留存在的列
        columns_order = [col for col in columns_order if col in df.columns]
        df = df[columns_order]

        # 确定输出路径
        if not output_path:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = Path(settings.output_dir) / f"co2_technologies_{timestamp}.xlsx"
        else:
            output_path = Path(output_path)

        # 确保输出目录存在
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # 导出到Excel
        df.to_excel(output_path, index=False, engine='openpyxl')

        logger.info(f"数据导出成功: {output_path} (共{len(technologies)}条记录)")
        return str(output_path)

    except Exception as e:
        logger.error(f"导出Excel失败: {e}")
        return None


def get_statistics() -> Dict:
    """
    获取统计信息

    Returns:
        统计信息字典
    """
    try:
        with get_db() as db:
            # 总技术数
            total_count = db.query(func.count(Technology.id)).scalar()

            # 分类分布
            category_dist = db.query(
                Technology.category,
                func.count(Technology.id)
            ).group_by(Technology.category).all()

            # 平均置信度
            avg_confidence = db.query(
                func.avg(Technology.confidence_score)
            ).scalar() or 0

            # 文献数量（唯一文件数）
            unique_sources = db.query(
                func.count(func.distinct(Technology.source_file))
            ).scalar()

            stats = {
                "total_technologies": total_count,
                "total_sources": unique_sources,
                "average_confidence": round(float(avg_confidence), 2),
                "category_distribution": {
                    cat: count for cat, count in category_dist if cat
                },
            }

            return stats

    except Exception as e:
        logger.error(f"获取统计信息失败: {e}")
        return {
            "total_technologies": 0,
            "total_sources": 0,
            "average_confidence": 0,
            "category_distribution": {},
        }
