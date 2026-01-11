# 企业知识库 Agent 后端

基于 LangGraph 的企业知识库智能问答系统，通过 Agent 架构实现文档检索和智能对话。

## 🌟 特性

- ✅ **LangGraph 驱动**: 使用 LangGraph 构建智能 Agent 工作流
- ✅ **渐进式 Skills 加载**: 三级加载机制，按需加载技能和资源
- ✅ **中间件架构**: 通过中间件动态加载 Tools 和 Skills
- ❌ **FastAPI 接口**: RESTful API 接口，支持 HTTP 调用
- ✅ **文档检索**: 支持关键词搜索、文件读取、目录浏览
- ✅ **模块化设计**: 清晰的目录结构，易于扩展

## 📁 项目结构

```
Agentic-Skill-Backend/
├── graph/                      # LangGraph 核心
│   ├── graph.py               # 图定义和编排
│   ├── langgraph.json        # LangGraph 配置
│   ├── prompts/              # 提示词模板
│   │   └── system_prompt.md
│   ├── skills/               # Skills 技能库
│   │   └── document_query/   # 文档查询技能
│   │       └── SKILL.md
│   ├── tools/                # 工具层
│   │   ├── document_retriever.py  # 文档检索工具
│   │   └── __init__.py
│   └── middleware/           # 中间件层
│       ├── skill_loader.py   # Skill 加载器
│       └── tool_loader.py    # Tool 加载器
├── src/                       # 应用层
│   └── main.py               # FastAPI 主应用
├── doc-outside-simulated/    # 模拟文档库
│   ├── HR部/
│   └── 公共知识/
├── pyproject.toml            # 项目配置
└── .env.example              # 环境变量模板

```

## 🚀 快速开始

### 1. 安装依赖

使用 uv (推荐):
```bash
uv sync
```
或者

```
make install
```

### 2. 配置环境变量

复制 `.env.example` 并重命名为 `.env`:
```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 OpenAI API Key:
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=https://api.chatanywhere.tech/v1
OPENAI_MODEL=gpt-4o-mini
```

### 3. 启动服务

或启动:
```bash
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

```
make dev
```


### 4. 访问 API

- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **聊天接口**: POST http://localhost:8000/chat

## 📝 API 使用示例

### 发送聊天请求

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "公司有哪些培训资料？"
  }'
```

## 🏗️ 架构说明

### Skills 渐进式加载

本项目实现了三级渐进式加载机制：

1. **Level 1 - 元数据**: 启动时加载所有 Skills 的 name 和 description
2. **Level 2 - 指令**: Agent 需要时加载完整的 SKILL.md 文件
3. **Level 3 - 资源**: 按需加载额外的资源文件（如示例、脚本等）

### Tools 和 Skills 关系

- **Tools**: 具体的执行单元（如文档搜索、文件读取）
- **Skills**: 使用 Tools 的方法论和策略（如文档查询技能）

### 中间件层

中间件负责：
- 自动发现和注册 Tools
- 加载和管理 Skills
- 向 Agent 提供动态能力