"""工具模块 - 导出所有可用的工具."""

from graph.tools.document_retriever import (
    list_documents,
    read_document,
    read_file,
    search_documents,
)

__all__ = [
    "search_documents",
    "read_document",
    "list_documents",
    "read_file",
]


def get_all_tools():
    """获取所有可用的工具列表.
    
    Returns:
        工具对象列表
    """
    return [
        search_documents,
        read_document,
        list_documents,
        read_file,
    ]
