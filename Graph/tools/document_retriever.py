"""文档检索工具 - 用于从本地文件系统检索文档内容."""

import os
from pathlib import Path
from typing import Annotated

from langchain_core.tools import tool

# 项目根目录（用于 read_file 工具）
PROJECT_ROOT = Path(__file__).parent.parent.parent


@tool
def search_documents(query: Annotated[str, "搜索关键词或问题"]) -> str:
    """在文档库中搜索相关文档。
    
    根据用户的查询关键词，在文档库中查找相关的文档。
    支持按文件名、路径或内容搜索。
    
    Args:
        query: 用户的搜索关键词或问题
        
    Returns:
        找到的文档列表和简要信息
    """
    doc_base = os.getenv("DOCUMENT_BASE_PATH", "./doc-outside-simulated")
    base_path = Path(doc_base)
    
    if not base_path.exists():
        return f"错误：文档库路径不存在: {doc_base}"
    
    results = []
    query_lower = query.lower()
    
    # 遍历所有 markdown 文件
    for md_file in base_path.rglob("*.md"):
        try:
            # 获取相对路径
            relative_path = md_file.relative_to(base_path)
            file_path_str = str(relative_path)
            
            # 按文件名搜索
            if query_lower in md_file.name.lower():
                results.append({
                    "path": file_path_str,
                    "name": md_file.name,
                    "match_type": "文件名匹配"
                })
                continue
            
            # 按路径搜索
            if query_lower in file_path_str.lower():
                results.append({
                    "path": file_path_str,
                    "name": md_file.name,
                    "match_type": "路径匹配"
                })
                continue
            
            # 按内容搜索
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if query_lower in content.lower():
                    # 提取匹配的上下文
                    lines = content.split('\n')
                    for i, line in enumerate(lines):
                        if query_lower in line.lower():
                            context_start = max(0, i - 1)
                            context_end = min(len(lines), i + 2)
                            context = '\n'.join(lines[context_start:context_end])
                            results.append({
                                "path": file_path_str,
                                "name": md_file.name,
                                "match_type": "内容匹配",
                                "context": context[:200] + "..." if len(context) > 200 else context
                            })
                            break
        except Exception as e:
            continue
    
    if not results:
        return f"未找到与 '{query}' 相关的文档。请尝试其他关键词。"
    
    # 格式化输出
    output = f"找到 {len(results)} 个相关文档:\n\n"
    for idx, result in enumerate(results[:10], 1):  # 最多返回10个结果
        output += f"{idx}. **{result['name']}**\n"
        output += f"   路径: {result['path']}\n"
        output += f"   匹配类型: {result['match_type']}\n"
        if 'context' in result:
            output += f"   相关内容: {result['context']}\n"
        output += "\n"
    
    if len(results) > 10:
        output += f"\n(还有 {len(results) - 10} 个结果未显示...)\n"
    
    return output


@tool
def read_document(file_path: Annotated[str, "要读取的文档相对路径"]) -> str:
    """读取指定文档的完整内容。
    
    根据文档的相对路径，读取并返回文档的完整内容。
    
    Args:
        file_path: 文档的相对路径（如: HR部/入职指南/新员工必读.md）
        
    Returns:
        文档的完整内容
    """
    doc_base = os.getenv("DOCUMENT_BASE_PATH", "./doc-outside-simulated")
    base_path = Path(doc_base)
    
    # 构建完整路径
    full_path = base_path / file_path
    
    # 安全检查：确保路径在允许的目录内
    try:
        full_path = full_path.resolve()
        base_path = base_path.resolve()
        if not str(full_path).startswith(str(base_path)):
            return "错误：无权访问此路径"
    except Exception:
        return "错误：路径解析失败"
    
    # 检查文件是否存在
    if not full_path.exists():
        return f"错误：文件不存在: {file_path}"
    
    if not full_path.is_file():
        return f"错误：这不是一个文件: {file_path}"
    
    # 读取文件内容
    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"文档: {file_path}\n\n{content}"
    except Exception as e:
        return f"错误：无法读取文件: {str(e)}"


@tool
def list_documents(directory: Annotated[str, "要列出的目录路径，留空表示根目录"] = "") -> str:
    """列出指定目录下的所有文档和子目录。
    
    Args:
        directory: 目录的相对路径（如: HR部），留空表示列出根目录
        
    Returns:
        目录结构信息
    """
    doc_base = os.getenv("DOCUMENT_BASE_PATH", "./doc-outside-simulated")
    base_path = Path(doc_base)
    
    if directory:
        target_path = base_path / directory
    else:
        target_path = base_path
    
    # 安全检查
    try:
        target_path = target_path.resolve()
        base_path = base_path.resolve()
        if not str(target_path).startswith(str(base_path)):
            return "错误：无权访问此路径"
    except Exception:
        return "错误：路径解析失败"
    
    if not target_path.exists():
        return f"错误：目录不存在: {directory}"
    
    if not target_path.is_dir():
        return f"错误：这不是一个目录: {directory}"
    
    # 列出内容
    try:
        items = []
        for item in sorted(target_path.iterdir()):
            relative_path = item.relative_to(base_path)
            if item.is_dir():
                items.append(f"📁 {relative_path}/")
            elif item.suffix == '.md':
                items.append(f"📄 {relative_path}")
        
        if not items:
            return f"目录 '{directory if directory else '根目录'}' 是空的"
        
        output = f"目录: {directory if directory else '根目录'}\n\n"
        output += "\n".join(items)
        return output
    except Exception as e:
        return f"错误：无法列出目录内容: {str(e)}"


@tool
def read_file(file_path: Annotated[str, "项目内文件的绝对路径"]) -> str:
    """读取项目内任意文件的内容（用于读取 SKILL.md 等项目文件）。
    
    此工具用于读取项目内的文件，例如 Skills 目录下的 SKILL.md 文件。
    系统会告诉你确切的文件路径，直接使用该路径即可。
    
    Args:
        file_path: 文件的绝对路径（如系统提示词中 Skills 列表提供的路径）
        
    Returns:
        文件的完整内容
    """
    try:
        full_path = Path(file_path)
        
        # 安全检查：确保路径在项目目录内
        try:
            resolved_path = full_path.resolve()
            resolved_root = PROJECT_ROOT.resolve()
            resolved_path.relative_to(resolved_root)
        except (ValueError, RuntimeError):
            return f"错误：安全检查失败，路径必须在项目目录内: {file_path}"
        
        # 检查文件是否存在
        if not full_path.exists():
            return f"错误：文件不存在: {file_path}"
        
        if not full_path.is_file():
            return f"错误：这不是一个文件: {file_path}"
        
        # 读取文件内容
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"文件: {file_path}\n\n{content}"
    
    except Exception as e:
        return f"错误：无法读取文件: {str(e)}"
