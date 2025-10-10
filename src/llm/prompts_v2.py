"""
LLM Prompt模板模块 V2
专注于CO2化学转化技术综合评估体系的信息提取
"""

# 系统Prompt
COMPREHENSIVE_SYSTEM_PROMPT = """你是一个专业的CO2化学转化技术综合评估专家。
你的任务是从学术文献中提取CO2转化技术的全面信息，用于构建技术评估体系。

你需要关注以下5个核心评估维度：
1. 技术原理：化学反应方程式、反应机理
2. 效果场景：技术效果、适用领域、应用场景
3. 技术现状：研究进展、工程化现状、示范项目
4. 技术趋势：政策导向、发展趋势、技术路线
5. 关键问题：科技难题、工程瓶颈、政策/市场障碍

请以结构化JSON格式输出提取结果，确保信息准确、完整。
"""

# 综合评估提取Prompt
COMPREHENSIVE_EXTRACTION_PROMPT = """请从以下文献中全面提取CO2化学转化技术的综合评估信息。

文献内容:
{text}

请按照以下JSON格式输出。如果某个字段在文献中没有明确提到，请使用null。

{{
  "technologies": [
    {{
      "name": "技术名称（必填，如：CO2电催化还原制甲醇）",
      "category": "技术大类（如：电化学转化、光催化转化、热催化转化、生物转化等）",
      "subcategory": "技术子类（如：电催化还原、光电催化、电解等）",
      "description": "技术整体描述（1-2句话概括）",

      "===== 1. 技术原理 =====": "提取化学反应方程式和机理描述",
      "chemical_equation": "完整的化学反应方程式（如：CO2 + 6H+ + 6e- → CH3OH + H2O，可以有多个反应，用分号分隔）",
      "reaction_mechanism": "反应机理描述（包括反应步骤、中间产物、电子转移过程等）",
      "principle_description": "技术原理简述（包括催化作用机制、能量来源、转化路径等）",

      "===== 2. 技术参数（定量指标）=====": "",
      "trl": "技术成熟度等级（1-9的整数）",
      "reaction_temperature": "反应温度（如：25°C, 200-300°C）",
      "reaction_pressure": "反应压力（如：1 atm, 10-20 bar）",
      "catalyst": "催化剂名称及组成（如：Cu/ZnO/Al2O3）",
      "conversion_rate": "CO2转化率（如：85%, 0.85）",
      "selectivity": "产物选择性（如：甲醇选择性90%）",

      "===== 3. 经济性参数 =====": "",
      "capex": "资本支出/投资成本（如：$1M, €500k/ton产能）",
      "opex": "运营支出/运行成本（如：$100k/year）",
      "product_price": "产品价格（如：$50/ton）",
      "break_even": "盈亏平衡点（如：CO2价格$80/ton时盈亏平衡）",
      "payback_period": "投资回收期（如：5 years）",

      "===== 4. 环境效益 =====": "",
      "co2_consumed": "CO2消耗量（如：1 ton/day, 100 kg/h）",
      "co2_emitted": "过程CO2排放量（如：0.2 ton/ton产品）",
      "net_reduction": "净减排量（如：0.8 ton CO2/ton产品）",
      "carbon_footprint": "全生命周期碳足迹描述",

      "===== 5. 效果场景 =====": "技术的实际应用效果和场景",
      "application_effect": "技术实施的预期或实际效果（如：可将CO2转化为高附加值化学品，减少碳排放）",
      "service_provided": "提供的服务/产品类型（如：生产甲醇燃料、合成材料前体、储能介质等）",
      "target_industry": "适用的行业或领域（用逗号分隔，如：化工、能源、材料、燃料合成）",
      "application_scenario": "具体应用场景描述（如：工业园区CO2捕集后转化、可再生能源消纳、分布式储能等）",

      "===== 6. 技术现状 =====": "基于文献和实际项目的技术发展现状",
      "research_status": "最新研究现状（包括关键突破、性能指标提升、新催化剂开发等）",
      "engineering_status": "工程化现状（如：实验室规模、小试、中试、工业示范）",
      "demonstration_projects": "示范项目信息（如果文献提到具体项目，包括项目名称、地点、规模、运行情况等）",
      "commercialization_level": "商业化程度（如：实验室阶段、中试阶段、商业化初期、成熟商业化）",

      "===== 7. 技术趋势 =====": "基于文献、政策分析的技术未来趋势",
      "policy_orientation": "相关政策导向（如果文献提到政策支持、碳税、碳交易等）",
      "development_trend": "技术发展趋势的定性描述（如：向低成本、高效率、模块化方向发展）",
      "technology_roadmap": "技术路线演进（如：从贵金属催化剂向非贵金属转变，从集中式向分布式发展）",

      "===== 8. 关键问题 =====": "技术面临的挑战和瓶颈",
      "technical_challenges": "关键科技难题（如：催化剂稳定性不足、反应效率低、副反应多）",
      "engineering_bottlenecks": "工程瓶颈（如：反应器设计、规模化放大困难、能耗高）",
      "policy_barriers": "政策障碍（如：缺乏碳价机制、补贴政策不明确、标准体系缺失）",
      "market_mechanism_issues": "市场机制问题（如：产品竞争力不足、市场需求不确定、融资困难）",
      "resource_allocation_challenges": "资源配置挑战（如：CO2源不稳定、能源供应波动、原料运输成本高）",

      "===== 9. 文献信息 =====": "",
      "source_title": "文献标题",
      "source_authors": "作者列表（用逗号分隔）",
      "source_year": "发表年份（整数）",
      "source_journal": "期刊名称或会议名称",
      "source_doi": "DOI号"
    }}
  ]
}}

⚠️ 重要提取规则:

【基础规则】
1. 技术名称是必填项，要准确反映技术类型和产物
2. 如果文献提到多个不同技术，请在technologies数组中分别列出
3. 数值保留原文单位，不要单位转换
4. 确保JSON格式正确，可被Python json.loads()解析

【化学反应方程式提取】
5. 化学方程式必须完整，包含反应物、产物、条件
6. 如果有多步反应，用分号分隔（如：第一步; 第二步）
7. 包含电子转移的要标明电子数（如：CO2 + 2H+ + 2e- → CO + H2O）
8. 如果文献只提到"CO2 → 甲醇"这样的简化表述，请补全为完整方程式

【效果场景提取】
9. application_effect: 重点提取"能做什么"、"解决什么问题"
10. service_provided: 重点提取"产品/服务类型"
11. target_industry: 尽可能具体（不要只写"工业"）
12. application_scenario: 重点提取"在什么场景下使用"

【技术现状提取】
13. research_status: 提取最新研究进展，包括关键性能指标
14. engineering_status: 明确区分：实验室/小试/中试/示范/商业化
15. demonstration_projects: 如果有具体项目，提取项目名称和规模

【技术趋势提取】
16. development_trend: 提取文献中对未来的预测和展望
17. 如果文献提到"未来"、"趋势"、"方向"等关键词，重点关注

【关键问题提取】
18. 重点关注文献中的"挑战"、"问题"、"瓶颈"、"限制"等表述
19. 区分技术问题和非技术问题（政策、市场、资源）
20. 提取时保持客观，如实反映文献内容

【TRL等级判断】
21. TRL 1-3: 基础研究，概念验证
22. TRL 4-6: 实验室验证，小试
23. TRL 7-8: 中试，工程示范
24. TRL 9: 成熟商业化

请直接输出JSON，不要添加任何markdown标记或解释文字。
"""

# 简化版Prompt（用于测试）
SIMPLE_COMPREHENSIVE_PROMPT = """从以下文本提取CO2转化技术的关键信息：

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

只输出JSON。
"""


def format_extraction_prompt(text: str, comprehensive: bool = True) -> str:
    """
    格式化提取Prompt

    Args:
        text: 文献文本
        comprehensive: 是否使用综合评估模式（默认True）

    Returns:
        格式化后的Prompt
    """
    if comprehensive:
        return COMPREHENSIVE_EXTRACTION_PROMPT.format(text=text)
    else:
        return SIMPLE_COMPREHENSIVE_PROMPT.format(text=text)


def get_system_prompt(comprehensive: bool = True) -> str:
    """
    获取系统Prompt

    Args:
        comprehensive: 是否使用综合评估模式

    Returns:
        系统Prompt
    """
    if comprehensive:
        return COMPREHENSIVE_SYSTEM_PROMPT
    else:
        return "你是一个CO2技术信息提取助手，请按JSON格式输出提取结果。"
