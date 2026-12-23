---
name: "course-handout"
description: "Use when turning any theoretical course's lesson range into a printable gongwen-style handout: normalize knowledge points into Markdown, add captioned figures, move teaching organization to the end, then render Markdown → Typst → PDF through gongwen."
metadata:
  short-description: "任意理论课程讲义 Markdown 到 Typst/PDF 工作流"
  version: "0.1.0"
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

# 理论课程讲义生成

## Objective

把一门理论课程的一个或几个课时，编成教师可直接打印、可对照板书讲授的讲义，并交付 Markdown、Typst、PDF 三件套。技能只负责三件事：**内容如何组织、图如何放、版如何出**；学科知识由任课教师提供或从教材、教案中提取，本技能不代替学科判断。

与相近技能的分工：本技能产出**讲义**，不产出教学设计方案、教案表格（由教学设计类技能负责），也不产出演示文稿（由 PPT 技能负责）。渲染与 PDF 导出委托 `gongwen`，本技能不复制其 renderer。

## Use When

- 用户要把某门理论课的若干课时做成讲义、授课材料或讲稿式讲义；
- 需要 A4 正式排版并导出 PDF；
- 需要按知识点配图（实拍图、教材插图或 AI 生成图）；
- 课程属于设备类、原理计算类、工艺流程类或规范管理类中的任意一类。

不适用：纯实操演示与视频脚本、只需要 PPT、只需要教案表格。

## Inputs

- `课程与对象`：课程名、专业、班级、层次（高职／本科／企业培训）。
- `课时范围与时长`：如“第 1—2 课时，每次 90 分钟”；超过 6 课时分册。
- `知识要点来源`：教材章节、已有教案、课程大纲或用户口述。知识必须可追溯到来源，不臆造数据。
- `配图需求`：是否配图、由谁提供、是否允许 AI 生成图；无图时按纯文字排版。
- `交付形态`：只要 PDF，还是 PDF 加可编辑 Markdown。
- `references/content-skeleton.md`：四套章节骨架，按课程性质选择，动笔前先定骨架。
- `references/format-rules.md`：frontmatter、标题层级、标点、公式写法、表格、图片与交付目录约束。
- `references/image-workflow.md`：图源优先级、检索接口、DPI 换算、命名规则与 AI 图核对。
- `references/checklist.md`：交付前逐页自检清单与常见故障对照。
- `templates/handout-template.md`：可复制的讲义骨架。

## Process

1. **定骨架**：按课程性质从 `references/content-skeleton.md` 选一套，列出标题清单交用户确认，再写正文。
2. **写正文**：只写知识——概念、结构、原理、参数、方法、易错点；教学组织（时间、板书、提问、作业、教具）一律不进正文；凡出现可验算数据必须自洽并给出验算；公式按 `references/format-rules.md` 的文字写法处理，不用 LaTeX。
3. **配图**：按 `references/image-workflow.md` 先列图清单（一图一知识点），再按图源优先级取图，文件名即图题，用 DPI 控制打印宽度 8.5—13 厘米。
4. **渲染**：在交付目录内调用 `gongwen` 的公开命令生成 Typst 与 PDF，不自行实现转换。
5. **逐页自检**：把 `.typ` 编译成预览图放在交付目录之外，按 `references/checklist.md` 核对页数、图号、图题、公式表述、空白与落款。
6. **交付**：复制 md、typ、pdf 与 `assets/` 到用户可见目录，比对校验值确认更新，报告页数、图数与遗留项。

## Runtime Adapter Notes

| Runtime | Notes |
|---------|-------|
| Codex | 整目录安装并读取 `SKILL.md`、`references/`、`templates/`；同时安装被依赖的 `gongwen` 技能。需要 Bash 执行渲染命令、Python 3 + Pillow 处理图片、`typst` CLI 导出 PDF；写授权 delivery root 与同根 `.work`。 |
| Claude Code | 完整 skill folder 安装到可发现路径，保持相对结构；`gongwen` 与 `typst` 同环境可用。授予 Bash、输入读取、delivery root 与 `.work` 写入权限。 |
| Gemini CLI | 由 `GEMINI.md` 或项目上下文指向完整 skill folder；显式 fallback 是直接调用 `gongwen` 的 `scripts/gongwen.sh render`。sandbox 需覆盖 delivery root 与 `.work`。 |
| OpenCode | 使用 native skill path 并保留全部支持文件；无法自动发现时显式执行 `gongwen` 的公开脚本。allowlist 覆盖 Bash、Python、`typst` 与授权写路径。 |
| OpenClaw | whole-folder 支持、frontmatter、support-file discovery 与路径行为均须 installation-time verified；保留 `gongwen` 显式 fallback，并验证 Bash/Python、`typst`、sandbox/allowlist 与 delivery root/`.work` 权限。 |
| Hermes Agent | whole-folder 项目/全局加载与权限模型须 installation-time verified；保留 `gongwen` 显式 fallback，验证 `typst` 可执行、字体可用与授权写路径；企业微信交付时由网关发送附件，失败如实报告。 |
| DeepSeek Harness | 整目录置于 `.dsh/skills`、`.agents/skills` 或 `customSkillDirs` 直属层；`skill` 按精确名称加载，资源相对技能根读取。`gongwen` 须同层安装；失败时显式读本文件并直接调用 `gongwen/scripts/gongwen.sh`。核验实际依赖、工具插件、输入/支持读、授权交付根/owned `.work`/独立核查目录写权限及 sandbox。源码核对不等于实机验收。 |
| HarmonyOS（DSHM） | 整目录连同 `gongwen` 置于 DSH 技能根，按精确名称分别加载；Bash、Python 3 + Pillow、Typst 0.15.1 已随 `gongwen` 验证。讲义三件套的端到端 fixture 尚未单独执行；交付根写工作区，回退沙箱时用 `publish`。 |

## Outputs

- `<标题>.md`：教师可审阅的 Markdown 中间态，是唯一事实源。
- `<标题>.typ`：渲染产物，不手改。
- `<标题>.pdf`：交付物，A4 公文版式，含页码与自动落款。
- `assets/*.jpg`：被正文引用的配图，文件名即图题。
- 长格式与验证细节见 `references/format-rules.md` 与 `references/checklist.md`。

## Delivery Directory

交付目录、候选生成、no-op 判定、`history` 归档与失败回滚**全部由 `gongwen` 的 render 事务保证**，本技能不自带 publisher。因此遵循 [clean-delivery contract](../../docs/clean-delivery-directory-contract.md)，且 managed set 与 `gongwen` 一致：

```text
documents/YYYYMMDD 事项名称/
├── <标题>.md
├── <标题>.typ
├── <标题>.pdf
├── assets/          # 仅被正文引用的图片
├── history/         # gongwen 自动维护
└── .work/           # 仅 owned run，成功后清理
```

- 稳定集合：同 stem 的 `.md`、`.typ`、`.pdf` 三件套；请求不带 `--pdf` 时 `.pdf` 移出集合，属整集变更。
- 交付根层只允许上述文件与 `assets/`、`history/`、`.work/`；预览图、临时文件、版本副本一律不得进入，否则 `gongwen` 拒绝发布。
- `assets/` 只保留被引用的图片；未被引用的旧图随交付说明提示用户自行清理，不静默删除。
- 不承诺跨文件硬原子性；渲染失败时保留既有 current，不半途覆盖。

## Verification

- [ ] 章节齐全，无空节；标题层级只到“（一）”，未使用四级标题。
- [ ] 正文不含教学组织内容；教学组织集中在文末一节。
- [ ] 图号连续、图题与图内容相符（重点核对 AI 图），每图后有一句解读。
- [ ] 可验算数据自洽，验算过程写进正文。
- [ ] 逐页预览无文字溢出、无大面积空白、落款由模板生成。
- [ ] PDF 文件头为 `%PDF-`，页数与预期一致；交付目录根层无临时文件。
- [ ] 复制到用户目录后已比对大小或校验值，确认确实更新。
- [ ] `templates/handout-template.md` 替换占位符后可经 `gongwen` render 成功产出三件套（技能可用性烟雾测试）。
- [ ] 详细条目见 `references/checklist.md`。

## Success Criteria

- 教师不改文字即可直接打印讲授；改文字只需编辑 `.md`。
- 同一份 Markdown 重复渲染得到相同产物，内容变更时由 `gongwen` 生成 `history` 归档。
- 配图不引入版权或事实风险：AI 图不用于需要精确数据的铭牌、参数表、接线图。

## Safety

- 不提交任何真实学生资料、照片、成绩或成品；技能只提供通用骨架与规则。
- 图片按用途注明来源；网络图与 AI 图仅用于内部教学，正式出版须替换为自有素材或取得授权。
- AI 生成图必须核对文字、连接关系与图题；与命名不符时以图为准修正图题和正文，不得照文件名讲错内容。
- 外部依赖需显式声明：`gongwen` 技能、`typst` CLI、Python 3 与 Pillow；网络检索仅用于取图，不下载可执行文件。
- 写文件前先确认 delivery root 已存在且为真实目录；不跟随 symlink，不扩大 managed set，不代替用户删除历史文件。
