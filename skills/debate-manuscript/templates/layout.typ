#let body-size = 16pt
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

#let next-action(name, value, spoken: false) = block(width: 100%, breakable: false)[
  #line(length: 100%, stroke: 0.4pt + soft)
  #v(2mm)
  #grid(
    columns: (32mm, 1fr), column-gutter: 4mm, align: top + left,
    text(size: 14pt, weight: "bold", name),
    text(fill: if spoken { black } else { secondary-ink }, value),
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

#let page-code(book, key) = {
  let number = padded(local-page(book, key))
  let phase = book.pages.find(p => p.key == key)
  if phase != none and "phase" in phase { numbering("I", phase.phase) + "-" + number }
  else { number }
}

#let jump(book, key, action) = context {
  link(mark(book, key), (if action != "" { action + " " } else { "" }) + page-code(book, key))
}

#let edition-label(data) = if data.rules_status == "mock" {
  "模拟赛制／不可作为正式赛规"
} else if data.edition == "practice" { "备练稿" } else { "正式上场稿" }

#let index(book, data) = {
  set text(size: 14pt)
  set block(spacing: 4pt)
  set par(spacing: 4pt)
  grid(columns: (1fr, auto), align: horizon,
    heading(level: 1, text(size: 26pt, weight: "bold", book.role + "上场手册")),
    text(size: 12pt, weight: "bold", edition-label(data)),
  )
  v(3mm)
  [#text(size: 16pt, data.motion)　#text(size: 14pt, weight: "bold")[#data.side · #data.position]]
  text(size: 12pt, fill: note-ink, data.event)
  v(3mm)
  say(data.thesis, prompt: "全队一句话")
  v(4mm)
  text(size: 16pt, weight: "bold")[本人赛程]
  v(2mm)
  table(
    columns: (65mm, 25mm, 1fr), inset: 2mm, stroke: 0.45pt,
    table.header([*环节*], [*计时*], [*对象与权限*]),
    ..book.rounds.flatten(),
  )
  v(1.5mm)
  text(size: 12pt, fill: note-ink)[纸稿：#data.at("paper_policy", default: "待确认")　计时：#data.at("timing_signal", default: "待确认")#if book.optional != "" [　未启用：#book.optional]#if book.pending != "" [　待确认：#book.pending]]
  if "stage_order" in data {
    v(2mm)
    let groups = book.pages.filter(p => "phase" in p).map(p => p.stage).dedup()
    text(size: 12pt)[*按环节翻*　#groups.map(stage => jump(book,
      book.pages.find(p => p.at("stage", default: "") == stage).key, stage)).join([　])]
  }
  v(4mm)
  text(size: 16pt, weight: "bold")[全队争点索引]
  v(2mm)
  table(
    columns: (19mm, 57mm, 1fr), inset: 1.6mm, stroke: 0.45pt,
    table.header([*争点*], [*关键词*], [*本册印刷页码*]),
    ..data.topics.map(((id, keyword)) => {
      let matches = book.pages.map(p => p.refs
        .filter(ref => ref.first() == id)
        .map(ref => jump(book, p.key, if "phase" in p { "" } else { ref.last() }))).flatten()
      (text(weight: "bold", id), keyword,
        if matches.len() == 0 { text(fill: note-ink)[本册未收录] } else { matches.join([／]) })
    }).flatten(),
  )
  v(4mm)
  grid(
    columns: (1fr, auto), align: horizon,
    book.pages.filter(p => p.kind == "evidence").map(p =>
      jump(book, p.key, p.key + " 证据" + if p.material.status == "verified" { "" } else { "（不可引用）" })
    ).join([　]),
    [*#jump(book, "notes", "交锋记录")*　#text(size: 12pt, fill: secondary-ink)[通用记录页，可记任一争点]],
  )
  v(5mm)
  text(size: 13pt, fill: secondary-ink)[*队内定位*　队友提到争点编号时，按自己手册的页码翻。]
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
      notes-page: local-page(book, "notes"), refs: refs,
    )) <review-page>
  ]
}

#let running-head(book, key, data) = {
  set text(size: 12pt, fill: secondary-ink)
  let page-data = book.pages.find(p => p.key == key)
  let info = if page-data != none and "round" in page-data {
    let (stage, time, rule) = book.rounds.at(page-data.round)
    [*#stage　#time*　#rule]
  } else if page-data != none and page-data.kind == "card" { [短答备练] }
    else if page-data != none and page-data.kind == "evidence" { [材料核对] }
    else if key == "notes" { [现场记录] }
    else { [赛程与索引] }
  grid(
    columns: (1fr, auto), align: horizon,
    [*#data.side · #book.role*　#info],
    [#if data.edition == "practice" [备练　]#jump(book, "index", "索引")　#jump(book, "notes", "记录")],
  )
}

#let page-frame(book, key, refs, body, data, fields: none, notes-height: 55mm) = {
  let is-index = key == "index"
  page(
    paper: "a4", flipped: true, margin: (x: 14mm, y: 14mm),
    header: running-head(book, key, data),
    footer: context grid(
      columns: (1fr, auto),
      text(size: 8pt, fill: note-ink)[#data.revision · #(book.role)分册],
      text(size: 13pt, weight: "bold", page-code(book, key)),
    ),
    [
      #place(top + left, [#metadata(none)#(mark(book, key))])
      #place(top + left, acceptance(book, key, refs))
      #context {
        let height = measure(block(width: 269mm, body)).height
        let limit = if is-index { 182mm } else { 179mm - notes-height }
        assert(height < limit, message: book.id + "/" + key + " " + (if is-index { "索引" } else { book.pages.find(p => p.key == key).title }) + " 超出版心")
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

#let content(book, p, data) = {
  set par(spacing: 5pt)
  set block(spacing: 5pt)
  let badge = if p.kind == "evidence" { tag(p.material.id) }
    else if p.at("citations", default: ()).len() > 0 {
      p.citations.map(id => tag(text(size: 12pt, jump(book, id, id + " · 第") + [ 页]))).join([ ])
    }
  heading-line(p.title, badge: badge)
  if (data.at("free_debate_handoff", default: "") == "seat" and
      p.at("stage", default: "") == "自由辩论" and
      book.pages.find(candidate => candidate.at("stage", default: "") == "自由辩论").key == p.key) {
    block(width: 100%, fill: luma(240), inset: 2.5mm,
      text(size: 13pt)[*换边计时*　我方发言 → 我方落座／对方开始计时 → 对方发言 → 对方落座／我方开始计时])
  }
  if p.kind == "speech" {
    speech-table(p.sections)
  } else if p.kind == "card" {
    say(p.say, prompt: if p.choices.len() > 0 { "先问这句" } else { "先说这句" })
    v(3mm)
    if p.at("stage", default: "") == "攻辩" {
      text(size: 13pt, weight: "bold", if p.choices.len() > 0 { "攻方只问 · 选一条追问" } else { "辩方只答 · 按题选答" })
    } else if p.choices.len() > 0 {
      text(size: 13pt, fill: secondary-ink)[*勾选对方答复*　#p.choices.map(choice => "□ " + choice).join("　")]
    }
    v(2mm)
    for (kind, name, value) in p.details {
      if kind == "展开" { say(value, prompt: name) }
      else { next-action(name, value, spoken: kind in ("回应", "追问")) }
    }
  } else if p.kind == "evidence" {
    let evidence = p.material
    let state = (mock: "模拟证据／不可引用", pending: "待核证据／不可引用", verified: "来源已核").at(evidence.status)
    text(size: 16pt, weight: "bold", state)
    v(3mm)
    for (name, value) in (
      ("口头出处", evidence.oral),
      ("对应论点", evidence.applies),
      ("能说明", evidence.supports),
      ("不能推出", evidence.limits),
      ("出处与定位", evidence.source),
      ("摘录", evidence.passage),
    ) { if value != "" { next-action(name, value) } }
  } else if p.kind == "notes" {
    text(size: 14pt)[*圈争点*　#data.topics.map(pair => pair.join(" ")).join("　　")]
    v(3mm)
    text(size: 13pt, fill: secondary-ink)[每组记一轮，左右同号。先写对方原话，回应后再打勾。赛规允许交流时，给队友标出争点号和待追问题。]
  } else if p.kind == "closing" {
    say(p.opening, prompt: "开场")
    v(3mm)
    for (label, body) in p.middle { next-action(label, body, spoken: true) }
    if p.middle.len() == 0 {
      next-action("结辩中段", "圈定一个争点，按对方原话、我方回应和比较判准归纳。")
    }
    if p.optional != "" { next-action("可跳比较", p.optional) }
    say(p.ending, prompt: "收束")
  }
}

#let render(book, data) = {
  page-frame(book, "index", (), index(book, data), data)
  for p in book.pages {
    let fields = if p.kind == "notes" {
      let turns = range(1, 4)
      let quotes = turns.map(n => [*#n　对方原话*　争点 #"____"])
      let follow-up = turns.map(n => [*#n　我方回应*　□ 已回应　□ 还要追　跟进人 #"____"])
      quotes + follow-up
    } else if p.kind == "closing" {
      ("对方实际怎么说", "我方如何回应", "按哪个判准比较", "最值得总结的争点（C__）")
    } else {
      ("现场触发词或原话", "补一句／追问")
    }
    page-frame(
      book, p.key, p.refs, content(book, p, data), data, fields: fields,
      notes-height: if p.kind == "notes" { 138mm }
        else if p.kind == "speech" { 26mm }
        else if p.kind == "card" and (p.choices.len() > 0 or p.stage == "攻辩") { 26mm }
        else if p.kind == "evidence" { 38mm }
        else if p.kind == "closing" and p.middle.len() > 0 { 34mm }
        else if book.id == "fourth" { 81mm } else { 52mm },
    )
  }
}

#let handbook(data) = {
  set text(font: "Source Han Sans SC", lang: "zh", size: body-size)
  set par(leading: 0.68em)
  set document(title: data.event + " · 辩论赛上场手册")
  let selected = sys.inputs.at("book", default: "all")
  let included = data.books.filter(book => selected == "all" or book.id == selected)
  assert(included.len() > 0, message: "Unknown book: " + selected)
  for book in included { render(book, data) }
}
