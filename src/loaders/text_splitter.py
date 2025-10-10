"""
文本分割器模块
使用LangChain的RecursiveCharacterTextSplitter实现智能文本分块
"""
from typing import List

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from loguru import logger

from ..config import settings


class CO2TextSplitter:
    """CO2文献文本分割器"""

    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None,
        separators: List[str] = None
    ):
        """
        初始化文本分割器

        Args:
            chunk_size: 分块大小，默认使用配置值
            chunk_overlap: 重叠大小，默认使用配置值
            separators: 分隔符列表，默认使用学术论文优化的分隔符
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap

        # 学术论文优化的分隔符
        if separators is None:
            separators = [
                "\n\n\n",  # 多个空行（章节分隔）
                "\n\n",    # 双空行（段落分隔）
                "\n",      # 单空行（句子分隔）
                ". ",      # 句号（句子边界）
                ", ",      # 逗号（子句边界）
                " ",       # 空格（词边界）
                "",        # 字符
            ]

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=separators,
            length_function=len,
            is_separator_regex=False,
        )

        logger.info(
            f"初始化文本分割器: chunk_size={self.chunk_size}, "
            f"chunk_overlap={self.chunk_overlap}"
        )

    def split_text(self, text: str) -> List[str]:
        """
        分割纯文本

        Args:
            text: 待分割的文本

        Returns:
            分割后的文本块列表
        """
        try:
            chunks = self.splitter.split_text(text)
            logger.info(f"文本分割完成: {len(chunks)}个块")
            return chunks
        except Exception as e:
            logger.error(f"文本分割失败: {e}")
            raise

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        分割Document对象列表

        Args:
            documents: Document对象列表

        Returns:
            分割后的Document列表
        """
        try:
            split_docs = self.splitter.split_documents(documents)

            # 添加chunk索引
            for i, doc in enumerate(split_docs):
                doc.metadata["chunk_index"] = i
                doc.metadata["total_chunks"] = len(split_docs)

            logger.info(
                f"文档分割完成: {len(documents)}个文档 -> {len(split_docs)}个块"
            )
            return split_docs

        except Exception as e:
            logger.error(f"文档分割失败: {e}")
            raise

    def create_chunks_from_pdf(
        self,
        pdf_text: str,
        metadata: dict = None
    ) -> List[Document]:
        """
        从PDF文本创建分块的Document对象

        Args:
            pdf_text: PDF提取的文本
            metadata: 可选的元数据字典

        Returns:
            Document对象列表
        """
        try:
            # 分割文本
            chunks = self.split_text(pdf_text)

            # 创建Document对象
            documents = []
            for i, chunk in enumerate(chunks):
                doc_metadata = metadata.copy() if metadata else {}
                doc_metadata.update({
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                })

                doc = Document(
                    page_content=chunk,
                    metadata=doc_metadata
                )
                documents.append(doc)

            logger.info(f"创建{len(documents)}个文档块")
            return documents

        except Exception as e:
            logger.error(f"创建文档块失败: {e}")
            raise


def split_pdf_text(
    text: str,
    chunk_size: int = None,
    chunk_overlap: int = None
) -> List[str]:
    """
    便捷函数：分割PDF文本

    Args:
        text: PDF文本
        chunk_size: 分块大小
        chunk_overlap: 重叠大小

    Returns:
        文本块列表
    """
    splitter = CO2TextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    return splitter.split_text(text)
