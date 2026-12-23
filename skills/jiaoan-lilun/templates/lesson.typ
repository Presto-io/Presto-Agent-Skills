#let cover-page(plan) = {
  set page(paper: "a4", margin: (top: 2.54cm, bottom: 2.54cm, left: 2.58cm, right: 2.08cm))
  set text(font: "STSong", lang: "zh", hyphenate: false, tracking: -0.3pt, cjk-latin-spacing: auto)
  v(3.20cm)
  align(center, text(size: 22pt, weight: "bold", plan.title))
  v(5.25cm)
  context {
    let labels = ("课程名称：", "课程属性：", "教材名称：", "教学班级：", "计划总课时：", "教师姓名：", "使用时间：")
    let field(value) = text(size: 14pt, weight: "bold", value)
    let label-width = calc.max(..labels.map(label => measure(field(label)).width))
    let value-width = 10cm
    align(center, table(
      columns: (label-width, value-width), stroke: none, align: bottom, inset: 0pt,
      ..labels.zip(plan.cover).map(((label, value)) => {
        let chars = label.clusters()
        let columns = range(chars.len() * 2 - 1).map(index => if calc.rem(index, 2) == 0 { auto } else { 1fr })
        let cells = chars.enumerate().map(((index, char)) => if index == chars.len() - 1 { (field(char),) } else { (field(char), []) }).flatten()
        (
          box(width: label-width, height: 1.50cm, inset: (bottom: 0.16cm), align(bottom, grid(columns: columns, column-gutter: 0pt, ..cells))),
          box(width: value-width, height: 1.50cm, stroke: (bottom: 0.5pt), inset: (bottom: 0.16cm), align(center + bottom, field(value))),
        )
      }).flatten(),
    ))
  }
}

#let render(plan) = {
  set document(date: none)
  cover-page(plan)
  set page(width: 595.3pt, height: 841.9pt, margin: (top: 72pt, bottom: 72pt, left: 67.75pt, right: 68.45pt))
  set text(font: "Songti SC", lang: "zh", size: 10.5pt)
  set par(leading: 5.46pt, spacing: 0pt)
  set text(top-edge: 0.8em, bottom-edge: -0.2em)
  set par(leading: 0.5em)
  let heading(value) = {
    place(top + center, dy: 9.7pt, text(size: 14pt, weight: "bold", value))
    v(32.14pt, weak: false)
  }
  let band(value) = table.cell(colspan: 2, align: center + horizon, strong(value))
  let lines(items) = items.map(item => text(item)).join(linebreak())
  let activity-lines(value) = value.split("\n").map(item => {
    let role = item.match(regex("^(教师活动：|学生活动：|课程思政：|评价与反馈：)"))
    if role == none { text(item) } else { strong(role.text) + text(item.slice(role.end)) }
  }).join(linebreak())
  heading(plan.analysis_title)
  table(
    columns: (49.1pt, 410pt), rows: auto, inset: (x: 5.45pt, y: 5pt), stroke: 0.48pt,
    band("一、教学目标"), table.cell(colspan: 2, lines(plan.goals.enumerate().map(pair => str(pair.at(0) + 1) + ". " + pair.at(1)))),
    band("二、教学内容"), table.cell(colspan: 2, lines(plan.topics.enumerate().map(pair => str(pair.at(0) + 1) + ". " + pair.at(1)))),
    band("三、重点、难点分析"),
    table.cell(align: center + horizon, [重点]), lines(plan.focus), table.cell(align: center + horizon, [难点]), lines(plan.difficulty),
  )
  pagebreak()
  heading(plan.period_title.replace(regex("^第([0-9]+)至第([0-9]+)课时$"), matched => "第 " + matched.captures.join("-") + " 课时").replace(regex("^第([0-9]+)课时$"), matched => "第 " + matched.captures.first() + " 课时"))
  table(
    columns: (36.6pt, 36.35pt, 156.55pt, 77.2pt, 62.6pt, 57.3pt, 32.5pt),
    rows: auto, stroke: 0.48pt, inset: (x: 5.45pt, y: 6pt),
    ..plan.intro.zip((2, 1, 1, 3)).map(pair => table.cell(colspan: pair.at(1), align: center + horizon, inset: (x: 5.45pt, y: 9pt), strong(pair.at(0)))),
    table.cell(colspan: 7, align: center + horizon, inset: (x: 5.45pt, y: 7pt), strong("教学过程")),
    ..("教学\n活动", "教学活动策划", "教学方法\n与手段", "时间\n分配").zip((1, 4, 1, 1)).map(pair => table.cell(colspan: pair.at(1), align: center + horizon, lines(pair.at(0).split("\n")))),
    ..plan.rows.map(row => row.zip((1, 4, 1, 1)).enumerate().map(entry => {
      let (value, span) = entry.at(1)
      let index = entry.at(0)
      if index == 0 and value.len() == 4 { value = value.slice(0, 2) + "\n" + value.slice(2) }
      if index == 1 { value = value.replace("；学生活动：", "\n学生活动：") }
      let content = if index == 1 { activity-lines(value) } else { lines(value.split("\n")) }
      table.cell(colspan: span, align: if index == 1 { left + horizon } else { center + horizon }, breakable: index == 1, content)
    })).flatten(),
  )
}
