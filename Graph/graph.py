"""LangGraph 核心图定义 - 企业知识库 Agent."""

import os
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, add_messages
from langgraph.prebuilt import ToolNode

from graph.middleware import get_skill_loader, get_tool_loader

# 加载环境变量
load_dotenv()


# 定义状态
class AgentState(TypedDict):
    """Agent 的状态定义."""
    
    messages: Annotated[list[BaseMessage], add_messages]
    """对话消息历史"""


def load_system_prompt() -> str:
    """加载系统提示词并注入 Skills 和 Tools 信息.
    
    Returns:
        完整的系统提示词
    """
    # 读取基础提示词
    prompt_file = Path(__file__).parent / "prompts" / "system_prompt.md"
    
    if prompt_file.exists():
        with open(prompt_file, 'r', encoding='utf-8') as f:
            base_prompt = f.read()
    else:
        base_prompt = "你是一个企业知识库助手。"
    
    # 获取 Skills 摘要
    skill_loader = get_skill_loader()
    skills_summary = skill_loader.get_skills_summary()
    
    # 获取 Tools 描述
    tool_loader = get_tool_loader()
    tools_description = tool_loader.get_tool_descriptions()
    
    # 组合完整提示词
    full_prompt = f"""{base_prompt}

{skills_summary}

{tools_description}

## 工作流程提示

1. 当用户提出问题时，首先判断是否需要使用 document_query 技能
2. 如果需要，根据技能说明选择合适的工具和策略
3. 优先使用 search_documents 查找相关文档
4. 使用 read_document 获取文档内容
5. 必要时使用 list_documents 浏览目录结构
6. **关键步骤**: 在获取文档内容后，你必须：
   - 仔细阅读和理解文档内容
   - 提取与用户问题相关的关键信息
   - 用简洁清晰的语言重新组织答案
   - 绝对不要直接返回工具返回的原始文档内容
7. 最后以专业、友好的方式向用户提供总结后的答案
"""
    
    return full_prompt


def create_agent_node(llm):
    """创建 Agent 节点.
    
    Args:
        llm: 语言模型实例
        
    Returns:
        Agent 节点函数
    """
    system_prompt = load_system_prompt()
    
    def agent_node(state: AgentState) -> AgentState:
        """Agent 节点 - 调用 LLM 决定下一步行动.
        
        Args:
            state: 当前状态
            
        Returns:
            更新后的状态
        """
        messages = state["messages"]
        
        # 添加系统提示词（仅在第一条消息时）
        if len(messages) == 1:
            messages = [
                {"role": "system", "content": system_prompt},
                *messages
            ]
        
        # 调用 LLM
        response = llm.invoke(messages)
        
        return {"messages": [response]}
    
    return agent_node


def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """判断是否继续执行工具调用.
    
    Args:
        state: 当前状态
        
    Returns:
        "tools" 如果需要调用工具，否则 "end"
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    # 如果最后一条消息包含工具调用，继续执行
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    
    return "end"


def create_graph():
    """创建并编译 LangGraph 图.
    
    Returns:
        编译后的图实例
    """
    # 初始化 LLM
    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
        temperature=0,
    )
    
    # 获取工具
    tool_loader = get_tool_loader()
    tools = tool_loader.get_tools()
    
    # 绑定工具到 LLM
    llm_with_tools = llm.bind_tools(tools)
    
    # 创建图
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("agent", create_agent_node(llm_with_tools))
    workflow.add_node("tools", ToolNode(tools))
    
    # 设置入口点
    workflow.set_entry_point("agent")
    
    # 添加条件边
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": "__end__",
        }
    )
    
    # 添加从工具回到 agent 的边
    workflow.add_edge("tools", "agent")
    
    # 编译图
    graph = workflow.compile()
    
    return graph


# 创建并导出图实例
graph = create_graph()
