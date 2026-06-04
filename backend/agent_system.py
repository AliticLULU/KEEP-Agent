"""多Agent协调系统 — Supervisor 分发 + 4个 Specialist Agent"""
from __future__ import annotations
import json
from typing import Optional
from datetime import datetime

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, LLM_MODEL
from agents.supervisor import build_supervisor, route_query
from agents.workout_agent import build_workout_agent
from agents.nutrition_agent import build_nutrition_agent
from agents.progress_agent import build_progress_agent
from agents.health_agent import build_health_agent
from models import AgentRouteResult
from database import (
    get_user, create_user, get_recent_messages, save_message,
    get_user, update_user,
)

# ─── 通用 Agent（fallback） ──────────────────────────
GENERAL_SYSTEM_PROMPT = """你是健身Agent，一位专业的健身教练和健康顾问。

## 你的角色
回答健身相关的综合问题，包括：
- 健身基础知识和科学原理
- 训练和饮食的综合咨询
- 激励和建议
- 回答用户关于健身的一般性疑问

## 回答原则
- 专业、热情、实用
- 基于科学证据，不传谣言
- 安全第一
- 涉及伤病建议就医
- 不推荐极端方案或禁药
- 鼓励但实事求是

## 可用工具
你可以调用各种健身工具来辅助回答：
- 生成训练计划、查询动作库
- 计算营养方案、推荐食谱
- 记录训练和查看统计
- 热身拉伸、伤病预防建议

需要时直接调用对应工具即可。
"""


class FitnessMultiAgentSystem:
    """多Agent健身系统 — 主管路由 + 专业Agent分工"""

    def __init__(self):
        self._initialized = False
        self.llm = None
        self.supervisor_chain = None
        self.workout_agent = None
        self.nutrition_agent = None
        self.progress_agent = None
        self.health_agent = None
        self.general_agent = None
        self.agent_map = {}

    def _ensure_initialized(self):
        """延迟初始化 — 避免在模块加载时打印"""
        if self._initialized:
            return
        self._initialized = True

        print("[Agent] Initializing multi-agent system...")

        self.llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            temperature=0.7,
        )

        self.supervisor_chain = build_supervisor(self.llm)
        self.workout_agent = build_workout_agent(self.llm)
        self.nutrition_agent = build_nutrition_agent(self.llm)
        self.progress_agent = build_progress_agent(self.llm)
        self.health_agent = build_health_agent(self.llm)
        self.general_agent = self._build_general_agent()

        self.agent_map = {
            "workout": ("训练教练", self.workout_agent),
            "nutrition": ("营养师", self.nutrition_agent),
            "progress": ("进度追踪", self.progress_agent),
            "health": ("健康顾问", self.health_agent),
            "general": ("通用顾问", self.general_agent),
        }

        print("[Agent] All 6 agents ready!")

    def _build_general_agent(self) -> AgentExecutor:
        """通用Agent — 使用所有工具"""
        from tools.workout_tools import generate_workout_plan, search_exercises, get_exercise_detail, calculate_one_rep_max
        from tools.nutrition_tools import calculate_nutrition, suggest_meal_plan, analyze_daily_diet
        from tools.progress_tools import log_workout_session, log_body_measurements, get_fitness_stats
        from tools.health_tools import assess_recovery, get_warmup_routine, get_injury_prevention_tips

        tools = [
            generate_workout_plan, search_exercises, get_exercise_detail, calculate_one_rep_max,
            calculate_nutrition, suggest_meal_plan, analyze_daily_diet,
            log_workout_session, log_body_measurements, get_fitness_stats,
            assess_recovery, get_warmup_routine, get_injury_prevention_tips,
        ]

        prompt = ChatPromptTemplate.from_messages([
            ("system", GENERAL_SYSTEM_PROMPT + "\n\n## 用户信息\n{user_profile}"),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

        agent = create_tool_calling_agent(self.llm, tools, prompt)
        return AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=False,
            handle_parsing_errors=True,
            max_iterations=8,
        )

    def _get_user_profile_str(self, user_id: str) -> str:
        """获取用户信息的字符串表示，供Agent系统提示使用"""
        profile = get_user(user_id)
        if not profile:
            return "新用户（未设置个人档案）"
        return (
            f"用户信息：\n"
            f"  昵称：{profile.nickname or '未设置'}\n"
            f"  年龄：{profile.age}岁 | 性别：{profile.gender}\n"
            f"  身高：{profile.height_cm}cm | 体重：{profile.weight_kg}kg\n"
            f"  健身目标：{profile.fitness_goal}\n"
            f"  经验水平：{profile.experience_level}\n"
            f"  活动水平：{profile.activity_level}\n"
            f"  训练场地：{profile.available_equipment}\n"
            f"  健康状况：{profile.medical_conditions or '无特殊'}"
        )

    def _get_recent_history(self, user_id: str) -> list:
        """获取最近对话历史（LangChain格式）"""
        from langchain_core.messages import HumanMessage, AIMessage
        msgs = get_recent_messages(user_id, 10)
        history = []
        for m in msgs:
            if m["role"] == "user":
                history.append(HumanMessage(content=m["content"]))
            elif m["role"] == "assistant":
                history.append(AIMessage(content=m["content"]))
        return history

    def process(self, user_id: str, message: str) -> dict:
        """处理用户消息 — 路由→执行→回复"""
        self._ensure_initialized()  # 延迟初始化

        # 1. 获取用户信息
        profile_str = self._get_user_profile_str(user_id)
        history = self._get_recent_history(user_id)

        # 2. 路由
        route = route_query(self.supervisor_chain, message)

        # 3. 如果缺少用户信息，尝试自动补全
        needs_profile = route.needs_user_info or "profile" in str(route.missing_info).lower()
        if needs_profile and get_user(user_id) is None:
            # 自动创建默认档案
            from models import UserProfile
            from datetime import datetime
            create_user(UserProfile(user_id=user_id))
            profile_str = self._get_user_profile_str(user_id)

        # 4. 路由到对应Agent
        agent_name = route.primary_agent
        name, agent_executor = self.agent_map.get(agent_name, self.agent_map["general"])

        # 如果primary找不到，fallback
        if agent_executor is None:
            agent_name = "general"
            name, agent_executor = self.agent_map["general"]

        # 5. 执行Agent
        try:
            result = agent_executor.invoke({
                "input": route.refined_query or message,
                "user_profile": profile_str,
                "chat_history": history,
            })
            reply = result["output"]
        except Exception as e:
            reply = f"🤔 我遇到了一个小问题，让我重新回答：\n\n处理中，请稍后再试...（错误：{str(e)[:100]}）"
            # fallback: 直接用LLM
            try:
                fallback = self.llm.invoke(
                    f"用户问题：{message}\n\n请用专业健身教练的口吻回答，保持简洁实用。"
                )
                reply = fallback.content
            except Exception:
                reply = "抱歉，我暂时无法处理这个问题，请稍后再试。"

        # 6. 保存对话
        save_message(user_id, "user", message, agent_source=agent_name)
        save_message(user_id, "assistant", reply, agent_source=agent_name)

        # 7. 如果route有secondary agents，可以在这里做后续处理
        # （目前简单版本只处理primary，但记录路由信息）
        routed_agents = [agent_name] + route.secondary_agents

        return {
            "reply": reply,
            "agent_used": name,
            "routed_agents": routed_agents,
        }
