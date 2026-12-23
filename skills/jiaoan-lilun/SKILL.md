---
name: jiaoan-lilun
description: 按学校原版式编写、修订和验证理论课教案，适用于普通授课、岗前认知课、双课时详案和教学竞赛。提供四列表、课时校验和 Typst/PDF 渲染。不用于实操教案、讲义和课件。
metadata:
  version: "0.1.0"
  portability: canonical
  dependencies: [teaching-design-package]
  supported-runtimes: [Codex, Claude Code, Gemini CLI, OpenCode, OpenClaw, Hermes Agent, DeepSeek Harness]
---

# 理论课教案

先读取 [理论课详案编写与验收](references/authoring.md)。参考任课教师最新审定的理论教案及学校版式。提炼组织方法，按本次材料重新核实学科内容、班级、页码、课时号和比赛平台。普通课不套比赛评分，实习订单课也不预设学生已具备现场操作能力。

## 工作流程

1. 在现行工作资料索引核对教师指定底稿、课程标准、既学内容、教材、专业、课时及学校模板；有评分表时读原文。版本冲突优先采用教师最新确认的要求。未知字段留待确认，不从已排课次猜课程总学时或学期周次。
2. 用已有基础和可证实的课程或岗位需求推出本课缺口、可观察目标、重点与难点；再设计由教师示范、学生练习、反馈修正到个体迁移的路径。写详案，不把一段长时间压成一句话，也不为每个具体动作另起一个活动栏目。
3. 只写封面、学习单元内容分析和教学过程。重点写「重点—依据—突出方法」，难点写「难点—依据—突破方法」；教学过程从「导入」起，教师要求有课前任务时可例外。两课时各写完整，分别45分钟，同表连续排版，中间只放无时长的「课间」行；过程不再添加每节课的介绍行。
4. 以教师可编辑的 Markdown 为唯一渲染入口，按参考中的格式录入；源稿与成品分离。先验证 `python3 scripts/render.py render-typst 审定源稿.md 诊断目录/教学设计方案.typ --first-period 5`，再用 Typst 编译 PDF 并逐页核对。要同时交付授课进度计划时，再使用 `render-package`；它复用教学设计资料包发布器，可用 `--publisher` 指定位置；不根据进度计划反推教案内容。
5. 学校版式以教师指定原件优先；默认使用附带的学校理论课教案版式：封面及分节标题居中，学习单元分析与教学过程分别起页；长活动策划可续页，不为凑分页截断教学流程。自动验收不能代替教师审阅。正式交付按现行工作资料规则登记，不覆盖原件。

## Runtime Adapter Notes

| 运行时 | 使用方式 |
| --- | --- |
| Codex、Claude Code、Gemini CLI、OpenCode | 从已配置的技能根加载完整目录。用工作区授权的终端运行 Python 3.9+，核对 Typst 能发现 STSong 或 Songti SC，再编译和回读。 |
| OpenClaw、Hermes Agent | 从启用的技能根按名称加载。核对沙箱内的终端、工作区与字体。Hermes 在启用 UWS 的正式任务中按其现行流程登记成品。 |
| DeepSeek Harness（DSH） | 放在配置的技能根下，按名称加载。运行前验证终端可用的 Python、Typst、中文字体和写入权限。使用当前环境的成品交付流程。 |
| HarmonyOS（DSHM） | 沿用 DSH 发现方式。先核对终端 Python、Typst、中文字体和授权输出目录，整包另验证 Node.js、pypdf 与发布器。当前未实机验证。 |

生成资料包时，安装同一技能根下的 `teaching-design-package`，或用 `--publisher` 指定其 `scripts/delivery-transaction.js`。此入口另需 Node.js 和 Python 的 `pypdf`。只在授权的独立目录发布，先通过课时、格式和 PDF 检查。公开技能仓仅保留通用模板和工作流。
