# 升级到 0.4.0

**更新指令 ≠ 迁移设计稿 ≠ 接受新风格。** 旧项目先做以下检查。不要先运行覆盖安装，否则无法识别原来的本地定制。

## 从哪个版本来

| 旧环境 | 应包含的升级 |
| --- | --- |
| 0.1 · pen.dev，8 项 | 0.2 的 OpenPencil 定位、JSX、组件/变量、验证与恢复；退役旧 audit_pen.py 和 Pencil MCP 调用；再包含下面两行 |
| 0.2 · OpenPencil，8 项 | 0.3 的第九项 pen-migrate，明确确认、另存和差异检查；再包含下一行 |
| 0.3 · OpenPencil，9 项 | 0.4 的局部编辑、设计方向、中文排版与状态、设计记忆、分级访谈、可选 Apple 参考、视觉对照、迁移差异提示 |
| 混合版本 / 部分安装 | 按目录内容核验，已知版本补齐到同一套；未知文件或来源先人工处理 |

0.4 保留全部命令名。共享规则、模板、脚本和 agents/openai.yaml 随整套发布，不能只替换 SKILL.md。无需逐版安装。仍要使用旧工具的项目留在 [legacy/pen-dev](https://github.com/andyzhshg/pen-design-skills/tree/legacy/pen-dev)。

## 项目级 Codex 升级

前提：Python 3.10+、Git，现有安装在目标项目的 `.agents/skills`。先把本地改动纳入版本控制或另做备份，暂停其他安装器和写入任务。GitHub 安装在**项目外**完整克隆最新发布仓库（local 来源请在原安装源克隆内先更新到最新干净版本），以下示例将 `/path/to/project` 换成项目根目录，不是 skills 目录。

```bash
git clone https://github.com/andyzhshg/pen-design-skills.git pen-skills-release
cd pen-skills-release
python3 scripts/validate.py
python3 scripts/upgrade.py --project /path/to/project
```

预检不写入。核对全部路径、各目录可能对应的版本、缺失项、旧规则提示、解除旧固定版本的影响。相同内容可对应多个版本。允许整套替换后再执行：

```bash
python3 scripts/upgrade.py --project /path/to/project --apply
python3 scripts/upgrade.py --project /path/to/project --verify
```

仅更换已知发布内容及补缺；已是同版则跳过。若项目锁含本套件，更新其中所有套件项，保留其他来源，去掉旧 ref，GitHub v2 锁使用发布仓库当前提交；local 锁仅接受指向当前发布仓库的地址并保留 local 来源。没有对应锁项的手工安装不生成锁。不要在未发布的分支上运行。不要把备份提交到项目。

- **定制、同名、第三方来源**：停止。将定制原件和锁单独备份到技能发现目录外，用全新临时项目安装新版对照。把产品偏好放入原有规范；工具脚本和旧规则逐条确认，勿整体拷回。确认后由维护者移走冲突副本，重新预检；已无套件目录时按 README 全套新装。
- **全局、链接或多个客户端**：脚本只改项目级真实目录，检查项目和用户常见 .agents/.codex/.claude/.cursor 重复项。指向同一项目目录的别名可保留。其他安装位置、插件及 MCP 配置需手工确认。若确实要全局升级，先外部备份全局套件与管理器锁，用原管理器在相同作用域安装全部九项（CLI 为 `npx skills@latest add andyzhshg/pen-design-skills --global`）。检查没有旧脚本和重复入口。在临时项目复制该套件后可做 --verify；全局锁及回退由原管理器和备份处理。全局更新会影响其他项目，旧版使用者应先隔离。

## 回退与异常

保存输出的 Backup 路径（项目 `.agents/.pen-upgrade-...`，在 skills 目录之外）。使用同一份发布仓库先预演，再还原。

```bash
python3 scripts/upgrade.py --project /path/to/project --rollback /path/to/project/.agents/.pen-upgrade-EXAMPLE
python3 scripts/upgrade.py --project /path/to/project --rollback /path/to/project/.agents/.pen-upgrade-EXAMPLE --apply
```

回退保留之前缺项的状态及原始锁，新文件移入备份的 next 目录。后续修改过套件或锁时停止，不强制覆盖。切换不是跨目录原子事务；移动失败会尝试逆序恢复。断电或恢复失败时保留 plan.json、next、原件及现场，逐个核对项目和摘要后手工恢复或从外部备份还原。不要让备份参与技能扫描。设计稿、业务文档和其他 Skill 不属于回退范围。

## 继续设计前的兼容检查

1. 重开客户端或新会话，确认起作用的核心标题为 0.4.0，九项同源。确认实际可见的 OpenPencil MCP 和共享范围。升级不会安装、开启或关闭 MCP。
2. 脚本只提示常见文件的可疑行号，不判定主稿。复查当前子目录、自动化、项目规范、提示模板以及全局指令；区分历史示例与在用规则。核对 [兼容清单](skills/pen-design-core/references/upgrade.md) 中的旧命令、工具、ID 和坐标假设。保留已确认的品牌、组件契约、主题、文案和例外。只有另获授权才调整文档。
3. 明确现有 .fig 主稿就只读检查；双主稿先确认；仍在用 .pen 则单独调用 [迁移流程](skills/pen-migrate/SKILL.md)，不覆盖、不自动切换链接。重新核验组件来源、覆盖、变量绑定、各主题、字体、图片、宽窄布局及代表性截图，差异未解决或未被接受前不改版。
4. 第一次请求可复制：

> $pen-review 我刚升级了 Skills。只读检查这份 OpenPencil 设计和项目约定是否一致，列出旧规则冲突、值得保留的设计决定、已核实和待确认项。不要改文件或迁移。

安装验收只证明文件与锁一致，不能替代主稿和设计验收。
