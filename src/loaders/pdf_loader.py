"""
PDF加载器模块
基于LangChain的PyPDFLoader实现PDF文档加载
"""
from pathlib import Path
from typing import List, Optional

from langchain_community.document_loaders import PyPDFLoader
from langchain.schema import Document
from loguru import logger


class CO2PDFLoader:
    """CO2文献PDF加载器"""

    def __init__(self, file_path: str):
        """
        初始化PDF加载器

        Args:
            file_path: PDF文件路径
        """
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"PDF文件不存在: {file_path}")

        self.loader = PyPDFLoader(str(self.file_path))
        logger.info(f"初始化PDF加载器: {self.file_path.name}")

    def load(self) -> List[Document]:
        """
        加载PDF文档，返回Document列表（按页分割）

        Returns:
            Document对象列表，每个对象代表一页
        """
        try:
            documents = self.loader.load()

            # 添加自定义元数据
            for i, doc in enumerate(documents):
                doc.metadata.update({
                    "source_file": self.file_path.name,
                    "file_path": str(self.file_path),
                    "page_number": i + 1,
                    "total_pages": len(documents),
                })

            logger.info(f"成功加载PDF: {self.file_path.name} (共{len(documents)}页)")
            return documents

        except Exception as e:
            logger.error(f"加载PDF失败: {self.file_path.name} - {e}")
            raise

    def load_and_merge(self) -> str:
        """
        加载PDF并合并所有页面为单个文本

        Returns:
            合并后的文本内容
        """
        try:
            documents = self.load()
            merged_text = "\n\n".join([doc.page_content for doc in documents])

            logger.info(
                f"合并PDF文本: {self.file_path.name} "
                f"(共{len(merged_text)}字符)"
            )
            return merged_text

        except Exception as e:
            logger.error(f"合并PDF文本失败: {self.file_path.name} - {e}")
            raise

    def get_metadata(self) -> dict:
        """
        获取PDF文件的基本元数据

        Returns:
            元数据字典
        """
        return {
            "filename": self.file_path.name,
            "file_path": str(self.file_path),
            "file_size": self.file_path.stat().st_size,
        }


def load_pdf(file_path: str, merge: bool = False) -> Optional[List[Document] | str]:
    """
    便捷函数：加载PDF文件

    Args:
        file_path: PDF文件路径
        merge: 是否合并为单个文本

    Returns:
        Document列表或合并后的文本
    """
    try:
        loader = CO2PDFLoader(file_path)
        if merge:
            return loader.load_and_merge()
        else:
            return loader.load()
    except Exception as e:
        logger.error(f"加载PDF失败: {e}")
        return None
