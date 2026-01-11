我目前需要实现的：

## 总目标
通过uvicorn 拉起 LangGraph 框架，制作一个最简单的Agent（Graph）用于获取模拟的外界的文档/Doc-outside-simulated并且告诉用户相关知识或者信息，所有的prompt均来自提示词文件夹/Graph/prompts。

这个Agent的所有的tools都是通过中间件加载的，然后Skills的应用规则也可以认为通过中间件加载到agent里的。

这个SKILLS应该是为如何使用 tools 提供完整的方法论

当前SKILL里面应该只有一个skill用于如何调用系统中有的tools的方法论


### 如何使用Skills（渐进式加载原则）

Skills 的特点
自包含性 ：每个 Skill 是一个独立的文件夹，包含所有必要的脚本和资源
可组合性 ：Skills 可以相互调用和组合，形成更复杂的工作流
上下文感知 ：Skills 能够访问项目上下文和环境信息
声明式定义 ：通过 SKILL.md 文件（包含 YAML frontmatter）声明 Skill 的元数据和能力


三级渐进式加载机制
Level 1：元数据（始终加载）

启动时，Claude 仅加载每个 Skill 的 YAML frontmatter（ name 和 description ），并将其包含在系统提示词中。

Level 2：指令（触发时加载）

如果 Claude 认为该skill与当前任务相关，它会读取完整的 SKILL.md 文件并将其加载到上下文中。

Level 3：资源和代码（按需加载）

随着skill复杂性的增加，它们可能包含过多的上下文信息，无法放入单个 SKILL.md 文件中，或者包含仅在特定场景下才相关的上下文信息。在这种情况下，可以在skill目录中映射其他文件，并在 SKILL.md 文件中按名称引用这些文件。