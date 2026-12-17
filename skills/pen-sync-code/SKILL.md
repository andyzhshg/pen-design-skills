---
name: pen-sync-code
description: "按已确认的方向同步 OpenPencil 与代码，包括仅同步 tokens（Design ↔ Code）。"
---

# OpenPencil 代码同步

按 [共享流程](../pen-design-core/SKILL.md) 执行 `$pen-sync-code`。只连接 OpenPencil MCP。

先读取两侧，按共享核心的设计与代码映射流程，确认方向、逐类权威来源、转换规则和文件或节点范围。仅同步 tokens 也要确定写入方向。双向请求按依赖拆成两个可分别验证的阶段，冲突未解时保护两侧。

保留现有 framework、组件 API、真实交互和已确认差异。一个阶段只写目标侧，优先使用已有抽象。核验目标侧原生检查和源侧不变，有可见变化时在固定条件下比较。报告未支持项与差异原因。
