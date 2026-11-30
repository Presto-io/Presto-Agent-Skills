# Directory Specification

本文档定义 Presto Agent Skills 的目录职责。新增文件时优先遵守这里的归属规则。

## Root

| Path | Purpose |
|------|---------|
| `README.md` | 给人类贡献者看的项目入口 |
| `AGENTS.md` | 给 coding agents 看的仓库规则和语言约束 |
| `docs/` | 持久化项目说明、兼容性矩阵、目录契约、干净交付约束、可复用操作提示词和 Markdown normalization contract |
| `examples/` | 可选参考示例目录；仅在确实需要示例时创建，不是 v1 必需交付 |
| `references/` | 跨技能或未来 orchestration skill 共享的长参考资料；例如 `references/scheduling-contract.md` |
| `skills/` | canonical 技能源文件 |
| `test/` | 版本化 fixture 和 deterministic evidence；例如 `test/1.11/scheduling-contract/` |
| `templates/` | 可复制的占位符模板 |
| `.planning/` | GSD 项目规划、需求、路线图和状态 |

## Skill Sources

`skills/party-member-study-notes-cn/SKILL.md` 是党员学习笔记、心得体会与组织生活记录的 canonical 写作入口。当前仅需单个入口文件，不预创建模板或脚本目录；默认优先依赖独立 `gongwen` 工作流交付 PDF，不可用时使用已有 PDF 工具兜底，不复制依赖的 renderer，并保留 Markdown 源稿。

职业认定技能分别位于 `skills/vocational-practical-exam/`、`skills/vocational-theory-exam/` 和 `skills/vocational-exam-package/`。实操与理论可单独安装；试卷包需同时发现两项依赖，其职责为工作流复用而非 sibling Python import。各目录的 `references/delivery.md` 定义候选交付流程；它们尚不属于既有六技能自动发布回归覆盖。

`skills/course-handout/` 提供任意理论课程讲义的单技能工作流：`templates/handout-template.md` 是可复制的讲义骨架，`references/` 保存四类章节骨架、格式与标点规则、配图工作流和逐页自检清单；渲染与交付事务不在本技能内实现，显式依赖 `gongwen` 的公开命令，故不进入独立 clean-delivery 覆盖集合。

| Path | Purpose |
|------|---------|
| `skills/<skill-name>/SKILL.md` | canonical 技能源文件 |
| `skills/<skill-name>/references/` | 可按需读取的长参考资料、支持文件和格式说明 |
| `skills/<skill-name>/scripts/` | 技能需要调用的辅助脚本 |
| `skills/<skill-name>/templates/` | 技能输出模板或文件模板 |
| `skills/<skill-name>/fixtures/` | skill-local canonical fixture；仅当该技能需要版本化样例、负例或 companion asset 时创建 |
| `skills/<skill-name>/fonts/` | 技能需要的受控字体、清单及许可，存在时须随完整技能安装 |
| `skills/<skill-name>/assets/` | 生成输出使用的通用静态资源及许可，不得存放学生资料或照片 |
| `skills/school-pptx/assets/` | 当前唯一学校PPTX模板与资源摘要；项目样稿、版本比较和开发记录不进入技能安装包 |

`skills/` 下的 `SKILL.md` 是 semantic source of truth。它应该保留触发意图、目标、输入、核心流程、脚本调用入口、输出概览、验证入口、安全边界和 `Runtime Adapter Notes`。长格式规则、完整字段表、示例、renderer notes、artifact 明细、UAT 清单和排障说明应放进同一技能的 `references/`，并从 `SKILL.md` 显式链接。技能正文应该尽量 runtime-neutral；遇到 runtime 差异时，写在同一个 `SKILL.md` 的 `Runtime Adapter Notes` 中。v1 不维护独立 adapter 文件，也不要复制出多份语义不同的技能。

`references/` 是 skill-local progressive disclosure 区域，不是新的 canonical skill body。引用文件可以很详细，但必须服务 owning skill 的 workflow；不要把某个模板的 metadata fields、renderer rules 或 fixture 细节提升为全仓库通用 schema。`scripts/` 只放可调用辅助命令或内部模块；大型脚本可以拆成 CLI dispatch、parsing、rendering、artifact writing、verification/reporting 等 skill-local modules，但外层公共命令、常用 flags、输出文件名、manifest keys 和行为契约必须保持稳定。`templates/` 只放生成输出时复制、渲染或填充的文件模板，不要把长说明文档混进模板目录。

这些路径描述的是 canonical repository ownership，不是用户 delivery root。安装技能时复制整个 `skills/<skill-name>/`，保留 `SKILL.md` 及实际存在的 `references/`、`scripts/`、`templates/`、`fonts/`、`assets/` 和 skill-local fixture；不要为 Codex、Claude Code、Gemini CLI、OpenCode、OpenClaw、Hermes Agent 或 DeepSeek Harness 创建 runtime-specific adapter folder，也不要复制分叉 workflow。真实学生简历、照片、预览和成品必须位于仓库外，不属于技能资源。

## User Delivery Roots

当前 clean-delivery coverage 是封闭四技能集合：`end-of-term-teaching-materials`、`gongwen`、`teaching-design-package`、`tiaokedan`。它们的用户交付根遵守 [canonical clean-delivery contract](clean-delivery-directory-contract.md)，但各自稳定 current 文件名和 optional/dynamic managed set 仍由 owning `SKILL.md` 与 artifact contract 声明。`school-pptx`按自身入口组织项目交付与验证目录。

```text
<authorized-delivery-root>/
├── <current-markdown>
├── <current-final-artifact(s)>
├── sources/   # optional；普通发布不修改
├── assets/    # optional；仅显式 managed、持续引用的内容随版归档
├── history/   # optional；完整旧 bundle 使用 max + 1 序号
└── .work/     # optional；仅 owned run 的 candidate/rollback/evidence
```

- current 是显式 managed relative-name set，不通过 glob、扩展名或“看起来像产物”猜测；optional artifact 的存在会改变 exact set。
- candidate 完整生成并通过最小 gate 后才可变更 current；exact path-set+bytes 相同是 no-op，changed 才创建 whole-bundle history。
- unknown、legacy hidden directory、legacy `media/`、symlink、partial 或 ambiguous group 必须在 mutation 前失败关闭，并按 [确认式 cleanup contract](agent-output-cleanup-prompt.md) 处理。
- normal render 不得持久化 manifest、status、model、log、diff、screenshot、staging、缓存、验证证据或 failed artifact 到成功根。空 support directory 不是必需 current；owned `.work` 在 success、no-op 或 handled failure 后应收尾。
- `verify --workdir <caller-evidence-root>` 一类路径由调用方拥有，用于持久 verification evidence；它不是 delivery root，也不得被普通 publisher 扫描、归档或清理。
- HarmonyOS 工作区通常是用户可见的 `Download/<包名>/`；如果会话工作区回退到沙箱，交付根仍遵守上面的目录结构，但成品必须用 `publish` 复制回用户可见目录，不能把“沙箱内成功”当作“用户已拿到文件”。
- portable guarantee 仅包括 candidate isolation、单路径 replace 和 handled failure/`INT`/`TERM` rollback；不得写成 `SIGKILL`、断电或多文件跨路径硬原子。

## Templates

| Path | Purpose |
|------|---------|
| `templates/skill/SKILL.md` | 新技能的默认 canonical 模板，复制后即可作为 `skills/<skill-name>/SKILL.md` |

模板必须保持占位符形式，不应包含真实项目的业务逻辑。模板里的 `SKILL.md` 也应体现轻入口模式：正文只写 agent 必须先读的语义和检查点，较长的规则应以 `references/<name>.md` 占位符链接表达。

## Runtime Compatibility

| Path | Purpose |
|------|---------|
| `docs/compatibility-matrix.md` | 记录各 runtime 的加载路径、能力差异和注意事项 |

runtime 差异优先写进 canonical `SKILL.md` 的 `Runtime Adapter Notes`。如果未来某个 runtime 真的需要独立说明或生成式运行时 shim，必须先重新打开范围，记录生成规则、来源 `SKILL.md`、安全边界和验证步骤；v1 不保留独立 adapter 目录，也不默认实现 wrapper。

`school-pptx`只在`assets/school-template.pptx`维护当前默认模板，其余制作规范与验收说明在`references/`。版本比较、候选模板、开发脚本与历史样稿不进入正式技能目录；历史实现由Git追溯。项目产物和具体验收记录放在项目目录。

## Document Workflow

| Path | Purpose |
|------|---------|
| `docs/markdown-normalization-contract.md` | 记录文档工作流技能共享的 Markdown intermediate 归一化契约 |
| `docs/harmonyos-adaptation.md` | 记录 HarmonyOS（DSHM 设备端）的路径、Python、Typst/Office/PDF、字体、权限和逐技能核验状态 |
| `docs/clean-delivery-directory-contract.md` | 记录所有写文件技能共享的交付一级目录、多轮修改归档、最小验证和失败清理约束 |
| `docs/agent-output-cleanup-prompt.md` | 提供审计、整理和安全清理历史 agent 散乱产物的可复用提示词 |

模板特定的 metadata fields、warning marker syntax、scripts 和 renderer rules 属于拥有它们的 skill/template，或后续目标格式文档；不要把这些差异提升成 universal shared schema。

所有写文件的技能都必须遵守 `docs/clean-delivery-directory-contract.md`。技能可以收紧公开文件白名单，但不得把中间模型、验证证据、失败产物或平铺历史版本重新放回交付根目录。

## Shared References and Fixtures

| Path | Purpose |
|------|---------|
| `references/scheduling-contract.md` | v1.11 integrated teaching-design package 的共享排课合同，供后续 package skill 组合授课计划、教案和可选期末材料时引用 |
| `test/1.11/scheduling-contract/` | 排课合同 fixture evidence，包含可审阅 source、确定性 JSON 和 Markdown 调度证据 |
| `scripts/verify-harmonyos-adaptation.py` | HarmonyOS 适配静态覆盖检查与设备能力探测；只读，不安装依赖或修改配置 |
| `skills/graduate-resume/SKILL.md` | 毕业生简历 skill 入口；真实资料校验、通用/定向三主题渲染、预检与事务交付，以及完整验收边界 |
| `skills/teaching-design-package/SKILL.md` | 教学设计整包 skill 入口；它用 package-owned model、skill-local calendar 和包内 renderer 生成授课进度计划表、教学设计方案及可选整包交付，正常运行不依赖 sibling skill folders |
| `skills/graduate-resume/references/schema-and-review-contract.md` | 毕业生简历字段职责、稳定 ID、复核状态、照片/target 契约与阻断规则 |
| `skills/graduate-resume/references/phase-46-baseline.md` | 毕业生简历在 Phase 46 的命令边界、fixture 基线和后续阶段交接说明 |
| `skills/graduate-resume/references/targeted-render-delivery-contract.md` | 定向条件、三件套、照片自包含、强制双栏、排版测量与干净事务交付契约 |
| `skills/graduate-resume/references/job-focused-writing.md` | 面向岗位证据的文案整理、课程排序、成绩与关键词强调边界 |
| `skills/graduate-resume/references/phase-49-verification-contract.md` | 完整验收的固定 gate、证据目录与发布、六 runtime、人工 UAT 边界 |
| `skills/graduate-resume/references/repository-publication.md` | 仓库发布隐私边界：真实学生资料外置、虚构夹具、合成媒体和暂存区审查 |
| `skills/graduate-resume/templates/graduate-resume.md` | 毕业生简历 canonical 混合资料模板：YAML `profile`/可选 `photo`/`preferences` 加 Markdown 事实正文 |
| `skills/graduate-resume/templates/resume-themes.typ` | 三主题生产与测量共用的自包含 Typst 模板，含信息栏、行内图标和正文排版 |
| `skills/graduate-resume/scripts/graduate-resume.sh` | 毕业生简历公开离线入口：`validate`、`target`、`plan`、`render`、`batch`、`verify` |
| `skills/graduate-resume/fonts/` | 受控字体、SHA-256 清单和字体许可；不得省略或依赖系统字体替代 |
| `skills/graduate-resume/assets/icons/lucide/` | 模块图标原始 SVG 与 ISC 许可，须与生产模板内嵌映射同步 |
| `skills/graduate-resume/scripts/test_publication_contract.py` | 发布包回归：仅生产 Typst 模板、无简历成品、照片夹具无身份信息 |
| `skills/teaching-design-package/references/format-and-orchestration.md` | 整包长规则、模块交接、manifest/status 和 TDP traceability |
| `skills/teaching-design-package/templates/teaching-design-package-full.md` | 整包 Markdown intermediate 模板 |
| `skills/teaching-design-package/scripts/teaching-design-package.sh` | 整包公开 helper command |
| `skills/tiaokedan/SKILL.md` | 调课单 skill 入口；从教师调课事实到 `tiaokedan.md`、Typst 和可选 PDF 的 Markdown-first 工作流 |
| `skills/tiaokedan/references/markdown-contract.md` | 调课单字段契约、必填/可选事实、复核标记和 renderer-owned defaults |
| `skills/tiaokedan/references/pdf-workflow.md` | 调课单 PDF gate、candidate/history/rollback、owned `.work` 和验证命令 |
| `skills/tiaokedan/templates/tiaokedan.md` | 调课单教师可审阅 Markdown intermediate 模板 |
| `skills/tiaokedan/scripts/tiaokedan.sh` | 调课单公开 helper command |

根目录 `references/` 只放确实跨技能或未来 orchestration skill 复用的长参考资料。单一技能专属规则仍放在 `skills/<skill-name>/references/`。`test/` 下的版本化 fixture 可以被脚本和计划验证读取；如果仓库 `.gitignore` 默认忽略测试产物，必须只强制纳入明确计划要求的 deterministic fixture 文件。

## Examples

| Path | Purpose |
|------|---------|
| `examples/<example-name>/SKILL.md` | 可选参考示例，帮助读者对照 canonical 模板 |

当前 v1 不保留示例文件。只有在确实有贡献者参考价值时，才创建 `examples/` 并补充短小、可审阅的示例；示例必须优先让读者看见 `templates/skill/SKILL.md`，而且不要把它写成 v1 的硬要求。

## 专业调研报告与 DSH

`skills/professional-research-report/` 保存通用工作流、证据/排版/交付规则、Markdown 骨架和标准库只读 DOCX 审计；不收录学校原始申报包、实拍或实际报告。`scripts/install-dsh-skills.py` 是仓库安装辅助入口，完整复制选定技能至显式 DSH 根，默认只读检查；不新增 runtime adapter 副本。DSH 同样消费 canonical `SKILL.md`，适配说明位于各技能自身的 Runtime Adapter Notes。

## 技能跨设备同步

`skills/presto-toolchain-and-upgrade/` 保存共同入口、Python 同步引擎、合成集成测试和配置/冲突协议。真实设备配置、触发密钥、基线、合并候选、冲突原文和安装备份必须在技能发现根及公开仓库之外；默认配置入口为 `~/.config/presto-skill-sync/config.json`。每台设备仅比较本机维护仓及活动安装，保留独立基线和缓存，通过GitHub交换版本，不注册远程控制器；不把某端私有路径写进 canonical 技能，也不复制历史分支到生产目录。
