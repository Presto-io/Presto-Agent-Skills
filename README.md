# Presto Agent Skills

Presto Agent Skills 是一套给 AI 助手用的技能，帮助教师和办公人员把课程资料、学校模板和已有文稿做成可审阅、可交付的文件。每项技能都提供对应的工作流程，按需附带模板和生成工具。

## 可以做什么

| 任务 | 可以得到什么 |
| --- | --- |
| [创建文档生产技能](skills/md-typ-pdf-skill-creator/SKILL.md) | 从 Typst 样张反推 Markdown 结构，再实现转换和 PDF 验收。 |
| [编写课程讲义](skills/course-handout/SKILL.md) | 把课程资料整理成配图、可打印的讲义 PDF。 |
| [编写理论课教案](skills/jiaoan-lilun/SKILL.md) | 按学校版式编写四列表详案，校验课时并生成 Typst/PDF。 |
| [编制课程实习耗材表](skills/consumables-list/SKILL.md) | 核对规格、单位和用量口径，生成六列可编辑 XLSX。 |
| [制作教学设计包](skills/teaching-design-package/SKILL.md) | 整合授课进度计划和实操教案，按需拆出期末提交材料。 |
| [整理期末教学材料](skills/end-of-term-teaching-materials/SKILL.md) | 汇总期末提交文档和成绩表，生成 PDF 和 Excel 工作簿。 |
| [起草和排版公文](skills/gongwen/SKILL.md) | 将已有文稿整理为符合约定版式的公文 PDF。 |
| [制作调课单](skills/tiaokedan/SKILL.md) | 根据调课信息生成可审阅的调课单或调课说明。 |
| [撰写工作总结和述职报告](skills/evidence-backed-work-summary/SKILL.md) | 从已有材料中核对事实，形成有据可查的正式稿件。 |
| [起草和审校校园新闻](skills/news-article/SKILL.md) | 核对活动事实，按审阅稿提炼的写法形成可编辑新闻稿。 |
| [撰写党员学习笔记](skills/party-member-study-notes-cn/SKILL.md) | 根据学习材料和已确认的个人经历起草心得或组织生活记录。 |
| [制作毕业生简历](skills/graduate-resume/SKILL.md) | 根据真实经历和目标岗位生成多种版式的简历 PDF。 |
| [审阅职规赛参赛内容](skills/zhigui-ppt-content-review/SKILL.md) | 从 PPT、讲稿等材料定位内容与证据缺口，给出可执行改法。 |
| [打磨职规赛展示 PPT](skills/zhigui-ppt-generation/SKILL.md) | 提取逐页 Markdown，按选手匹配 [30 套样式](skills/zhigui-ppt-generation/references/styles/index.md) 与专属封面，生成独立提示词或通过 Banana CLI 导出 PPTX。 |
| [开展专题深度调研](skills/deep-research/SKILL.md) | 查找和核验来源，梳理证据，为复杂决策提供依据。 |
| [用 Banana Slides 改版或混编 PPT](skills/banana-slides-ppt/SKILL.md) | 提取原稿空白样式，分配生成页和可编辑页，逐页核对后导出。 |
| [准备辩论赛](skills/debate-matrial-research/SKILL.md) | 核验证据，推演正反双方攻防，按辩位准备训练材料。 |
| [编排辩论赛上场手册](skills/debate-manuscript/SKILL.md) | 四位辩手分册与综合册，当前提供原生 Typst 模拟样张供评审。 |
| [组装职业技能等级认定试卷包](skills/vocational-exam-package/SKILL.md) | 将理论卷、实操卷、答案和评分材料按统一套号整理成套。 |

## 交给你的 AI 助手

复制这段话给你的 AI 助手，再在后面写上你要做的事。

> 请打开 https://github.com/Presto-io/Presto-Agent-Skills，先读 AGENTS.md，再从 skills/README.md 找到适合我任务的技能。读完该技能的 SKILL.md 和它要求的支持文件后，告诉我需要提供哪些材料，并按技能流程完成任务。

[全部技能](skills/README.md) · [Agent 使用与维护指南](docs/agent-guide.md) · [运行环境兼容性](docs/compatibility-matrix.md) · [HarmonyOS 适配](docs/harmonyos-adaptation.md)
