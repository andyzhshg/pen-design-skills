---
name: pen-migrate
description: "将 pen.dev / Pencil 的 .pen 旧稿迁移到 OpenPencil 的新 .fig。先预检并确认，再转换、核验和交接。支持只评估迁移风险。"
---

# OpenPencil 旧稿迁移

本命令负责把指定旧稿转换为可编辑的 OpenPencil 文档。只用 OpenPencil 官方导入器。保留原稿，不调用 pen.dev 的 MCP。升级 Skill 本身见[兼容检查](../pen-design-core/references/upgrade.md)，不属于本命令。按[共享流程](../pen-design-core/SKILL.md)界定本阶段权限，已从核心进入这里时直接往下执行。

## 1. 预检与选择

仅当前项目使用旧工具但缺源稿时，先问是否切换工作流和源稿位置，不新建空稿。用户已指定同意的源和新路径时不重复确认。普通设计、沉默、“全部按推荐”和命令名都不算迁移同意。仅评估或拒绝后不打开、不转换、不保存，本轮不重复询问。只读、只选区、仅写代码时不迁移。

- 先核实这是用户要继续使用的 pen.dev 项目。只读查看指定源、相关项目规范、配套库和已有目标。用 `list_documents` 区分前台文档和实际来源，检查是否已导入，不能从文档清单推断无未保存编辑。发现同名 `.fig` 时先查它是否已是当前主稿。已有主稿直接复用，避免把后续改动覆盖掉。
- 文件系统可读时，从本 Skill 目录运行下方预检，路径替换为已确认的绝对路径。默认目标是源文件同目录同名 `.fig`。预检不启动编辑器、不执行转换、不写文件。`occupied` 表示目标已被占用，含失效符号链接。冲突时建议新名字，如 `checkout-openpencil.fig`，重新预检。检查目标也没有被打开占用。
- 记录主题、变量、组件、实例覆盖、字体、图片、外部引用和特殊层。脚本只给风险线索。跨文件图层、script / browser / shader / note / context、相邻图片需要逐项验证。检查原始设计截图或项目基准是否可用。只分享选区时不扩大到磁盘或整份文档。

```bash
python3 scripts/migrate.py /project/design/checkout.pen --output /project/design/checkout.fig
```

若用户只要方案或评估，到此为止。否则说明源、拟创建的目标、风险及保留项，遵守[主稿边界](../pen-design-core/SKILL.md)。尚未同意时等待明确选择。多个文件先列出映射表，一次确认整个指定集合，逐一执行。拒绝、暂缓或只读都不能执行下一步。指令名本身不代表同意写入。

## 2. 确认后选择一条迁移路径

按[文件与目标规则](../pen-design-core/references/workflow.md)检查权限。优先处理用户指定的版本。打开的旧稿有额外编辑时，确认选择内存版本还是磁盘版本。只处理获准文件与必要依赖。来源或目标变更时更新计划，不能沿用其他路径的授权。

**在 OpenPencil 编辑器中继续**。核实旧稿已在编辑器导入则复用。否则用 OpenPencil `open_document(path)` 打开旧稿，按返回目标和 `list_documents` 核对身份。读取导入结果，出现计划外重大缺失时先说明并暂停。保存前复查目标路径可用，调用 `save_document(document_id, path)`，明确给出新 `.fig` 路径。核对返回路径和实际文件，浏览器下载或编辑器内的更改须分别说明。无法判定目标是否空闲时不直接写该路径。

**转换磁盘文件**。当用户要迁移已保存的文件且可用可信 OpenPencil CLI 时，可以使用下面的保护脚本。需要 Python 3 和支持 `convert`、`info --json`、有主题或变量时支持 `variables --json` 的 OpenPencil CLI。用 `--cli` 指定可执行文件路径，或使用 PATH 中的 `openpencil`。在获准的项目根目录运行时，将命令中的脚本路径改为绝对路径。源文件及其引用必须在获准读取范围内。不要用此方式绕过选区分享、文件权限或只读限制。

```bash
python3 scripts/migrate.py /project/design/checkout.pen --output /project/design/checkout.fig --apply --sha256 "预检返回的源文件摘要"
```

脚本在目标目录暂存，转换后独立打开检查，确认源摘要一致才以独占方式发布。目标文件系统不支持硬链接时会安全失败。不要通过直接覆盖来重试。若工具不足，说明缺少的权限或能力，可建议在桌面应用打开原稿并另存新文件。超时先核实目标文件和已打开文档，按[恢复流程](../pen-design-core/references/execution-and-recovery.md)处理，避免二次导入。

## 3. 核对与交接

脚本的 saved 只说明新文件存在。verification.status 为 differences 时先核实丢失或重命名项，partial 表示通过有限计数/模式检查，仍逐项核对 pending。保留原品牌与组件语义；旧工具调用、坐标假设和测试结论不能当作新稿证据。

- 确认源稿未变、新文件存在并能读取。用 `get_document_info`、`get_page_tree` 或 CLI `info`、`tree` 按页面、角色、层级和内容比对。新 ID 可能不同。仅能确认编辑器内结果时说明持久化未验证。
- 核对代表组件源、实例关联与覆盖、变量绑定和每个模式值。组合主题可能合并为集合中的多个模式。检查字体替换、图片、库依赖、裁剪与布局。按[质量规则](../pen-design-core/references/quality.md)检查聚焦图像。缺原环境截图时，转换前后同一导入器的渲染只能证明往返一致性。
- 逐文件列出已保存、已验证、存在差异、受阻和待核实项。保留原文件和已生成的有效结果。若用户还明确授权切换项目约定，在验证通过后仅替换相关主稿链接、编辑器名称和调用说明。核对新路径与旧链接的引用范围，保留历史资料。结构重建、改配置或修改代码均需对应授权。
- 仅在目标可用且关键差异已解决或被接受时，才把新路径和重新定位的节点交还给原本已授权的任务。迁移本身不包含改版、同步代码或删除旧稿。

参考 [OpenPencil 官方迁移说明](https://openpencil.dev/user-guide/coming-from-pen-dev)。
