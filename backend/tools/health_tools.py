"""健康与恢复工具 — 恢复建议、热身冷却、伤病预防"""
from __future__ import annotations
import random
from datetime import datetime
from langchain_core.tools import tool


@tool
def assess_recovery(
    sleep_hours: float = 7.0,
    soreness_level: int = 5,
    stress_level: int = 5,
    last_workout_intensity: str = "中等",
    nutrition_quality: str = "中等",
) -> str:
    """评估身体恢复状态，给出今日训练建议
    参数：
        sleep_hours: 昨晚睡眠小时数 (4-10)
        soreness_level: 肌肉酸痛程度 1-10 (1=不酸, 10=极酸)
        stress_level: 压力水平 1-10 (1=轻松, 10=极大压力)
        last_workout_intensity: 上次训练强度 低/中等/高
        nutrition_quality: 营养质量 差/中等/好
    """
    # 恢复分数 0-10
    score = 10.0

    # 睡眠
    if sleep_hours < 5:
        score -= 3
    elif sleep_hours < 6:
        score -= 2
    elif sleep_hours < 7:
        score -= 1
    else:
        score += 0.5

    # 酸痛
    if soreness_level >= 8:
        score -= 3
    elif soreness_level >= 6:
        score -= 1.5
    elif soreness_level >= 4:
        score -= 0.5

    # 压力
    if stress_level >= 8:
        score -= 2
    elif stress_level >= 6:
        score -= 1
    elif stress_level <= 3:
        score += 0.5

    # 上次强度
    if last_workout_intensity == "高":
        score -= 1
    elif last_workout_intensity == "低":
        score += 0.5

    # 营养
    if nutrition_quality == "差":
        score -= 1.5
    elif nutrition_quality == "好":
        score += 0.5

    score = max(0, min(10, score))

    # 建议
    if score >= 8:
        suggestion = "✅ 状态很好！可以进行高强度训练，冲击大重量"
        color = "🟢"
    elif score >= 6:
        suggestion = "👍 状态不错，建议中高强度训练，注意热身"
        color = "🟡"
    elif score >= 4:
        suggestion = "⚠️ 恢复一般，建议降低强度或做不同部位，可以做些低强度有氧"
        color = "🟠"
    else:
        suggestion = "🔴 恢复不足，建议休息一天或只做轻松有氧和拉伸"
        color = "🔴"

    return (
        f"🔄 恢复评估\n"
        f"{'━' * 30}\n"
        f"💤 睡眠：{sleep_hours}h\n"
        f"🤕 肌肉酸痛：{soreness_level}/10\n"
        f"😰 压力水平：{stress_level}/10\n"
        f"🏋️  上次强度：{last_workout_intensity}\n"
        f"🍽️  营养质量：{nutrition_quality}\n"
        f"\n{color} 恢复评分：{score:.1f}/10\n"
        f"{suggestion}\n"
        f"\n📎 小贴士：{'早点休息，明天再练' if score < 4 else '多喝水、拉伸、保证睡眠'}"
    )


# ─── 热身方案 ──────────────────────────────────────────
_WARM_UP_GENERAL = [
    "原地慢跑 3分钟",
    "肩关节环绕 向前向后各15次",
    "手臂摆动 前后各15次",
    "躯干转体 左右各15次",
    "髋关节环绕 左右各10次",
    "弓步蹲转体 每侧8次",
    "深蹲自重 10次",
    "开合跳 30秒",
]

_WARM_UP_UPPER = [
    "肩部环绕 前后各15次",
    "弹力带肩外旋 2×15",
    "手臂前后摆动 15次",
    "猫牛式脊柱活动 10次",
    "自重俯卧撑 10次（渐进式）",
    "轻重量卧推/推举 2×15（空杆或最轻哑铃）",
]

_WARM_UP_LOWER = [
    "腿部摆动 前后各15次",
    "侧弓步 每侧10次",
    "自重深蹲 15次",
    "髋关节4字活动 每侧10次",
    "站姿腘绳肌拉伸 每侧10秒",
    "小腿提踵 15次",
]

_COOLDOWN_STRETCHES = [
    "胸部拉伸（门框拉伸） 每侧30秒",
    "背阔肌拉伸（悬挂或侧弯） 每侧30秒",
    "腘绳肌拉伸 每侧30秒",
    "股四头肌拉伸 每侧30秒",
    "臀肌拉伸（4字拉伸） 每侧30秒",
    "肩部拉伸 每侧30秒",
    "猫牛式脊柱活动 10次",
]


@tool
def get_warmup_routine(focus: str = "全身", available_minutes: int = 8) -> str:
    """获取训练前的热身方案
    参数：
        focus: 全身/上肢/下肢（根据今日训练部位选择）
        available_minutes: 可用时间(分钟)
    """
    if focus == "上肢":
        pool = _WARM_UP_UPPER
    elif focus == "下肢":
        pool = _WARM_UP_LOWER
    else:
        pool = _WARM_UP_GENERAL

    # 根据时间选择项目
    items_per_min = max(2, available_minutes)
    selected = pool[:items_per_min]

    lines = [
        f"🏃 训练前热身方案（{focus} | {available_minutes}分钟）",
        f"{'━' * 35}",
    ]
    for item in selected:
        lines.append(f"  ✅ {item}")

    lines.extend([
        "",
        "💡 热身要点：",
        "  • 热身应该出薄汗但不要消耗太多体力",
        "  • 正式组前用轻重量做1-2组激活组",
        "  • 冬天热身时间适当延长",
        "  • 静态拉伸放到训练后，训练前只做动态热身",
    ])
    return "\n".join(lines)


@tool
def get_cooldown_routine(had_cardio: bool = False) -> str:
    """获取训练后的冷却拉伸方案
    参数：
        had_cardio: 是否做了有氧（影响冷却建议）
    """
    lines = [
        "🧘 训练后冷却方案",
        f"{'━' * 35}",
    ]

    if had_cardio:
        lines.extend([
            "🏃 有氧冷却：",
            "  • 慢走 3-5分钟，让心率逐渐下降",
            "  • 不要突然停下，防止血液淤积",
            "",
        ])

    lines.append("🧘 静态拉伸（每个动作保持15-30秒，不要弹振）：")
    for stretch in _COOLDOWN_STRETCHES:
        lines.append(f"  ✅ {stretch}")

    lines.extend([
        "",
        "💡 拉伸要点：",
        "  • 拉伸到轻微牵拉感即可，不要到疼痛",
        "  • 保持均匀呼吸",
        "  • 趁肌肉还暖和时拉伸效果最好",
    ])
    return "\n".join(lines)


# ─── 伤病预防 ──────────────────────────────────────────
_COMMON_INJURIES = {
    "下背痛": {
        "cause": "久坐+核心弱+硬拉深蹲动作不当",
        "prevention": [
            "强化核心（平板支撑、死虫式）",
            "坐姿1小时起来活动5分钟",
            "硬拉和深蹲全程保持背部挺直",
            "髋关节灵活性训练"
        ],
        "warning_signs": ["下背部持续钝痛", "弯腰时刺痛", "久坐后加重"],
    },
    "肩峰撞击": {
        "cause": "卧推/推举动作不规范+胸肌过紧背肌弱",
        "prevention": [
            "面拉、外旋等肩后束训练每周2次",
            "卧推时肩胛骨收紧",
            "避免杠铃落点过高",
            "胸肌拉伸每天做"
        ],
        "warning_signs": ["抬臂过头时肩前侧疼痛", "卧推时肩关节咔哒声", "侧睡压肩疼"],
    },
    "膝痛（髌骨软化）": {
        "cause": "股四头肌内侧弱+膝内扣+深蹲动作不良",
        "prevention": [
            "深蹲时膝盖对准脚尖方向",
            "强化内侧股四头肌（末端伸膝）",
            "避免膝盖过度超越脚尖",
            "大腿前后侧力量平衡训练"
        ],
        "warning_signs": ["上下楼梯时膝前痛", "久坐站起时膝僵硬", "深蹲时膝咔哒声"],
    },
    "网球肘/高尔夫球肘": {
        "cause": "前臂肌群过度使用+手腕屈伸力量不平衡",
        "prevention": [
            "训练前后拉伸前臂",
            "腕屈伸力量训练",
            "不要长时间握手机/鼠标一个姿势",
            "引体向上时用助力带降低前臂负荷"
        ],
        "warning_signs": ["握拳或拧毛巾时肘痛", "手肘外侧/内侧压痛", "握力下降"],
    },
}


@tool
def get_injury_prevention_tips(body_part: str = "") -> str:
    """获取常见运动伤病的预防建议
    参数：
        body_part: 身体部位关键词（下背/肩/膝/肘/腕），留空返回概览
    """
    if not body_part:
        lines = ["⚠️ 常见运动伤病预防指南\n"]
        for name, info in _COMMON_INJURIES.items():
            lines.append(f"🔹 {name}")
            lines.append(f"   成因：{info['cause']}")
            lines.append(f"   关键预防：{info['prevention'][0]}")
            lines.append("")
        lines.append("📌 输入具体部位获取详细预防方案（下背/肩/膝/肘）")
        return "\n".join(lines)

    # 匹配
    matched = None
    for key, info in _COMMON_INJURIES.items():
        if body_part in key or body_part in key.replace(" ", ""):
            matched = (key, info)
            break

    if not matched:
        return f"未找到「{body_part}」，可选：{'/'.join(_COMMON_INJURIES.keys())}"

    name, info = matched
    lines = [
        f"⚠️ {name} 预防指南",
        f"{'━' * 35}",
        f"📌 常见成因：{info['cause']}",
        "",
        "🛡️ 预防措施：",
    ]
    for tip in info["prevention"]:
        lines.append(f"  ✅ {tip}")

    lines.extend(["", "🚨 警示信号："])
    for sign in info["warning_signs"]:
        lines.append(f"  ⚠️  {sign}")

    lines.extend([
        "",
        "📎 重要提示：",
        "  • 已经出现持续疼痛建议就医",
        "  • 轻微不适先休息3-5天",
        "  • 恢复训练从50%强度开始",
        "  • 冰敷15分钟/次，每天3-4次（适用于急性期）",
    ])
    return "\n".join(lines)


@tool
def get_sleep_recovery_advice(sleep_hours: float = 7.0, sleep_quality: str = "中等") -> str:
    """获取睡眠和恢复建议
    参数：
        sleep_hours: 平均睡眠时长
        sleep_quality: 好/中等/差
    """
    tips = []

    if sleep_hours < 6:
        tips.append("🔴 严重睡眠不足，影响肌肉恢复和激素分泌，优先解决睡眠问题")
        tips.append("  • 每天固定作息时间（包括周末）")
        tips.append("  • 睡前1小时远离屏幕")
        tips.append("  • 卧室温度18-22度最宜")
        tips.append("  • 咖啡因下午2点后不喝")
    elif sleep_hours < 7:
        tips.append("🟡 睡眠偏少，可以再增加一些")
        tips.append("  • 目标是7-9小时")
        tips.append("  • 午间小睡20分钟有助于恢复")

    if sleep_quality == "差":
        tips.append("😴 睡眠质量需要改善：")
        tips.append("  • 睡前做5分钟腹式呼吸或冥想")
        tips.append("  • 保持黑暗安静的睡眠环境")
        tips.append("  • 睡前不要吃大餐或大量喝水")
        tips.append("  • 镁补充剂可能有助于改善睡眠质量")
    elif sleep_quality == "好":
        tips.append("✅ 睡眠质量不错，继续保持！")

    lines = [
        "💤 睡眠恢复建议",
        f"{'━' * 35}",
        f"⏱️  平均睡眠：{sleep_hours}h",
        f"📊 睡眠质量：{sleep_quality}",
        "",
    ]
    lines.extend(tips)

    if not tips:
        lines.append("👍 睡眠状态良好，继续坚持规律作息")

    lines.extend([
        "",
        "📎 恢复小贴士：",
        "  • 睡前补充酪蛋白或希腊酸奶有助于夜间肌肉合成",
        "  • 深度睡眠阶段是生长激素分泌高峰",
        "  • 休息日做低强度活动促进血液循环",
        "  • 按摩/泡沫轴可以缓解肌肉紧张",
    ])
    return "\n".join(lines)
