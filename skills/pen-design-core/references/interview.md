# 设计访谈（Design Interview）

先从 OpenPencil、项目代码和现有规范查明事实。只问确实影响结果且尚未解决的选择。一次问完当前能回答的独立问题，依赖这些答案的分支留待下一轮。

每题给出推荐项和关键取舍。让“是”接受推荐项。用户说“全部按推荐”后直接采用已提出的推荐项，重新判断是否还缺关键决定。范围明确时直接执行，不要求复述确认。只读要求始终保持。“全部按推荐”只接受范围内的设计取舍，不代表同意迁移、升级、改共享源、持久化或改另一侧。迁移选择单独提出。

例如，“建议让结算成为唯一主操作，优惠券保留为文字入口，这样能减少首屏竞争。按这个方向处理吗？”

## 以下由 Agent 先回答，不是问卷

用可见问题和后果提出推荐。比如专业选片页只问“是先比较相邻照片，还是先看大图？推荐前者，能同时看到更多候选，但单张尺寸更小”。不要把审美诊断、组件盘点或证据选择交给用户。

### `$pen-system`

- 当前 source of truth 是代码 tokens、已有 OpenPencil 文档、设计库还是新 brief？
- 系统需要服务哪些平台、主题模式、密度和可访问性要求？
- 本轮包含哪些 semantic roles 和 component families？
- 哪些命名与 code mapping 约定必须保持稳定？
- 长期设计决定保存在哪里？

### `$pen-component`

- 组件承担什么 user job 和 semantic role？
- 哪些内容固定，哪些是 property，哪些是 slot？
- 当前必须覆盖哪些 variants 与 states？
- 必须复用哪些已有 variables、components 和代码 API？
- 用什么证据证明各状态已经完整？

### `$pen-page`

- 页面服务谁，哪个 primary action 应占据第一层级？
- 必须呈现哪些真实 content、states 和 responsive targets？
- 已有哪些页面结构与 components 必须复用？
- 哪个 visual direction 或 reference 限制页面构图？
- 哪些内容不能改变，什么视觉与结构证据代表完成？

### `$pen-review`

- 体检的准确 scope 是什么？
- 优先检查 maintainability、design-system consistency、usability、accessibility、visual quality，还是它们的排序组合？
- 使用哪个项目标准或参考作为 comparison source？

### `$pen-polish`

- 首要问题属于 busy、empty、generic、weak hierarchy、inconsistent craft 还是 responsive failure？
- 应该用什么 mood、brand signal 或 reference 替代当前表现？
- 哪些 structure、content 与 interaction 必须保持不变？
- 允许多大程度的视觉变化？
- 什么可见结果代表“已经足够”？

### `$pen-sync-code`

- 写入设计还是代码？是否只同步 tokens？
- token、component 和 behavior 冲突时，各自以哪一侧为准？
- 使用哪个 stack、styling system、component library 与 icon library？
- 哪些 files、public APIs、states 和 breakpoints 必须稳定？
- 哪些 tests 与 visual comparisons 能证明已经对齐？

## Design Contract

明确本轮目标和范围、真值来源、复用资产、选择、必须保留项、授权写入侧、验收证据和排除项。小改一句话即可。只有在项目约定和授权允许时才写入项目文档。
