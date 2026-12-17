#import "../fixtures/mock.typ": books, evidence, motion, position, revision, thesis, topics

#let body-size = 16pt
#set text(font: "Source Han Sans SC", lang: "zh", size: body-size)
#set par(leading: 0.68em)
#set document(title: "辩论赛上场手册 · 模拟样张")
#let soft = gray.lighten(40%)
#let secondary-ink = luma(65)
#let note-ink = luma(95)
#let mark(book, key) = label(book.id + "-" + key)
#let local-page(book, key) = locate(mark(book, key)).page() - locate(mark(book, "index")).page() + 1
#let padded(number) = if number < 10 { "0" + str(number) } else { str(number) }

#let tag(value) = box(
  stroke: 0.65pt,
  inset: (x: 6pt, y: 3pt),
  text(weight: "bold", value),
)

#let heading-line(title, badge: none) = {
  grid(
    columns: (1fr, auto), column-gutter: 3mm, align: horizon,
    heading(level: 1, outlined: false, text(size: 22pt, weight: "bold", title)),
    badge,
  )
  v(2mm)
  line(length: 100%, stroke: 1.5pt)
  v(3mm)
}

#let say(value, prompt: "先说") = block(
  width: 100%, stroke: 1.4pt, inset: 4mm,
  [
    #text(size: 12pt, weight: "bold", prompt)
    #linebreak()
    #text(size: 18pt, weight: "bold", value)
  ],
)

#let next-action(name, value) = block(width: 100%, breakable: false)[
  #line(length: 100%, stroke: 0.4pt + soft)
  #v(2mm)
  #grid(
    columns: (32mm, 1fr), column-gutter: 4mm, align: top + left,
    text(size: 14pt, weight: "bold", name),
    text(fill: secondary-ink, value),
  )
  #v(2.5mm)
]

#let speech-table(rows) = {
  set par(leading: 0.62em)
  table(
    columns: (33mm, 1.55fr, 1fr),
    align: left + horizon,
    inset: (x: 3mm, y: 3.4mm),
    stroke: (x, y) => (bottom: 0.5pt + luma(190)),
    fill: (x, y) => {
      if y == 0 { if x == 1 { black } else { luma(225) } }
      else if x == 2 { luma(246) }
    },
    table.header(
      table.cell(inset: (left: 0pt), text(size: 14pt, weight: "bold")[段落]),
      text(size: 15pt, weight: "bold", fill: white)[必讲　从上往下读],
      text(size: 14pt, weight: "bold")[可跳　有余时再补],
    ),
    ..rows.map(((name, must, extra)) => (
      table.cell(inset: (left: 0pt, right: 2mm, y: 3mm),
        text(size: 14pt, weight: "bold", name.split(" · ").join(linebreak()))),
      text(size: body-size, must),
      text(size: 14pt, fill: secondary-ink, extra),
    )).flatten(),
  )
}

#let jump(book, key, action) = context {
  let number = local-page(book, key)
  link(mark(book, key), action + " " + padded(number))
}

#let index(book) = {
  set text(size: 14pt)
  set block(spacing: 4pt)
  set par(spacing: 4pt)
  grid(columns: (1fr, auto), align: horizon,
    heading(level: 1, text(size: 26pt, weight: "bold", book.role + "上场手册")),
    text(size: 12pt, weight: "bold")[模拟赛制／不可作为正式赛规],
  )
  v(3mm)
  [#text(size: 16pt, motion)　#text(size: 14pt, weight: "bold", position)]
  v(3mm)
  say(thesis, prompt: "全队一句话")
  v(4mm)
  text(size: 16pt, weight: "bold")[本人赛程]
  v(2mm)
  table(
    columns: (65mm, 25mm, 1fr), inset: 2mm, stroke: 0.45pt,
    table.header([*环节*], [*计时*], [*对象与权限*]),
    ..book.rounds.flatten(),
  )
  v(1.5mm)
  text(size: 12pt, fill: note-ink)[仅带纸稿，按现场计时。#if "optional" in book [　可选环节「#book.optional」本场未启用。]]
  v(6mm)
  text(size: 16pt, weight: "bold")[全队争点索引]
  v(2mm)
  table(
    columns: (22mm, 74mm, 1fr), inset: 2mm, stroke: 0.45pt,
    table.header([*争点*], [*关键词*], [*本册印刷页码*]),
    ..topics.map(((id, keyword)) => {
      let matches = book.pages.map(p => p.refs
        .filter(ref => ref.first() == id)
        .map(ref => jump(book, p.key, ref.last()))).flatten()
      (text(weight: "bold", id), keyword,
        if matches.len() == 0 { text(fill: note-ink)[本册未收录] } else { matches.join([／]) })
    }).flatten(),
  )
  v(4mm)
  grid(
    columns: (1fr, auto), align: horizon,
    [#tag(evidence.id)　#jump(book, "evidence", "证据卡")　#text(size: 12pt, weight: "bold")[模拟证据／不可引用]],
    [*#jump(book, "notes", "交锋记录")*　#text(size: 12pt, fill: secondary-ink)[通用记录页，可记任一争点]],
  )
  v(5mm)
  text(size: 13pt, fill: secondary-ink)[*队内定位*　队友提到 C02 时，按自己手册的页码翻。]
  v(4mm)
  line(length: 100%, stroke: 0.5pt + soft)
  v(2mm)
  text(size: 13pt)[*赛前核对*　□ 辩位和立场　　□ 本场时限与权限　　□ 纸稿携带规定　　□ 计时提示方式]

}

#let write-area(height, fields) = {
  set block(spacing: 0pt)
  line(length: 100%, stroke: 0.65pt)
  v(2mm)
  text(size: 11pt, weight: "bold")[现场补记]
  v(2mm)
  let split = calc.ceil(fields.len() / 2)
  let field-height = (height - 10mm) / split
  let pitch = 8mm
  let first-line = 5mm
  let lines = calc.floor((field-height - first-line - 0.5mm) / pitch)
  let column(labels) = {
    for group in range(split) {
      block(width: 100%, height: field-height, {
        let label = labels.at(group, default: "")
        place(top + left, text(size: 12pt, fill: note-ink, label))
        for i in range(lines + 1) {
          let ink = if i == 0 and label != "" { luma(130) } else { luma(165) }
          place(top + left, dy: first-line + i * pitch,
            line(length: 100%, stroke: (paint: ink, thickness: 0.45pt, dash: (3pt, 2pt))))
        }
      })
    }
  }
  grid(
    columns: (1fr, 1fr), column-gutter: 38mm, align: top + left,
    column(fields.slice(0, split)),
    column(fields.slice(split)),
  )
}

#let acceptance(book, key, refs) = context {
  let number = local-page(book, key)
  [
    #metadata((
      book: book.id, key: key, physical: here().page(), printed: number,
      notes-page: local-page(book, "notes"), evidence-page: local-page(book, "evidence"),
      refs: refs, evidence: if key == "evidence" { evidence.id },
    )) <review-page>
  ]
}

#let running-head(book, key) = {
  set text(size: 12pt, fill: secondary-ink)
  let page-data = book.pages.find(p => p.key == key)
  let info = if page-data != none and "round" in page-data {
    let (stage, time, rule) = book.rounds.at(page-data.round)
    [*#stage　#time*　#rule]
  } else if key == "answer" { [短答备练] }
    else if key == "evidence" { [材料核对] }
    else if key == "notes" { [现场记录] }
    else { [赛程与索引] }
  grid(
    columns: (1fr, auto), align: horizon,
    [*反方 · #book.role*　#info],
    [模拟赛制　#jump(book, "index", "索引")　#jump(book, "notes", "记录")],
  )
}

#let page-frame(book, key, refs, body, fields: none, notes-height: 55mm) = {
  let is-index = key == "index"
  page(
    paper: "a4", flipped: true, margin: (x: 14mm, y: 14mm),
    header: running-head(book, key),
    footer: context grid(
      columns: (1fr, auto),
      text(size: 8pt, fill: note-ink)[#revision · #(book.role)分册],
      text(size: 13pt, weight: "bold", padded(local-page(book, key))),
    ),
    [
      #place(top + left, [#metadata(none)#(mark(book, key))])
      #place(top + left, acceptance(book, key, refs))
      #context {
        let height = measure(block(width: 269mm, body)).height
        let limit = if is-index { 182mm } else { 179mm - notes-height }
        assert(height < limit, message: book.id + "/" + key + " " + repr(height) + " > " + repr(limit))
        if not is-index {
          let number = padded(local-page(book, key))
          // 页码中心距纸张底边 24 mm，与补记区高度无关。
          place(center + horizon, dy: 81mm,
            text(size: 52pt, weight: "bold", fill: luma(220), number))
          let notes = write-area(notes-height, fields)
          place(bottom + left, block(width: 100%, height: notes-height, notes))
        }
      }
      #body
    ],
  )
}

#let content(book, p) = {
  set par(spacing: 5pt)
  set block(spacing: 5pt)
  let badge = if p.kind == "evidence" { tag(evidence.id) }
    else if p.at("badge", default: false) {
      tag(text(size: 14pt, jump(book, "evidence", evidence.id + " · 第") + [ 页]))
    }
  heading-line(p.title, badge: badge)
  if p.kind == "speech" {
    speech-table(p.sections)
  } else if p.kind == "card" {
    say(p.say, prompt: if p.key == "ask" { "先问这句" } else { "先说这句" })
    v(3mm)
    if p.key == "ask" {
      text(size: 13pt, fill: secondary-ink)[*听完再选*　勾选对方答复　□ 不能　　□ 能　　□ 未正面回答]
    } else if book.id == "third" {
      text(size: 13pt, fill: secondary-ink)[*答辩*　只回答对方的问题，按本场模拟规则不反问。]
    }
    v(2mm)
    for (name, value) in p.details { next-action(name, value) }
  } else if p.kind == "evidence" {
    text(size: 16pt, weight: "bold")[模拟证据／不可引用　#evidence.title]
    v(3mm)
    for (name, value) in (
      ("口头出处", evidence.oral),
      ("对应论点", evidence.applies),
      ("能说明", evidence.supports),
      ("不能推出", evidence.limits),
      ("出处与定位", evidence.source),
      ("模拟情境全文", evidence.passage),
      ("核验状态", evidence.status),
    ) { next-action(name, value) }
  } else if p.kind == "notes" {
    text(size: 14pt)[*圈争点*　C01 规则底线　　C02 止损与预防　　C03 无人监督]
    v(3mm)
    text(size: 13pt, fill: secondary-ink)[每组记一轮，左右同号。先写对方原话，回应后再打勾。赛规允许交流时，给队友标出争点号和待追问题。]
  } else if p.kind == "closing" {
    say(p.opening, prompt: "开场")
    v(3mm)
    next-action("结辩中段", "圈定一个争点，按对方原话、我方回应和比较判准归纳。")
    next-action("可跳比较", p.optional)
    say(p.ending, prompt: "收束")
  }
}

#let render(book) = {
  page-frame(book, "index", (), index(book))
  for p in book.pages {
    let fields = if p.kind == "notes" {
      let turns = range(1, 4)
      let quotes = turns.map(n => [*#n　对方原话*　C01　C02　C03　其他 #"____"])
      let follow-up = turns.map(n => [*#n　我方回应*　□ 已回应　□ 还要追　跟进人 #"____"])
      quotes + follow-up
    } else if p.kind == "closing" {
      ("对方实际怎么说", "我方如何回应", "按哪个判准比较", "最值得总结的争点（C__）")
    } else {
      ("现场触发词或原话", "补一句／追问")
    }
    page-frame(
      book, p.key, p.refs, content(book, p), fields: fields,
      notes-height: if p.kind == "notes" { 138mm }
        else if p.kind == "speech" { 40mm }
        else if p.kind == "evidence" { 38mm }
        else if book.id == "fourth" { 81mm } else { 52mm },
    )
  }
}

#let selected = sys.inputs.at("book", default: "all")
#let included = books.filter(book => selected == "all" or book.id == selected)
#assert(included.len() > 0, message: "Unknown book: " + selected)
#for book in included { render(book) }
