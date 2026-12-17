#!/usr/bin/env bash
set -euo pipefail

TEST_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "$TEST_DIR/.." && pwd)"
FIXTURE_DIR="$SKILL_DIR/references/fixtures"
RENDERER="$SKILL_DIR/scripts/gongwen.sh"
TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/gongwen-heading-test.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT
mkdir "$TMP_DIR/clean" "$TMP_DIR/numbered" "$TMP_DIR/title" "$TMP_DIR/utf8"

cat > "$TMP_DIR/title/title.md" <<'EOF'
---
title: "标题编号归一化测试"
author: "测试单位"
date: "2026-06-13"
template: "gongwen"
signature: false
---

# 标题编号归一化测试

正文内容。
EOF

"$RENDERER" render \
  --input "$FIXTURE_DIR/heading-normalization-clean.md" \
  --typ "$TMP_DIR/clean/heading.typ" >/dev/null
"$RENDERER" render \
  --input "$FIXTURE_DIR/heading-normalization-numbered.md" \
  --typ "$TMP_DIR/numbered/heading.typ" >/dev/null

cmp -s "$TMP_DIR/clean/heading.typ" "$TMP_DIR/numbered/heading.typ" || {
  printf '带手写序号和不带序号的标题渲染结果不一致。\n' >&2
  diff -u "$TMP_DIR/clean/heading.typ" "$TMP_DIR/numbered/heading.typ" >&2 || true
  exit 1
}

grep -Fq '#let FONT_HEI = ("SimHei", "STHeiti", "Heiti SC", "Noto Sans CJK SC", "Source Han Sans SC", "思源黑体", "Microsoft YaHei", "FZHeiT-SC", "HeiT-SC")' "$TMP_DIR/clean/heading.typ"
grep -Fq '#let FONT_SONG = ("SimSun", "NSimSun", "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", "思源宋体")' "$TMP_DIR/clean/heading.typ"
grep -Fq '#let FONT_XBS = ("FZXiaoBiaoSong-B05", "FZXiaoBiaoSong-B05S", "FZXiaoBiaoSongS-B-GB", "方正小标宋简体", "方正小标宋_GBK", "FZXiaoBS-SC")' "$TMP_DIR/clean/heading.typ"

"$RENDERER" render \
  --input "$TMP_DIR/title/title.md" \
  --typ "$TMP_DIR/title/title.typ" >/dev/null
[[ "$(grep -Fc '标题编号归一化测试' "$TMP_DIR/title/title.typ")" -eq 1 ]] || {
  printf '与 frontmatter 标题相同的 Markdown 一级标题未被剥离。\n' >&2
  exit 1
}
if grep -Fq '\\# 标题编号归一化测试' "$TMP_DIR/title/title.typ"; then
  printf 'Markdown 一级标题被错误输出为 Typst 正文。\n' >&2
  exit 1
fi

LC_ALL= LANG= "$RENDERER" render \
  --input "$FIXTURE_DIR/heading-normalization-clean.md" \
  --typ "$TMP_DIR/utf8/heading.typ" >/dev/null
iconv -f UTF-8 -t UTF-8 "$TMP_DIR/utf8/heading.typ" >/dev/null || {
  printf '无 locale 环境生成的 Typst 不是有效 UTF-8。\n' >&2
  exit 1
}

if grep '^#let FONT_HEI' "$TMP_DIR/clean/heading.typ" | grep -Eq 'SimSun|STSong|Serif|宋体'; then
  printf '黑体 fallback 中出现了宋体类字体。\n' >&2
  exit 1
fi

if grep '^#let FONT_SONG' "$TMP_DIR/clean/heading.typ" | grep -Eq 'SimHei|STHeiti|Sans|黑体'; then
  printf '宋体 fallback 中出现了黑体类字体。\n' >&2
  exit 1
fi

if grep '^#let FONT_XBS' "$TMP_DIR/clean/heading.typ" | grep -Eq 'SimSun|STSong|Songti|Serif|宋体'; then
  printf '小标宋 fallback 中出现了宋体类字体。\n' >&2
  exit 1
fi

render_indent_case() {
  local name="$1"
  mkdir "$TMP_DIR/$name"
  {
    printf '%s\n' '---' 'title: "缩进测试"' 'author: "测试单位"' 'date: "2026-06-13"' 'template: gongwen' 'signature: false' '---' ''
    while IFS= read -r line; do printf '%s\n' "$line"; done
  } > "$TMP_DIR/$name/notice.md"
  "$RENDERER" render --input "$TMP_DIR/$name/notice.md" --typ "$TMP_DIR/$name/notice.typ" >/dev/null
}

assert_indent() {
  local name="$1" text="$2" want="$3"
  awk -v text="$text" -v want="$want" '
    $0 == text { count++; if ((previous == "#block[" ? "flush" : "indent") != want) bad = 1 }
    { previous = $0 }
    END { exit (count != 1 || bad) }
  ' "$TMP_DIR/$name/notice.typ" || {
    printf '缩进不符合预期（%s，%s）：%s\n' "$name" "$want" "$text" >&2
    exit 1
  }
}

render_indent_case opening <<'EOF'
# 缩进测试

<!-- 此注释不计入首段 -->
临时评审组：

这是普通正文。

现将有关事项通知如下：

## 事项说明
附件:

附件：现场领取。

需要顶格的提示：{.noindent}
EOF
assert_indent opening '临时评审组：' flush
assert_indent opening '这是普通正文。' indent
assert_indent opening '现将有关事项通知如下：' indent
assert_indent opening '附件：' flush
assert_indent opening '附件：现场领取。' indent
assert_indent opening '需要顶格的提示：' flush

render_indent_case ascii <<'EOF'
评审秘书组:

补充事项:
EOF
assert_indent ascii '评审秘书组：' flush
assert_indent ascii '补充事项：' indent

render_indent_case ordinary <<'EOF'
普通首段没有冒号。

后续事项：

## 排版标记
::: {.noindent}
沿用旧版顶格区块。
区块内缩进。{.indent}
区块内两种标记。{.indent}{.noindent}
:::

结束后恢复缩进：
EOF
assert_indent ordinary '普通首段没有冒号。' indent
assert_indent ordinary '后续事项：' indent
assert_indent ordinary '沿用旧版顶格区块。' flush
assert_indent ordinary '区块内缩进。' indent
assert_indent ordinary '区块内两种标记。' flush
assert_indent ordinary '结束后恢复缩进：' indent

render_indent_case section_first <<'EOF'
## 第一节

分节首段：
EOF
assert_indent section_first '分节首段：' indent

render_indent_case override <<'EOF'
显式缩进的开头：{.indent}

附件：
EOF
assert_indent override '显式缩进的开头：' indent
assert_indent override '附件：' flush

printf 'gongwen 标题归一化、字体 fallback 与正文缩进测试通过。\n'
