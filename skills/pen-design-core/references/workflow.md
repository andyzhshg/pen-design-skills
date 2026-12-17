# OpenPencil 现场操作

下文使用工具短名。按当前连接的命名空间和 schema 调用，确认提供方为 OpenPencil。缺少某项能力时用已开放的等效工具或说明缺口，禁止借脚本、设置变更或其他 MCP 绕过授权。

## 定位目标

- 完整连接先 `list_documents`。记录文档的 `id`、`kind`、路径、`current_page_id` 和相关 `pages`。用户指定的目标优先。前台页、会话上次使用的文档和应用内聊天绑定的文档可能不同。不要按列表顺序猜测。
- 将文档 `id` 作为 `document_id`，页面 `id` 作为 `page_id`。读写和导出都对接受这些参数的工具显式传入两者。单传 `page_id` 只能在当前会话文档中定位。文档名或页面名重名时按路径、ID 和父级确认。重开、切页或跨会话后重新定位。
- 请求指向选区时先 `get_selection`。用 `get_page_tree(root_id, depth)` 限制范围，或先浅读页面，再用 `find_nodes` 定位。`get_node(id, depth)` 取具体属性，`get_bounds(id)` 看绝对位置。页面、画板 Frame、图层是三种不同目标。用户要求一个产品页面时通常在指定 Page 上组装 Frame。
- 若服务器只分享选区（Share only the selection），以 `get_selection` 返回节点为根。仅用可用的 `get_node`、带 `root_id` 的 `get_page_tree`、`describe` 和不带路径的 `export_image` 检查选区及后代。没有选中内容就请用户选中。明确说明未检查整个文件。写入请求需先具备对应编辑权限。
- 没有 OpenPencil 连接时说明缺少的能力。若用户已给静态图，可按其内容做有限点评，不能把图片描述当成编辑器读回或变量检查。

## 文档生命周期

- 已打开的设计可直接操作，包含未命名的新设计。仅当需求确实包含打开或创建文档时使用 `open_document(path)` 或 `create_document(kind="design")`，再核对返回目标。传入创建路径可能立即写盘。普通页面修改不需要新文档。
- 旧 `.pen` 在 OpenPencil 中作为导入源。检查外部引用、特殊图层、邻近图片、字体、组件覆盖和主题组合，标出缺失项。必要时请用户在桌面应用打开源文件。保留源文件，按授权另存到未占用的 `.fig`。不承诺无损往返。
- 写入通过编辑器进行。明确需要持久化时，在允许的 MCP 根目录和授权路径内 `save_document`，核对返回路径。已有文档可能还包含用户的其他未保存改动。避免擅自覆盖、关页、丢弃或切换活动页。不能保存时交代内存状态。需要验证重开时只对可安全重开的文件进行，重新定位并按语义比对。

## 画布与布局

首次为 `render` 写 JSX 前调用 `get_authoring_reference`，按当前版本的设计 JSX 生成图层。单个表达式可直接传，多语句最后用 `return` 返回 JSX。先检查同名资产和目标父级，显式提供 `parent_id` 或顶层放置区域，查看返回警告，再读回树与尺寸。

```jsx
<Frame name="Summary" w={320} h="hug" flex="col" gap={8} p={20}>
  <Text name="Title" size={20} weight="bold">本周概览</Text>
  <Text w="fill" size={14}>检查长文本和窄屏下的换行。</Text>
</Frame>
```

- 普通内容使用 Auto Layout。`flex="col"` / `flex="row"` 决定流向。`fill` 依赖父级提供空间，避免和同轴 `hug` 循环。检查长文本、真实字体、最小宽度、裁剪及窄屏重排。
- 小改优先使用 `update_node`、对应的 `set_*` 或补丁。需要重建子树时先查 `get_jsx`，检查截断、`keepChildren`、实例及变量声明。`replace_id` 涉及子树替换，别假定所有后代 ID、覆盖与绑定都能保留。按需重读并核对。
- 导出的 JSX 可能包含会改写同名集合的 `defineVars`。局部任务引用已存在的变量与实例，剥离越界声明。仅在已授权创建或更新集合时使用 `defineVars` 和 `defineMode`。

工具行为参考 [MCP Server](https://openpencil.dev/developers/mcp-server) 和 [Coming from pen.dev](https://openpencil.dev/user-guide/coming-from-pen-dev)。
