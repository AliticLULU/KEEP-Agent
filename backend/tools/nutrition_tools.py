"""营养工具 — 热量计算、饮食推荐、膳食规划"""
from __future__ import annotations
import json
import random
from pathlib import Path
from typing import Optional
from langchain_core.tools import tool

DATA_DIR = Path(__file__).parent.parent / "data"
MEALS_PATH = DATA_DIR / "meals.json"

ACTIVITY_FACTORS = {
    "久坐不动": 1.2, "轻度运动": 1.375, "中度运动": 1.55,
    "大量运动": 1.725, "专业运动员": 1.9,
}


def _load_meals() -> list[dict]:
    if MEALS_PATH.exists():
        return json.loads(MEALS_PATH.read_text(encoding="utf-8"))
    return []


@tool
def calculate_nutrition(
    weight_kg: float,
    height_cm: float,
    age: int,
    gender: str = "男",
    activity_level: str = "中度运动",
    goal: str = "减脂",
    meal_count: int = 3,
) -> str:
    """计算每日营养方案：BMR、TDEE、三大营养素分配、每餐参考
    参数：
        weight_kg: 体重(kg)
        height_cm: 身高(cm)
        age: 年龄
        gender: 男/女
        activity_level: 久坐不动/轻度运动/中度运动/大量运动/专业运动员
        goal: 减脂/增肌/维持/增力
        meal_count: 每日几餐 (3-6)
    """
    # BMR (Mifflin-St Jeor)
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + (5 if gender == "男" else -161)
    factor = ACTIVITY_FACTORS.get(activity_level, 1.55)
    tdee = round(bmr * factor)

    # 根据目标调整热量
    goal_lower = goal.lower()
    if "减脂" in goal_lower:
        deficit = 0.20 if "快速" not in goal_lower else 0.25
        cal = round(tdee * (1 - deficit))
        label = f"减脂期（热量缺口{deficit*100:.0f}%）"
        p_r, f_r, c_r = 0.35, 0.25, 0.40
    elif "增肌" in goal_lower or "增力" in goal_lower:
        surplus = 0.12
        cal = round(tdee * (1 + surplus))
        label = f"增肌期（热量盈余{surplus*100:.0f}%）"
        p_r, f_r, c_r = 0.30, 0.25, 0.45
    else:
        cal, label = tdee, "维持期"
        p_r, f_r, c_r = 0.25, 0.30, 0.45

    p_g = round(cal * p_r / 4)
    f_g = round(cal * f_r / 9)
    c_g = round(cal * c_r / 4)

    # 每餐分配
    meals = max(3, min(meal_count, 6))
    p_per = round(p_g / meals)
    c_per = round(c_g / meals)
    f_per = round(f_g / meals)

    lines = [
        f"📊 {label}",
        f"{'━' * 35}",
        f"🔥 基础代谢 BMR：{bmr:.0f} kcal",
        f"⚡ 总消耗 TDEE：{tdee} kcal",
        f"🎯 建议摄入：{cal} kcal",
        "",
        "🥩 蛋白质：{:>3}g（{:>2}%）→ {:.1f}g/kg体重".format(p_g, p_r*100, round(p_g/weight_kg, 1)),
        f"🍚 碳水：   {c_g}g（{c_r*100:.0f}%）",
        f"🥑 脂肪：   {f_g}g（{f_r*100:.0f}%）",
        "",
        f"📋 每餐参考（{meals}餐）：",
        f"   每餐约 {p_per}g蛋白质 / {c_per}g碳水 / {f_per}g脂肪",
        "",
        "💡 建议：",
        "  • 蛋白质每餐均匀摄入效果最佳",
        "  • 训练前后多分配碳水",
        "  • 多喝水 2.5-3.5L/天",
        "  • 膳食纤维 25-30g/天",
    ]
    return "\n".join(lines)


@tool
def suggest_meal_plan(
    goal: str = "增肌",
    meal_type: str = "",
    calorie_target: int = 0,
    diet_preference: str = "",
    count: int = 5,
) -> str:
    """根据目标推荐食谱
    参数：
        goal: 增肌/减脂/维持
        meal_type: 早餐/午餐/晚餐/加餐（留空不限）
        calorie_target: 目标热量(kcal)，0为不限制
        diet_preference: 高蛋白/低碳/素食/快手
        count: 推荐数量（默认5）
    """
    meals = _load_meals()
    if not meals:
        return "⏳ 食谱库加载中，请稍后再试"

    filtered = meals
    if meal_type:
        filtered = [m for m in filtered if meal_type in m.get("meal_type", "")]
    if calorie_target > 0:
        filtered = [m for m in filtered if abs(m.get("calories", 0) - calorie_target) < 150]
    if diet_preference:
        dp = diet_preference.lower()
        filtered = [m for m in filtered if any(
            dp in tag.lower() for tag in m.get("tags", [])
        )]
    if goal:
        gl = goal.lower()
        filtered = [m for m in filtered if any(gl in tag.lower() for tag in m.get("tags", []))]

    if not filtered:
        # fallback: 先按meal_type再按goal
        filtered = [m for m in meals if not meal_type or meal_type in m.get("meal_type", "")]
        if not filtered:
            filtered = meals

    random.shuffle(filtered)
    selected = filtered[:count]

    result = [f"🍽️ 推荐食谱（{goal}）\n"]
    for m in selected:
        result.append(f"📌 {m['name']} ({m['meal_type']})")
        result.append(f"   🔥 {m['calories']}kcal  P:{m['protein_g']}g  C:{m['carbs_g']}g  F:{m['fat_g']}g")
        result.append(f"   🛒 食材：{'、'.join(m.get('ingredients', []))}")
        result.append(f"   📝 做法：{'；'.join(m.get('instructions', []))}")
        result.append("")

    result.append("💡 以上食谱可根据个人口味调整食材和分量")
    return "\n".join(result)


@tool
def analyze_daily_diet(
    meals_json: str,
    weight_kg: float = 70.0,
    goal: str = "减脂",
) -> str:
    """分析一天的饮食记录并给出建议
    参数：
        meals_json: JSON字符串，格式 [{"type":"早餐","calories":450,"protein_g":30,"carbs_g":50,"fat_g":12}, ...]
        weight_kg: 体重
        goal: 减脂/增肌/维持
    """
    try:
        meals = json.loads(meals_json) if isinstance(meals_json, str) else meals_json
    except json.JSONDecodeError:
        return "❌ meals_json 格式错误，请提供有效的JSON数组"

    if not meals:
        return "没有输入饮食数据"

    total_cal = sum(m.get("calories", 0) for m in meals)
    total_p = sum(m.get("protein_g", 0) for m in meals)
    total_c = sum(m.get("carbs_g", 0) for m in meals)
    total_f = sum(m.get("fat_g", 0) for m in meals)

    p_per_kg = round(total_p / weight_kg, 1) if weight_kg > 0 else 0

    # 简单评估
    rec_p = round(weight_kg * (2.0 if "减脂" in goal else 1.8))

    lines = [
        f"📊 今日饮食分析",
        f"{'━' * 30}",
        f"🔥 总热量：{total_cal} kcal",
        f"🥩 蛋白质：{total_p}g（{p_per_kg}g/kg体重）",
        f"🍚 碳水：  {total_c}g",
        f"🥑 脂肪：  {total_f}g",
        "",
        "📋 评估：",
    ]

    if total_p < rec_p:
        lines.append(f"  ⚠️ 蛋白质不足（建议≥{rec_p}g），多吃肉蛋奶或补充蛋白粉")
    else:
        lines.append(f"  ✅ 蛋白质达标，继续保持")

    # 蛋白质分配均匀度
    meal_proteins = [m.get("protein_g", 0) for m in meals]
    if meal_proteins and max(meal_proteins) > sum(meal_proteins) * 0.6:
        lines.append("  💡 蛋白质分布不均，建议每餐均匀摄入20-40g")

    lines.extend([
        "",
        "📎 优化建议：",
        "  • 尽量选择天然食物而非加工食品",
        "  • 多摄入深色蔬菜获取微量元素",
        "  • 训练前后注意碳水的摄入",
        "  • 每日饮水目标：2.5-3.5L",
    ])
    return "\n".join(lines)


@tool
def calculate_macro_for_meal(
    target_calories: int,
    protein_per_kg: float = 2.0,
    weight_kg: float = 70.0,
    carbs_ratio: float = 0.45,
    fat_ratio: float = 0.25,
) -> str:
    """根据目标热量和宏量营养素比例，计算一餐的三大营养素分配
    参数：
        target_calories: 目标热量
        protein_per_kg: 每kg体重蛋白质摄入(g)
        weight_kg: 体重
        carbs_ratio: 碳水占比 0-1
        fat_ratio: 脂肪占比 0-1
    """
    total_p = round(protein_per_kg * weight_kg)
    p_cal = total_p * 4
    remaining = target_calories - p_cal
    c_cal = round(remaining * carbs_ratio)
    f_cal = round(remaining * fat_ratio)

    # 调整确保总和=target_calories
    c_g = round(c_cal / 4)
    f_g = round(f_cal / 9)
    actual_cal = total_p * 4 + c_g * 4 + f_g * 9

    return (
        f"🎯 单餐营养素分配（{target_calories}kcal目标）\n"
        f"{'━' * 35}\n"
        f"🥩 蛋白质：{total_p}g（{total_p*4}kcal）\n"
        f"🍚 碳水：  {c_g}g（{c_g*4}kcal）\n"
        f"🥑 脂肪：  {f_g}g（{f_g*9}kcal）\n"
        f"📊 实际热量：{actual_cal}kcal\n"
        f"{'≈ 目标' if abs(actual_cal - target_calories) < 20 else ' (有微小偏差，可微调)'}\n"
        f"\n💡 食物搭配参考：\n"
        f"  • {total_p}g蛋白质 ≈ {round(total_p/30)}份鸡胸肉/蛋白"
        f"  • {c_g}g碳水 ≈ {round(c_g/50)}碗米饭"
        f"  • {f_g}g脂肪 ≈ {round(f_g/15)}汤匙橄榄油"
    )
