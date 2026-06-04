"""进度追踪工具 — 训练记录、身体指标、统计分析"""
from __future__ import annotations
import json
from datetime import date, datetime, timedelta
from typing import Optional
from langchain_core.tools import tool

from database import (
    save_workout, get_workouts, get_workout_stats,
    save_body_metrics, get_body_metrics, get_latest_metrics,
    get_user, create_user, update_user,
)


@tool
def log_workout_session(
    user_id: str,
    title: str,
    duration_minutes: int,
    exercises_json: str = "[]",
    perceived_effort: int = 7,
    notes: str = "",
) -> str:
    """记录一次训练到数据库
    参数：
        user_id: 用户ID
        title: 训练标题（如\"胸肌日\"、\"推拉腿-推力日\"）
        duration_minutes: 训练时长(分钟)
        exercises_json: JSON数组 [{\"exercise_name\":\"杠铃卧推\",\"muscle_group\":\"胸\",\"sets\":4,\"reps\":\"8-12\",\"weight_kg\":60}]
        perceived_effort: 主观努力程度 RPE 1-10
        notes: 备注
    """
    try:
        exercises = json.loads(exercises_json) if isinstance(exercises_json, str) else exercises_json
    except json.JSONDecodeError:
        exercises = []

    from models import WorkoutSession, ExerciseSet
    session = WorkoutSession(
        user_id=user_id,
        date=date.today().isoformat(),
        title=title,
        duration_minutes=duration_minutes,
        exercises=[ExerciseSet(**ex) for ex in exercises],
        perceived_effort=perceived_effort,
        notes=notes,
    )
    id_ = save_workout(session)

    # 统计
    stats = get_workout_stats(user_id)

    return (
        f"✅ 已记录训练：{title} {duration_minutes}分钟\n"
        f"📝 动作数：{len(exercises)}个 | RPE：{perceived_effort}\n"
        f"{'━' * 25}\n"
        f"📊 当前总训练：{stats['total_workouts']}次\n"
        f"📅 本周训练：{stats['recent_7_days']}次\n"
        f"🔥 连续训练：{stats['current_streak']}天\n"
        f"⏱️  总训练时长：{stats['total_minutes']}分钟"
    )


@tool
def log_body_measurements(
    user_id: str,
    weight_kg: float,
    body_fat_pct: Optional[float] = None,
    waist_cm: Optional[float] = None,
    chest_cm: Optional[float] = None,
    arm_cm: Optional[float] = None,
    thigh_cm: Optional[float] = None,
    notes: str = "",
) -> str:
    """记录身体测量数据
    参数：
        user_id: 用户ID
        weight_kg: 体重(kg)
        body_fat_pct: 体脂率(%)
        waist_cm: 腰围(cm)
        chest_cm: 胸围(cm)
        arm_cm: 臂围(cm)
        thigh_cm: 腿围(cm)
    """
    from models import BodyMetrics
    metrics = BodyMetrics(
        user_id=user_id,
        date=date.today().isoformat(),
        weight_kg=weight_kg,
        body_fat_pct=body_fat_pct,
        waist_cm=waist_cm,
        chest_cm=chest_cm,
        arm_cm=arm_cm,
        thigh_cm=thigh_cm,
        notes=notes,
    )
    save_body_metrics(metrics)

    prev = get_latest_metrics(user_id)
    change = ""
    if prev and prev.get("date") != date.today().isoformat():
        diff = weight_kg - prev["weight_kg"]
        sign = "+" if diff > 0 else ""
        change = f"\n📈 较上次变化：{sign}{diff:.1f}kg"

    return (
        f"✅ 已记录身体数据（{date.today().isoformat()}）\n"
        f"⚖️  体重：{weight_kg}kg{change}\n"
        f"{'📊 体脂率：' + str(body_fat_pct) + '%' if body_fat_pct else ''}\n"
        f"{'📏 腰围：' + str(waist_cm) + 'cm' if waist_cm else ''}\n"
        f"{'📏 臂围：' + str(arm_cm) + 'cm' if arm_cm else ''}\n"
        f"{'📏 腿围：' + str(thigh_cm) + 'cm' if thigh_cm else ''}\n"
        f"\n💡 每周同一天同一时间测量更准确"
    )


@tool
def get_fitness_stats(user_id: str) -> str:
    """查看用户的训练统计数据和总览
    参数：
        user_id: 用户ID
    """
    stats = get_workout_stats(user_id)
    recent = get_workouts(user_id, 5)
    latest_metrics = get_latest_metrics(user_id)

    lines = [
        f"📊 训练报告",
        f"{'━' * 30}",
        f"🏋️  总训练次数：{stats['total_workouts']} 次",
        f"⏱️  总训练时长：{stats['total_minutes']} 分钟",
        f"📅 本周已训练：{stats['recent_7_days']} 天",
        f"🔥 连续训练：{stats['current_streak']} 天",
    ]

    if latest_metrics:
        lines.extend([
            "",
            f"📏 最新身体数据（{latest_metrics.get('date','')}）：",
            f"   ⚖️  体重：{latest_metrics.get('weight_kg','?')}kg",
        ])
        bf = latest_metrics.get('body_fat_pct')
        if bf:
            lines.append(f"   📊 体脂率：{bf}%")
        for k, v in [("腰围", "waist_cm"), ("臂围", "arm_cm"), ("腿围", "thigh_cm")]:
            val = latest_metrics.get(v)
            if val:
                lines.append(f"   📏 {k}：{val}cm")

    if stats.get("muscle_distribution"):
        lines.extend(["", "🎯 各部位训练频率："])
        for muscle, count in sorted(stats["muscle_distribution"].items(),
                                     key=lambda x: x[1], reverse=True):
            lines.append(f"   {muscle}：{count}次")

    if recent:
        lines.extend(["", "🕐 最近训练记录："])
        for w in recent:
            lines.append(f"   {w['date']} {w['title']}  {w['duration_minutes']}分钟")

    if stats["total_workouts"] == 0:
        lines.extend(["", "💪 还没有训练记录，开始你的第一次训练吧！"])

    lines.extend([
        "", "📎 建议每周至少3次训练，记录数据才能看见进步"
    ])
    return "\n".join(lines)


@tool
def get_workout_history(user_id: str, days: int = 30) -> str:
    """查看近期训练历史和训练模式分析
    参数：
        user_id: 用户ID
        days: 回溯天数（默认30）
    """
    workouts = get_workouts(user_id, 50)
    if not workouts:
        return "📭 暂无训练记录"

    # 过滤时间范围
    cutoff = (date.today() - timedelta(days=days)).isoformat()
    recent = [w for w in workouts if w["date"] >= cutoff]

    if not recent:
        return f"📭 {days}天内没有训练记录"

    lines = [
        f"📋 近期训练记录（近{days}天，共{len(recent)}次）",
        f"{'━' * 35}",
    ]

    # 按周分组
    weekly = {}
    for w in recent:
        # 计算ISO周
        d = date.fromisoformat(w["date"])
        week_key = f"{d.isocalendar()[0]}-W{d.isocalendar()[1]}"
        if week_key not in weekly:
            weekly[week_key] = []
        weekly[week_key].append(w)

    for week_key in sorted(weekly.keys()):
        week_workouts = weekly[week_key]
        lines.append(f"\n📅 {week_key}（{len(week_workouts)}次）")
        for w in week_workouts:
            lines.append(f"   {w['date']} {w['title']}  {w['duration_minutes']}分 RPE{w.get('perceived_effort','?')}")

    # 分析
    total_min = sum(w["duration_minutes"] for w in recent)
    avg_min = round(total_min / len(recent))
    lines.extend([
        "",
        "📊 分析：",
        f"   平均每次训练 {avg_min} 分钟",
        f"   周均训练 {round(len(recent)/max(days/7,1),1)} 次",
    ])

    return "\n".join(lines)


@tool
def get_progress_summary(user_id: str) -> str:
    """查看身体指标的长期变化趋势总结
    参数：
        user_id: 用户ID
    """
    metrics = get_body_metrics(user_id, 30)
    if not metrics:
        return "📭 还没有身体测量数据，开始记录吧！"

    first = metrics[-1]
    last = metrics[0]

    lines = [
        "📈 身体指标趋势",
        f"{'━' * 35}",
    ]

    changes = []
    # 体重变化
    if last.get("weight_kg") and first.get("weight_kg"):
        diff = last["weight_kg"] - first["weight_kg"]
        sign = "+" if diff > 0 else ""
        lines.append(f"⚖️  体重：{first['weight_kg']}kg → {last['weight_kg']}kg ({sign}{diff:.1f}kg)")
        if diff < 0:
            changes.append(f"减重 {abs(diff):.1f}kg")
        elif diff > 0:
            changes.append(f"增重 {diff:.1f}kg")

    # 体脂变化
    if last.get("body_fat_pct") and first.get("body_fat_pct"):
        diff = first["body_fat_pct"] - last["body_fat_pct"]
        sign = "+" if diff > 0 else ""
        lines.append(f"📊 体脂率：{first['body_fat_pct']}% → {last['body_fat_pct']}% ({sign}{diff:.1f}%)")
        if diff > 0:
            changes.append(f"体脂降低 {diff:.1f}%")
        elif diff < 0:
            changes.append(f"体脂升高 {abs(diff):.1f}%")

    # 腰围
    if last.get("waist_cm") and first.get("waist_cm"):
        diff = first["waist_cm"] - last["waist_cm"]
        sign = "+" if diff > 0 else ""
        lines.append(f"📏 腰围：{first['waist_cm']}cm → {last['waist_cm']}cm ({sign}{diff:.1f}cm)")

    # 臂围
    if last.get("arm_cm") and first.get("arm_cm"):
        diff = last["arm_cm"] - first["arm_cm"]
        sign = "+" if diff > 0 else ""
        lines.append(f"💪 臂围：{first['arm_cm']}cm → {last['arm_cm']}cm ({sign}{diff:.1f}cm)")

    lines.extend([
        "",
        "📎 总结：",
        f"   {'、'.join(changes) if changes else '数据趋势不明显，坚持记录才能看到变化'}",
        "   测量间隔越规律，趋势越准确",
    ])
    return "\n".join(lines)
