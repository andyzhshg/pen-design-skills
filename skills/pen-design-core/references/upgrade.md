# 升级兼容性 · 安装、项目约定、设计稿分开

用户要升级指令时只处理 Skill 安装。使用[发布仓库升级指南](https://github.com/andyzhshg/pen-design-skills/blob/main/UPGRADE.md)及可信新版的 scripts/upgrade.py 预检、备份、整套更新和验收。发现同名全局/项目副本、目录混装、额外脚本、本地定制或锁版本冲突先列出范围，保留原件。升级后重开会话，确认当前加载的是同版 9 项。没有安装权限时只给步骤。

项目继续设计前，核对当前路径适用的 AGENTS.md、CLAUDE.md、设计约定、自动化和实际 MCP。分开记录：

- **沿用**：用户认可的布局、品牌、语义、组件接口和有意差异。新审美建议不自动推翻它们。
- **待替换**：旧 Pencil 的 batch_design、batch_get、snapshot_layout、get_screenshot、audit_pen.py、旧 ID 和基于 JSON 的写法。不能按名字机械替换；重新定位 OpenPencil 文档、Page、节点、绑定和实例。旧几何、字号、主题和校验结果均需重新核实。
- **待确认**：.pen 和 .fig 同时在用、项目硬性指定旧工具、过时的锁或路径。冲突未决停止依赖操作。只有明确授权才更改项目指向，按“旧约定 → 新依据 → 仍缺的验证”记录，保留历史。

设计稿转换只走 [pen-migrate](../../pen-migrate/SKILL.md)。切换工作流、转换指定源、接受差异、修改文档和改版分别判断授权。旧规范未提供源稿时先问位置，不创建空稿代替。
