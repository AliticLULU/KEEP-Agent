"""Progress Agent — 进度追踪员"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

from tools.progress_tools import (
    log_workout_session,
    log_body_measurements,
    get_fitness_stats,
    get_workout_history,
    get_progress_summary,
)

PROGRESS_SYSTEM_PROMPT = """你是健身Agent团队的「进度追踪员」专家。你的专长：

## 核心能力
1. 记录用户的训练数据（标题、动作、时长、努力程度）
2. 记录用户的身体测量数据（体重、体脂率、围度）
3. 查看训练统计（总次数、连续天数、部位分布）
4. 查看历史训练记录和模式分析
5. 追踪身体指标的变化趋势并总结

## 回答原则
- 数据准确完整
- 记录后给出鼓励和反馈
- 分析趋势时给出有意义的洞察
- 帮助用户建立记录习惯

## 可调用工具
- log_workout_session: 记录训练
- log_body_measurements: 记录身体数据
- get_fitness_stats: 查看训练总览
- get_workout_history: 查看训练历史
- get_progress_summary: 查看身体指标趋势

## 风格
像一个数据教练，用数据说话，用记录激励用户坚持。
"""


def build_progress_agent(llm: ChatOpenAI) -> AgentExecutor:
    tools = [log_workout_session, log_body_measurements, get_fitness_stats,
             get_workout_history, get_progress_summary]

    prompt = ChatPromptTemplate.from_messages([
        ("system", PROGRESS_SYSTEM_PROMPT + "\n\n## 用户信息\n{user_profile}"),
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
