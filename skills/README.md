# Skills

Canonical skills live here.

Current skills:

- [jiaoan-lilun](jiaoan-lilun/SKILL.md)：按学校版式编写理论课教案，校验课时与四列表格，从 Markdown 生成 Typst/PDF。
- [consumables-list](consumables-list/SKILL.md)：核对课程耗材及用量口径，按六列模板生成可编辑 XLSX。
- [news-article](news-article/SKILL.md)：核验活动事实，按审阅稿提炼的写法起草、改写或审校校园新闻。
- [md-typ-pdf-skill-creator](md-typ-pdf-skill-creator/SKILL.md)：创建或改造垂直 Markdown → Typst → PDF 技能，附四阶段验收模板和独立开馆检查单示例。

- [zhigui-ppt-content-review](zhigui-ppt-content-review/SKILL.md)：按适用赛制审阅成长、就业赛道的参赛展示内容，接受 PPT、提纲、讲稿及其他可读取材料。
- [zhigui-ppt-generation](zhigui-ppt-generation/SKILL.md) · 提取职规赛 PPT 原料，打磨逐页内容，匹配 [30 套内置样式](zhigui-ppt-generation/references/styles/index.md) 与专属封面。每位选手独立交付 Markdown 与提示词，Banana CLI 可用时导出 PPTX。
- [zhigui-speech-cooaching](zhigui-speech-cooaching/SKILL.md) · 结合成长或就业赛道与个人 PPT 指导限时陈述、评委提问或综合面试，以及第三环节回应。复用 gongwen 交付个人 PDF。
- [banana-slides-ppt](banana-slides-ppt/SKILL.md)：通过 `banana-cli` 生成、修改和导出幻灯片。改版或混编时，按[原稿改版与混编验收](banana-slides-ppt/references/deck-workflows.md)复用原样式并逐页检查。
- [web-share-card](web-share-card/SKILL.md)：将网页链接生成可在聊天中分享的预览图片。
- [presto-toolchain-and-upgrade](presto-toolchain-and-upgrade/SKILL.md)
- [student-certificate](student-certificate/SKILL.md)
- [deep-research](deep-research/SKILL.md)：跨领域专题调研、证据核验和复杂决策。
- [debate-matrial-research](debate-matrial-research/SKILL.md) · 核验备赛证据，推演正反双方攻防，按辩位整理训练资料，按需复用 `gongwen` 生成公文 PDF。
- [debate-manuscript](debate-manuscript/SKILL.md) · 编排辩论赛四位辩手的上场手册，当前可生成四册和综合册的模拟 PDF。
- [evidence-backed-work-summary](evidence-backed-work-summary/SKILL.md): 教师总结与岗位述职，核验来源并续接相关附件；正式 PDF 依赖 `gongwen`，保留 UWS 环境适配，不提供后台监控。
- [professional-research-report](professional-research-report/SKILL.md)：专业申报调研/设置可行性报告，以人才需求、供给问题及本校条件形成四章论证；继承原 Word 格式，保留可追溯取证、图外标题备注和独立来源账本。内容、DOCX 格式与全页视觉分别复核，未纳入自动发布覆盖。

- [party-member-study-notes-cn](party-member-study-notes-cn/SKILL.md): 从学习材料与已确认个人经历起草、审阅党员学习笔记、心得体会和组织生活记录；默认优先依赖 `gongwen` 交付 PDF，不可用时用已有 PDF 工具兜底，并保留 Markdown 源稿，不计入四技能自动发布覆盖。

- [vocational-practical-exam](vocational-practical-exam/SKILL.md): 职业技能等级认定实操出题、逐字母版重构、评分表与只读 DOCX 审计。
- [vocational-theory-exam](vocational-theory-exam/SKILL.md): 职业技能等级认定理论命题、多套等值卷及独立答案评分文件。
- [vocational-exam-package](vocational-exam-package/SKILL.md): 显式依赖并复用前两项技能，统一套号、版本、成员集合与整包验收；安装时需三项完整目录。

职业认定技能安装须携带二进制母版：实操技能内两份用户原始 DOCX，理论技能内考生卷和答案两份派生 DOCX。试卷包复用依赖中的模板，不保留分叉副本；理论派生模板尚待用户人工版式审阅。

- [end-of-term-teaching-materials](end-of-term-teaching-materials/SKILL.md): 期末教学提交材料和表格的 Markdown intermediate 到固定模板 Typst/PDF、deterministic table artifacts、calculated score evidence 和 workbook 的工作流。
- [graduate-resume](graduate-resume/SKILL.md): `0.6.2` 毕业生简历工作流（Typst `0.15.1`）；真实资料校验后，离线生成通用或定向的三主题 Markdown/Typst/PDF，并可将基础三主题与视觉 41 款合并为默认目标 44 款的单个超长 PDF（理想每款 1 页）。三主题 `render`/`batch` 只是该合集的子步骤，不自动生成 44 款；通过 `graduate_resume_style_collection.py` 逐款门禁、合订和报告，少于 44 款必须明确报告，不得用低质/虚构内容或 ZIP 悄悄补数。包含 44 款模板目录（基础 3 款、风格合集 33 款、参考复刻 8 款）与 41 款单页选样入口，支持实际排版测量、强制双栏主题、网格信息栏、图标与岗位词组强调，以及预检、确认发布和完整三件套历史。Phase 49 完整验收、六 runtime 安装与人工 UAT 仍需独立证据；真实学生资料及成品严禁进入仓库。
- [gongwen](gongwen/SKILL.md): 类公文 Markdown intermediate 到 Presto gongwen Typst/PDF 的工作流。
- [course-handout](course-handout/SKILL.md): 任意理论课程若干课时的讲义；先按四类骨架归一化知识要点 Markdown（正文只讲知识、教学组织单列文末），配图按一图一知识点并控制打印尺寸，再复用 `gongwen` 渲染 Typst/PDF；自带逐页自检清单与讲义模板，不复制 renderer。
- [school-pptx](school-pptx/SKILL.md): 学校统一模板与原生可编辑 PPTX；固定页族样式，正文按内容设计，完成结构、模板资产及渲染复核。
- [teaching-design-package](teaching-design-package/SKILL.md): 教学设计整包 Markdown intermediate 到授课进度计划表/教学设计方案/可选期末材料拆分 Typst/PDF status 的编排工作流；旧授课计划和实操教案版式已迁入 package-owned renderer，正常运行不依赖 sibling skill folders。
- [tiaokedan](tiaokedan/SKILL.md): `调课单`/`调课说明` Markdown intermediate 到 skill-local Typst/PDF 的单表单工作流；Markdown 可省略标题、收文对象、表格序号列和表格后落款行，renderer 自动补默认值、序号和宋体加粗标题，教师确认 `tiaokedan.md` 后再运行 final render gate。

`end-of-term-teaching-materials`、`gongwen`、`teaching-design-package`、`tiaokedan` 四个技能构成当前 explicit managed clean-delivery coverage；其他技能不能据此声称已完成完整验收。四者都遵守同一 [canonical clean-delivery contract](../docs/clean-delivery-directory-contract.md)：完整 candidate 先验门，exact path-set+bytes 相同则 no-op，changed 将完整旧 bundle 放入同一 `history/<max+1>/`，handled failure 回滚，unknown/legacy/symlink/partial 状态在 mutation 前失败关闭。历史散乱产物只能通过 [audit → confirm → execute cleanup contract](../docs/agent-output-cleanup-prompt.md) 整理。`school-pptx` 依照自身入口交付并复核。

成功 delivery root 只包含技能声明的当前 Markdown、当前最终产物，以及按需存在的 `sources/`、`assets/`、`history/`、`.work/`。`sources/` 不由普通发布修改；只有显式 managed 且持续引用的 assets 随版本归档。manifest、status、model、log、diff、screenshot、staging、验证证据和失败产物不属于 current；调用方 verification workdir 也不等同 delivery root。

Expected layout:

```text
skills/
└── <skill-name>/
    ├── SKILL.md
    ├── references/
    ├── scripts/
    └── templates/
```

Only `SKILL.md` is required. Add supporting folders only when the skill needs them.

`graduate-resume` 还必须保留 `fonts/`、`assets/icons/`、fixtures 和对应许可，不能只安装入口或脚本。任何技能目录都不是学生资料存储区；简历技能的仓库发布规则见 [repository-publication.md](graduate-resume/references/repository-publication.md)。

Directory ownership:

- `SKILL.md` is the lightweight semantic entry: trigger intent, objective, inputs, high-level process, Markdown intermediate, output overview, verification entry, safety boundary, and runtime adapter notes.
- `references/` holds progressive disclosure material: long format rules, artifact contract details, renderer notes, support resources such as calendars, UAT checklists, and troubleshooting.
- `scripts/` holds public helper commands and skill-local internal modules. Keep public command names, common flags, output filenames, manifest keys, and behavior stable when splitting scripts.
- `templates/` holds copyable Markdown intermediates, output scaffolds, or renderer templates. Do not mix long documentation into templates.

Artifact contract discovery:

| Skill | Markdown intermediate | Artifact contract |
|-------|-----------------------|-------------------|
| `jiaoan-lilun` | [教案 Markdown 字段与四列表规则](jiaoan-lilun/references/authoring.md) | [渲染入口](jiaoan-lilun/scripts/render.py)，按需复用 `teaching-design-package` 发布整包 |
| `consumables-list` | [课程与耗材 JSON 输入约定](consumables-list/SKILL.md#输入约定) | [生成脚本](consumables-list/scripts/render.py)及[空白 XLSX 模板](consumables-list/templates/consumables.xlsx) |
| `end-of-term-teaching-materials` | `templates/end-of-term-full.md` | `references/data-contract.md`, `references/workflow-and-artifacts.md` |
| `graduate-resume` | `templates/graduate-resume.md` | `SKILL.md`, `references/schema-and-review-contract.md`, `references/targeted-render-delivery-contract.md`, `references/job-focused-writing.md`, `references/phase-49-verification-contract.md`, `references/repository-publication.md`, `scripts/graduate-resume.sh` |
| `gongwen` | `templates/gongwen-full.md` | `references/format-and-rendering.md` |
| `school-pptx` | `SchoolDeck` 使用当前五页学校模板制作原生可编辑PPTX | `SKILL.md`, `references/school-visual.md`, `references/native-authoring.md`, `references/review-and-edit.md`, `scripts/school_native.py`, `scripts/school_pptx.py`, `assets/school-template.pptx` |
| `teaching-design-package` | `templates/teaching-design-package-full.md` | `SKILL.md`, `references/format-and-orchestration.md`, `scripts/teaching-design-package.sh` |
| `course-handout` | `templates/handout-template.md` | `references/content-skeleton.md`, `references/format-rules.md`, `references/image-workflow.md`, `references/checklist.md`；渲染与交付事务由 `gongwen` 提供 |
| `tiaokedan` | `templates/tiaokedan.md` | `SKILL.md`, `references/markdown-contract.md`, `references/pdf-workflow.md`, `scripts/tiaokedan.sh` |

Before adding a new skill, copy `templates/skill/SKILL.md` and fill the runtime adapter table for all required runtimes, including DeepSeek Harness（DSH）.

HarmonyOS 使用 DSH 的直接技能根，但设备侧还有独立约束：工作区可能回退到沙箱并在交付时用 `publish`，终端 `python3` 与 DSH `python` 工具是两套环境，Typst/Office/PDF 工具可能是 shim，Git 子进程可能不可用。每个技能的 HarmonyOS 行只声明本机实际核验过的能力；完整事实与逐技能状态见 [docs/harmonyos-adaptation.md](../docs/harmonyos-adaptation.md)。

Every skill that writes files must also follow `docs/clean-delivery-directory-contract.md`: keep only the current Markdown and current final deliverables at the delivery root, archive previous successful output sets together under `history/`, and clean temporary verification from `.work/`.
