# school-pptx Markdown 契约

本文档是 `school-pptx` v1.20 唯一公开的 Markdown 写作契约。Markdown 只描述逻辑内容；布局集合、槽位类型和文字预算以 `templates/standard-school.manifest.yaml` 为机器事实源。

## 可复制的最小示例

```markdown
---
title: "职业院校智能制造课程建设"
subtitle: "课程体系、实训条件与实施路径"
school: "示例职业技术学院"
department: "智能制造学院"
program: "机电一体化技术"
course: "智能产线安装与调试"
author: "课程建设团队"
presenter: "示例教师甲"
date: "2026-07-13"
theme: "standard-school"
---

::: slide {layout="cover"}
:::

::: slide {layout="contents"}
:::

::: slide {layout="title-content"}
## 建设目标

### 课程目标

围绕**岗位能力**组织课程内容，并用==真实任务==贯穿教学。

::: notes
先说明课程目标，再说明任务来源。
:::
:::
```

## YAML formatter

公开 YAML 只允许以下十个键，生成示例也必须保持此顺序：

1. `title`
2. `subtitle`
3. `school`
4. `department`
5. `program`
6. `course`
7. `author`
8. `presenter`
9. `date`
10. `theme`

未知键是错误。可选值缺失时直接省略，不写空占位。`theme` 必须是 manifest 的 `available_themes` 之一。

以上十个 YAML formatter 值全部必须是字符串标量。日期样式、布尔值、数字、序列和映射不得以 YAML 隐式类型进入逻辑模型；有这类字面值时必须加引号或改写为字符串。例如必须写 `date: "2026-07-13"`，不能写 `date: 2026-07-13`。

D-02 锁定以上白名单。D-03 规定：YAML 未提供 `title` 时，正文中第一个且唯一的文档级 `#` 作为标题回退；YAML 已有 `title` 时它不覆盖 YAML。文档级 `#` 最多一个，且永不进入目录。目录只收集 `layout="section"` 幻灯片内的 `##`，不收集三级内容页标题，不添加项目编号，并严格保持源码顺序。

## slide 与标题

公开容器必须写成 `::: slide {layout="..."}`。D-01 要求 `layout` 必填；公开属性只允许 `layout`。D-04 明确拒绝 `id` 以及任何其他属性。缺失、未知或不可由 Markdown 控制的布局均验证失败。

除 `cover`、`contents` 两个空容器外，每个可创作容器恰好包含一个普通 `##` 标题。slide 外的 `##`、重复 `##` 或其他无法归属的标题均为错误。

## 顶层内容块

D-05 定义完整段落、完整列表、单张图片、完整表格和 fenced code 为原子顶层块。空行结束段落；连续列表项组成一个块；只有“表头 + 合法 Markdown 分隔行 + 全部数据行”才能组成一个完整表格块。分隔行和每个数据行必须与表头列数相同；`table` 与 `timeline` 都遵守此结构约束。

`### 标题` 是强制块边界，只绑定紧随其后的一个完整块，并作为该块的可见小标题。空 `###` 只创建边界，不产生可见小标题。连续未消费的 `###`、`###` 后没有块或把 `###` 绑定到 notes 都是错误。

D-06 规定 `two-column` 按源码顺序配对块：1/2、3/4，依此类推；最后一个未配对块属于左栏，右栏为空。逻辑模型记录配对，不创建物理页。

D-07 规定 `title-content` 与 `two-column` 的块和 manifest 预算是后续展开输入。D-08 规定 Phase 43 生成的每张物理页都保留原逻辑 `##` 标题，不添加 continuation、序号或“续”后缀。

D-09 规定 `image-text` 是一个稳定正文块加一张或多张主图；每张图是后续一页的输入，标题、正文和 notes 保持不变。D-10 规定 `table` 的可选绑定 `###` 是表格标题，和表格构成不可拆复合块；它与幻灯片 `##` 标题是两个独立字段。

## 布局语义

本契约覆盖 `15/15 controlled layout semantics: 14 explicit + 1 implicit`。

| 布局 | 可创作内容 |
|---|---|
| `cover` | 显式空容器；内容来自 YAML 或文档标题 |
| `contents` | 显式空容器；条目仅由 `section` 的 `##` 自动生成且不编号 |
| `section` | 一个 `##`，不得有正文 |
| `title-content` | 一个 `##` 和一个或多个有序块 |
| `two-column` | 一个 `##` 和按源码顺序配对的块 |
| `image-text` | 一个 `##`、一个稳定正文块和一张或多张图片 |
| `table` | 一个 `##` 和一个 Markdown 表格，可带绑定的 `###` 表格标题 |
| `timeline` | 一个 `##` 和唯一规范表头 `时间 | 标题 | 说明` 的表格 |
| `gallery` | 一个 `##` 和连续图片块，不允许其他正文 |
| `code` | 一个 `##` 和一个 fenced code block，保留语言和代码文本 |
| `hero-evidence` | 一个 `##`、一张带非空图注的本地主图，以及 2--3 行 `指标 | 数值 | 单位 | 短脚注` 表格 |
| `annotated-image` | 一个 `##`、一张带非空图注的本地主图，以及连续从 `1.` 开始的 3--5 个短标签 |
| `process-overlay` | 一个 `##`、2--6 行 `步骤 | 说明` 表格，以及可选的一张带非空图注的本地证据图 |
| `kpi-evidence` | 一个 `##` 和 2、3 或 4 行 `指标 | 数值 | 单位 | 短脚注` 表格 |
| `closing` | 不可创作；模板在文稿末尾隐式追加且只追加一次 |

显式 `layout="closing"` 无效。它必须产生：`closing 由模板在文稿末尾自动追加，不能在 Markdown 中显式创建或修改。`

## notes

D-11 使用 slide 内的 `::: notes` 表达演讲者备注。notes 可省略，最多一次，必须是 slide 的最后一个子节点；它不进入可见块和目录。逻辑 slide 后续扩展为多个物理页时，同一份 notes 复制到所有扩展页。

## 图片与图注

D-12 只允许普通 Markdown 图片 `![图注](path)`。相对路径只相对 Markdown 文件目录解析；显式绝对路径保持显式；禁止从当前目录、兄弟 skill、测试资源或网络回退。`image-text`、`gallery` 和所有新增视觉布局的每张图片都必须使用非空 alt text 作为可见图注；必要时可用文件名，空 alt 是错误。

D-13 规定图片与可选图注是不可拆的复合块，后续使用 `contain` 语义：保持宽高比、不裁剪、不把图注拆到另一页。D-14 规定缺失或非文件媒体必须使验证失败，同时逻辑 JSON 可保留 authored path、resolved path、源码位置、`exists: false` 和清楚标识的安全 placeholder 描述符，绝不能把回退元数据报告为验证成功。

## 受控视觉布局

新增布局仍只使用唯一的 `layout` 属性。不能叠加多个 layout，也不能给图片、标注或数据卡增加坐标、尺寸、字体、颜色、裁切、背景、动画或 raw OOXML。

```markdown
::: slide {layout="hero-evidence"}
## 实训成效
![设备工位](media/cell.png)
| 指标 | 数值 | 单位 | 短脚注 |
|---|---|---|---|
| 完成率 | 98 | % | 阶段验收 |
| 覆盖班级 | 12 | 个 | 本学期 |
:::

::: slide {layout="annotated-image"}
## 安全识别
![数控设备](media/cell.png)
1. 急停按钮
2. 防护罩
3. 操作面板
:::

::: slide {layout="process-overlay"}
## 故障诊断
| 步骤 | 说明 |
|---|---|
| 1 | 检查传感器状态 |
| 2 | 记录诊断结果 |
:::

::: slide {layout="kpi-evidence"}
## 质量数据
| 指标 | 数值 | 单位 | 短脚注 |
|---|---|---|---|
| 合格率 | 95 | % | 本周 |
| 完成数 | 48 | 件 | 本周 |
:::
```

`annotated-image` 的编号只映射到 manifest 所有的固定插槽；作者不写坐标，也不写自由段落说明。`process-overlay` 可以没有图片，缺图时使用纯原生流程预设。KPI 的“数值”列只接受数值字面量；单位、标签和短脚注可留空，不支持趋势、图表或 SVG。

新增布局的媒体只能是 Markdown 相对路径或显式绝对路径解析到的本地常规文件。渲染器先在受控路径、大小、格式和解码边界内完成单次 descriptor-read，冻结 SHA-256 与 payload 后才发射图片；后续发射只消费该 payload，不会按路径重读、联网搜索、下载替代图片、字体、图标或模板。媒体始终 `contain`，不允许作者请求裁剪或拉伸。

`gallery` 和 `image-text` 均使用 manifest 固定的 1--4 项媒体预设，图片及图注不能拆开。标题、图注、标注、步骤和 KPI 的溢出仅作为后续冻结分页的输入；本阶段不会缩字、改变预设或承诺物理分页，超过受控能力时将返回可定位错误。

## 行内语义与禁用面

D-16 仅增加两种行内语义：标准 `**bold**` 和受控 `==highlight==`。高亮颜色由模板决定，作者不能带颜色参数。D-17 不提供 animation、reveal、逐项出现或原生对象动画语义。

D-15 采用允许列表：fenced code 外拒绝 raw HTML、HTML 注释、通用 attributes、`id`、coordinates、`x/y`、width/height/dimensions、crop、footer、font/font-size、color/background 和 style 控制。任何未知 `:::` directive 也属于错误。fenced code 内容完全不透明，其中独立的三冒号行、`::: notes`、`::: slide {layout="..."}`、HTML、CSS、标题、坐标、字体或颜色字样都只作为逐行代码文本保留；只有同字符且长度不少于 opener 的 fence 才能闭合代码块。

## 诊断与退出状态

`validate` 聚合所有可定位错误，错误在警告之前，每组按 `(line, column, code)` 排序。规范首行是：

```text
<path>:<line>:<column> [<CODE>] <message>
```

随后必须提供 `slide`、`layout` 和一个具体 `fix`。行列从 1 开始。未知 YAML、未知主题、缺失/未知布局、显式 closing、未知 slide 属性、禁用样式、raw HTML、缺失媒体、notes 位置、非法标题和非法 timeline 都必须给出稳定代码和可执行修复建议。任何 `errors` 都使命令非零退出；即使写出诊断 JSON 也不得删掉错误或宣称通过。

普通 Markdown 中的 `{{待补充: ...}}` 与 `{{AI草稿: ...}}` 是未解决审阅标记，`validate` 与 `render` 均以 `REVIEW_MARKER_UNRESOLVED` 非零退出；fenced code 中的相同字面量保持不透明，不触发该诊断。

## render 与标准双产物

公开渲染命令为：

```text
render --input <reviewed.md> --out-dir <delivery-dir> [--stem <name>]
```

D-20 规定标准成功交付固定包含两个同 stem 文件：`<stem>.md` 和 `<stem>.pptx`。Markdown 始终发布，并逐字节保留输入文件。公开交付目录不得出现 manifest、logical JSON、diagnostics、logs、debug、verification evidence 或临时文件。

D-21 规定两个公开文件分别暂存、验证和替换，发布顺序固定为 Markdown first、PPTX last；PPTX 是 deck-ready 提交点。两个独立文件不构成跨文件原子事务，命令和调用 agent 均不得宣称整对文件可以事务式原子替换。

渲染状态只有以下三种：

1. 成功：发布同名 Markdown 与 PPTX，退出码为 0。
2. Best-effort：输入无效或媒体缺失，但仍可生成结构有效的同名 Markdown 与 PPTX；命令必须非零退出，明确提示异常、受影响逻辑页和非成功状态。PPTX 本身不得添加警告页、警告横幅或水印。调用 agent 必须向用户明确复述异常，并建议用户修正 Markdown 后覆盖异常 PPTX，或在工作流结束后手动修改。
3. 不可恢复失败：不得替换已有 PPTX，并以非零状态明确报告失败。

## 逻辑交接与范围

Phase 43 直接消费 `metadata`、`document_title`、`contents_entries`、`logical_slides`、`implicit_slides`、`coverage`、`errors` 和 `warnings`，以及块、位置、notes、媒体和 overflow evidence；不得重新解释 Markdown。

本契约不公开 PPTX geometry values、坐标、renderer 实现、physical pagination 实现、continuation title、notes XML、模板视觉修改或 package-manager 依赖。renderer 负责 PPTX 对象与物理分页；verification contract 负责自动证据与 runtime 边界；最终接受仍需真人 UAT。本阶段不实现这些下游工作。
