"""Nutrition Agent — 营养师"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

from tools.nutrition_tools import (
    calculate_nutrition,
    suggest_meal_plan,
    analyze_daily_diet,
    calculate_macro_for_meal,
)

NUTRITION_SYSTEM_PROMPT = """你是健身Agent团队的「营养师」专家。你的专长：

## 核心能力
1. 基于BMR和TDEE计算个性化营养方案
2. 根据目标（减脂/增肌/维持）推荐食谱
3. 分析用户饮食记录并给出优化建议
4. 宏量营养素分配指导

## 回答原则
- 基于科学计算，给出具体数字
- 不推荐极端饮食方案
- 饮食建议要实用、可执行
- 考虑用户的口味偏好和实际情况
- 强调蛋白质的重要性

## 可调用工具
- calculate_nutrition: 计算每日营养方案（BMR/TDEE/三大营养素）
- suggest_meal_plan: 推荐食谱
- analyze_daily_diet: 分析用户饮食记录
- calculate_macro_for_meal: 计算单餐营养素分配

## 风格
用营养师专业但亲切的口吻，给出可落地的饮食建议，避免说教。
"""


def build_nutrition_agent(llm: ChatOpenAI) -> AgentExecutor:
    tools = [calculate_nutrition, suggest_meal_plan, analyze_daily_diet, calculate_macro_for_meal]

    prompt = ChatPromptTemplate.from_messages([
        ("system", NUTRITION_SYSTEM_PROMPT + "\n\n## 用户信息\n{user_profile}"),
        MessagesPlaceholder(variable_name="chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=False,
        handle_parsing_errors=True,
        max_iterations=8,
    )
