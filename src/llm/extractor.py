"""
信息提取器模块
整合PDF加载、文本分割和LLM提取
"""
import json
from pathlib import Path
from typing import List, Dict, Optional

from loguru import logger

from .service import get_llm_service
from .prompts_v2 import format_extraction_prompt, get_system_prompt
from ..loaders.pdf_loader import CO2PDFLoader
from ..loaders.text_splitter import CO2TextSplitter


class TechnologyExtractor:
    """技术信息提取器"""

    def __init__(self):
        """初始化提取器"""
        self.llm_service = get_llm_service()
        self.text_splitter = CO2TextSplitter()
        logger.info("技术信息提取器初始化完成")

    def extract_from_pdf(
        self,
        pdf_path: str,
        comprehensive: bool = True
    ) -> List[Dict]:
        """
        从PDF文件提取技术信息

        Args:
            pdf_path: PDF文件路径
            comprehensive: 是否使用综合评估模式（默认True）

        Returns:
            提取的技术信息列表
        """
        try:
            # 1. 加载PDF
            logger.info(f"开始处理PDF: {pdf_path}")
            pdf_loader = CO2PDFLoader(pdf_path)
            pdf_text = pdf_loader.load_and_merge()
            pdf_metadata = pdf_loader.get_metadata()

            # 2. 文本分块
            logger.info("分割文本")
            chunks = self.text_splitter.split_text(pdf_text)

            # 如果文本较短，直接处理整个文本
            if len(chunks) <= 2:
                logger.info("文本较短，直接处理")
                technologies = self._extract_from_text(
                    pdf_text,
                    pdf_metadata,
                    comprehensive
                )
            else:
                # 处理多个块并合并结果
                logger.info(f"处理{len(chunks)}个文本块")
                technologies = self._extract_from_chunks(
                    chunks,
                    pdf_metadata,
                    comprehensive
                )

            logger.info(f"提取完成: 共找到{len(technologies)}个技术")
            return technologies

        except Exception as e:
            logger.error(f"PDF提取失败: {e}")
            raise

    def _extract_from_text(
        self,
        text: str,
        metadata: Dict,
        comprehensive: bool = True
    ) -> List[Dict]:
        """
        从单个文本块提取技术信息

        Args:
            text: 文本内容
            metadata: 元数据
            comprehensive: 是否使用综合评估模式

        Returns:
            技术信息列表
        """
        try:
            # 构建Prompt
            user_prompt = format_extraction_prompt(text, comprehensive)
            system_prompt = get_system_prompt(comprehensive)

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            # 调用LLM
            logger.info("调用LLM提取信息")
            response = self.llm_service.generate_with_chat_format(messages)

            # 解析JSON
            result = self._parse_extraction_result(response)

            if result and "technologies" in result:
                technologies = result["technologies"]

                # 添加元数据和源文件信息
                for tech in technologies:
                    tech["source_file"] = metadata["filename"]
                    # 不保存raw_extraction避免循环引用，改为保存为JSON字符串
                    # tech["raw_extraction"] = result  # 会导致循环引用
                    # 改为只保存技术名称列表作为简化的raw_extraction
                    tech["raw_extraction"] = None  # 暂时不保存原始数据

                return technologies
            else:
                logger.warning("未能提取到有效技术信息")
                return []

        except Exception as e:
            logger.error(f"文本提取失败: {e}")
            return []

    def _extract_from_chunks(
        self,
        chunks: List[str],
        metadata: Dict,
        comprehensive: bool = True
    ) -> List[Dict]:
        """
        从多个文本块提取并合并技术信息

        Args:
            chunks: 文本块列表
            metadata: 元数据
            comprehensive: 是否使用综合评估模式

        Returns:
            合并后的技术信息列表
        """
        all_technologies = []

        for i, chunk in enumerate(chunks):
            logger.info(f"处理块 {i+1}/{len(chunks)}")

            technologies = self._extract_from_text(chunk, metadata, comprehensive)
            all_technologies.extend(technologies)

        # 合并重复的技术（根据技术名称）
        merged_technologies = self._merge_duplicate_technologies(all_technologies)

        logger.info(
            f"合并完成: {len(all_technologies)} -> {len(merged_technologies)}"
        )
        return merged_technologies

    def _merge_duplicate_technologies(
        self,
        technologies: List[Dict]
    ) -> List[Dict]:
        """
        合并重复的技术信息

        Args:
            technologies: 技术信息列表

        Returns:
            合并后的技术信息列表
        """
        if not technologies:
            return []

        # 使用技术名称作为键
        tech_dict = {}

        for tech in technologies:
            name = tech.get("name", "").strip()
            if not name:
                continue

            if name in tech_dict:
                # 合并信息（保留非空值）
                existing = tech_dict[name]
                for key, value in tech.items():
                    if value and not existing.get(key):
                        existing[key] = value
            else:
                tech_dict[name] = tech

        return list(tech_dict.values())

    def _parse_extraction_result(self, response: str) -> Optional[Dict]:
        """
        解析LLM提取结果

        Args:
            response: LLM响应

        Returns:
            解析后的JSON对象
        """
        try:
            # 使用LLM服务的JSON提取方法
            result = self.llm_service.extract_json_from_response(response)

            if result:
                logger.info("JSON解析成功")
                return result
            else:
                logger.warning("JSON解析失败，尝试其他方法")

                # 尝试清理响应
                cleaned = response.strip()

                # 移除markdown标记
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.startswith("```"):
                    cleaned = cleaned[3:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]

                cleaned = cleaned.strip()

                # 再次尝试解析
                return json.loads(cleaned)

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
            logger.debug(f"响应内容: {response[:500]}")
            return None
        except Exception as e:
            logger.error(f"解析失败: {e}")
            return None


def extract_technologies_from_pdf(pdf_path: str) -> List[Dict]:
    """
    便捷函数：从PDF提取技术信息

    Args:
        pdf_path: PDF文件路径

    Returns:
        技术信息列表
    """
    extractor = TechnologyExtractor()
    return extractor.extract_from_pdf(pdf_path)
