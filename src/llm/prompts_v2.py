"""
LLM Prompt模板模块 V2 - 修复版
移除所有无效的分隔符字段，确保生成合法JSON
"""

# 系统Prompt
COMPREHENSIVE_SYSTEM_PROMPT = """你是一个专业的CO2化学转化技术综合评估专家。
你的任务是从学术文献中提取CO2转化技术的全面信息。

请严格按照JSON格式输出，不要添加任何注释、分隔符或解释性文字。
所有字段名必须是有效的JSON键名，不能包含特殊符号如"====="。
"""

# 综合评估提取Prompt
COMPREHENSIVE_EXTRACTION_PROMPT = """请从以下文献中提取CO2化学转化技术的综合评估信息。

文献内容:
{text}

请按照以下JSON格式输出（字段值为null表示文献中未提及）：

{{
  "technologies": [
    {{
      "name": "技术名称",
      "category": "技术大类",
      "subcategory": "技术子类",
      "description": "技术整体描述",
      "chemical_equation": "化学反应方程式",
      "reaction_mechanism": "反应机理描述",
      "principle_description": "技术原理简述",
      "trl": 5,
      "reaction_temperature": "反应温度",
      "reaction_pressure": "反应压力",
      "catalyst": "催化剂名称",
      "conversion_rate": "CO2转化率",
      "selectivity": "产物选择性",
      "capex": "资本支出",
      "opex": "运营支出",
      "product_price": "产品价格",
      "break_even": "盈亏平衡点",
      "payback_period": "投资回收期",
      "co2_consumed": "CO2消耗量",
      "co2_emitted": "CO2排放量",
      "net_reduction": "净减排量",
      "carbon_footprint": "碳足迹",
      "application_effect": "技术实施效果",
      "service_provided": "提供的服务类型",
      "target_industry": "适用行业",
      "application_scenario": "应用场景",
      "research_status": "最新研究现状",
      "engineering_status": "工程化现状",
      "demonstration_projects": "示范项目",
      "commercialization_level": "商业化程度",
      "policy_orientation": "政策导向",
      "development_trend": "发展趋势",
      "technology_roadmap": "技术路线",
      "technical_challenges": "关键科技难题",
      "engineering_bottlenecks": "工程瓶颈",
      "policy_barriers": "政策障碍",
      "market_mechanism_issues": "市场机制问题",
      "resource_allocation_challenges": "资源配置挑战",
      "source_title": "文献标题",
      "source_authors": "作者列表",
      "source_year": 2024,
      "source_journal": "期刊名称",
      "source_doi": "DOI号"
    }}
  ]
}}

重要规则：
1. 必须输出严格的JSON格式，不要添加注释或分隔符
2. 技术名称(name)是必填项
3. trl和source_year必须是整数
4. 如果某字段文献中未提到，填null
5. 不要添加```json```标记
6. 确保JSON可被Python json.loads()解析

直接输出JSON：
"""

# 简化版Prompt
SIMPLE_COMPREHENSIVE_PROMPT = """从以下文本提取CO2转化技术信息：

{text}

JSON格式：
{{
  "technologies": [
    {{
      "name": "技术名称",
      "category": "技术分类",
      "chemical_equation": "化学反应方程式",
      "principle_description": "原理描述",
      "application_scenario": "应用场景",
      "research_status": "研究现状",
      "technical_challenges": "关键挑战",
      "source_title": "文献标题"
    }}
  ]
}}

只输出JSON，不要添加其他内容。
"""


def format_extraction_prompt(text: str, comprehensive: bool = True) -> str:
    """格式化提取Prompt"""
    if comprehensive:
        return COMPREHENSIVE_EXTRACTION_PROMPT.format(text=text)
    else:
        return SIMPLE_COMPREHENSIVE_PROMPT.format(text=text)


def get_system_prompt(comprehensive: bool = True) -> str:
    """获取系统Prompt"""
    if comprehensive:
        return COMPREHENSIVE_SYSTEM_PROMPT
    else:
        return "你是一个CO2技术信息提取助手，请按JSON格式输出提取结果。"
