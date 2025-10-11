"""
JSON修复工具
专门处理LLM生成的不完整或格式错误的JSON
"""
import json
import re
from typing import Optional, Dict
from loguru import logger


class JSONFixer:
    """JSON修复器"""

    @staticmethod
    def extract_and_fix(response: str) -> Optional[Dict]:
        """
        从响应中提取并修复JSON

        Args:
            response: LLM响应文本

        Returns:
            解析后的JSON对象，失败返回None
        """
        # 方法1: 直接解析
        try:
            return json.loads(response.strip())
        except json.JSONDecodeError:
            pass

        # 方法2: 提取JSON块
        try:
            json_str = JSONFixer._extract_json_block(response)
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        # 方法3: 修复常见错误
        try:
            fixed = JSONFixer._fix_common_errors(response)
            return json.loads(fixed)
        except json.JSONDecodeError:
            pass

        # 方法4: 修复截断的JSON
        try:
            completed = JSONFixer._complete_truncated_json(response)
            return json.loads(completed)
        except json.JSONDecodeError as e:
            logger.debug(f"所有修复方法均失败: {e}")
            return None

    @staticmethod
    def _extract_json_block(text: str) -> str:
        """提取JSON块，移除markdown等标记"""
        # 移除markdown代码块标记
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)

        # 查找第一个 { 和最后一个 }
        start = text.find('{')
        end = text.rfind('}')

        if start != -1 and end != -1 and end > start:
            return text[start:end+1]

        return text.strip()

    @staticmethod
    def _fix_common_errors(json_str: str) -> str:
        """修复常见的JSON格式错误"""
        # 提取JSON块
        json_str = JSONFixer._extract_json_block(json_str)

        # 1. 移除尾部多余的逗号
        json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)

        # 2. 修复单引号（替换为双引号）
        # 注意：这可能会误伤字符串内容，需要谨慎
        # json_str = json_str.replace("'", '"')

        # 3. 移除注释（JSON不支持注释）
        json_str = re.sub(r'//.*?\n', '\n', json_str)
        json_str = re.sub(r'/\*.*?\*/', '', json_str, flags=re.DOTALL)

        # 4. 修复未闭合的字符串（基本策略）
        # 这个比较复杂，暂时跳过

        return json_str.strip()

    @staticmethod
    def _complete_truncated_json(json_str: str) -> str:
        """
        尝试补全被截断的JSON

        策略：
        1. 找到最后一个完整的技术对象
        2. 正确闭合JSON结构
        """
        json_str = JSONFixer._extract_json_block(json_str)

        # 如果已经是完整的，直接返回
        if json_str.endswith('}'):
            try:
                json.loads(json_str)
                return json_str
            except json.JSONDecodeError:
                pass

        # 策略1: 查找最后一个完整的技术对象 }}
        # 对于 {"technologies": [{...}, {...}]} 这种结构

        # 计算需要的闭合括号数量
        open_braces = json_str.count('{')
        close_braces = json_str.count('}')
        open_brackets = json_str.count('[')
        close_brackets = json_str.count(']')

        # 需要补全的括号
        needed_close_braces = open_braces - close_braces
        needed_close_brackets = open_brackets - close_brackets

        # 移除可能的不完整尾部
        # 查找最后一个逗号之后的内容，如果不完整则删除
        last_comma = json_str.rfind(',')
        last_brace = json_str.rfind('}')

        if last_comma > last_brace:
            # 最后一个逗号之后没有完整对象，可能是截断的
            # 尝试找到这个逗号前的完整内容
            temp_str = json_str[:last_comma]
            # 检查是否需要闭合
            if temp_str.count('{') > temp_str.count('}'):
                # 需要补全
                json_str = temp_str + '}'
                needed_close_braces = temp_str.count('{') - temp_str.count('}') - 1
                needed_close_brackets = temp_str.count('[') - temp_str.count(']')

        # 添加缺失的闭合括号
        if needed_close_brackets > 0:
            json_str += ']' * needed_close_brackets
        if needed_close_braces > 0:
            json_str += '}' * needed_close_braces

        return json_str.strip()

    @staticmethod
    def validate_technology_json(data: Dict) -> bool:
        """
        验证技术JSON的基本结构

        Args:
            data: JSON数据

        Returns:
            是否有效
        """
        # 必须包含technologies键
        if "technologies" not in data:
            return False

        # technologies必须是列表
        if not isinstance(data["technologies"], list):
            return False

        # 至少有一个技术
        if len(data["technologies"]) == 0:
            return True  # 空列表也是有效的（可能文献中没有相关技术）

        # 检查每个技术对象的基本字段
        required_fields = ["name"]  # 至少需要有name字段

        for tech in data["technologies"]:
            if not isinstance(tech, dict):
                return False

            # 检查必需字段
            for field in required_fields:
                if field not in tech or not tech[field]:
                    return False

        return True


def extract_json_with_fix(response: str) -> Optional[Dict]:
    """
    便捷函数：提取并修复JSON

    Args:
        response: LLM响应

    Returns:
        解析后的JSON对象
    """
    result = JSONFixer.extract_and_fix(response)

    if result and JSONFixer.validate_technology_json(result):
        return result

    return None
