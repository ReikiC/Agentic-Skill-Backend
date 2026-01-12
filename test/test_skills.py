"""测试新的 Skills 系统."""

from graph.middleware import get_skill_loader

def test_skills_loader():
    """测试 SkillLoader 是否正确加载技能."""
    print("=== 测试 Skills 加载 ===\n")
    
    # 获取 SkillLoader
    skill_loader = get_skill_loader()
    
    # 打印技能元数据
    print("加载的技能元数据:")
    for skill in skill_loader.skills_metadata:
        print(f"  - {skill['name']}: {skill['description']}")
        print(f"    路径: {skill['path']}")
    
    print(f"\n共加载 {len(skill_loader.skills_metadata)} 个技能\n")
    
    # 打印系统提示词中的技能部分
    print("=== 系统提示词中的 Skills 部分 ===\n")
    skills_summary = skill_loader.get_skills_summary()
    print(skills_summary)

if __name__ == "__main__":
    test_skills_loader()
