# 个人任务管理 AI Agent

基于 **LangChain + FastAPI + Vue3 + SQLite** 的轻量级 AI 任务管理工具。

## 功能

- 自然语言录入任务，AI 自动提取关键字段并确认
- 复杂任务智能拆解为子任务
- 紧急-重要四象限优先级排序
- 贪心算法自动排期到空闲时段
- 任务开始/截止/逾期多维度提醒
- 每日/每周复盘统计

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue3 + Element Plus + Pinia |
| 后端 | Python + FastAPI |
| Agent | LangChain `create_react_agent` |
| LLM | DeepSeek / Anthropic / 本地模型 |
| 数据库 | SQLite (aiosqlite) |

## 快速开始

### 1. 安装依赖

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置 LLM

设置环境变量：

```bash
# DeepSeek (默认)
export LLM_PROVIDER=deepseek
export LLM_DEEPSEEK_API_KEY=sk-your-key

# 或 Anthropic
export LLM_PROVIDER=anthropic
export LLM_ANTHROPIC_API_KEY=sk-ant-your-key

# 或本地模型 (Ollama)
export LLM_PROVIDER=local
export LLM_LOCAL_BASE_URL=http://localhost:11434/v1
export LLM_LOCAL_MODEL=qwen2.5:7b
```

### 3. 启动后端

```bash
cd backend
source .venv/bin/activate
python run.py
```

访问 http://localhost:8000/docs 查看 Swagger API 文档。

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 使用应用。

## 使用示例

在对话界面输入：

- "周三前完成项目方案，大概3小时，高优先级"
- "明天下午2点参加周会，1小时"
- "我这周有哪些待办任务？"
- "帮我看看今天还有多少时间空余"

AI 会自动提取任务信息并以确认卡片形式展示，确认后任务将自动排期。

## 项目结构

```
task-agent/
├── backend/
│   ├── app/
│   │   ├── agent/        # LangChain Agent (ReAct + 提取器)
│   │   ├── tools/        # LangChain @tool 定义
│   │   ├── services/     # 业务逻辑层
│   │   ├── routes/       # FastAPI 路由
│   │   ├── models/       # SQLAlchemy ORM
│   │   └── schemas/      # Pydantic 校验
│   └── run.py
└── frontend/
    └── src/
        ├── views/        # 5 页面
        ├── components/   # UI 组件
        ├── stores/       # Pinia 状态
        └── api/          # Axios 请求层
```
# task-agent
