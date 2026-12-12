# AGENTS.md

## Language

始终使用简体中文回复用户，除非用户明确要求其他语言，或正在编辑的文件格式必须使用其他语言。

## Project Purpose

本仓库用于沉淀可跨多类 AI agent 使用的技能。核心策略是：一个 canonical `SKILL.md` 作为语义源文件，再用 runtime adapter 说明 Codex、Claude Code、Gemini CLI、OpenCode、OpenClaw、Hermes Agent、DeepSeek Harness（DSH）的差异。

## 使用和安装技能

按任务意图从 [技能索引](skills/README.md) 定位技能，读取该技能的 `SKILL.md`，再按入口读取支持文件。安装、验证、安全和交付流程见 [Agent 使用与技能维护指南](docs/agent-guide.md)，运行环境差异见 [兼容性矩阵](docs/compatibility-matrix.md)。

## Editing Rules

- 优先保持文档和模板简洁、可复制、可审阅。
- 不要把某个 agent 的私有语法写进 canonical 技能主体；放到 adapter notes。
- 新技能默认放在 `skills/<skill-name>/SKILL.md`。
- 如确需新增示例技能，放在 `examples/<example-name>/SKILL.md`。
- 模板只放在 `templates/`，不要把示例内容和模板混在一起。
- 更新目录约定时，同步更新 `README.md` 和 `docs/directory-spec.md`。
- 如果新增 runtime 支持，同步更新 `docs/compatibility-matrix.md`。
- 严禁提交任何真实学生的简历资料、联系方式、照片、预览或成品；仅允许完全虚构的测试资料和不含身份信息的合成媒体。简历技能发布边界见 `skills/graduate-resume/references/repository-publication.md`，提交前检查暂存区文件及内容，不得仅依赖 `.gitignore`。

## Skill Authoring Rules

- `description` 必须说明什么时候使用该技能，不要写营销句。
- 一个技能只服务一个明确工作流。
- 复杂背景材料放到 `references/`，脚本放到 `scripts/`，输出模板放到 `templates/`。
- 技能涉及外部命令、网络、凭据或文件写入时，必须写明安全边界和验证步骤。
- OpenClaw 与 Hermes Agent 是必须考虑的 runtime；新增技能不能只写 Claude/Codex 说明；同时补齐 DeepSeek Harness（DSH）的目录发现、工具和权限差异。

## GSD Workflow

本仓库已初始化为 GSD 项目。规划文件位于 `.planning/`：

- `.planning/PROJECT.md`
- `.planning/REQUIREMENTS.md`
- `.planning/ROADMAP.md`
- `.planning/STATE.md`
- `.planning/config.json`

执行新阶段前，优先阅读 `.planning/ROADMAP.md` 和 `.planning/STATE.md`。
