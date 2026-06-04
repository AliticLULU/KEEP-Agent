"""Supervisor Agent — 路由分发"""
from __future__ import annotations
import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from models import AgentRouteResult


SUPERVISOR_PROMPT = """你是一个健身Agent系统的路由专家。你的职责是分析用户的问题，决定由哪个专家Agent来处理。

## 可用专家：
1. workout — 训练教练
   - 训练计划制定（增肌/减脂/增力）
   - 训练动作指导和技巧
   - 训练分化方案选择
   - 动作库查询、1RM计算

2. nutrition — 营养师
   - 热量计算和营养方案
   - 食谱推荐和饮食规划
   - 饮食分析和建议
   - 补剂咨询

3. progress — 进度追踪员
   - 记录训练和身体数据
   - 查看训练统计和趋势
   - 生成进度报告

4. health — 健康顾问
   - 恢复状态评估
   - 热身和拉伸方案
   - 伤病预防建议
   - 睡眠恢复建议

5. general — 通用顾问
   - 综合性的健身问题
   - 需要多个专家协同的问题
   - 闲聊和一般健身知识

## 输出格式（仅返回JSON，不要其他内容）：
{{
    "primary_agent": "workout|nutrition|progress|health|general",
    "secondary_agents": [],
    "refined_query": "对问题的精炼重述，补充缺失的关键信息",
    "needs_user_info": false,
    "missing_info": []
}}

## 规则：
- 如果问题涉及多个领域，primary_agent选最主要的，secondary_agents列辅助的
- 如果缺少关键信息（如体重、身高、目标等），在missing_info中列出
- refined_query要精炼但保留所有关键细节
- 如果是闲聊或问候，用general
"""


def build_supervisor(llm: ChatOpenAI):
    """构建Supervisor — 用于路由分类"""
    prompt = ChatPromptTemplate.from_messages([
        ("system", SUPERVISOR_PROMPT),
        ("human", "用户问题：{input}\n\n对话历史：{history}"),
    ])

    chain = prompt | llm | JsonOutputParser()
    return chain


def route_query(llm_chain, user_input: str, history: str = "") -> AgentRouteResult:
    """路由用户查询到对应的Agent"""
    try:
        result = llm_chain.invoke({"input": user_input, "history": history})
        return AgentRouteResult(**result)
    except Exception as e:
        # fallback to general
        return AgentRouteResult(
            primary_agent="general",
            refined_query=user_input,
        )
