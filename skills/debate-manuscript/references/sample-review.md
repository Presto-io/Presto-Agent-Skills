# 原生 Typst 样张复现与验收

样张验收时的技能版本 0.1.0，模拟版次 MOCK-02。辩题为「校园安全管理，严格校规与柔性引导何者更重要？」。我方反方。所有环节、时长和 E07 情境均为演示输入。

## 回装与复现

保留 `SKILL.md`、`references/`、`templates/`、`fixtures/` 和 `scripts/`。依赖 Python 3、Typst 0.15.1 与 Source Han Sans SC 的 Regular、Bold。字体已有系统安装时可省去 `--font-path`；否则传入已取得的字库目录。样张用同一份原生 Typst 模板和模拟数据，不依赖相邻技能。仓库内复核使用现有的思源黑体文件。

从技能根运行，样张与可选预览路径都须是尚不存在的新目录，且上级目录已存在。

```sh
python3 scripts/render_sample.py --output ./mock-pdf --previews ./mock-previews
```

从仓库根使用现有字体复核的命令如下，按需改为新的目标目录。

```sh
python3 skills/debate-manuscript/scripts/render_sample.py \
  --font-path skills/graduate-resume/fonts/source-han-sans \
  --output ./documents/辩论赛上场手册样张
```

## 已核验

| 文件 | A4 页数 | C02 的首个现场动作 | E07 的分册印刷页 |
| --- | ---: | --- | ---: |
| 一辩上场手册.pdf | 5 | 立论 02 | 04 |
| 二辩上场手册.pdf | 5 | 驳论 02 | 03 |
| 三辩上场手册.pdf | 5 | 追问 02 | 04 |
| 四辩上场手册.pdf | 5 | 结辩 02 | 05 |
| 综合上场手册.pdf | 20 | 四份分册依序汇合 | 沿用分册印刷页 |

- 本机终端运行 Typst 0.15.1。五份 PDF 的 MediaBox、页数、Regular / Bold 字体嵌入和 Unicode 映射均通过检查。
- 排版查询核对每册目录锚点、印刷页序与 E07 位置。以 PNG 导出对比，综合册 20 页与分册逐页一致。
- 横向 A4（297 × 210 mm）。正文 16 pt、开口句 18 pt、页题 22 pt。正文行间距 0.68 em，立论表格内为 0.62 em，单元格上下各留 3.4 mm。立论按段落、必讲和可跳三列排列，保留左栏与页题对齐以及正文悬挂缩进。
- 复核了目录、立论、质询、证据卡、结辩与记录页。精简模拟台词后，立论七行的必讲和可跳内容均在各自单元格内单行显示。补记区仅上方粗线贯通，提示字下方左右分栏画虚线，书写线间距 8 mm，浅灰页码固定居中，中心距底边 24 mm，立论页高 40 mm，结辩页高 81 mm，记录页高 138 mm。
- 逐页查看 20 页预览。核对三辩质询与答辩的时限切换、E07 在各册的落页、三组交锋记录的左右对齐和底部页码间隙。脚本同时核对记录页和证据页的排版定位。
- 已验证批量生成。外部 PDF 阅读器打印与全文提取、实际试印、学生试用和 Hermes 回装待核验。样张已获通过。第二轮结构见 [Markdown Schema 2](markdown-schema.md)。
