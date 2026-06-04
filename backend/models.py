"""Pydantic 数据模型 — 用户、训练、营养、进度"""
from __future__ import annotations
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


# ─── 枚举常量 ───────────────────────────────────────────
class Goal(str):
    增肌 = "增肌"
    减脂 = "减脂"
    维持 = "维持"
    增力 = "增力"


class ExperienceLevel(str):
    初学者 = "初学者"
    中级 = "中级"
    高级 = "高级"


class ActivityLevel(str):
    久坐不动 = "久坐不动"
    轻度运动 = "轻度运动"
    中度运动 = "中度运动"
    大量运动 = "大量运动"
    专业运动员 = "专业运动员"


# ─── 用户 ──────────────────────────────────────────────
class UserProfile(BaseModel):
    """用户档案"""
    user_id: str
    nickname: str = ""
    age: int = 25
    weight_kg: float = 70.0
    height_cm: float = 175.0
    gender: str = "男"
    activity_level: str = "中度运动"
    fitness_goal: str = "增肌"
    experience_level: str = "中级"
    available_equipment: str = "健身房"  # 健身房 / 居家 / 自由重量
    medical_conditions: str = ""
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class UserProfileUpdate(BaseModel):
    nickname: Optional[str] = None
    age: Optional[int] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    gender: Optional[str] = None
    activity_level: Optional[str] = None
    fitness_goal: Optional[str] = None
    experience_level: Optional[str] = None
    available_equipment: Optional[str] = None
    medical_conditions: Optional[str] = None


# ─── 训练 ──────────────────────────────────────────────
class ExerciseSet(BaseModel):
    """一组训练数据"""
    exercise_name: str
    muscle_group: str
    sets: int
    reps: str  # e.g. "8-12" or "力竭"
    weight_kg: Optional[float] = None
    notes: str = ""


class WorkoutSession(BaseModel):
    """一次训练记录"""
    id: Optional[int] = None
    user_id: str
    date: str = Field(default_factory=lambda: date.today().isoformat())
    title: str  # e.g. "胸肌日"
    duration_minutes: int
    exercises: list[ExerciseSet] = []
    perceived_effort: int = Field(default=7, ge=1, le=10)  # RPE 1-10
    notes: str = ""
    created_at: datetime = Field(default_factory=datetime.now)


# ─── 身体指标 ──────────────────────────────────────────
class BodyMetrics(BaseModel):
    """身体指标记录"""
    id: Optional[int] = None
    user_id: str
    date: str = Field(default_factory=lambda: date.today().isoformat())
    weight_kg: float
    body_fat_pct: Optional[float] = None
    waist_cm: Optional[float] = None
    chest_cm: Optional[float] = None
    arm_cm: Optional[float] = None
    thigh_cm: Optional[float] = None
    notes: str = ""
    created_at: datetime = Field(default_factory=datetime.now)


# ─── 饮食 ──────────────────────────────────────────────
class MealRecord(BaseModel):
    """一餐记录"""
    meal_type: str  # 早餐/午餐/晚餐/加餐
    foods: list[dict] = []  # [{"name": "鸡胸肉", "amount_g": 200}, ...]
    total_calories: int = 0
    protein_g: float = 0
    carbs_g: float = 0
    fat_g: float = 0


class DailyDietLog(BaseModel):
    """每日饮食记录"""
    id: Optional[int] = None
    user_id: str
    date: str = Field(default_factory=lambda: date.today().isoformat())
    meals: list[MealRecord] = []
    total_calories: int = 0
    total_protein_g: float = 0
    total_carbs_g: float = 0
    total_fat_g: float = 0
    water_ml: int = 0


# ─── 聊天历史 ──────────────────────────────────────────
class ConversationMessage(BaseModel):
    role: str  # "user" / "assistant" / "system"
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    agent_source: str = ""  # 哪个Agent产生的


class ConversationSession(BaseModel):
    """一次对话会话"""
    id: Optional[int] = None
    user_id: str
    messages: list[ConversationMessage] = []
    summary: str = ""
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


# ─── API 请求/响应 ────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    user_id: str = "default_user"


class ChatResponse(BaseModel):
    reply: str
    agent_used: str = ""
    routed_agents: list[str] = []


class AgentRouteResult(BaseModel):
    """Supervisor 路由结果"""
    primary_agent: str = "general"
    secondary_agents: list[str] = []
    refined_query: str = ""
    needs_user_info: bool = False
    missing_info: list[str] = []
