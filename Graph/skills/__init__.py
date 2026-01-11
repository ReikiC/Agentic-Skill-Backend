"""Skills 模块 - 管理和导出所有可用的技能."""

from pathlib import Path

__all__ = ["get_all_skills", "get_skill_metadata"]


def get_all_skills():
    """获取所有可用技能的元数据列表.
    
    Returns:
        技能元数据列表，每个元数据包含 name 和 description
    """
    skills_dir = Path(__file__).parent
    skills = []
    
    # 遍历 skills 目录下的所有子目录
    for skill_dir in skills_dir.iterdir():
        if skill_dir.is_dir() and not skill_dir.name.startswith('_'):
            skill_md = skill_dir / "SKILL.md"
            if skill_md.exists():
                metadata = _parse_skill_metadata(skill_md)
                if metadata:
                    metadata['path'] = str(skill_md)
                    skills.append(metadata)
    
    return skills


def get_skill_metadata(skill_name: str):
    """获取指定技能的元数据.
    
    Args:
        skill_name: 技能名称
        
    Returns:
        技能元数据字典，如果未找到则返回 None
    """
    skills = get_all_skills()
    for skill in skills:
        if skill['name'] == skill_name:
            return skill
    return None


def load_skill_content(skill_name: str):
    """加载指定技能的完整内容.
    
    Args:
        skill_name: 技能名称
        
    Returns:
        技能的完整内容（SKILL.md 文件内容），如果未找到则返回 None
    """
    metadata = get_skill_metadata(skill_name)
    if not metadata:
        return None
    
    skill_path = Path(metadata['path'])
    if skill_path.exists():
        with open(skill_path, 'r', encoding='utf-8') as f:
            return f.read()
    return None


def _parse_skill_metadata(skill_md_path: Path):
    """解析 SKILL.md 文件的 YAML frontmatter.
    
    Args:
        skill_md_path: SKILL.md 文件路径
        
    Returns:
        包含 name 和 description 的字典，如果解析失败则返回 None
    """
    try:
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 简单的 YAML frontmatter 解析
        if not content.startswith('---'):
            return None
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            return None
        
        frontmatter = parts[1].strip()
        metadata = {}
        
        for line in frontmatter.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()
        
        if 'name' in metadata and 'description' in metadata:
            return {
                'name': metadata['name'],
                'description': metadata['description']
            }
        
        return None
    except Exception:
        return None
