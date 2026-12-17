---
name: pen-page
description: "在 OpenPencil 中新建或改版页面、组装响应式流程，也可精确修改选区内容和布局（Compose / Edit）。"
---

# OpenPencil 页面构建

按 [共享流程](../pen-design-core/SKILL.md) 执行 `$pen-page`。只连接 OpenPencil MCP。

明确的文案或属性修改走 Quick，优先实例覆盖或现有变量，只修改选中目标；无法保留组件关系时说明限制。只改这里不等于改源。重排或替换风格须有对应授权，保留产品事实和已有功能。

组装或改版先按[方向](../pen-design-core/references/direction.md)确认用户任务、主要操作、真实内容、状态、屏幕宽度、视觉方向和保留项。先找目标 Page、现有导航、变量、组件与相邻画板的边界。明确要求新建编辑器 Page 时才用 `create_page`。

先搭 Frame 与 Auto Layout 骨架，再放实例与内容，最后处理表面细节。一次性结构留在页面内。共享组件或设计标准的变更另定范围。

用[细节判断](../pen-design-core/references/craft.md)逐项核对约定的 viewport、状态和长文本。检查画板不覆盖相邻设计，主要操作在目标尺寸下可见，比较实际视觉落点和预期，提供对应画板的结构和图像证据。
