---
name: debate-manuscript
description: 根据一至四辩现有稿件、赛规与评分表编排可打印的辩论手卡。适用于完整版备练、每人五至六页的上场精简版及综合册。
metadata:
  short-description: 四位辩手上场手册与综合册
  version: "0.4.0"
  portability: canonical
  supported-runtimes:
    - Codex
    - Claude Code
    - Gemini CLI
    - OpenCode
    - OpenClaw
    - Hermes Agent
    - DeepSeek Harness
---

# 辩论赛上场手册

把四位辩手的已有稿件、同一场赛规与核验证据编排成四份分册和一份完整综合册。服务上场前试读、上场时快速翻页、交锋后补记。

## 选择版本

- **完整版**用于集中备练、复核证据和补足攻防储备，沿用本技能的 Schema 2 与完整手册转换流程。
- **上场精简版**用于限制翻页负担。用户要求上场短卡或每人五至六页时，按 [精简版编排与验收](references/compact.md) 从已审稿件提炼，保留必要的顺读主稿、关键应答和可定位出处。两版分别交付。

## 样张评审与后续实施

1. **先评样张。** 当前入口为 `scripts/render_sample.py`。按 [复现和验收记录](references/sample-review.md) 生成并检查五份 A4 模拟 PDF。对照各册首页、可直接说的句子、证据页和现场手写区。第一轮样张版式已通过验收。
2. **再定 Markdown 结构。** 按 [Markdown Schema 2](references/markdown-schema.md) 归一化，参考 [完整模拟稿](fixtures/mock.md) 和 [验收用例](references/schema-review.md)。保留原稿、来源及改写记录，正文带稳定争点和证据 ID，印刷页码由 Typst 求得。
3. **转换为 Typst。** 使用 [命令与验证说明](references/conversion.md) 运行 `scripts/convert.py`。 解析审阅后的 Markdown、校验角色与正式赛规、将文本安全传入模板，并给输入错误定位。生成可独立编译的 Typst 源文件。
4. **验收完整链路。** 从模拟 Markdown 实际生成五份 PDF，跑坏引用、重复 ID、缺失、模拟材料混入正式册和重分页等用例。确认四册索引、综合册完整性和手写区，并单列试印与学生试用。

版式和业务验收看 [手册编排要求](references/handbook.md)。样张源为 `fixtures/mock.typ` 与 `templates/sample.typ`。单独生成样张只需 Python 3、Typst 和已有思源黑体。证据确有缺口且用户授权调研时，可另用现有 `debate-matrial-research`。

## 可朗读内容验收

按 [手册编排要求](references/handbook.md#可朗读内容验收) 审稿。每个陈述环节都交可连贯朗读的主稿，每张攻防卡提供开口、完整展开或可直接说出的条件回应。结辩提供可填入真实交锋的完整句式。按实际赛制和选手试读确定长度，发现内容太长时按论证段落拆页。

## 安全与交付

使用用户授权的稿件和赛规。保留学生原稿；校规、时限、纸质材料携带、对方是否可反问或打断以可定位的本场赛规为准。欠缺正式规则时按备练版交付，模拟证据与场上可引用证据明确分开。只有虚构资料用作公开夹具。

样张脚本仅执行本地 Typst，读取技能文件与指定字体目录，在新输出路径准备并验证这批 PDF。预览如需保留写到独立新目录。正式工作流在实施后应先验证完整候选，整套归档旧成功版本，同字节结果保留原文件，失败恢复旧版。安装依赖、联网、发布及上传文件须有明确授权。

## Runtime Adapter Notes

| 运行时 | 发现和权限 |
| --- | --- |
| Codex | 整目录放入已配置技能根。可显式读本入口，调用样张脚本；核验沙箱命令、字体和输出路径。 |
| Claude Code | 整目录放入项目或用户技能根。自动发现失败时显式读入口和相对资源，核验命令与路径权限。 |
| Gemini CLI | 用本地技能配置或项目桥接定位整目录。可按相对路径读和执行；核验沙箱对终端和候选目录的权限。 |
| OpenCode | 按配置安装整目录，发现失败时显式读入口和执行样张脚本。核验工具审批与目录边界。 |
| OpenClaw | 回装时确认整目录安装、支持文件发现、终端执行和沙箱允许列表。显式入口和脚本可用于核对。 |
| Hermes Agent | 回装时核验项目或全局技能根、相对资源、终端 Python 3 与 Typst、字体目录及工作路径；发现不确定时显式读入口并运行样张。 |
| DeepSeek Harness（DSH） | 整目录放在 `.dsh/skills`、`.agents/skills` 或 `customSkillDirs` 直属层。用 `skill` 精确加载，失败时显式读入口，核验工具插件、终端执行与读写。 |
| HarmonyOS PC（DSHM） | 沿用 DSH 发现规则。本次已使用工作区终端 Python 3 和 Typst 编译；实测路径和读写见样张记录。工作区落入沙箱时，经授权用 `publish` 交付成品。 |

各环境核验执行 Python 3 / Typst、读取技能根及字体，以及新样张目录、临时候选与独立核查目录的权限。实际部署状态以目标设备回装验证为准。
