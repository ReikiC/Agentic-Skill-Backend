"""Tool 加载器中间件 - 管理和加载工具."""

from typing import List

from langchain_core.tools import BaseTool

from graph.tools import get_all_tools


class ToolLoader:
    """Tool 加载器 - 管理所有可用工具."""
    
    def __init__(self):
        """初始化 Tool 加载器."""
        self.tools = []
        self._load_tools()
    
    def _load_tools(self):
        """加载所有可用工具."""
        self.tools = get_all_tools()
    
    def get_tools(self) -> List[BaseTool]:
        """获取所有工具列表.
        
        Returns:
            工具对象列表
        """
        return self.tools
    
    def get_tool_names(self) -> List[str]:
        """获取所有工具名称列表.
        
        Returns:
            工具名称列表
        """
        return [tool.name for tool in self.tools]
    
    def get_tool_descriptions(self) -> str:
        """获取所有工具的描述信息.
        
        Returns:
            格式化的工具描述文本
        """
        if not self.tools:
            return "当前没有可用的工具。"
        
        descriptions = "## 可用工具 (Available Tools)\n\n"
        
        for idx, tool in enumerate(self.tools, 1):
            descriptions += f"### {idx}. {tool.name}\n"
            descriptions += f"{tool.description}\n\n"
        
        return descriptions


# 全局单例
_tool_loader = None


def get_tool_loader() -> ToolLoader:
    """获取全局 ToolLoader 实例.
    
    Returns:
        ToolLoader 实例
    """
    global _tool_loader
    if _tool_loader is None:
        _tool_loader = ToolLoader()
    return _tool_loader
