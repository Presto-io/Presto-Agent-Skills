#let opening-checklist(title, items) = {
  set page(paper: "a4", margin: 22mm, numbering: "1")
  set text(font: "Libertinus Serif", size: 12pt, lang: "en")
  set par(leading: 0.65em)
  set document(title: title)
  heading(level: 1, text(title))
  line(length: 100%, stroke: 0.8pt)
  v(0.7em)
  if items.len() == 0 {
    text(style: "italic")[No checks scheduled.]
  } else {
    for (id, body) in items {
      block(width: 100%, breakable: false)[
        #context {
          [#metadata((id: id, body: body, page: here().page())) <check-item>]
        }
        #grid(
          columns: (auto, auto, 1fr),
          column-gutter: 0.7em,
          box(width: 0.8em, height: 0.8em, stroke: 0.8pt),
          strong(text(id)),
          text(body),
        )
      ]
    }
  }
}
