# 项目事实与复用

## 查清范围

先读目标子树、邻近命名、布局、组件来源与变量绑定，按需核对项目 `AGENTS.md`、设计规范、品牌资料、代码 tokens、组件 API、断点和测试。分别记录 tokens、组件、内容与行为、视觉方向、响应式的权威来源。关键事实附节点或文件位置。遇到冲突才提问。项目事实留在项目。

## 项目记忆

优先沿用项目约定的 DESIGN.md、设计文档或 OpenPencil Spec（可用且获准时用 get_spec 读取）。同一决定只有一个权威位置，其他地方只保留链接；文档、代码与主稿矛盾时标出各自日期、来源和影响，不凭文件名或新旧直接覆盖。跨会话重查当前节点和绑定，旧 ID 不是身份。

只有要求保存长期决定且获准写入时，更新已确认的方向、理由、例外和替代关系。已有文档局部修订，Spec 先读再 edit_spec；没有位置时可提议[项目模板](../assets/DESIGN.template.md)。不复制变量表、试稿猜测或临时 ID。只读、Quick 和单侧同步不顺手写文档。

## 变量和模式

1. `list_collections` → `get_collection(id)` 找出集合、默认模式和每个 mode ID。用 `list_variables` 搜候选，按集合 ID、名称、类型和语义确认唯一性。用 `get_variable(id)` 的 `valuesByMode` 查各模式与别名。列表的简短 `value` 只表示默认模式。
2. 对代表节点查 `get_bindings(id)` 和 `get_variable_modes(id)`。确认具体字段、变量 ID、继承来源和生效值。值相同不代表已绑定。模式可能从父级继承，子级也能覆盖。
3. 已获写入授权时，缺失的集合与变量可用 `create_collection`、`create_variable`。`set_variable(id, mode, value)` 用变量 ID 和模式 ID 改共享值。`set_variable_mode(ids, collection, mode)` 只改变指定图层或页面显示的已有模式，`mode: null` 恢复继承。增加模式需核对当前工具实际支持的创建路径。不要靠切换模式来创建模式。
4. `bind_variable(node_id, field, variable_id)` 按类型绑定现有属性。例子包括 COLOR 对应 `fills/0/color`，FLOAT 对应 `itemSpacing`。先核对填充索引与字段，传 `null` 会解绑。改后重新读变量、绑定、有效模式及受影响的实例。涉及视觉时检查实际图像。

## 组件与库

获准整页盘点且有 analyze_clusters 时可找重复结构，按语义复核后才提取。用 `list_components` 区分 `document` 与 `libraries` 来源，必要时查 `list_libraries`。注意过滤范围和结果上限。结合 `get_node`、`get_jsx` 与 `export_component_map` 检查实际类型、来源、变体、覆盖与引用数量。名称相同或外观相似时逐项核实。数据不足时说明来源未确认。

- **Reuse**。角色、属性、状态和变量兼容时复用。嵌入新布局可用 `<Instance of="组件ID" />`。使用 `create_instance(component_id)` 后核对父级，必要时在授权范围内 `reparent_node`。库组件按 `library_id` 和 `asset_key` 调用 `insert_library_component`，有固定修订时保留。
- **Repair**。只有问题属于共享来源、来源可编辑且授权覆盖传播影响时才改源，并复查代表实例和覆盖。
- **Wrap / Extend**。需要局部差异时优先属性、插槽或外层布局，保留实例关系。
- **Create**。本地、已启用的库和项目代码都没有兼容候选时才新建，说明差异。一次性容器可保持 Frame。

交付时说明复用了什么、影响到哪里、哪些约束未能核实。只在项目约定和授权范围内更新长期设计文档。
