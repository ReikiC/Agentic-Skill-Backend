"""Skill 加载器中间件 - 实现渐进式 Skill 加载机制."""

from pathlib import Path
from typing import List

from graph.skills import get_all_skills, load_skill_content


class SkillLoader:
    """Skill 加载器 - 实现三级渐进式加载."""
    
    def __init__(self):
        """初始化 Skill 加载器."""
        self.skills_metadata = []
        self.loaded_skills = {}
        self._load_level_1()
    
    def _load_level_1(self):
        """Level 1: 加载所有 Skills 的元数据 (name + description)."""
        self.skills_metadata = get_all_skills()
    
    def get_skills_summary(self) -> str:
        """获取所有 Skills 的摘要信息（用于系统提示词）.
        
        Returns:
            格式化的 Skills 摘要文本
        """
        if not self.skills_metadata:
            return "当前没有可用的技能。"
        
        summary = "## 可用技能 (Available Skills)\n\n"
        summary += "以下是系统中可用的技能。当任务与某个技能相关时，你可以请求加载该技能的详细说明。\n\n"
        
        for idx, skill in enumerate(self.skills_metadata, 1):
            summary += f"### {idx}. {skill['name']}\n"
            summary += f"{skill['description']}\n\n"
        
        return summary
    
    def load_skill(self, skill_name: str) -> str:
        """Level 2: 按需加载指定 Skill 的完整内容.
        
        Args:
            skill_name: 要加载的技能名称
            
        Returns:
            技能的完整内容，如果未找到则返回错误消息
        """
        # 检查是否已加载
        if skill_name in self.loaded_skills:
            return self.loaded_skills[skill_name]
        
        # 加载技能内容
        content = load_skill_content(skill_name)
        if content:
            self.loaded_skills[skill_name] = content
            return content
        else:
            return f"错误：未找到名为 '{skill_name}' 的技能。"
    
    def is_skill_loaded(self, skill_name: str) -> bool:
        """检查指定技能是否已加载.
        
        Args:
            skill_name: 技能名称
            
        Returns:
            如果已加载返回 True，否则返回 False
        """
        return skill_name in self.loaded_skills
    
    def get_loaded_skills(self) -> List[str]:
        """获取已加载的技能名称列表.
        
        Returns:
            已加载的技能名称列表
        """
        return list(self.loaded_skills.keys())


# 全局单例
_skill_loader = None


def get_skill_loader() -> SkillLoader:
    """获取全局 SkillLoader 实例.
    
    Returns:
        SkillLoader 实例
    """
    global _skill_loader
    if _skill_loader is None:
        _skill_loader = SkillLoader()
    return _skill_loader
