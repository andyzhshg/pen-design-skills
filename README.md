# OpenPencil Design Skills

用中文让 Agent 在 [OpenPencil](https://openpencil.dev/) 里迁移 pen.dev 旧稿、建立设计标准、构建组件、组装页面、只读审查、打磨质感和同步代码。保留 `$ask-pen` 和 `$pen-*` 命令。主分支的画布操作只使用 OpenPencil MCP。

## 一行安装到项目

在需要使用设计命令的项目根目录运行

```bash
npx skills@latest add andyzhshg/pen-design-skills
```

需要 Node.js 和 npx。出现提示时选择 Codex、项目范围和全部 9 个 Skills。检查 `.agents/skills/pen-design-core/SKILL.md` 的介绍是否写明 OpenPencil。安装后新开一个任务，让客户端重新加载指令。

**已有安装请先读 [升级与回退指南](UPGRADE.md)**。0.1、0.2、0.3 均可直接升级，先预检本地改动、锁文件和旧约定。不要先覆盖安装。升级不迁移设计稿，也不要求项目改风格。

### 连接编辑器

1. 在桌面应用中打开目标设计。已有可用的 OpenPencil MCP 连接时直接进入下一步。首次连接可按[官方 MCP 文档](https://openpencil.dev/developers/mcp-server)使用本地 stdio，客户端的命令填 `npx`，参数依次填 `-y` 和 `@open-pencil/mcp`。安装 Skills 和连接 MCP 是独立步骤。
2. 确认客户端能看到 OpenPencil 的 `list_documents`、`get_page_tree`、`get_node` 和 `export_image`。只分享选区时可从 `get_selection` 开始，能做局部只读检查。需要编辑时确认相应写工具也已开放。
3. 选中一个画板，在新任务中发送下面的请求。检查回复里的目标、证据和未核验项。

```text
$pen-review 只读检查 OpenPencil 里选中的画板。
先说清楚你看到了哪个区域，再给出最影响使用的两个问题。
不要修改或保存文件。看不到的部分请标出来。
```

### 其他安装方式

```bash
# 只查看清单
npx skills@latest add andyzhshg/pen-design-skills --list

# 明确指定 Codex，项目级安装全部 9 项
npx skills@latest add andyzhshg/pen-design-skills --agent codex --skill '*' -y

# 希望多个项目都使用同一版时，选择用户级安装
npx skills@latest add andyzhshg/pen-design-skills --global
```

[skills CLI](https://github.com/vercel-labs/skills) 负责发现和安装。七个业务命令都依赖同级 `pen-design-core`，核心也会按自然语言请求读取相应业务指令。装全套可保证所有路由都可用。

若需要先预览，并在存在任意同名目录时拒绝整套安装，使用仓库自带的 Python 安装器。将下方目的地换成实际项目路径。

```bash
git clone https://github.com/andyzhshg/pen-design-skills.git
cd pen-design-skills
python3 scripts/install.py --dest /path/to/project/.agents/skills
python3 scripts/install.py --dest /path/to/project/.agents/skills --apply
```

### 保留 pen.dev

[legacy/pen-dev](https://github.com/andyzhshg/pen-design-skills/tree/legacy/pen-dev) 保留迁移前的完整版本，包括旧 MCP 工作流、README 和 JSON 审计脚本。需要原版时在目标项目安装固定提交，避免随主分支切换编辑器。

```bash
npx skills@latest add https://github.com/andyzhshg/pen-design-skills/tree/fca57d5452e886dcd50d9a3e03c2a1423f115155 --agent codex --skill '*' -y
```

### 从 pen.dev 迁移到 OpenPencil

当项目仍以 pen.dev 的设计规范或 `.pen` 主稿为准，`$pen-page`、`$pen-component` 等命令会先查清使用的是哪份设计，再询问是否迁移。已有明确的 `.fig` 主稿时，归档目录里的旧样例不会触发提示。也可以直接调用 [`$pen-migrate`](skills/pen-migrate/SKILL.md)。

```text
$pen-migrate 评估 design/app.pen 的迁移风险，先不要转换。
```

如果目标路径可用，Agent 会给出类似的选择。

> 建议保留 `design/app.pen`，另存为 `design/app.fig`，并检查组件、主题和图片。要先迁移吗？也可以只看风险或暂不迁移。

明确同意后才会转换。已经知道输入和输出时，可一次说清楚。

```text
$pen-migrate 同意将 design/app.pen 迁移到新的 design/app.fig。
保留原稿，核验主题、组件实例和文案覆盖，列出缺失项。
```

- **同意迁移**。用 OpenPencil 导入并另存新文件，核对源稿、目标、组件与模式。若原任务是继续做界面，确认迁移结果可用后再继续。修改项目引用需另外明确范围。
- **只评估或暂不迁移**。保留原状。`$pen-review` 始终只读，只提供后续迁移建议。
- **目标被占用**。先确认已有文件是否为主稿，或提议新路径。原稿和已有目标都会保留。

OpenPencil 可以导入 `.pen`，保存时使用 `.fig`。跨文件引用、部分特殊图层和本地图片可能缺失。详见[官方迁移指南](https://openpencil.dev/user-guide/coming-from-pen-dev)。

#### 可选的命令行迁移

编辑器路径使用 OpenPencil MCP。对于磁盘上已保存的旧稿，也可使用套件内的 Python 脚本，预检只依赖 Python 3。确认后转换需要已安装的 [OpenPencil CLI](https://openpencil.dev/developers/)，已用 `@open-pencil/cli@0.18.0` 验证。以下示例在安装了整套 Skills 的目标项目根目录运行。

```bash
python3 .agents/skills/pen-migrate/scripts/migrate.py design/app.pen --output design/app.fig
```

先检查输出的源路径、目标路径、风险和 `occupied`。决定转换后，将下方摘要替换为预检返回的 `sha256`。若 CLI 不在 PATH，附加 `--cli /absolute/path/to/openpencil`。

```bash
python3 .agents/skills/pen-migrate/scripts/migrate.py design/app.pen --output design/app.fig --apply --sha256 "预检返回的源文件摘要"
```

脚本拒绝覆盖已有文件。转换结果经 CLI 重新打开检查，源稿摘要一致才发布到目标路径。`saved` 表示新文件已生成，`verification` 会提示组件/实例数量、变量和单维模式缺失等线索，仍需复核图层、绑定和视觉。目标文件系统需支持硬链接。

## 0.4.0 · 用中文直接提出需求

- **Quick**「把 OpenPencil 选中按钮改成‘导入 8 张’，只改这里。」检查实例、局部修改、读回，无需风格访谈。
- **Standard**「在 OpenPencil 延续当前项目风格做导入页，窄窗口也要能看到选中数量。」复用已有设计，检查状态、长文本和画板。
- **Explore**「探索图片检索工具的官网首屏，先给方向，别动设计。」从真实搜索与结果提炼构图和辨识度，先给取舍，再按授权试稿。

无需记住模式名。已有 DESIGN.md 或 OpenPencil Spec 优先；获准记录长期决定时可使用[设计记忆模板](skills/pen-design-core/assets/DESIGN.template.md)。项目风格与控件契约优先于通用审美建议。

### 可选 Apple 专项

```bash
npx skills@latest add dickwu/apple-design-skill
```

例如「$pen-review 结合 Apple Design 只读审查 iOS 选片流程，区分规范、测量和审美判断」。只有当前宿主提供时才引用已安装参考；第三方不参与写入。未装也能使用本套件，精确规范另查官方原文。详见[适配说明](skills/pen-design-core/references/apple.md)。

## 命令速查

| 命令 | 何时用 | 交付与边界 |
| --- | --- | --- |
| `$ask-pen` | 不清楚从哪开始 | 推荐命令和可直接复制的请求，不执行 |
| `$pen-migrate` | 从 pen.dev 继续已有项目 | 先询问，再创建新 `.fig`，保留旧 `.pen` 并核对差异 |
| `$pen-system` | 设计标准、变量与主题 | 盘点集合和模式，核对代表消费者 |
| `$pen-component` | 按钮、表单项等复用单元 | 处理组件源、变体和授权实例，验证继承与覆盖 |
| `$pen-page` | 新界面、改版或精确编辑 | 在目标 Page 下用 Frame 组装状态与响应式布局 |
| `$pen-review` | 排查结构、视觉、可维护性 | 只读，按影响给证据、建议和验收方法 |
| `$pen-polish` | 改善已有页面的质感 | 保留内容和行为，一次处理一个主要问题 |
| `$pen-sync-code` | 设计和代码对齐 | 确定权威来源，一阶段只写一侧 |
| `pen-design-core` | OpenPencil 自然语言请求 | 共享定位、访谈、复用、恢复和核验流程 |

### 中文调用示例

```text
$ask-pen 我想提升结算页质感，还没弄清哪里不对，应该先用哪个命令？

$pen-system 为当前项目规划浅色和深色模式。
先对照代码 tokens 和 OpenPencil 已有集合，给出建议，不改现有变量。

$pen-component 检查有没有可复用的 Button，再补齐上传按钮的
默认、上传中、成功、失败和禁用状态，保留已有 API。

$pen-page 在 App.fig 的「账号」页组装安全设置界面。
复用现有导航和组件，覆盖手机、桌面、加载和错误状态。

$pen-polish 只调整当前画板标题和正文的视觉层级，保留原有文案、
布局结构、交互和组件绑定。用同一个画板的前后图验证。

$pen-sync-code 把代码里已确认的颜色 tokens 同步到 OpenPencil。
只改已映射的深色模式值，保留浅色值和别名，不改代码。

$pen-sync-code 按已选画板更新现有前端组件，保留公开 API 和交互。
只改代码，运行项目检查，再用相同宽度和数据比较。
```

## Agent 如何工作

**先查事实，再问选择。** 多文档环境中按文档、页面和图层 ID 定位。只读取相关子树，核对本地组件、已启用的库、代码约定和项目资料。复用前检查语义、状态、属性、绑定和来源。优先复用或修复可维护的来源，局部变化可组合已有实例。

**访谈围绕未定的选择。** 例如，结算页是优先突出支付，还是优先解释优惠条件？Agent 会给出推荐项和取舍。你可以回答“全部按推荐”，也可以只改其中一项。边界清楚的小改直接处理。

**小批写入，独立读回。** 新建布局先读取连接版本的 JSX 参考。已有设计优先局部调整。补丁先预览，再检查旧值是否匹配。发生超时后先确定已完成、缺失和意外变化，避免重放创建操作。编辑器内生效与磁盘已保存分开报告。

**验收看实际证据。** 先查节点、布局边界、变量与实例，再按视觉问题导出对应画板。`lint` 的零条报告只说明当前范围内所选规则没有命中。无图时清楚列出尚未核验的视觉问题。

### 进一步阅读

- [目标定位、文件迁移与 JSX](skills/pen-design-core/references/workflow.md)
- [设计访谈](skills/pen-design-core/references/interview.md)
- [变量、模式、组件与库](skills/pen-design-core/references/reuse-and-context.md)
- [局部修改与失败恢复](skills/pen-design-core/references/execution-and-recovery.md)
- [质量检查和视觉打磨](skills/pen-design-core/references/quality.md)
- [设计与代码同步](skills/pen-design-core/references/design-code.md)

## 常见问题

**我已经装了 Skill，为什么看不到设计？** 先确认连接的是 OpenPencil、对应应用已经打开，并检查 Settings → Tool access 中的本地 MCP 权限。更改工具权限后按官方说明重启服务并重新连接。若只分享选区，先在画布中选中目标。

**同时打开了两个项目怎么办？** 在请求中写文件名、页面名和画板名。遇到同名文件再提供路径。只读检查不会切换当前标签或模式。

**为什么审查没有直接修复？** `$pen-review` 的承诺是零写入。确认问题后，局部视觉调整用 `$pen-polish`，组件来源问题用 `$pen-component`，共享变量问题用 `$pen-system`。

## 验证与维护

```bash
python3 scripts/validate.py
python3 -B evals/test_upgrade.py -v
python3 -B evals/test_migrate.py -v
```

静态检查覆盖 [manifest.json](manifest.json)、9 个 Skills、10 份共享参考、依赖、调用策略和 [26 个中文场景](evals/pen-command-suite.json)。行为和集成验证见[测试协议](evals/forward-test-protocol.md)。

本次在 OpenPencil 临时文档中实测了双模式变量、组件与实例、Auto Layout、图像导出、布局检查、补丁预检与旧值冲突、单模式值修改和 CSS 导出。另以独立模拟检查选区只读和超时后避免重复创建。另用合成的 `.pen` 文件实测 CLI 转换和 `.fig` 重开，检查了主题、实例文案覆盖、绑定及往返图像。真实项目的跨文件库、编辑器另存、并发编辑和完整前端同步仍需单独验证。

## 致谢

组件优先、骨架优先和小批验证思路参考 [Nisus74/pencil-skill](https://github.com/Nisus74/pencil-skill)。编辑器操作以 [OpenPencil MCP](https://openpencil.dev/developers/mcp-server) 和当前连接的工具定义为准。

设计方法参考 [Anthropic frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design)、[Impeccable](https://github.com/pbakaus/impeccable)、[Taste](https://github.com/Leonxlnx/taste-skill)、[Apple Design Skill](https://github.com/dickwu/apple-design-skill)、[Apple HIG](https://developer.apple.com/design/human-interface-guidelines) 与 [GOV.UK 错误提示](https://design-system.service.gov.uk/components/error-message/)。未捆绑第三方 Skill、Apple 指南原文或脚本。
