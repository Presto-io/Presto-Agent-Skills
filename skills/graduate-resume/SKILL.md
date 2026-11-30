---
name: "graduate-resume"
description: "Use when collecting and verifying Chinese graduate resume facts, or generating a generic or targeted resume package; by default a package combines 44 styles in one PDF, with an optional photo."
metadata:
  short-description: "毕业生简历资料契约与离线生成工作流"
  version: "0.6.2"
  portability: "canonical"
  supported-runtimes:
    - Codex
    - Claude Code
    - Gemini CLI
    - OpenCode
    - OpenClaw
    - Hermes Agent
    - DeepSeek Harness
---

# Graduate Resume

## Objective

把毕业生提供的个人资料、教育、技能、项目、实训、经历、目标岗位和照片信息整理为一份可审阅、可验证、可离线消费的 `graduate-resume.md`。在资料通过校验后，再进入后续主题规划、定向选择和 Markdown/Typst/PDF 渲染流程。

## Use When

- 用户要整理一名电气、机电、智能制造、发电厂或新能源方向大专毕业生的真实简历资料。
- 用户需要先建立主题无关的 canonical 简历资料，再决定通用版、定向版、照片版或无照片版。
- 用户需要离线、零 token 的 `validate`、`target`、`plan`、`render`、`batch`、`verify` 工作流。

## Inputs

- `source_facts`: 候选人提供的已核实资料、待核实资料、目标单位/岗位信息和照片情况。
- `templates/graduate-resume.md`: canonical Markdown/YAML 资料模板。
- `references/schema-and-review-contract.md`: 字段职责、稳定 ID、复核状态、一次追问和阻断规则。
- `references/targeted-render-delivery-contract.md`: 目标投影、四态条件、三主题最终 Markdown、自包含照片与 patch/authority 干净投递契约。
- `references/phase-46-baseline.md`: Phase 46 骨架、夹具基线、CLI 边界和字体/依赖要求。
- `references/repository-publication.md`: 技能提交前的学生资料隔离、合成夹具与暂存区审查边界。
- `fixtures/`: 有照片、无照片、通用版、多目标和错误样例。
- `scripts/graduate-resume.sh`: 离线公开 CLI 入口。

## 本次任务与质量基线

开始时从当前对话和已批准产物确认“人数 × 每人套数 × 每套页数”、参考版本、文案要求与照片模式。默认人类工作流中的“简历包”是**一名候选人的一个超长合订 PDF**：包含目录中的 44 款不同版式（基础三主题 + 视觉 41 款），理想情况下每款占 1 页；“44套”表示 44 种版式，“44页”表示合集页数时才按页数理解，不将两者或人数互相替代。用户明确要求其他数量、单款/三主题、拆分文件或其他格式时，以该显式要求为准；不得隐式改成三份或 ZIP。只有上下文仍无法判断时才追问。用户要求重写或参照他人写法时先阅读 `references/job-focused-writing.md`，完成语义重写后再排版；参考他人的行文而不借用其经历。批量修订与交付核查见 `references/revision-quality-contract.md`，本次更正须同步所有受影响的单份和合集。

## Canonical Workflow

资料整理和文案优化先阅读 `references/job-focused-writing.md`，以 HR 能快速识别的岗位匹配证据为目标：明确求职方向，突出相关技术、本人行动与真实成果；教育经历分开呈现学业表现和相关课程，相关课程优先，优秀成绩有据才强调。原始事实与熟练程度必须保留。离线渲染器按已确认岗位/招聘要求或通用求职方向自动排序课程并对正文匹配词组加粗，每段最多 3 处；测量和正式渲染共用强调结果，不能仅在导出的 PDF 中临时加粗。

1. 收集候选人的个人资料、教育、技能、证书、项目、实训、经历、目标岗位和照片情况。
2. 对缺失且影响可信度的资料执行一次追问，不循环追问。
3. 生成或更新 `graduate-resume.md`：把首页信息栏所需的 `profile`、可选本地 `photo` 路径和派生偏好写入 YAML frontmatter；把教育、技能、证书、项目、实训、经历和目标写入 Markdown 正文。
4. 运行 `validate` 检查 schema、必填、稳定 ID、待确认事实、照片状态和 target 完整度。
5. 资料通过 `validate` 后，使用 `render --generic` 或 `render --target <stable-id>` 预检单份版本；使用 `batch` 预检 generic 与全部 confirmed targets。这两个底层命令生成保守稳妥、现代简洁、个性设计三个基础主题，仅是简历包的准备步骤。
6. 检查预检中的版本矩阵、逐条件四态、gap allow、完整 stems 和 `added/updated/unchanged/removed`。没有确认时不改变 current/history；确认无误后用完全相同参数追加 `--confirm --approval-digest <该次预检输出的64位digest>`。
7. 逐页检查三个基础主题的布局、文字和照片；单页与双页都检查逐栏铺满。`fill_satisfied` 为 false 时如实说明，不能声称满足铺满。正常内容优先单页；自动双页须两页达标，强制双页内容不足时显示警告。
8. **用户要求“简历包”且未指定其他数量时，继续生成目录中的其余 41 款，并连同基础三款合订为一个 PDF，目标共 44 款。** 不得在三个基础主题完成后停止并把三份文件或 ZIP 当作简历包交付。逐款核验、合订、统计实际款数和页数；不合格或缺失时如实说明，不伪报 44 款。
9. 失败时按稳定错误码修正事实、覆盖冲突、gap、照片、字体、命名碰撞或投递根异常，再重新预检。不要手工发布 partial triple 或绕过 `.work`/history 审计。
10. 使用 `verify --workdir <临时证据目录>` 运行完整技能验收。其发布、跨运行环境和人工 UAT 证据缺失应如实说明，不能替代本次产物的 PDF 页数、内容与视觉检查。排版回归入口见 `references/targeted-render-delivery-contract.md`。

## 简历包的视觉样式

生成前核对用户提供的全部已确认事实，尤其是技能说明、资格证书、实训动作和实习职责；不要只提取标题而丢弃说明。可将已提供的事实整理成清楚的行动描述，但不得补造课程、成绩、熟练度、项目或量化成果。正常内容优先充实一页；确需两页时两页都须有充分正文。资料不足时说明缺失事实，不以超大间距或重复内容冒充铺满。

全部运行环境必须使用本技能的模板目录和渲染脚本，不得另建布局族或仅换配色冒充 44 款模板。模板总数是候选目录数量，不是交付保底数量。生成前阅读 `references/visual-styles.md` 的有限轮次选样流程和 `catalog.json` 的逐模板推荐字数。先依据真实资料准备一次正文；不在推荐范围时最多重新组织一次已确认事实，资料仍不足则排除该款，不编造、不堆套话、不删除必须保留的事实。

41 款视觉样式固定执行：默认字号渲染并检测 → 必要时在模板范围内调整字号一次并复检 → 保留合格版或排除。禁止重复调用渲染器重置次数、继续改字号、放宽阈值或为凑齐 44 款改模板。Typst `measure/query` 检查正文区域未用高度和模块间隔，PDF 检查逐页密度、完整性、安全区及字体。`--allow-sparse-preview` 仅供明确标注的模拟诊断展示，不得进入正式合订本或冒充合格。使用 `graduate_resume_style_collection.py` 自动生成合格样式合订本和逐款排除清单；全不合格时不生成空合订本。基础三主题保持原事务入口与逐栏冻结测量，不额外循环调字号；通过其原有逐栏检查后才可通过 `--canonical FINAL_MD PLAN_JSON` 加入同一合集。

八款参考复刻的有照片版本由技能内置脚本在运行时生成抠图、网点、相纸和装饰组合，不能直接覆盖为统一矩形照片槽。照片须为经透明度验证的 PNG、浅色纯背景或可可靠分离的均匀蓝/绿背景人像；无法可靠抠图时返回 `PORTRAIT_CUTOUT_REQUIRED`，不可静默退化。无照片版本继续使用不含人像的背景。

模板目录共 44 款：基础三主题、风格合集 33 款、美图参考复刻 8 款。需要后 41 款单页视觉选样、对照修订或数字居中调整时，阅读 `references/visual-styles.md`，使用 `scripts/graduate_resume_styles.py`。此入口消费已验证的最终 Markdown，另存 PDF，不替代三主题 `render` / `batch` 的事务、资料校验与 current/history 契约。

### 默认简历包与 44 款演示合集

在没有其他显式交付要求时，“简历包”应按一个包含 44 款版式的超长合订 PDF 规划：基础三主题和视觉 41 款各作为独立样式页，理想目标为每款 1 页，合订顺序和实际页数写入交付报告。`render`/`batch` 仍只负责其公开的通用或定向三主题子步骤；它们不会自动生成 44 款，也不能据此宣称已完成默认简历包。应先用三主题入口取得已验证的 canonical/plan 结果，再用视觉样式入口和 `graduate_resume_style_collection.py` 逐款生成、审计并合订；基础主题只有在提供对应 `FINAL_MD` 与 `PLAN_JSON` 后才会加入合集。

默认目标数量为 44 款。若某款因事实不足、内容稀疏、溢出、照片抠图、字体、页边界或其他质量门禁失败，必须在 `selection-report.json` 和面向用户的报告中列出样式、失败原因、是否仅作带明确警示的模拟诊断，以及实际合格数量；不得悄悄只交三款、把低质或虚构内容凑入正式合集，或把未通过样式冒充正式合格。mock/演示可以保留诊断样张，但必须明确标注“非正式合格、不可用于真实学生交付”；正式包只合并通过门禁的页面。若 44 款无法全部合格，应报告 `request_satisfied: false` 或等价的未满足状态，并说明缺口，不以 ZIP 替代合订 PDF。用户显式要求其他数量或形式时优先执行该要求并报告实际数量。

## One-Time Questions

- 缺 target 时：询问一次是否提供单位/岗位；用户明确不提供后，继续生成通用版。
- 照片可选：询问一次是否提供本地照片；用户没有照片或选择无照片时省略 `photo` 字段并继续。
- 缺核心事实时：只问缺失的真实资料，不询问主题配色、Typst 细节、字体或布局坐标。

照片默认策略：`photo` 存在时必须是学生明确提供的本地路径；字段不存在即走无照片版。

## Finalized Markdown / CLI Entry

```bash
skills/graduate-resume/scripts/graduate-resume.sh validate \
  --input skills/graduate-resume/templates/graduate-resume.md

skills/graduate-resume/scripts/graduate-resume.sh target \
  --input skills/graduate-resume/templates/graduate-resume.md

skills/graduate-resume/scripts/graduate-resume.sh plan \
  --input skills/graduate-resume/templates/graduate-resume.md \
  --theme <conservative|modern|expressive>

skills/graduate-resume/scripts/graduate-resume.sh render \
  --input graduate-resume.md \
  --generic \
  --delivery-root delivery

skills/graduate-resume/scripts/graduate-resume.sh render \
  --input graduate-resume.md \
  --target target-grid-001 \
  --not-applicable target-grid-001 condition-0123456789abcdefabcd "招聘方确认本批次不适用" \
  --delivery-root delivery

skills/graduate-resume/scripts/graduate-resume.sh batch \
  --input graduate-resume.md \
  --allow-gap-target target-grid-001 \
  --delivery-root delivery

skills/graduate-resume/scripts/graduate-resume.sh verify \
  --workdir <临时证据目录>

# 默认简历包：三个基础主题由 render 产生；每款计划由 plan 产生。
python3 skills/graduate-resume/scripts/graduate_resume_style_collection.py \
  --input <已发布的最终Markdown> --output <全新内部合集目录> \
  --canonical <保守稳妥Markdown> <保守稳妥plan.json> \
  --canonical <现代简洁Markdown> <现代简洁plan.json> \
  --canonical <个性设计Markdown> <个性设计plan.json>
```

`render` 在 `--generic` 与 `--target` 中二选一，固定采用 patch 语义；`batch` 默认展开 generic + all confirmed targets，固定采用 authority 语义。`--retain`、`--exclude`、`--pin`、`--allow-gap-target` 可重复；不适用覆盖只有 `--not-applicable <target-id> <condition-id> <reason>` 这一种公开三参数语法。先运行上述命令查看预检，再追加 `--confirm --approval-digest <该次预检输出的64位digest>` 发布。

## Runtime Adapter Notes

先检查所选 Python 环境能导入 PyYAML、Pillow 与 PDF 读取后端（PyMuPDF 或 pypdfium2）；头像合成已不依赖 NumPy。Typst 使用 0.15.1；PDF 物理门不再强制 Poppler。缺失依赖可安装到调用方工作目录的虚拟环境或依赖目录，不写入技能文件夹。

有照片的信息栏必须在整组文字与照片布局底部保留至少 3 mm 的实体内边距，使分割线与正文侧栏底色分离。不得依赖照片比文字高时自然产生的留白，或会在布局边界折叠的块间距；测量与正式渲染必须使用同一结构，并检查文字高于照片、照片高于文字两种情况。

现代简洁、个性设计是强制左右双栏主题，每一页左右两栏都必须有真实正文，禁止回落单栏，也不能用空白栏冒充双栏。现代简洁主题的浅色侧栏允许 60、70、80、88 mm 候选宽度，逐栏测量后选择完整且铺满的双栏组合；资料没有证书或独立项目时，也应评估“技能＋实训”侧栏和其他合理的模块分配。优先保持模块完整；长模块必要时可按完整条目跨栏，并在两栏分别重复模块标题，不拆开单条经历。无法保持指定结构、完整内容与可读边界时返回 `LAYOUT_UNSATISFIABLE`，不得发布结构降级产物。单页/双页铺满约束继续执行；保守稳妥保持单栏。

来源明确列出出生日期、籍贯、民族和政治面貌但未列性别时，可使用 `出生日期：…；籍贯：…；民族：…；政治面貌：…` 的概述格式，渲染器将其拆为独立信息栏字段；不得根据照片推断性别。其他未匹配的概述保持完整。

头像规范化时以透明像素补齐隐形尺寸槽位，禁止添加白色底框，保持 contain 等比显示。正文说明段落（概述、课程、技能、资格说明、项目/实训/经历说明及备注）整体向内缩进一字符，首行与续行保持同一起点；标题、条目名称、日期角色等元信息与信息栏保持各自对齐。成果项目符号使用一字符宽的独立标记列，圆点在该列与第一行字符高度内居中，正文及续行从一字符处开始，与普通说明段落对齐；禁止用空格凑缩进。独立说明段落统一以中文句号结束，已有问号或叹号保留，不将分号、逗号留在段尾；标题、日期、角色和信息栏不加句号。仅在展示层规范标点，不修改原始事实。排版变化后重新测量并验证逐页逐栏铺满。

信息栏采用对齐的两列网格，列间距 8 mm、行间距 2.5 mm，每个单元格为 15 mm 固定宽度标签与字段值，标签和内容之间留白，不加冒号、分隔点、逗号或句号。电话与邮箱排首行；标准四段个人资料严格匹配后拆为性别、出生日期、民族、籍贯，随后展示现居地等其余联系方式。标签用主题适配的次要颜色，字段值保持清晰。仅移除该标准句式的语法标点和“出生”“籍贯”等已由标签表达的字词；原始资料保持不变，其他自然语言概述保持完整，不猜测字段。三主题及有照、无照版本均用实际布局重新测量，检查邮箱换行、标签列对齐、逐项只出现一次和单页/双页铺满。

模块标题统一使用本地 Lucide 0.468.0 线性 SVG：教育 graduation-cap、技能 wrench、证书 badge-check、项目 folder-kanban、实训 flask-conical、经历 briefcase-business，预留基本信息 user-round 与概述 file-text。原始 SVG 与 ISC 许可位于 `assets/icons/lucide/`，来源为 https://github.com/lucide-icons/lucide/tree/0.468.0/icons 。生产模板内嵌 SVG 字符串以保持交付 Typst 自包含；更新图形时同步原始 SVG 与模板映射。

图标按主题 accent 着色，尺寸 4.2 mm，作为标题行内字符占位，使用 box 的 14% 基线对齐，图标与标题文字间距 1 mm。图标从原标题起点开始，标题文字自然向右移动 5.2 mm；不使用悬挂、负缩进、绝对定位或逐图标偏移。浅色侧栏保持原始底色边界。正文横向起点、栏宽和段落间距保持不变，标题行高度由行内排版自然计算并重新检查分页。基本信息头部没有模块标题时不额外添加图标。视觉检查须放大检查图标与文字的行内对齐、底色边界及裁切；模块图标可见图形中心与标题字框中心的纵向偏差不超过 0.5 pt。单页与双页铺满检查照常执行。

Codex、Claude Code、Gemini CLI、OpenCode、OpenClaw 与 Hermes Agent 都应保留完整 skill folder，并通过同一个 `scripts/graduate-resume.sh` 执行上述 runtime-neutral 工作流。运行环境只需允许离线 shell、读取用户授权的输入/本地照片，以及写入用户授权的 workdir 和 delivery root。跨 runtime 的安装与发现验收属于 Phase 49，本技能不在 Phase 48 声称已经完成。

### DeepSeek Harness

整目录置于已启用 filesystem provider 的 `.dsh/skills`、`.agents/skills` 或 `customSkillDirs` 直属层；按精确名称用 `skill` 加载，支持资源相对返回的技能根读取。发现失败时显式读取本文件并执行本技能公开命令。核验实际依赖与工具插件、输入/支持读取、授权交付根/owned `.work` 和独立 verify workdir 写权限及 sandbox；源码核对不等于实机验收。

### HarmonyOS（DSHM）

整目录置于 DSH 技能根，按精确名称加载。本机 HarmonyOS PC 已用 toolchain Python 3.12、PyYAML、Pillow、pypdfium2、Typst 0.15.1 和技能内字体验证 `validate`、`plan`、`render`（三主题 PDF）、照片 PDF、PDF 物理门、视觉密度审计、头像抠图及 8 款参考样式。PyMuPDF/NumPy 在本机无法安装时，PDF 读取使用 `pypdfium2` 回退、头像合成使用 Pillow 回退；直接依赖 PyMuPDF 的物理测试会 skip，缺后端时物理门仍以 `LAYOUT_RENDER_MISMATCH` 失败关闭。`verify` 会按验收契约报告发布前提与人工 UAT 证据缺失，不能把 `render` 成功当作完整验收。交付根写用户可见工作区，回退沙箱时用 `publish`；真实学生资料与照片不得进入仓库或公开交付根。

## Outputs

- `graduate-resume.md`: 候选人可审阅的 canonical 资料源文件。YAML 只保存信息栏和派生偏好；正文按语义模块保存其余事实，正文顺序不是事实语义。
- `validate` diagnostics: 仅用于说明为什么当前资料不能进入 final render。
- target brief summary / frozen plan: 输出不含候选人事实、照片路径或 EXIF 的 JSON 摘要。
- layout evidence: `verify` 仅在调用方临时 workdir 中生成受控 Typst/PDF/PNG 样张证据。
- render/batch preflight: 只显示有界版本矩阵、四态、digest、stems 和 delta，不显示完整理由、联系方式、照片路径或绝对路径。
- 默认简历包：一个合订 PDF，目标为 44 款不同版式；不足时明确报告实际款数与原因，不默认交付 ZIP。模拟诊断合集必须标注为非正式。
- 基础主题子流程 current: 平铺的正式 Markdown/Typst/PDF triples；不包含 manifest sidecar、完整 evidence、preview、照片中间件或日志。
- history: 只归档 updated/removed 的旧完整 triples；精确 no-op 不创建 history、不改变 inode/mtime。

## Verification

- [x] `scripts/graduate-resume.sh --help` 暴露 `validate`、`target`、`plan`、`render`、`batch`、`verify`。
- [x] 模板可表达 candidate、education、skills、certificates、projects、training、experience、targets、photo、preferences。
- [x] fixture 至少覆盖：有照片、无照片、通用版、多目标、未知字段、重复 ID、待确认核心事实、非法照片路径。
- [x] canonical 主流程不包含 runtime 私有语法。
- [x] `validate`、`target`、`plan`、`render`、`batch`、`verify` 被定义为离线、零 token 边界。
- [x] `plan --theme <conservative|modern|expressive>` 可冻结主题、页数和照片模式；每个主题均进入实际 Typst 布局，`verify` 对固定有照/无照、短内容、临界和压力样张逐页检查 A4、页数、锚点与条目归属。
- [x] `render` 以 patch 发布一个 generic/target 三主题矩阵并保留其他 current；`batch` 以 authority 发布 generic + all confirmed targets，并在确认前显示 removals。
- [x] gap allow 逐 target 生效；unknown 只警告；`--not-applicable TARGET_ID CONDITION_ID "REASON"` 是唯一公开覆盖入口。
- [x] 任一候选或事务失败不改变 current/history；相同输入为 true no-op。
- [x] 不可满足的强制页数经公开 shell CLI 以非零退出和稳定 JSON `LAYOUT_UNSATISFIABLE` 失败，不输出 traceback、部分 Typst、PDF 或 PNG。
- [x] 受控编译锁定 Typst 0.15.1、skill-local 字体和 `--ignore-system-fonts`；照片槽位不超过 35 mm x 49 mm，默认 contain 等比、禁止拉伸，只有主题显式许可时才可受控裁切。

## Safety

- 严禁将任何真实学生的简历源资料、联系方式、照片、预览、Markdown/Typst/PDF 成品或含个人信息的日志提交到技能仓库。真实资料和制作 workdir 必须位于仓库外；仓库 fixtures 只能使用完全虚构资料，照片测试仅使用无身份信息的合成像素。维护或提交技能前阅读 `references/repository-publication.md`。
- 不要把 target 关键词、主题偏好或照片布局回写为基础事实。
- 不要把未确认、过期或推断出的资料当作 final render 事实。
- 不要为照片生成、猜测或写入远程 URL；无照片时省略 `photo` 字段。
- 不要把主题、页数或照片布局回写为 `graduate-resume/v2` 的基础事实；照片必须是显式本地文件，且无照片输出不得保留图像、路径、EXIF 或照片装饰。
- 不要把电话、邮箱、身份证、原始招聘 URL 写入输出 stem 或 history 路径。
- 不要把完整 condition reason/evidence、preview、normalized photo 或 manifest sidecar 放入 delivery root。
- 不要在未检查权威目标矩阵和 removals 时追加 `--confirm`。
- 不要把 Codex、Claude Code、Gemini CLI、OpenCode、OpenClaw 或 Hermes Agent 的私有语法写入 canonical 主流程。
