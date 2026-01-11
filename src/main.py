"""FastAPI 主应用 - 企业知识库 API 服务."""

import os
from contextlib import asynccontextmanager
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field

from graph.graph import graph

# 加载环境变量
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理."""
    # 启动时执行
    print("🚀 启动企业知识库 API 服务...")
    print(f"📂 文档路径: {os.getenv('DOCUMENT_BASE_PATH', './doc-outside-simulated')}")
    print(f"🤖 模型: {os.getenv('OPENAI_MODEL', 'gpt-4o-mini')}")
    
    yield
    
    # 关闭时执行
    print("👋 关闭企业知识库 API 服务...")


# 创建 FastAPI 应用
app = FastAPI(
    title="企业知识库 API",
    description="基于 LangGraph 的企业知识库智能问答系统",
    version="0.0.1",
    lifespan=lifespan,
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============= 数据模型 =============

class Message(BaseModel):
    """消息模型."""
    
    role: str = Field(..., description="消息角色: user, assistant, system")
    content: str = Field(..., description="消息内容")


class ChatRequest(BaseModel):
    """聊天请求模型."""
    
    message: str = Field(..., description="用户消息", min_length=1)
    history: Optional[List[Message]] = Field(
        default=None,
        description="对话历史（可选）"
    )


class ChatResponse(BaseModel):
    """聊天响应模型."""
    
    response: str = Field(..., description="AI 回复内容")
    tool_calls: Optional[List[dict]] = Field(
        default=None,
        description="使用的工具调用信息（可选）"
    )


class HealthResponse(BaseModel):
    """健康检查响应模型."""
    
    status: str = Field(..., description="服务状态")
    version: str = Field(..., description="版本号")
    document_path: str = Field(..., description="文档路径")


# ============= API 端点 =============

@app.get("/", response_model=dict)
async def root():
    """根路径."""
    return {
        "message": "欢迎使用企业知识库 API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查端点."""
    return HealthResponse(
        status="healthy",
        version="0.0.1",
        document_path=os.getenv("DOCUMENT_BASE_PATH", "./doc-outside-simulated")
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """聊天端点 - 处理用户查询.
    
    Args:
        request: 聊天请求
        
    Returns:
        AI 回复
        
    Raises:
        HTTPException: 处理失败时抛出
    """
    try:
        # 构建消息列表
        messages = []
        
        # 添加历史消息（如果有）
        if request.history:
            for msg in request.history:
                if msg.role == "user":
                    messages.append(HumanMessage(content=msg.content))
                # 可以扩展支持其他消息类型
        
        # 添加当前用户消息
        messages.append(HumanMessage(content=request.message))
        
        # 调用图执行
        result = graph.invoke({"messages": messages})
        
        # 提取最后一个 AI 消息作为回复
        response_content = ""
        from langchain_core.messages import AIMessage
        
        for msg in reversed(result["messages"]):
            if isinstance(msg, AIMessage) and msg.content:
                response_content = msg.content
                break
        
        if not response_content:
            response_content = "抱歉，我无法生成回复。请稍后再试。"
        
        # 提取工具调用信息（如果有）
        tool_calls = None
        last_ai_message = None
        for msg in result["messages"]:
            if isinstance(msg, AIMessage) and hasattr(msg, 'tool_calls') and msg.tool_calls:
                last_ai_message = msg
        
        if last_ai_message and last_ai_message.tool_calls:
            tool_calls = [
                {
                    "name": tc.get("name"),
                    "args": tc.get("args")
                }
                for tc in last_ai_message.tool_calls
            ]
        
        return ChatResponse(
            response=response_content,
            tool_calls=tool_calls
        )
        
    except Exception as e:
        print(f"❌ 处理聊天请求时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"处理请求失败: {str(e)}")


# ============= 启动配置 =============

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
