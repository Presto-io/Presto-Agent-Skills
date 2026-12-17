# 从 Markdown 生成 Typst

使用 Python 3.9 或更新版本。转换只需标准库，从审阅过的 Schema 2 Markdown 与技能自带版式生成单个 Typst 文件。数据作为字符串传给模板。

```sh
python3 skills/debate-manuscript/scripts/convert.py \
  skills/debate-manuscript/fixtures/mock.md --output handbook.typ
```

输出路径须尚不存在。省略 `--output` 时写到标准输出。输入错误带文件路径和行号，并返回非零状态。

可用 Typst 0.15.1 和已安装的思源黑体试编译。默认综合册，`--input book=first`、`second`、`third`、`fourth` 可分别编译分册。在仓库根目录验证示例时，可使用已有字体目录：

```sh
typst compile --font-path skills/graduate-resume/fonts/source-han-sans handbook.typ check.pdf
```

证据卡按各册首次引用顺序生成，统一放在发言内容后、记录页前。四辩模拟稿在结辩显式引用 E07，使该册保留原有证据卡。已通过验收的原生样张仍由 `render_sample.py` 复现。

Schema 2 支持「展开（段名）」与「中段（段名）」两个可选标记。展开用粗框作为顺读台词，结辩中段和条件回应以黑字呈现，提示性文字用深灰。当前版式会阻止内容越出版心。自动拆续页、正式 PDF 交付与回装验收仍待实现。
