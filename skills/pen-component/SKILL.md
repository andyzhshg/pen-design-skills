---
name: pen-component
description: "构建或改进 OpenPencil 可复用组件、变体和实例（Components and variants）。"
---

# OpenPencil 组件构建

按 [共享流程](../pen-design-core/SKILL.md) 执行 `$pen-component`。只连接 OpenPencil MCP。

负责一个组件或紧密关联的组件族。检查语义、结构、属性、插槽、状态、现有实例、变量绑定及项目的代码 API。区分修改共享源与只改某个实例，先判断传播范围。

现有来源优先复用。新建时可以用设计 JSX 的 `Component`，或用 `convert_to_components` 转换已授权的 Frame。需要组件集时核对各组件同父级，按 `State=Default` 等维度命名，再 `combine_as_variants`。绑定先在源上验证。

按[交互与文字](../pen-design-core/references/craft.md)设计状态和恢复路径。当前连接支持 get_behaviour 且组件声明行为时，读取主组件、变体或组件集的角色、属性与插槽缺项；区分缺失、未定义和未验证的运行时行为。

按需求核对每个状态，验证代表性 `INSTANCE` 的来源、覆盖和继承，检查图片与布局。缺少全局规则时报告缺口，由 `$pen-system` 处理。
