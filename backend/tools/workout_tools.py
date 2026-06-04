"""训练工具 — 计划生成、动作库查询、训练方案推荐"""
from __future__ import annotations
import json, random
from pathlib import Path
from datetime import datetime
from typing import Optional
from langchain_core.tools import tool

DATA_DIR = Path(__file__).parent.parent / "data"
EXERCISES_PATH = DATA_DIR / "exercises.json"
PLANS_PATH = DATA_DIR / "workout_plans.json"


def _load_exercises() -> list[dict]:
    """加载动作库"""
    if EXERCISES_PATH.exists():
        return json.loads(EXERCISES_PATH.read_text(encoding="utf-8"))
    return []


# ─── 训练计划生成 ──────────────────────────────────────
_TRAINING_SPLITS = {
    "推拉腿": {
        "desc": "一周6练，最科学的自然训练分化之一",
        "weekly_freq": "胸2/肩2/三头2  背2/二头2  腿2",
    },
    "上下肢分化": {
        "desc": "一周4练，适合中级训练者",
        "weekly_freq": "上肢2次  下肢2次",
    },
    "全身训练": {
        "desc": "一周3练，适合初学者或时间紧张",
        "weekly_freq": "全身3次",
    },
    "五分化": {
        "desc": "一周5练，适合高级训练者细雕各部位",
        "weekly_freq": "胸/背/肩/腿/手臂各1次",
    },
}


@tool
def generate_workout_plan(
    goal: str = "增肌",
    environment: str = "健身房",
    experience: str = "中级",
    split_type: str = "",
    days_per_week: int = 4,
) -> str:
    """根据目标、场地、经验水平生成个性化一周训练计划
    参数：
        goal: 增肌/减脂/居家/增力
        environment: 健身房/居家/混合
        experience: 初学者/中级/高级
        split_type: 推拉腿/上下肢分化/全身训练/五分化 (留空自动推荐)
        days_per_week: 每周训练天数 (3-6)
    """
    env_lower = environment.lower()
    goal_lower = goal.lower()
    exp_lower = experience.lower()

    # ── 居家模式 ──
    if "居家" in env_lower or "家庭" in env_lower:
        return _generate_home_plan(goal_lower, exp_lower, days_per_week)

    # ── 自动推荐分化 ──
    if not split_type:
        if exp_lower in ("高级",):
            split_type = "推拉腿" if days_per_week >= 5 else "五分化"
        elif exp_lower in ("中级",):
            split_type = "推拉腿" if days_per_week >= 5 else "上下肢分化"
        else:
            split_type = "全身训练"
    else:
        # 中文匹配
        for key in _TRAINING_SPLITS:
            if key in split_type or split_type in key:
                split_type = key
                break

    # ── 减脂 ──
    if "减脂" in goal_lower or "减肥" in goal_lower:
        return _generate_fat_loss_plan(exp_lower, days_per_week, split_type)

    # ── 默认增肌/增力 ──
    return _generate_muscle_building_plan(exp_lower, days_per_week, split_type)


def _generate_home_plan(goal: str, exp: str, days: int) -> str:
    """家庭训练方案"""
    plans = {
        "增肌": [
            ("周一 · 上肢推力", ["标准俯卧撑 4×力竭", "钻石俯卧撑 3×12", "椅子臂屈伸 4×15",
                               "平板支撑 4×45秒", "自重划船（桌下）3×12"]),
            ("周二 · 下肢力量", ["深蹲 4×20", "弓步蹲 4×15", "臀桥 4×15",
                               "提踵 4×20", "靠墙静蹲 3×45秒"]),
            ("周三 · 核心+有氧", ["登山者 3×30秒", "俄罗斯转体 3×20", "波比跳 3×10",
                               "平板支撑 3×60秒", "高抬腿 3×30秒"]),
            ("周五 · 全身循环", ["深蹲跳 3×15", "俯卧撑 3×力竭", "弓步蹲转体 3×12",
                               "滑雪跳 3×20", "死虫式 3×12"]),
            ("周六 · 拉伸+灵活性", ["阳光致敬式 5轮", "战士序列 3轮", "全身拉伸 20分钟",
                               "泡沫轴放松 15分钟"]),
        ],
        "减脂": [
            ("周一 · 全身燃脂", ["开合跳 3×30秒", "深蹲 3×20", "俯卧撑 3×力竭",
                               "登山者 3×30秒", "波比跳 3×10"]),
            ("周二 · 有氧核心", ["跳绳/快走 30分钟", "平板支撑 4×45秒",
                               "俄罗斯转体 3×20", "仰卧抬腿 3×15"]),
            ("周三 · 力量循环", ["弓步蹲 3×15", "臀桥 3×15", "俯卧撑 3×力竭",
                               "自重深蹲 3×20", "超人式 3×12"]),
            ("周五 · HIIT", ["HIIT 20分钟（30秒/30秒）", "全身拉伸 10分钟"]),
            ("周六 · 积极恢复", ["快走 40分钟", "全身拉伸 20分钟"]),
        ],
    }

    plan = plans.get(goal, plans["增肌"])
    lines = [f"🏠 居家训练方案（{exp} | {days}天/周）\n"]
    for day_title, exercises in plan[:days]:
        lines.append(f"📌 {day_title}")
        for ex in exercises:
            lines.append(f"   ✅ {ex}")
        lines.append("")
    lines.extend(["📎 居家训练贴士：",
                  "  • 训练前热身5分钟（原地小跑+关节活动）",
                  "  • 用书包装书代替哑铃做负重",
                  "  • 训练后拉伸5-10分钟",
                  "  • 门框单杠是性价比最高的居家设备"])

    _save_plan_record({"goal": goal, "exp": exp, "plan_type": "居家", "plan": plan[:days]})
    return "\n".join(lines)


def _generate_fat_loss_plan(exp: str, days: int, split: str) -> str:
    """减脂训练方案"""
    plans = [
        ("周一 · 力量+有氧", ["哑铃深蹲 3×15", "俯卧撑 3×力竭", "杠铃划船 3×12",
                           "哑铃推举 3×15", "有氧 30分钟（心率130-150）"]),
        ("周二 · HIIT+核心", ["HIIT 20分钟（30秒冲刺/30秒休息）", "平板支撑 4×45秒",
                           "俄罗斯转体 3×20", "登山者 3×30秒", "全身拉伸"]),
        ("周三 · 力量+有氧", ["酒杯深蹲 3×15", "哑铃卧推 3×12", "高位下拉 3×12",
                           "哑铃弯举 3×15", "有氧 30分钟"]),
        ("周四 · 低强度恢复", ["快走 45分钟", "全身拉伸 20分钟", "泡沫轴放松 15分钟"]),
        ("周五 · 力量+HIIT", ["硬拉 3×12", "哑铃推举 3×15", "保加利亚分腿蹲 3×12",
                            "引体向上/下拉 3×力竭", "HIIT 15分钟"]),
        ("周六 · 混合有氧", ["跳绳 15分钟", "波比跳挑战 5分钟",
                           "战绳（如有）3×30秒", "全身拉伸 15分钟"]),
    ]
    lines = [f"🔥 减脂训练方案（{exp} | {days}天/周 | {split}）\n"]
    for day_title, exercises in plans[:days]:
        lines.append(f"📌 {day_title}")
        for ex in exercises:
            lines.append(f"   ✅ {ex}")
        lines.append("")
    lines.extend(["💡 减脂训练关键：",
                  "  • 力量训练保留大重量低次数组（6-10RM）保护肌肉",
                  "  • 有氧放在力量之后，不要反",
                  "  • NEAT（日常步数）比专门有氧更重要",
                  "  • 减脂不是越累越好，身体信号要听"])

    _save_plan_record({"goal": "减脂", "exp": exp, "plan_type": "减脂", "plan": plans[:days]})
    return "\n".join(lines)


def _generate_muscle_building_plan(exp: str, days: int, split: str) -> str:
    """增肌训练方案"""
    from datetime import date, timedelta

    # 根据分化类型生成
    if "推拉腿" in split:
        rotation = [
            ("推力日（胸/肩/三头）",
             ["杠铃卧推 4×8-12", "哑铃上斜卧推 3×10-15", "哑铃侧平举 4×12-15",
              "绳索下压 3×12-15", "脸拉 3×15"]),
            ("拉力日（背/二头）",
             ["引体向上 4×力竭", "杠铃划船 4×8-12", "高位下拉 3×10-12",
              "哑铃弯举 4×10-12", "绳索飞鸟夹胸（收尾）3×15"]),
            ("腿部日",
             ["杠铃深蹲 4×8-10", "罗马尼亚硬拉 3×8-12", "腿举 3×12-15",
              "坐姿提踵 4×15-20", "悬垂举腿 3×15"]),
        ]
        schedule = []
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六"]
        for i in range(min(days, 6)):
            d = rotation[i % 3]
            schedule.append((f"{weekdays[i]} · {d[0]}", d[1]))

    elif "上肢" in split or "下肢" in split:
        schedule = [
            ("周一 · 上肢A（推为主）",
             ["杠铃卧推 4×8-10", "哑铃推举 3×12", "哑铃侧平举 3×15",
              "绳索下压 3×15", "平板支撑 3×45秒"]),
            ("周二 · 下肢A",
             ["杠铃深蹲 4×8-10", "腿举 3×12", "坐姿提踵 4×15",
              "悬垂举腿 3×12", "快走 20分钟"]),
            ("周四 · 上肢B（拉为主）",
             ["引体向上 4×力竭", "杠铃划船 4×8-12", "面拉 3×15",
              "哑铃弯举 3×12", "侧平板支撑 3×30秒"]),
            ("周五 · 下肢B",
             ["罗马尼亚硬拉 4×8-10", "酒杯深蹲 3×15", "保加利亚分腿蹲 3×12",
              "臀推 3×15", "农夫行走 2组"]),
        ]

    elif "五分化" in split:
        schedule = [
            ("周一 · 胸肌日",
             ["杠铃卧推 4×10-12", "哑铃上斜卧推 4×10-12", "绳索飞鸟 3×15",
              "双杠臂屈伸 3×力竭", "俯卧撑收尾 2×力竭"]),
            ("周二 · 背部日",
             ["引体向上 4×力竭", "杠铃划船 4×10-12", "高位下拉 3×12",
              "坐姿划船 3×12", "面拉 3×15"]),
            ("周三 · 肩部日",
             ["杠铃推举 4×8-10", "哑铃侧平举 4×12-15", "面拉 3×15",
              "前平举 3×12", "农夫行走 3组"]),
            ("周五 · 腿部日",
             ["杠铃深蹲 4×8-10", "罗马尼亚硬拉 3×10-12", "腿举 3×12-15",
              "坐姿提踵 4×15", "悬垂举腿 3×15"]),
            ("周六 · 手臂日",
             ["窄距卧推 3×10-12", "哑铃弯举 4×10-12", "绳索下压 4×12",
              "锤式弯举 3×12", "仰卧臂屈伸 3×12"]),
        ]

    else:
        # 全身训练
        schedule = [
            ("周一 · 全身A（力量）",
             ["杠铃深蹲 3×8-10", "杠铃卧推 3×8-12", "杠铃划船 3×8-12",
              "哑铃推举 3×10-12", "平板支撑 3×45秒"]),
            ("周三 · 全身B（容量）",
             ["哑铃深蹲 3×12-15", "哑铃上斜卧推 3×12-15", "高位下拉 3×12",
              "哑铃侧平举 3×15", "农夫行走 3组"]),
            ("周五 · 全身C（强度）",
             ["罗马尼亚硬拉 4×8-10", "双杠臂屈伸 3×力竭", "引体向上 3×力竭",
              "酒杯深蹲 3×15", "悬垂举腿 3×12"]),
        ]

    lines = [f"💪 {split}训练方案（{exp} | {days}天/周）\n"]
    for day_title, exercises in schedule[:days]:
        lines.append(f"📌 {day_title}")
        for ex in exercises:
            lines.append(f"   ✅ {ex}")
        lines.append("")

    lines.extend(["📎 训练原则：",
                  "  • 训练前动态热身5-10分钟",
                  "  • 组间休息：复合动作60-90秒，孤立动作45-60秒",
                  "  • 训练后静态拉伸5-10分钟",
                  "  • 渐进超负荷：每周加一点重量或次数",
                  "  • 最后1-2次应接近力竭但不失动作质量"])

    _save_plan_record({"goal": "增肌", "exp": exp, "split": split, "plan": schedule[:days]})
    return "\n".join(lines)


# ─── 动作库查询 ────────────────────────────────────────
@tool
def search_exercises(
    muscle_group: str = "",
    equipment: str = "",
    difficulty: str = "",
    keyword: str = "",
    limit: int = 5,
) -> str:
    """从动作库中搜索训练动作，可按肌群/设备/难度/关键词筛选
    参数：
        muscle_group: 胸/背/腿/肩/手臂/核心/臀/全身
        equipment: 杠铃/哑铃/器械/绳索/自重/单杠
        difficulty: 初级/中级/高级
        keyword: 动作名称关键词
    """
    exercises = _load_exercises()
    if not exercises:
        return "⏳ 动作库正在加载中，请稍后再试"

    filtered = exercises
    if muscle_group:
        filtered = [e for e in filtered if muscle_group in e.get("muscle_group", "")]
    if equipment:
        filtered = [e for e in filtered if equipment in e.get("equipment", "")]
    if difficulty:
        filtered = [e for e in filtered if difficulty in e.get("difficulty", "")]
    if keyword:
        kw = keyword.lower()
        filtered = [e for e in filtered if kw in e.get("name", "").lower()
                    or kw in e.get("name_en", "").lower()
                    or kw in e.get("muscle_group", "").lower()]

    if not filtered:
        return f"未找到符合条件的动作（肌群={muscle_group} 设备={equipment}）\n💡 试试其他筛选条件"

    result = [f"🔍 找到 {len(filtered)} 个匹配动作：\n"]
    for ex in filtered[:limit]:
        result.append(f"🏋️ {ex['name']} ({ex.get('name_en','')})")
        result.append(f"   🎯 目标肌群：{'/'.join(ex.get('target_muscles',[]))}")
        result.append(f"   ⚙️  设备：{ex.get('equipment','')} | 难度：{ex.get('difficulty','')}")
        result.append(f"   📝 要点：{ex.get('tips',[''])[0] if ex.get('tips') else ''}")
        result.append("")

    if len(filtered) > limit:
        result.append(f"... 还有 {len(filtered)-limit} 个结果")

    return "\n".join(result)


@tool
def get_exercise_detail(exercise_id: str) -> str:
    """查看某个训练动作的详细信息，包括动作要领、技巧、常见错误
    参数：
        exercise_id: 动作ID（从 search_exercises 获取）
    """
    exercises = _load_exercises()
    ex = next((e for e in exercises if e.get("id") == exercise_id), None)
    if not ex:
        # 尝试按名称匹配
        ex = next((e for e in exercises if exercise_id in e.get("name", "")), None)
    if not ex:
        return f"未找到动作：{exercise_id}"

    lines = [
        f"🏋️ {ex['name']} {ex.get('name_en', '')}",
        f"{'━' * 40}",
        f"🎯 目标肌群：{'/'.join(ex.get('target_muscles', []))}",
        f"⚙️  设备：{ex.get('equipment', '')} | 难度：{ex.get('difficulty', '')}",
        f"📂 动作类型：{ex.get('type', '')}",
        "",
        "📋 动作步骤：",
    ]
    for i, step in enumerate(ex.get("instructions", []), 1):
        lines.append(f"  {i}. {step}")

    lines.append("")
    lines.append("💡 技巧提示：")
    for tip in ex.get("tips", []):
        lines.append(f"  ✅ {tip}")

    lines.append("")
    lines.append("❌ 常见错误：")
    for err in ex.get("common_mistakes", []):
        lines.append(f"  ⚠️  {err}")

    return "\n".join(lines)


@tool
def get_workout_split_info(split_type: str = "") -> str:
    """获取训练分化的详细介绍和选择建议
    参数：
        split_type: 推拉腿/上下肢分化/全身训练/五分化（留空返回概览）
    """
    if not split_type:
        result = ["📊 训练分化类型概览\n"]
        for name, info in _TRAINING_SPLITS.items():
            result.append(f"🔹 {name}")
            result.append(f"   {info['desc']}")
            result.append(f"   频率：{info['weekly_freq']}")
            result.append("")
        result.append("💡 输入具体分化名称获取更详细建议")
        return "\n".join(result)

    for key in _TRAINING_SPLITS:
        if key in split_type or split_type in key:
            info = _TRAINING_SPLITS[key]
            return (
                f"📌 {key}\n"
                f"{'━' * 30}\n"
                f"{info['desc']}\n"
                f"频率：{info['weekly_freq']}\n\n"
                f"👍 适合人群：\n"
                f"{'  • 推拉腿：中级以上，每周能练6天' if '推拉' in key else ''}"
                f"{'  • 上下肢：中级，每周4练' if '上肢' in key else ''}"
                f"{'  • 全身训练：初学者，每周3练' if '全身' in key else ''}"
                f"{'  • 五分化：高级训练者，精细雕琢' if '五分' in key else ''}"
            )

    return f"未找到「{split_type}」，可选：{'/'.join(_TRAINING_SPLITS.keys())}"


@tool
def calculate_one_rep_max(weight_kg: float, reps: int) -> str:
    """根据你某个动作能做多少重量和次数，估算1RM（单次极限重量）
    参数：
        weight_kg: 使用的重量(kg)
        reps: 在该重量下能做的最大次数（1-12）
    """
    if reps < 1 or reps > 12:
        return "次数范围1-12次"
    # Epley formula: 1RM = weight * (1 + 0.0333 * reps)
    rm = weight_kg * (1 + 0.0333 * reps)
    rm = round(rm)

    # 各RM区间
    zones = []
    for target_reps in [1, 3, 5, 8, 10, 12]:
        w = round(rm / (1 + 0.0333 * target_reps))
        zones.append((target_reps, w))

    lines = [
        f"🏋️ 估算结果",
        f"{'━' * 30}",
        f"1RM (单次极限)：{rm} kg",
        f"",
        f"📊 各RM对应重量：",
    ]
    for r, w in zones:
        lines.append(f"  {r}RM → {w} kg")
    lines.extend([
        "",
        "📍 训练参考：",
        f"  增力 (1-5RM)：{zones[0][1]}-{zones[2][1]} kg",
        f"  增肌 (6-12RM)：{zones[3][1]}-{zones[5][1]} kg",
        "",
        "⚠️ 建议在有人保护时测1RM，或根据3-5RM推算更安全",
    ])
    return "\n".join(lines)


# ─── 内部辅助 ─────────────────────────────────────────
def _save_plan_record(record: dict):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    records = json.loads(PLANS_PATH.read_text(encoding="utf-8")) if PLANS_PATH.exists() else []
    record["created_at"] = datetime.now().isoformat()
    records.append(record)
    # 保留最近50条
    records = records[-50:]
    PLANS_PATH.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
