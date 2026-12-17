---
name: pen-page
description: "在 OpenPencil 中用现有设计系统组装页面、响应式画板或流程（Compose screens）。"
---

# OpenPencil 页面构建

按 [共享流程](../pen-design-core/SKILL.md) 执行 `$pen-page`。只连接 OpenPencil MCP。

确认用户任务、主要操作、真实内容、状态、屏幕宽度、视觉方向和保留项。先找目标 Page、现有导航、变量、组件与相邻画板的边界。明确要求新建编辑器 Page 时才用 `create_page`。

先搭 Frame 与 Auto Layout 骨架，再放实例与内容，最后处理表面细节。一次性结构留在页面内。共享组件或设计标准的变更另定范围。

逐项核对约定的 viewport、状态和长文本。检查画板不覆盖相邻设计，主要操作在目标尺寸下可见，提供对应画板的结构和图像证据。
