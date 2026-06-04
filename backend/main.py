"""FastAPI 服务入口 — 多Agent健身系统"""
from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

from agent_system import FitnessMultiAgentSystem
from config import HOST, PORT, PROJECT_DIR
from models import (
    UserProfile, UserProfileUpdate, WorkoutSession, BodyMetrics,
    ChatRequest, ChatResponse,
)
from database import (
    get_user, create_user, update_user,
    save_workout, get_workouts, get_workout_stats,
    save_body_metrics, get_body_metrics, get_latest_metrics,
    get_recent_messages,
)

# ─── 应用 ─────────────────────────────────────────────
app = FastAPI(
    title="健身Agent API",
    version="2.0.0",
    description="多Agent健身教练系统 — Supervisor + 4个专业Agent",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── 多Agent系统（延迟初始化） ──────────────────────────
_agent_system: FitnessMultiAgentSystem | None = None

def get_agent() -> FitnessMultiAgentSystem:
    global _agent_system
    if _agent_system is None:
        _agent_system = FitnessMultiAgentSystem()
    return _agent_system


# ─── 数据模型 ─────────────────────────────────────────
class ProfileResponse(BaseModel):
    user_id: str
    profile: Optional[UserProfile] = None


class WorkoutRequest(BaseModel):
    user_id: str = "default_user"
    title: str
    duration_minutes: int
    exercises: list[dict] = []
    perceived_effort: int = 7
    notes: str = ""


class MetricsRequest(BaseModel):
    user_id: str = "default_user"
    weight_kg: float
    body_fat_pct: Optional[float] = None
    waist_cm: Optional[float] = None
    chest_cm: Optional[float] = None
    arm_cm: Optional[float] = None
    thigh_cm: Optional[float] = None
    notes: str = ""


class SystemStatus(BaseModel):
    status: str
    version: str
    agents: list[str]
    total_tools: int
    user_count: int


# ─── 健康检查 ─────────────────────────────────────────
@app.get("/api/health")
def health():
    return {"status": "ok", "agent": "健身Agent多Agent系统", "version": "2.0.0"}


# ─── 聊天 ─────────────────────────────────────────────
@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """发送消息给多Agent系统，自动路由到对应的专业Agent"""
    try:
        result = get_agent().process(
            user_id=req.user_id,
            message=req.message,
        )
        return ChatResponse(
            reply=result["reply"],
            agent_used=result["agent_used"],
            routed_agents=result["routed_agents"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── 用户管理 ─────────────────────────────────────────
@app.get("/api/user/{user_id}", response_model=ProfileResponse)
def get_user_profile(user_id: str):
    """获取用户档案"""
    profile = get_user(user_id)
    return ProfileResponse(user_id=user_id, profile=profile)


@app.post("/api/user/{user_id}")
def create_user_profile(user_id: str, profile: UserProfile):
    """创建用户档案"""
    profile.user_id = user_id
    result = create_user(profile)
    return {"message": "用户创建成功", "user_id": user_id}


@app.put("/api/user/{user_id}")
def update_user_profile(user_id: str, updates: UserProfileUpdate):
    """更新用户档案"""
    filtered = {k: v for k, v in updates.model_dump().items() if v is not None}
    if not filtered:
        raise HTTPException(status_code=400, detail="没有需要更新的字段")
    result = update_user(user_id, filtered)
    if not result:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {"message": "更新成功", "profile": result}


# ─── 训练记录 ─────────────────────────────────────────
@app.post("/api/workout")
def add_workout(req: WorkoutRequest):
    """手动记录训练（不走Agent，直接API）"""
    session = WorkoutSession(
        user_id=req.user_id,
        title=req.title,
        duration_minutes=req.duration_minutes,
        exercises=req.exercises,
        perceived_effort=req.perceived_effort,
        notes=req.notes,
    )
    id_ = save_workout(session)
    return {"message": "训练记录成功", "id": id_}


@app.get("/api/workout/{user_id}")
def list_workouts(user_id: str, limit: int = 20):
    """获取训练记录列表"""
    return {"workouts": get_workouts(user_id, limit)}


@app.get("/api/workout/stats/{user_id}")
def workout_stats(user_id: str):
    """获取训练统计"""
    return get_workout_stats(user_id)


# ─── 身体指标 ─────────────────────────────────────────
@app.post("/api/metrics")
def add_metrics(req: MetricsRequest):
    """记录身体指标"""
    metrics = BodyMetrics(
        user_id=req.user_id,
        weight_kg=req.weight_kg,
        body_fat_pct=req.body_fat_pct,
        waist_cm=req.waist_cm,
        chest_cm=req.chest_cm,
        arm_cm=req.arm_cm,
        thigh_cm=req.thigh_cm,
        notes=req.notes,
    )
    id_ = save_body_metrics(metrics)
    return {"message": "记录成功", "id": id_}


@app.get("/api/metrics/{user_id}")
def list_metrics(user_id: str, limit: int = 30):
    """获取身体指标历史"""
    return {"metrics": get_body_metrics(user_id, limit)}


@app.get("/api/metrics/latest/{user_id}")
def latest_metrics(user_id: str):
    """获取最新身体指标"""
    data = get_latest_metrics(user_id)
    if not data:
        raise HTTPException(status_code=404, detail="暂无数据")
    return data


# ─── 对话历史 ─────────────────────────────────────────
@app.get("/api/chat/history/{user_id}")
def chat_history(user_id: str, limit: int = 20):
    """获取对话历史"""
    return {"messages": get_recent_messages(user_id, limit)}


# ─── 系统状态 ─────────────────────────────────────────
@app.get("/api/system/status")
def system_status():
    """系统状态总览"""
    from database import get_conn
    conn = get_conn()
    user_count = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
    conn.close()

    return SystemStatus(
        status="running",
        version="2.0.0",
        agents=["supervisor", "workout", "nutrition", "progress", "health", "general"],
        total_tools=18,
        user_count=user_count,
    )


# ─── 直接调用工具（高级API） ─────────────────────────
from tools.workout_tools import generate_workout_plan, search_exercises
from tools.nutrition_tools import calculate_nutrition, suggest_meal_plan
from tools.health_tools import assess_recovery, get_warmup_routine


class ToolCallRequest(BaseModel):
    tool_name: str
    params: dict = {}


@app.post("/api/tools/call")
def call_tool_direct(req: ToolCallRequest):
    """直接调用某个工具（不经过Agent）"""
    tool_map = {
        "generate_workout_plan": generate_workout_plan,
        "search_exercises": search_exercises,
        "calculate_nutrition": calculate_nutrition,
        "suggest_meal_plan": suggest_meal_plan,
        "assess_recovery": assess_recovery,
        "get_warmup_routine": get_warmup_routine,
    }
    tool_fn = tool_map.get(req.tool_name)
    if not tool_fn:
        raise HTTPException(status_code=404, detail=f"工具 {req.tool_name} 不存在")
    try:
        result = tool_fn.invoke(req.params)
        return {"tool": req.tool_name, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─── 启动 ─────────────────────────────────────────────
if __name__ == "__main__":
    import sys, io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

    import uvicorn
    print("[FitnessAgent] Multi-Agent System v2.0 starting on http://localhost:" + str(PORT))
    uvicorn.run(app, host=HOST, port=PORT)
