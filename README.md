# 健身Agent 🏋️ — 多Agent智能健身教练系统

> 一个基于 **LangChain + DeepSeek** 的多Agent健身教练系统，包含 Supervisor 路由和 4 个专业 Agent。

---

## ✨ 系统架构

```
用户输入
    │
    ▼
┌──────────────────────────────────────────────────┐
│  Supervisor (路由分发)                             │
│  分析用户意图 → 分配到对应 Agent                   │
└────────┬─────────┬─────────┬─────────┬───────────┘
         │         │         │         │
    ┌────┴──┐ ┌───┴────┐ ┌──┴────┐ ┌──┴──────┐
    │训练教练│ │ 营养师  │ │进度追踪│ │ 健康顾问  │
    │Agent   │ │Agent   │ │Agent   │ │Agent     │
    └───┬───┘ └───┬────┘ └───┬───┘ └───┬──────┘
        │         │          │          │
    ┌───┴───┐ ┌───┴────┐ ┌──┴────┐ ┌──┴──────┐
    │5个工具 │ │4个工具  │ │5个工具 │ │5个工具   │
    └───────┘ └────────┘ └───────┘ └─────────┘
                                          │
    ┌──────────────────────────────────────┘
    ▼
┌──────────────────────────────────────────────┐
│  通用 Agent (fallback)                        │
│  处理综合问题 / 需要多Agent协同的场景           │
└──────────────────────────────────────────────┘
```

### Agent 团队

| Agent | 角色 | 核心能力 |
|-------|------|----------|
| 🏋️ **训练教练** | Workout Coach | 训练计划、动作指导、1RM计算、训练分化推荐 |
| 🥩 **营养师** | Nutritionist | BMR/TDEE计算、食谱推荐、饮食分析、宏量营养素分配 |
| 📊 **进度追踪** | Progress Tracker | 训练记录、身体指标、统计分析、趋势报告 |
| 💚 **健康顾问** | Health Advisor | 恢复评估、热身拉伸、伤病预防、睡眠建议 |
| 🧠 **通用顾问** | General Assistant | 综合健身知识、多领域问题 |

---

## 🚀 快速开始

### 前置要求

- Python 3.9+
- Node.js 18+
- DeepSeek API Key

### 1. 后端启动

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的 DEEPSEEK_API_KEY

# 启动服务
python main.py
```

后端默认运行在 `http://localhost:8010`

### 2. 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端默认运行在 `http://localhost:3000`（自动代理 API 到 8010）

---

## 📡 API 文档

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/health` | 健康检查 |
| `POST` | `/api/chat` | 发送消息给多Agent系统 |
| `GET` | `/api/user/{user_id}` | 获取用户档案 |
| `POST` | `/api/user/{user_id}` | 创建用户档案 |
| `PUT` | `/api/user/{user_id}` | 更新用户档案 |
| `POST` | `/api/workout` | 手动记录训练 |
| `GET` | `/api/workout/{user_id}` | 获取训练记录列表 |
| `GET` | `/api/workout/stats/{user_id}` | 获取训练统计 |
| `POST` | `/api/metrics` | 记录身体指标 |
| `GET` | `/api/metrics/{user_id}` | 获取身体指标历史 |
| `GET` | `/api/metrics/latest/{user_id}` | 获取最新指标 |
| `GET` | `/api/chat/history/{user_id}` | 获取对话历史 |
| `GET` | `/api/system/status` | 系统状态总览 |
| `POST` | `/api/tools/call` | 直接调用工具 |

---

## 🛠 技术栈

| 组件 | 技术 |
|------|------|
| **AI框架** | LangChain (Tool Calling Agent) |
| **LLM** | DeepSeek Chat (deepseek-chat) |
| **后端** | FastAPI + Uvicorn |
| **数据库** | SQLite (WAL模式) |
| **前端** | Vue 3 + Vite + Vue Router |
| **HTTP** | Axios |

### 项目结构

```
健身Agent/
├── backend/
│   ├── agents/              # 多Agent系统
│   │   ├── supervisor.py    # 路由分发 Agent
│   │   ├── workout_agent.py # 训练教练
│   │   ├── nutrition_agent.py # 营养师
│   │   ├── progress_agent.py  # 进度追踪
│   │   └── health_agent.py    # 健康顾问
│   ├── tools/               # LangChain 工具
│   │   ├── workout_tools.py # 训练相关工具 (5个)
│   │   ├── nutrition_tools.py # 营养相关工具 (4个)
│   │   ├── progress_tools.py  # 进度追踪工具 (5个)
│   │   └── health_tools.py    # 健康恢复工具 (5个)
│   ├── data/                # 数据文件
│   │   ├── exercises.json   # 30个训练动作库
│   │   ├── meals.json       # 15个食谱模板
│   │   ├── fitness_knowledge.json # 知识库
│   │   └── fitness.db       # SQLite数据库(自动生成)
│   ├── database.py          # 数据库层
│   ├── models.py            # Pydantic数据模型
│   ├── agent_system.py      # 多Agent协调器
│   ├── main.py              # FastAPI入口
│   └── config.py            # 配置文件
├── frontend/
│   └── src/
│       ├── components/      # Vue组件
│       │   ├── ChatView.vue        # AI对话(含Agent来源显示)
│       │   ├── WorkoutPlanner.vue  # 训练计划页
│       │   ├── NutritionCalculator.vue # 营养计算页
│       │   ├── ProgressTracking.vue    # 进度追踪页
│       │   └── HealthRecovery.vue      # 健康顾问页
│       └── router/index.js  # 路由配置
└── README.md
```

---

## ⚙️ 配置

### 环境变量

创建 `.env` 文件：

```env
DEEPSEEK_API_KEY=your_api_key_here
```

### DeepSeek API Key 获取

1. 访问 [DeepSeek 官网](https://platform.deepseek.com/) 注册账号
2. 进入 API Keys 页面创建 API Key
3. 填入 `.env` 文件的 `DEEPSEEK_API_KEY` 字段

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个项目！

## 📄 许可证

MIT License
