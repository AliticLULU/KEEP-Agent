"""SQLite 数据库层 — 用户/训练/指标持久化"""
from __future__ import annotations
import json
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional
from models import (
    UserProfile, WorkoutSession, BodyMetrics,
    ConversationSession, ConversationMessage,
)

DB_DIR = Path(__file__).parent / "data"
DB_PATH = DB_DIR / "fitness.db"
DB_DIR.mkdir(parents=True, exist_ok=True)


# ─── 初始化 ────────────────────────────────────────────
def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """初始化数据库表结构"""
    conn = get_conn()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                nickname TEXT DEFAULT '',
                age INTEGER DEFAULT 25,
                weight_kg REAL DEFAULT 70.0,
                height_cm REAL DEFAULT 175.0,
                gender TEXT DEFAULT '男',
                activity_level TEXT DEFAULT '中度运动',
                fitness_goal TEXT DEFAULT '增肌',
                experience_level TEXT DEFAULT '中级',
                available_equipment TEXT DEFAULT '健身房',
                medical_conditions TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS workout_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL REFERENCES users(user_id),
                date TEXT NOT NULL,
                title TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                exercises TEXT DEFAULT '[]',
                perceived_effort INTEGER DEFAULT 7,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS body_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL REFERENCES users(user_id),
                date TEXT NOT NULL,
                weight_kg REAL NOT NULL,
                body_fat_pct REAL,
                waist_cm REAL,
                chest_cm REAL,
                arm_cm REAL,
                thigh_cm REAL,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS diet_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL REFERENCES users(user_id),
                date TEXT NOT NULL,
                meals_data TEXT DEFAULT '[]',
                total_calories INTEGER DEFAULT 0,
                total_protein_g REAL DEFAULT 0,
                total_carbs_g REAL DEFAULT 0,
                total_fat_g REAL DEFAULT 0,
                water_ml INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                agent_source TEXT DEFAULT '',
                timestamp TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_workout_user_date ON workout_sessions(user_id, date);
            CREATE INDEX IF NOT EXISTS idx_metrics_user_date ON body_metrics(user_id, date);
            CREATE INDEX IF NOT EXISTS idx_diet_user_date ON diet_logs(user_id, date);
            CREATE INDEX IF NOT EXISTS idx_conv_user ON conversations(user_id, timestamp);
        """)
        conn.commit()
    finally:
        conn.close()


# ─── 用户 CRUD ─────────────────────────────────────────
def get_user(user_id: str) -> Optional[UserProfile]:
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        if row:
            return UserProfile(**dict(row))
        return None
    finally:
        conn.close()


def create_user(profile: UserProfile) -> UserProfile:
    conn = get_conn()
    try:
        now = datetime.now().isoformat()
        conn.execute("""
            INSERT OR REPLACE INTO users
            (user_id, nickname, age, weight_kg, height_cm, gender,
             activity_level, fitness_goal, experience_level,
             available_equipment, medical_conditions, created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (profile.user_id, profile.nickname, profile.age,
              profile.weight_kg, profile.height_cm, profile.gender,
              profile.activity_level, profile.fitness_goal,
              profile.experience_level, profile.available_equipment,
              profile.medical_conditions, now, now))
        conn.commit()
        return profile
    finally:
        conn.close()


def update_user(user_id: str, updates: dict) -> Optional[UserProfile]:
    """部分更新用户字段"""
    if not updates:
        return get_user(user_id)
    updates["updated_at"] = datetime.now().isoformat()
    sets = ", ".join(f"{k}=?" for k in updates)
    vals = list(updates.values()) + [user_id]
    conn = get_conn()
    try:
        conn.execute(f"UPDATE users SET {sets} WHERE user_id=?", vals)
        conn.commit()
        return get_user(user_id)
    finally:
        conn.close()


# ─── 训练记录 ─────────────────────────────────────────
def save_workout(session: WorkoutSession) -> int:
    conn = get_conn()
    try:
        cur = conn.execute("""
            INSERT INTO workout_sessions
            (user_id, date, title, duration_minutes, exercises,
             perceived_effort, notes, created_at)
            VALUES (?,?,?,?,?,?,?,?)
        """, (session.user_id, session.date, session.title,
              session.duration_minutes,
              json.dumps([e.model_dump() for e in session.exercises], ensure_ascii=False),
              session.perceived_effort, session.notes,
              session.created_at.isoformat()))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_workouts(user_id: str, limit: int = 20) -> list[dict]:
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT * FROM workout_sessions
            WHERE user_id=? ORDER BY date DESC, id DESC LIMIT ?
        """, (user_id, limit)).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            d["exercises"] = json.loads(d["exercises"]) if isinstance(d["exercises"], str) else d["exercises"]
            result.append(d)
        return result
    finally:
        conn.close()


def get_workout_stats(user_id: str) -> dict:
    """训练统计数据"""
    conn = get_conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) as cnt FROM workout_sessions WHERE user_id=?", (user_id,)
        ).fetchone()["cnt"]

        total_min = conn.execute(
            "SELECT COALESCE(SUM(duration_minutes),0) as mins FROM workout_sessions WHERE user_id=?",
            (user_id,)
        ).fetchone()["mins"]

        recent_7 = conn.execute("""
            SELECT COUNT(*) as cnt FROM workout_sessions
            WHERE user_id=? AND date >= date('now', '-7 days')
        """, (user_id,)).fetchone()["cnt"]

        # 连续训练天数（当前连续）
        streak = 0
        rows = conn.execute("""
            SELECT DISTINCT date FROM workout_sessions
            WHERE user_id=? ORDER BY date DESC
        """, (user_id,)).fetchall()
        if rows:
            from datetime import date, timedelta
            today = date.today()
            dates = sorted(set(r["date"] for r in rows), reverse=True)
            check = today
            for d in dates:
                if d == check.isoformat():
                    streak += 1
                    check -= timedelta(days=1)
                else:
                    break

        # 各部位训练频率
        muscle_counts = {}
        rows2 = conn.execute("""
            SELECT exercises FROM workout_sessions WHERE user_id=?
        """, (user_id,)).fetchall()
        for r in rows2:
            exercises = json.loads(r["exercises"]) if isinstance(r["exercises"], str) else r["exercises"]
            for ex in exercises:
                mg = ex.get("muscle_group", "其他")
                muscle_counts[mg] = muscle_counts.get(mg, 0) + 1

        return {
            "total_workouts": total,
            "total_minutes": total_min,
            "recent_7_days": recent_7,
            "current_streak": streak,
            "muscle_distribution": muscle_counts,
        }
    finally:
        conn.close()


# ─── 身体指标 ─────────────────────────────────────────
def save_body_metrics(metrics: BodyMetrics) -> int:
    conn = get_conn()
    try:
        cur = conn.execute("""
            INSERT INTO body_metrics
            (user_id, date, weight_kg, body_fat_pct, waist_cm,
             chest_cm, arm_cm, thigh_cm, notes, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (metrics.user_id, metrics.date, metrics.weight_kg,
              metrics.body_fat_pct, metrics.waist_cm,
              metrics.chest_cm, metrics.arm_cm, metrics.thigh_cm,
              metrics.notes, metrics.created_at.isoformat()))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_body_metrics(user_id: str, limit: int = 30) -> list[dict]:
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT * FROM body_metrics
            WHERE user_id=? ORDER BY date DESC LIMIT ?
        """, (user_id, limit)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_latest_metrics(user_id: str) -> Optional[dict]:
    conn = get_conn()
    try:
        row = conn.execute("""
            SELECT * FROM body_metrics
            WHERE user_id=? ORDER BY date DESC LIMIT 1
        """, (user_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


# ─── 聊天记录 ─────────────────────────────────────────
def save_message(user_id: str, role: str, content: str, agent_source: str = ""):
    conn = get_conn()
    try:
        conn.execute("""
            INSERT INTO conversations (user_id, role, content, agent_source, timestamp)
            VALUES (?,?,?,?,?)
        """, (user_id, role, content, agent_source, datetime.now().isoformat()))
        conn.commit()
    finally:
        conn.close()


def get_recent_messages(user_id: str, limit: int = 20) -> list[dict]:
    conn = get_conn()
    try:
        rows = conn.execute("""
            SELECT * FROM conversations
            WHERE user_id=? ORDER BY timestamp DESC LIMIT ?
        """, (user_id, limit)).fetchall()
        return list(reversed([dict(r) for r in rows]))
    finally:
        conn.close()


def get_conversation_summary(user_id: str) -> str:
    """生成对话摘要（最近的对话主题）"""
    msgs = get_recent_messages(user_id, 10)
    if not msgs:
        return ""
    topics = []
    for m in msgs:
        if m["role"] == "user":
            topics.append(m["content"][:50])
    return " | ".join(topics[-5:])


# ─── 启动时初始化 ────────────────────────────────────
init_db()
