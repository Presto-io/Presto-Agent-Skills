# 开馆检查单示例

值班人员手持 A4 清单逐项检查。设计采用单栏、勾选框、短编号与页脚页码。空清单显示说明，长清单按检查项整块分页。数据是虚构的英文短句，使用 Typst 内置的 Libertinus Serif，不需要另装字体。原生样张 `fixtures/opening-checklist/sample.typ` 直接传入示例数据。转换结果复用同一模板，便于核对内容和布局。

## Schema 1

1. UTF-8 文本第一行用 `<!-- schema: 1 -->`，第二行是非空的一级标题 `# 标题`。
2. 后续允许空行和零到多行 `- A01: 检查项文字`。每项 ID 由一个大写英文字母和两位数字构成，全稿唯一，照原顺序输出。文字字段去掉首尾空白，作为可打印的单行纯文本处理。无字段引用，页码由 Typst 排版决定。
3. 示例的 Markdown 子集仅接受上述结构。内容里的引号、反斜杠、井号和 Markdown 标记按字面处理。缺标题、未知版本、重复 ID 或未知行结构都报错。新增不兼容结构应使用新的版本，现有转换器拒绝未知版本。

## 在本地复现

在独立技能根目录执行。环境需要 Python 3.8 或更新版本、Typst 0.15.1，以及可写的临时目录。可选的 `pdfinfo`、`pdftotext` 用来直接核验成品；脚本会报告跳过的项。

```sh
python3 scripts/verify_example.py
```

需要保留 PDF 供查看时，在新的临时目录内分别编译原生和转换样张。转换器在输入有效时将 Typst 写到标准输出。以下命令先收集成功结果，再写候选文件。

```sh
checklist_work="$(mktemp -d)" &&
cp templates/opening-checklist.typ fixtures/opening-checklist/sample.typ "$checklist_work/" &&
checklist_source="$(python3 scripts/opening_checklist.py fixtures/opening-checklist/valid.md)" &&
printf '%s\n' "$checklist_source" > "$checklist_work/normal.typ" &&
typst compile --root "$checklist_work" "$checklist_work/sample.typ" "$checklist_work/sample.pdf" &&
typst compile --root "$checklist_work" "$checklist_work/normal.typ" "$checklist_work/normal.pdf" &&
printf '%s\n' "$checklist_work"
```

示例只写本次临时目录。作为正式业务技能复用时，按目标项目需求实现候选发布与历史归档。独立安装应保留完整技能根，包括 `SKILL.md`、`references/`、`templates/`、`scripts/` 和 `fixtures/`。在 Hermes 目标环境完成发现、执行与路径检查后再验收回装。

## 本机验证记录

- 技能 0.1.0，示例 Schema 1，Typst 0.15.1，字体 Libertinus Serif。
- 原生样张、正常、空项及 80 项长清单均编译为 PDF。正常样张 2 项都在第 1 页，长清单最后一项在第 3 页。Typst 查询核对项目内容、顺序以及引号、井号、反斜杠，重复转换的 Typst 源一致。
- 重复 ID、未知 Schema、缺少标题分别在第 5、1、2 行拒绝，无 Typst 输出。
- 当前终端缺少 `pdfinfo` 和 `pdftotext`，PDF 的物理纸型及文本提取尚未独立验证。屏幕视觉、试印、中文样张和 Hermes 回装待验证。
