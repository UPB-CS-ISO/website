// The drawings of this deck use the helpers of the network decks (drawing,
// at, pin, label, draw-arrow, tag, popup, explain, parts-terminal, ...), the
// network configuration section is shared with 09 - Network Infrastructure
#import "/src/09_network_infrastructure/common.typ": *
// the files shown on the slides (unit files, scripts)
#import "/src/files.typ": code-file, debug-code, tok
// the process trees of 03 - Processes, and its boot sequence
#import "/src/03_processes/tree.typ": tree-steps, tree-text

// ---------------------------------------------------------------------------
// Colors of the drawings
// ---------------------------------------------------------------------------

// the kernel, the hardware (the draw.io palette of the other decks)
#let hw-c = (fill: rgb("ffe6cc"), stroke: rgb("d79b00"))
// a program that runs in user space
#let user-c = (fill: rgb("bac8d3"), stroke: rgb("23445d"))
// a service
#let svc-c = (fill: rgb("d5e8d4"), stroke: rgb("82b366"))
// a file (a unit file, a configuration file)
#let file-c = (fill: rgb("fff3bf"), stroke: rgb("f08c00"))
// a unit or a program that is starting (yellow, on every slide); running is
// green (svc-c), waiting is gray and dashed
#let starting-c = (fill: rgb("fff3bf"), stroke: rgb("f08c00"))
// systemd, or whatever the slide talks about on this step
#let sd-c = (fill: hl-bg, stroke: hl)
// something that is not there, or not used
#let off-c = (fill: luma(245), stroke: luma(170))

// ---------------------------------------------------------------------------
// Boxes of the drawings
// ---------------------------------------------------------------------------

// a box with its top left corner at (x, y): a bold name and an optional
// small line below it, centered; `c` is one of the colors above
// e.g. #node(0pt, 20pt, 90pt, [`systemd`], sub: [PID 1], c: sd-c)
#let node(x, y, w, name, sub: none, c: user-c, h: 34pt, size: 9pt, dash: none) = at(x, y, box(
  width: w,
  height: h,
  radius: 4pt,
  fill: c.fill,
  stroke: (paint: c.stroke, thickness: 1pt, dash: dash),
  align(center + horizon, stack(
    spacing: 3pt,
    text(size: size, weight: "bold", name),
    if sub != none { text(size: size - 2pt, fill: luma(60), sub) },
  )),
))

// a horizontal arrow between two boxes, with an optional label above it
#let h-arrow(x1, x2, y, body: none, color: luma(110), dash: none) = {
  draw-arrow((x1, y), (x2, y), color: color, dash: dash)
  if body != none { label((x1 + x2) / 2, y - 7pt, text(fill: luma(80), style: "italic", body), size: 7pt) }
}

// a vertical arrow, with an optional label on its right
#let v-arrow(x, y1, y2, body: none, color: luma(110), dash: none) = {
  draw-arrow((x, y1), (x, y2), color: color, dash: dash)
  if body != none { at(x + 4pt, (y1 + y2) / 2 - 5pt, text(size: 7pt, fill: luma(80), style: "italic", body)) }
}

// a folder of the drawings: a path in a monospace font, with a small label
// e.g. #folder(0pt, 0pt, 200pt, "/etc/systemd/system/", [yours])
#let folder(x, y, w, path, sub, c: file-c, h: 30pt) = at(x, y, box(
  width: w,
  height: h,
  radius: 3pt,
  fill: c.fill,
  stroke: 1pt + c.stroke,
  inset: (x: 6pt),
  align(left + horizon, stack(
    spacing: 3pt,
    text(size: 8.5pt)[📁 #raw(path)],
    text(size: 7pt, fill: luma(60), sub),
  )),
))

// a round state of a service (the state drawing): a mark, the state, the
// words systemctl uses
#let state(x, y, mark, name, sub, c: off-c, w: 96pt) = pin(x, y, box(
  width: w,
  height: 44pt,
  radius: 22pt,
  fill: c.fill,
  stroke: 1.2pt + c.stroke,
  align(center + horizon, stack(spacing: 3pt, text(size: 10pt, weight: "bold")[#mark #name], text(size: 7pt, raw(sub)))),
))

// ---------------------------------------------------------------------------
// The boot sequence of 03 - Processes, with some lines marked
// ---------------------------------------------------------------------------

// the last step of the boot tree of 03 - Processes, the lines that contain
// one of the `marks` keys get a colored background and a word on the right
// - marks: (key, color, word), e.g. ("NetworkManager", svc-c, [service])
// e.g. #marked-tree(boot-tree, (("systemd-udevd", svc-c, [service]),))
#let marked-tree(src, marks, size: 10.5pt) = tree-text(size: size, {
  show raw.line: it => {
    let m = marks.find(((key, c, word)) => it.text.contains(key))
    if m == none {
      let comment = it.text.trim(regex("[│├└─ ]+"), at: start).starts-with("#")
      if comment { text(fill: luma(130), style: "italic", it.text) } else { it.text }
    } else {
      let (key, c, word) = m
      // the tree branches in front stay as they are, the rest is marked
      let name = it.text.trim(regex("[│├└─ ]+"), at: start)
      let branches = it.text.slice(0, it.text.len() - name.len())
      branches
      highlight(fill: c.fill, extent: 1pt, radius: 2pt, text(weight: "bold", name))
      h(1.5em)
      text(size: 0.85em, weight: "bold", fill: c.stroke.darken(30%), word)
    }
  }
  raw(src, block: true)
})

// ---------------------------------------------------------------------------
// Cards
// ---------------------------------------------------------------------------

// a card with an emoji, a bold title and a small text, of a fixed size,
// for the comparisons (a program and a service, the two configurations)
#let card(e, title, body, w: 150pt, h: 110pt, c: (fill: luma(248), stroke: luma(200))) = box(
  width: w,
  height: h,
  radius: 5pt,
  fill: c.fill,
  stroke: 1pt + c.stroke,
  inset: 8pt,
  align(center, stack(
    spacing: 6pt,
    icon(e, size: 20pt),
    text(size: 10.5pt, weight: "bold", fill: accent, title),
    align(left, text(size: 8.5pt, body)),
  )),
)

// ---------------------------------------------------------------------------
// The unit file of NetworkManager (Fedora 44), only the lines we talk
// about, in the same order as in the real file
// ---------------------------------------------------------------------------

#let nm-unit = ```ini
[Unit]
Description=Network Manager
Documentation=man:NetworkManager(8)
Wants=network.target
After=network-pre.target dbus.service
Before=network.target
BindsTo=dbus.service

[Service]
Type=dbus
BusName=org.freedesktop.NetworkManager
ExecStart=/usr/bin/NetworkManager --no-daemon
Restart=on-failure
ProtectHome=read-only
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
```

// ---------------------------------------------------------------------------
// Units in the drawings
// ---------------------------------------------------------------------------

// one color per type of unit
#let unit-c = (
  service: (fill: rgb("d5e8d4"), stroke: rgb("82b366")),
  socket: (fill: rgb("dae8fc"), stroke: rgb("6c8ebf")),
  target: (fill: rgb("bac8d3"), stroke: rgb("23445d")),
  timer: (fill: rgb("f8cecc"), stroke: rgb("b85450")),
  mount: (fill: rgb("e1d5e7"), stroke: rgb("9673a6")),
  device: (fill: rgb("ffe6cc"), stroke: rgb("d79b00")),
)
#let unit-emoji = (service: "⚙️", socket: "🔌", target: "🎯", timer: "⏰", mount: "📁", device: "💾")

// a unit with its top left corner at (x, y): its name and, below it, its
// state as systemctl writes it; the color comes from the type in the name.
// on: false draws it inactive (gray, dashed); only the colors change, so an
// inactive and an active unit at the same place have the same size
// e.g. #unit(0pt, 0pt, 120pt, "cups.socket", state: "active (listening)")
// c: other colors (e.g. sd-c for a unit that is starting now)
#let unit(x, y, w, name, on: true, h: 30pt, state: none, c: none) = {
  let c = if c != none { c } else { unit-c.at(name.split(".").last()) }
  at(x, y, box(
    width: w,
    height: h,
    radius: 4pt,
    fill: if on { c.fill } else { luma(246) },
    stroke: (paint: if on { c.stroke } else { luma(160) }, thickness: 1.2pt, dash: if on { none } else { "dashed" }),
    align(center + horizon, stack(
      spacing: 3pt,
      text(size: 7.5pt, font: "DejaVu Sans Mono", weight: "bold", fill: if on { black } else { luma(120) }, name),
      if state != none { text(size: 6.5pt, font: "DejaVu Sans Mono", fill: if on { luma(60) } else { luma(140) }, state) },
    )),
  ))
}

// what activates a unit: an emoji, a short text and an optional second line
// e.g. #trigger(0pt, 0pt, 150pt, "🧑", [you ask], sub: [...])
#let trigger(x, y, w, e, body, sub: none, h: 30pt) = at(x, y, box(
  width: w,
  height: h,
  radius: 4pt,
  fill: luma(248),
  stroke: 0.8pt + luma(185),
  inset: (x: 5pt),
  align(left + horizon, grid(
    columns: (auto, 1fr),
    column-gutter: 4pt,
    align: (center + horizon, left + horizon),
    icon(e, size: 12pt),
    stack(spacing: 3pt, text(size: 8pt, weight: "bold", body), if sub != none { text(size: 6.5pt, sub) }),
  )),
))

// a command in a drawing, with the terminal colors
#let cmd(c) = text(font: "DejaVu Sans Mono", highlight-shell(c))
