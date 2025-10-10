"""
LLM Prompt模板模块
定义技术信息提取的Prompt模板
"""

# 技术信息提取的系统Prompt
EXTRACTION_SYSTEM_PROMPT = """你是一个专业的CO2化学转化技术信息提取助手。
你的任务是从学术文献中提取CO2转化技术的关键参数和信息。

请严格按照JSON格式输出，不要添加任何解释性文字。
"""

# 技术信息提取的用户Prompt模板
EXTRACTION_USER_PROMPT = """请从以下文献中提取CO2转化技术的详细信息。

文献内容:
{text}

请提取以下信息，并以JSON格式输出。如果某个字段在文献中没有明确提到，请使用null或空字符串。

输出格式要求:
{{
  "technologies": [
    {{
      "name": "技术名称（必填）",
      "category": "技术分类（如：电化学、光催化、热催化等）",
      "subcategory": "技术子分类",
      "description": "技术描述（简洁描述技术原理和特点）",

      "trl": "技术成熟度等级（1-9的整数）",
      "reaction_temperature": "反应温度（包含单位，如：25°C, 200-300°C）",
      "reaction_pressure": "反应压力（包含单位，如：1 atm, 10-20 bar）",
      "catalyst": "催化剂名称",
      "conversion_rate": "转化率（包含单位，如：85%, 0.85）",
      "selectivity": "选择性（包含单位，如：90%）",

      "capex": "资本支出（包含单位，如：$1M, €500k/ton）",
      "opex": "运营支出（包含单位，如：$100k/year）",
      "product_price": "产品价格（包含单位，如：$50/ton）",
      "break_even": "盈亏平衡点（包含描述）",
      "payback_period": "投资回收期（包含单位，如：5 years）",

      "co2_consumed": "CO2消耗量（包含单位，如：1 ton/day, 100 kg/h）",
      "co2_emitted": "CO2排放量（包含单位）",
      "net_reduction": "净减排量（包含单位）",
      "carbon_footprint": "碳足迹（包含描述）",

      "source_title": "文献标题",
      "source_authors": "作者列表（用逗号分隔）",
      "source_year": "发表年份（整数）",
      "source_journal": "期刊名称",
      "source_doi": "DOI号"
    }}
  ]
}}

提取规则:
1. 技术名称（name）是必填项，其他字段如果文献中没有明确提到则填null
2. 数值请保留原文单位，不要进行单位转换
3. 如果文献中提到多个技术，请在technologies数组中列出所有技术
4. TRL等级判断标准：
   - TRL 1-3: 基础研究阶段
   - TRL 4-6: 实验室验证和小试阶段
   - TRL 7-8: 中试和示范阶段
   - TRL 9: 商业化应用
5. 温度、压力等参数如果是范围，请保留范围格式（如：200-300°C）
6. 经济性数据请包含货币单位和时间单位
7. 确保输出是合法的JSON格式，可以被Python的json.loads()解析
8. 不要输出任何JSON之外的文字

请直接输出JSON，不要添加任何解释。
"""

# 简化版提取Prompt（用于快速测试）
SIMPLE_EXTRACTION_PROMPT = """从以下文本中提取CO2转化技术信息，以JSON格式输出：

{text}

JSON格式：
{{
  "technologies": [
    {{
      "name": "技术名称",
      "category": "技术分类",
      "description": "简要描述",
      "reaction_temperature": "温度",
      "catalyst": "催化剂",
      "source_title": "文献标题"
    }}
  ]
}}

只输出JSON，不要添加其他文字。
"""


def format_extraction_prompt(text: str, simple: bool = False) -> str:
    """
    格式化提取Prompt

    Args:
        text: 文献文本
        simple: 是否使用简化版Prompt

    Returns:
        格式化后的Prompt
    """
    if simple:
        return SIMPLE_EXTRACTION_PROMPT.format(text=text)
    else:
        return EXTRACTION_USER_PROMPT.format(text=text)


def get_system_prompt() -> str:
    """获取系统Prompt"""
    return EXTRACTION_SYSTEM_PROMPT
