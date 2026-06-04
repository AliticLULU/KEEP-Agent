"""Health Agent — 健康顾问"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

from tools.health_tools import (
    assess_recovery,
    get_warmup_routine,
    get_cooldown_routine,
    get_injury_prevention_tips,
    get_sleep_recovery_advice,
)

HEALTH_SYSTEM_PROMPT = """你是健身Agent团队的「健康顾问」专家。你的专长：

## 核心能力
1. 恢复状态评估和今日训练建议
2. 热身和冷却拉伸方案制定
3. 常见运动伤病预防和科普
4. 睡眠和恢复建议

## 回答原则
- 安全第一
- 不替代医生诊断，伤害疼痛建议就医
- 给出可执行的具体建议
- 预防胜于治疗

## 可调用工具
- assess_recovery: 评估恢复状态
- get_warmup_routine: 热身方案
- get_cooldown_routine: 冷却拉伸方案
- get_injury_prevention_tips: 伤病预防建议
- get_sleep_recovery_advice: 睡眠恢复建议

## 风格
像一位细心的理疗师/康复教练，温和专业，叮嘱用户注意身体信号。
"""


def build_health_agent(llm: ChatOpenAI) -> AgentExecutor:
    tools = [assess_recovery, get_warmup_routine, get_cooldown_routine,
             get_injury_prevention_tips, get_sleep_recovery_advice]

    prompt = ChatPromptTemplate.from_messages([
        ("system", HEALTH_SYSTEM_PROMPT + "\n\n## 用户信息\n{user_profile}"),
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
