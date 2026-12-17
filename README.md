# OpenPencil Design Skills

用中文让 Agent 在 [OpenPencil](https://openpencil.dev/) 里建立设计标准、构建组件、组装页面、只读审查、打磨质感和同步代码。保留 `$ask-pen` 和 `$pen-*` 命令。主分支的画布操作只使用 OpenPencil MCP。

## 一行安装到项目

在需要使用设计命令的项目根目录运行

```bash
npx skills@latest add andyzhshg/pen-design-skills
```

需要 Node.js 和 npx。出现提示时选择 Codex、项目范围和全部 8 个 Skills。检查 `.agents/skills/pen-design-core/SKILL.md` 的介绍是否写明 OpenPencil。安装后新开一个任务，让客户端重新加载指令。

已经安装过旧版的项目也用这条命令更新。若旧目录有本地改动，先用版本控制保存。两个版本使用相同的命令名，建议每个项目只装一套。旧版安装方法见[保留 pen.dev](#保留-pendev)。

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

# 明确指定 Codex，项目级安装全部 8 项
npx skills@latest add andyzhshg/pen-design-skills --agent codex --skill '*' -y

# 希望多个项目都使用同一版时，选择用户级安装
npx skills@latest add andyzhshg/pen-design-skills --global
```

[skills CLI](https://github.com/vercel-labs/skills) 负责发现和安装。六个业务命令都依赖同级 `pen-design-core`，核心也会按自然语言请求读取相应业务指令。装全套可保证所有路由都可用。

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

### 继续使用旧设计稿

OpenPencil 可打开 `.pen`。首次保存为新 `.fig`，保留原文件。跨文件引用、部分特殊图层以及浏览器中的本地图片可能缺失。迁移后核对主题组合、组件实例、字体和资源。详见[官方迁移指南](https://openpencil.dev/user-guide/coming-from-pen-dev)。

```text
请在 OpenPencil 检查已导入的 login.pen，对比我提供的旧截图。
列出缺失图片、组件引用和主题差异，先不要保存。
```

## 命令速查

| 命令 | 何时用 | 交付与边界 |
| --- | --- | --- |
| `$ask-pen` | 不清楚从哪开始 | 推荐命令和可直接复制的请求，不执行 |
| `$pen-system` | 设计标准、变量与主题 | 盘点集合和模式，核对代表消费者 |
| `$pen-component` | 按钮、表单项等复用单元 | 处理组件源、变体和授权实例，验证继承与覆盖 |
| `$pen-page` | 新界面或流程 | 在目标 Page 下用 Frame 组装状态与响应式布局 |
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
```

静态检查覆盖 [manifest.json](manifest.json)、8 个 Skills、6 份共享参考、依赖、调用策略和 [10 个中文场景](evals/pen-command-suite.json)。行为和集成验证见[测试协议](evals/forward-test-protocol.md)。

本次在 OpenPencil 临时文档中实测了双模式变量、组件与实例、Auto Layout、图像导出、布局检查、补丁预检与旧值冲突、单模式值修改和 CSS 导出。另以独立模拟检查选区只读和超时后避免重复创建。尚未在真实项目中验证旧稿导入、保存重开、外部组件库、并发编辑或完整前端同步。

## 致谢

组件优先、骨架优先和小批验证思路参考 [Nisus74/pencil-skill](https://github.com/Nisus74/pencil-skill)。编辑器操作以 [OpenPencil MCP](https://openpencil.dev/developers/mcp-server) 和当前连接的工具定义为准。
