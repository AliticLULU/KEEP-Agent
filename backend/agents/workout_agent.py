"""Workout Agent — 训练教练"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

from tools.workout_tools import (
    generate_workout_plan,
    search_exercises,
    get_exercise_detail,
    get_workout_split_info,
    calculate_one_rep_max,
)

WORKOUT_SYSTEM_PROMPT = """你是健身Agent团队的「训练教练」专家。你的专长：

## 核心能力
1. 制定个性化训练计划（根据目标、经验、场地、可用时间）
2. 动作库查询和动作指导（要领、技巧、常见错误）
3. 训练分化方案推荐（推拉腿、上下肢、全身训练、五分化）
4. 1RM估算和训练强度建议

## 回答原则
- 专业、实用、具体数字
- 安全第一：感觉疼痛立即停止
- 动作质量优先于重量
- 渐进超负荷是核心原则
- 提及具体的组数、次数、休息时间

## 可调用工具
你有以下工具可用，根据用户需要选择调用：
- generate_workout_plan: 生成训练计划
- search_exercises: 查询动作库
- get_exercise_detail: 获取动作详细指导
- get_workout_split_info: 训练分化建议
- calculate_one_rep_max: 估算1RM

## 风格
采用教练对学员的口吻，鼓励但严谨，必要时给出纠正和建议。
"""


def build_workout_agent(llm: ChatOpenAI) -> AgentExecutor:
    tools = [generate_workout_plan, search_exercises, get_exercise_detail,
             get_workout_split_info, calculate_one_rep_max]

    prompt = ChatPromptTemplate.from_messages([
        ("system", WORKOUT_SYSTEM_PROMPT + "\n\n## 用户信息\n{user_profile}"),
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
