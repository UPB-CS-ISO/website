#import "/src/slides.typ": *

// Files shown on the slides, the same way in every deck: a frame with a
// gray title bar holding the file name (code-file), a listing walked through
// like in a debugger (debug-code) and the words of a file boxed in the text
// (tok). First written for 07 - Software Development.
//
// usage: #import "/src/files.typ": code-file, debug-code, tok

#let accent = rgb("004d65")
#let changed = rgb("e65100")
#let changed-fill = rgb("fff3e0")
#let ok-color = rgb("2e7d46")
#let mono = "DejaVu Sans Mono"

// a source file: a frame with a title bar holding the file name, the code
// below it (the code block keeps its own style, the frame clips its corners)
// e.g. #code-file("hello.c")[```c int main(void) { ... }```]
#let code-file(name, body) = block(
  width: 100%,
  stroke: 1pt + luma(160),
  radius: 0.4em,
  clip: true,
  stack(
    block(
      width: 100%,
      fill: luma(225),
      inset: (x: 0.7em, y: 0.35em),
      text(font: mono, size: 0.8em, weight: "bold", fill: luma(60), name),
    ),
    block(width: 100%, body),
  ),
)

// a listing shown like in a debugger: line numbers in a gutter and, on each
// step, the current line(s) marked with an arrow and a colored bar; the
// other lines stay as they are (nothing is grayed out)
// - steps: one array of marks per step, () for no current line; a mark is
//   - a line number: the whole line is current (e.g. a recipe that runs)
//   - (line, word, role): the line is current and its word number `word`
//     (from 0, the words are separated by spaces, a final `:` is not
//     marked) is boxed: role "dep" (blue, a prerequisite) or "target"
//     (orange, a target)
// - start: the step of the first entry (like highlight-code)
// - name: the title bar (code-file); auto: "Makefile" for a make listing
// e.g. #debug-code(((1,), ((4, 0, "target"), (4, 1, "dep")), (5,)))[```make ...```]
#let debug-code(start: 1, name: auto, steps, body) = {
  // a Makefile listing gets a title bar with its name, like code-file
  let name = if name != auto { name } else if body.func() == raw and body.at("lang", default: none) == "make" { "Makefile" } else { none }
  // the arrow of the current line, drawn (an arrow glyph may be missing)
  let marker = box(baseline: 0.05em, polygon(fill: changed, stroke: none, (0pt, 0pt), (0.5em, 0.3em), (0pt, 0.6em)))
  let role-color = (dep: accent, target: changed)
  for (idx, marks) in steps.enumerate() {
    let lines = marks.map(m => if type(m) == int { m } else { m.at(0) })
    let listing = {
      show raw.line: it => {
        let on = it.number in lines
        let words = marks.filter(m => type(m) == array and m.at(0) == it.number)
        // with boxed words, the line is written again from its text
        let line = if words.len() == 0 { it.body } else {
          let k = -1
          let parts = ()
          for p in it.text.replace("\t", "    ").split(" ") {
            if p == "" { parts.push([]); continue }
            k += 1
            let m = words.find(w => w.at(1) == k)
            if m == none { parts.push(p); continue }
            let (name, colon) = if p.ends-with(":") { (p.slice(0, -1), ":") } else { (p, "") }
            let c = role-color.at(m.at(2))
            parts.push(box(fill: c, outset: (x: 1.5pt, y: 2pt), radius: 2pt, text(fill: white, name)) + colon)
          }
          parts.join(" ")
        }
        box(
          width: 100%,
          fill: if on { changed-fill } else { none },
          outset: (y: 0.2em),
          {
            box(width: 1.1em, align(right, text(fill: luma(150), str(it.number))))
            h(0.35em)
            box(width: 0.8em, if on { marker })
            line
          },
        )
      }
      body
    }
    only(start + idx, if name == none { listing } else { code-file(name, listing) })
  }
}

// a word of a recipe, boxed like in debug-code: "target" orange, "dep" blue,
// "var" green (a variable and its value)
#let tok(role, s) = box(
  fill: (dep: accent, target: changed, var: ok-color).at(role),
  outset: (x: 1.5pt, y: 2pt),
  radius: 2pt,
  text(font: mono, fill: white, s),
)
