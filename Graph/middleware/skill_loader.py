"""Skills middleware - Implements Anthropic's Agent Skills pattern with progressive disclosure.

This middleware follows the correct implementation pattern:
1. Parse YAML frontmatter from SKILL.md files at initialization
2. Inject skills metadata (name + description + path) into system prompt
3. Agent reads full SKILL.md content when relevant to a task using read_file

Skills directory structure:
- Project skills: graph/skills/
"""

import re
from pathlib import Path
from typing import TypedDict


# Maximum size for SKILL.md files (10MB)
MAX_SKILL_FILE_SIZE = 10 * 1024 * 1024


class SkillMetadata(TypedDict):
    """Metadata for a skill."""

    name: str
    """Name of the skill."""

    description: str
    """Description of what the skill does."""

    path: str
    """Path to the SKILL.md file."""


def _is_safe_path(path: Path, base_dir: Path) -> bool:
    """Check if a path is safely contained within base_dir.

    This prevents directory traversal attacks via symlinks or path manipulation.

    Args:
        path: The path to validate
        base_dir: The base directory that should contain the path

    Returns:
        True if the path is safely within base_dir, False otherwise
    """
    try:
        resolved_path = path.resolve()
        resolved_base = base_dir.resolve()
        resolved_path.relative_to(resolved_base)
    except ValueError:
        return False
    except (OSError, RuntimeError):
        return False
    else:
        return True


def _parse_skill_metadata(skill_md_path: Path) -> SkillMetadata | None:
    """Parse YAML frontmatter from a SKILL.md file.

    Args:
        skill_md_path: Path to the SKILL.md file.

    Returns:
        SkillMetadata with name, description, and path, or None if parsing fails.
    """
    try:
        file_size = skill_md_path.stat().st_size
        if file_size > MAX_SKILL_FILE_SIZE:
            return None

        content = skill_md_path.read_text(encoding="utf-8")

        frontmatter_pattern = r"^---\s*\n(.*?)\n---\s*\n"
        match = re.match(frontmatter_pattern, content, re.DOTALL)

        if not match:
            return None

        frontmatter = match.group(1)

        metadata: dict[str, str] = {}
        for line in frontmatter.split("\n"):
            kv_match = re.match(r"^(\w+):\s*(.+)$", line.strip())
            if kv_match:
                key, value = kv_match.groups()
                metadata[key] = value.strip()

        if "name" not in metadata or "description" not in metadata:
            return None

        return SkillMetadata(
            name=metadata["name"],
            description=metadata["description"],
            path=str(skill_md_path),
        )

    except (OSError, UnicodeDecodeError):
        return None


def list_skills(skills_dir: Path) -> list[SkillMetadata]:
    """List all skills from the skills directory.

    Scans the skills directory for subdirectories containing SKILL.md files,
    parses YAML frontmatter, and returns skill metadata.

    Args:
        skills_dir: Path to the skills directory.

    Returns:
        List of skill metadata dictionaries with name, description, and path.
    """
    skills_dir = skills_dir.expanduser()
    if not skills_dir.exists():
        return []

    try:
        resolved_base = skills_dir.resolve()
    except (OSError, RuntimeError):
        return []

    skills: list[SkillMetadata] = []

    for skill_dir in skills_dir.iterdir():
        if not _is_safe_path(skill_dir, resolved_base):
            continue

        if not skill_dir.is_dir():
            continue

        skill_md_path = skill_dir / "SKILL.md"
        if not skill_md_path.exists():
            continue

        if not _is_safe_path(skill_md_path, resolved_base):
            continue

        metadata = _parse_skill_metadata(skill_md_path)
        if metadata:
            skills.append(metadata)

    return skills


def format_skills_for_prompt(skills: list[SkillMetadata], skills_dir: Path) -> str:
    """Format skills metadata for display in system prompt.

    Args:
        skills: List of skill metadata
        skills_dir: Path to skills directory for display

    Returns:
        Formatted string to inject into system prompt
    """
    if not skills:
        return f"""
## Skills System

**Skills Directory**: `{skills_dir}`

(No skills available yet. You can create skills in `{skills_dir}/`)
"""

    skills_list = []
    for skill in skills:
        skills_list.append(f"- **{skill['name']}**: {skill['description']}")
        skills_list.append(f"  → Read `{skill['path']}` for full instructions")

    skills_text = "\n".join(skills_list)

    return f"""
## Skills System

**Skills Directory**: `{skills_dir}`

You have access to a skills library that provides specialized capabilities and domain knowledge.

**Available Skills:**

{skills_text}

**How to Use Skills (Progressive Disclosure):**

Skills follow a **progressive disclosure** pattern - you know they exist (name + description above),
but you only read the full instructions when needed:

1. **Recognize when a skill applies**: Check if the user's task matches any skill's description
2. **Read the skill's full instructions**: Use the `read_file` tool with the path shown above
3. **Follow the skill's instructions**: SKILL.md contains step-by-step workflows, best practices, and examples
4. **Access supporting files**: Skills may include helper scripts or reference docs in the same directory

**When to Use Skills:**
- When the user's request matches a skill's domain (e.g., "查询文档" → document_query skill)
- When you need specialized knowledge or structured workflows
- When a skill provides proven patterns for complex tasks

Remember: Skills are tools to make you more capable and consistent. When in doubt, check if a skill exists for the task!
"""


class SkillLoader:
    """Skill loader - Implements progressive skill loading."""

    def __init__(self, skills_dir: Path | str | None = None):
        """Initialize the skill loader.

        Args:
            skills_dir: Path to the skills directory. If None, uses default location.
        """
        if skills_dir is None:
            # Default to graph/skills/
            self.skills_dir = Path(__file__).parent.parent / "skills"
        else:
            self.skills_dir = Path(skills_dir)

        self.skills_metadata = list_skills(self.skills_dir)

    def get_skills_summary(self) -> str:
        """Get skills summary for system prompt.

        Returns:
            Formatted skills summary text
        """
        return format_skills_for_prompt(self.skills_metadata, self.skills_dir)


# Global singleton
_skill_loader = None


def get_skill_loader() -> SkillLoader:
    """Get global SkillLoader instance.

    Returns:
        SkillLoader instance
    """
    global _skill_loader
    if _skill_loader is None:
        _skill_loader = SkillLoader()
    return _skill_loader
