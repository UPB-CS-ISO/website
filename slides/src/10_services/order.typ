#import "/src/slides.typ": *
#import "common.typ": *

// How systemd decides the start order, on one example: the same ten units
// on every slide. Only a few of their real dependencies are drawn.

#slide[
  = The Start Order #text(size: 10pt, weight: "regular")[\ _targets: what starts, and when_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3.2 - _Booting and Unit Dependency Graphs_
      - Section 6.3.6 - _systemd Dependencies_
      - Section 6.3.7 - _systemd On-Demand and Resource-Parallelized Startup_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// Targets
// ---------------------------------------------------------------------------

// a target of the drawing, on the left
#let target(y, name, on: false) = node(0pt, y, 120pt, raw(name), c: if on { sd-c } else { user-c }, h: 26pt, size: 8.5pt)
// the units a target wants, in a row on its right
#let wanted(y, ..names) = for (i, n) in names.pos().enumerate() {
  node(170pt + i * 104pt, y + 2pt, 98pt, raw(n), c: svc-c, h: 22pt, size: 7.5pt)
}

#slide[
  == Targets
  a target runs nothing: it is a name for a group of units, a goal of the boot

  #drawing(width: 480pt, height: 176pt)[
    // the chain of targets
    #target(0pt, "graphical.target", on: true)
    #target(50pt, "multi-user.target")
    #target(100pt, "basic.target")
    #target(150pt, "sysinit.target")
    #for y in (26pt, 76pt, 126pt) {
      v-arrow(60pt, y + 1pt, y + 23pt)
      at(64pt, y + 7pt, text(size: 7pt, fill: luma(80), style: "italic")[requires])
    }

    #uncover("2-")[
      #wanted(150pt, "systemd-journald", "systemd-udevd", "local-fs.target")
      #h-arrow(121pt, 168pt, 163pt)
    ]
    #uncover("3-")[
      #wanted(100pt, "sockets.target", "timers.target", "paths.target")
      #h-arrow(121pt, 168pt, 113pt)
    ]
    #uncover("4-")[
      #wanted(50pt, "NetworkManager.service", "crond.service", "dbus.service")
      #h-arrow(121pt, 168pt, 63pt, color: hl)
    ]
    #uncover("5-")[
      #wanted(0pt, "gdm.service")
      #h-arrow(121pt, 168pt, 13pt)
    ]
  ]

  #v(0.2em)
  #set text(size: 0.9em)
  #only(1)[💡 systemd boots *towards one target*, here `graphical.target`; each target requires the one below it]
  #only(2)[💡 `sysinit.target`: the basics, the logs, the devices, the local disks]
  #only(3)[💡 `basic.target`: the sockets, the timers, ready for the services]
  #only(4)[💡 `multi-user.target`: all the services, a text login; the services you `enable` go here]
  #only(5)[💡 `graphical.target`: the graphical login on top; SysV called these _runlevels_ (3 and 5)]
]

// ---------------------------------------------------------------------------
// Which target: the kernel command line, or default.target
// (real output: the Fedora 44 lab VM, a server: it boots to multi-user.target)
// ---------------------------------------------------------------------------

#slide[
  == Which Target?
  systemd asks two questions, in this order

  #drawing(width: 480pt, height: 96pt)[
    // 1. the kernel command line
    #node(0pt, 0pt, 190pt, [🥾 1. the kernel command line], sub: [has `systemd.unit=...`? (typed in GRUB)], c: hw-c, h: 38pt)
    #h-arrow(192pt, 262pt, 19pt, body: [yes], color: hl)
    #node(264pt, 4pt, 120pt, [`rescue.target`], sub: [to repair the system], c: unit-c.target, h: 30pt)
    #at(392pt, 8pt, box(width: 88pt, text(size: 7pt, fill: luma(70))[or `emergency.target`, or any other target]))
    // 2. default.target
    #uncover("2-")[
      #v-arrow(95pt, 39pt, 57pt, body: [no])
      #node(0pt, 58pt, 190pt, [🔗 2. `default.target`], sub: [a link to a target: `/etc` first, then `/usr/lib`], c: sd-c, h: 38pt)
      #h-arrow(192pt, 262pt, 77pt, body: [points to], color: hl)
      #node(264pt, 62pt, 120pt, [`graphical.target`], sub: [the usual one], c: unit-c.target, h: 30pt)
    ]
  ]

  #v(0.3em)
  #uncover("3-")[
    #block({
      set text(size: 0.6em)
      reveal-terminal(start: 3, before: none, lines: (2, 2), full: false)[```terminal
      $ systemctl get-default
      multi-user.target
      ```]
    })
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 in GRUB, press #kbd("e") and add `systemd.unit=rescue.target` to the kernel line: a one-time boot, to repair]
    #only(2)[💡 otherwise, systemd starts `default.target`: a link, found like any unit file, in `/etc` first]
    #only(3)[💡 `get-default`: where the link points; the lab VM is a server, without a desktop]
    #only(4)[💡 `set-default graphical.target`: a new link in `/etc`, from the next boot; to switch now: `isolate`]
  ])
]

// ---------------------------------------------------------------------------
// 1. What to start: follow Wants=
// ---------------------------------------------------------------------------

// a small label on an arrow
#let small(x, y, body) = label(x, y, text(fill: luma(90), style: "italic", body), size: 6.5pt)
// an arrow from the right side of a box to the left side of another one
// dash: "dashed" for a unit pulled in indirectly
#let wants-arrow(x1, y1, x2, y2, color: luma(120), dash: none) = draw-arrow((x1, y1), (x2, y2), color: color, thickness: 1pt, dash: dash)

#slide[
  == What to Start
  systemd follows every `Wants=` and `Requires=`, from the default target down

  #drawing(width: 480pt, height: 166pt)[
    // the default target
    #unit(0pt, 66pt, 104pt, "graphical.target", h: 24pt, on: false)

    #uncover("2-")[
      #unit(124pt, 24pt, 112pt, "gdm.service", h: 24pt, on: false)
      #unit(124pt, 106pt, 112pt, "multi-user.target", h: 24pt, on: false)
      #wants-arrow(105pt, 78pt, 123pt, 36pt)
      #wants-arrow(105pt, 78pt, 123pt, 118pt)
      #small(160pt, 15pt)[the display manager]
    ]
    #uncover("3-")[
      #let ys = (8pt, 41pt, 74pt, 107pt, 140pt)
      #let names = ("NetworkManager.service", "sshd.service", "systemd-logind.service", "systemd-user-sessions.service", "basic.target")
      #for (y, n) in ys.zip(names) {
        unit(256pt, y, 140pt, n, h: 24pt, on: false)
        wants-arrow(237pt, 118pt, 255pt, y + 12pt)
      }
    ]
    #uncover("4-")[
      #unit(410pt, 0pt, 70pt, "dbus.service", h: 22pt, on: false)
      #unit(410pt, 30pt, 70pt, "network.target", h: 22pt, on: false)
      #wants-arrow(397pt, 20pt, 409pt, 11pt)
      #wants-arrow(397pt, 20pt, 409pt, 41pt)
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the boot starts with *one* unit: the default target, here `graphical.target`]
    #only(2)[💡 `graphical.target` wants the login screen and requires `multi-user.target`]
    #only(3)[💡 `multi-user.target` wants the services: the ones you `enable`, and some from systemd]
    #only(4)[💡 `NetworkManager` has `BindsTo=dbus.service` and `Wants=network.target`: they are added too]
    #only(5)[💡 `Wants=` and `Requires=` only say *what* to start; nothing here says *when*]
  ])

  #only(5)[#popup("🤔", [10 units to start, but in which order?], sub: [`Wants=` and `Requires=` give the *list*; the order comes from `After=` and `Before=`], width: 290pt, dx: 40pt, dy: 6pt)]
]

// the dependency tree of the default target, cut
#let deps-lines = (
  "$ systemctl list-dependencies graphical.target",
  ((none, "graphical.target"),),
  ((none, "○ ├─display-manager.service"),),
  ((none, "○ ├─udisks2.service"),),
  ((none, "● └─"), ("t", "multi-user.target")),
  ((none, "    ..."),),
  ((none, "●   ├─chronyd.service"),),
  ((none, "●   ├─crond.service"),),
  ((none, "    ..."),),
  ((none, "●   ├─"), ("nm", "NetworkManager.service")),
  ((none, "    ..."),),
  ((none, "●   ├─"), ("t", "basic.target")),
  ((none, "●   │ ├─-.mount"),),
  ((none, "    ..."),),
  ((none, "●   │ ├─"), ("t", "sockets.target")),
  ((none, "●   │ │ ├─dbus.socket"),),
  ((none, "..."),),
)

#slide[
  == The Boot Is a Tree
  the real list of what to start, on the lab VM

  #toolbox.side-by-side(columns: (3fr, 2fr), gutter: 1em)[
    #only(1)[#parts-terminal(deps-lines, size: 0.72em)]
    #only(2)[#parts-terminal(deps-lines, hl: ((("t",), ip-peach),), size: 0.72em)]
    #only("3-")[#parts-terminal(deps-lines, hl: ((("nm",), ip-blue),), size: 0.72em)]
  ][
    #set text(size: 0.82em)
    - `●` active (running or done)
    - `○` inactive: not running now (done, or not used: the VM has no desktop)
    #uncover("2-")[#block[- the targets, one inside the other]]
    #uncover("3-")[#block[- `NetworkManager` is reached through `multi-user.target`]]
  ]

  #v(0.3em)
  #only(1)[💡 `systemctl list-dependencies`: the units a unit wants, and what *they* want]
  #only(2)[💡 the same chain as the drawing: `graphical`, `multi-user`, `basic`, ...]
  #only(3)[💡 on your computer: the real list, much longer than the drawing]
]

// ---------------------------------------------------------------------------
// 2. Who waits for whom: After= and Before=
// ---------------------------------------------------------------------------

// the units in rows: a unit waits for the units of the rows above it.
// (name, column 0 = left / 1 = right, row)
#let order-units = (
  ("basic.target", 0, 0),
  ("dbus.service", 0, 1),
  ("systemd-logind.service", 1, 1),
  ("NetworkManager.service", 0, 2),
  ("network.target", 0, 3),
  ("systemd-user-sessions.service", 0, 4),
  ("sshd.service", 1, 4),
  ("gdm.service", 0, 5),
  ("multi-user.target", 1, 5),
  ("graphical.target", 0, 6),
)
#let row-h = 25pt
#let box-h = 15pt
#let col-x = (34pt, 182pt)
#let box-w = 140pt
// the top left corner of a unit
#let pos(name) = {
  let (n, c, r) = order-units.find(u => u.at(0) == name)
  (col-x.at(c), r * row-h)
}
// a unit of the order drawings in a state: "wait", "start", "on"
#let order-unit(name, st) = {
  let (x, y) = pos(name)
  if st == "wait" { unit(x, y, box-w, name, h: box-h, on: false) } else if st == "start" {
    unit(x, y, box-w, name, h: box-h, c: starting-c)
  } else { unit(x, y, box-w, name, h: box-h) }
}
// "b waits for a": an arrow from a to b; in the same column it goes
// straight down, otherwise it turns a corner so it never crosses a box
#let after(a, b, color: accent) = {
  let (xa, ya) = pos(a)
  let (xb, yb) = pos(b)
  let st = 1.1pt + color
  if xa == xb {
    draw-arrow((xa + box-w / 2, ya + box-h + 1pt), (xb + box-w / 2, yb - 1pt), color: color, thickness: 1.1pt)
  } else if xa < xb {
    // out of the right side of a, then down into the top of b
    let y = ya + box-h / 2
    wire((xa + box-w, y), (xb + box-w / 2, y), stroke: st)
    draw-arrow((xb + box-w / 2, y), (xb + box-w / 2, yb - 1pt), color: color, thickness: 1.1pt)
  } else {
    // out of the bottom of a, then left into the right side of b
    let y = yb + box-h / 2
    wire((xa + box-w / 2, ya + box-h), (xa + box-w / 2, y), stroke: st)
    draw-arrow((xa + box-w / 2, y), (xb + box-w + 1pt, y), color: color, thickness: 1.1pt)
  }
}
// the edges, in the order they are explained: (step, a, b)
#let order-edges = (
  (2, "dbus.service", "NetworkManager.service"),
  (3, "NetworkManager.service", "network.target"),
  (4, "network.target", "systemd-user-sessions.service"),
  (4, "network.target", "sshd.service"),
  (5, "systemd-user-sessions.service", "gdm.service"),
  (6, "sshd.service", "multi-user.target"),
  (6, "multi-user.target", "graphical.target"),
  (6, "gdm.service", "graphical.target"),
  (7, "basic.target", "dbus.service"),
  (7, "basic.target", "systemd-logind.service"),
)
// the time axis on the left of the drawing
#let time-axis = {
  draw-arrow((14pt, 0pt), (14pt, 6 * row-h + box-h), color: luma(140))
  at(0pt, 6 * row-h + box-h + 2pt, text(size: 7pt, fill: luma(100))[time])
}

// the card on the right of "Who Waits for Whom": where the arrows come from.
// a line of a unit file, with one word boxed (tok)
#let fline(before, word, after: "") = text(font: "DejaVu Sans Mono", size: 6.6pt)[#before#if word != "" { tok("dep", word) }#after]
// a part of a unit file: its name in a title bar, then its lines
#let fpart(name, ..lines) = block(width: 100%, radius: 3pt, stroke: 0.7pt + luma(170), clip: true, stack(
  block(width: 100%, fill: luma(225), inset: (x: 5pt, y: 3pt), text(font: "DejaVu Sans Mono", size: 6.6pt, weight: "bold", fill: luma(60), name)),
  block(width: 100%, fill: luma(248), inset: (x: 5pt, y: 5pt), { set par(leading: 0.95em); lines.pos().join(linebreak()) }),
))
// a note under the file parts
#let fnote(body) = text(size: 7.5pt, fill: luma(60), body)
#let why-card(body) = at(336pt, 0pt, box(width: 144pt, height: 172pt, radius: 5pt, fill: white, stroke: 0.8pt + luma(200), inset: 7pt, {
  text(size: 8pt, weight: "bold", fill: accent)[📄 where the arrow comes from]
  v(2pt)
  set block(spacing: 6pt)
  body
}))

#slide[
  == Who Waits for Whom
  `After=` and `Before=` put the units in an order

  #drawing(width: 480pt, height: 172pt)[
    #time-axis
    #for (n, c, r) in order-units { order-unit(n, "wait") }
    #for (step, a, b) in order-edges {
      only(str(step), after(a, b, color: hl))
      only(str(step + 1) + "-", after(a, b))
    }
    // how to read an arrow, then the lines of the unit files behind each step
    #only(1, at(336pt, 0pt, box(width: 144pt, height: 172pt, radius: 5pt, fill: white, stroke: 0.8pt + luma(200), inset: 7pt, {
      text(size: 8pt, weight: "bold", fill: accent)[🔎 how to read an arrow]
      place(top + left, dx: 0pt, dy: 24pt, box(width: 50pt, height: 16pt, radius: 3pt, fill: luma(246), stroke: (paint: luma(160), dash: "dashed"), align(center + horizon, text(size: 8pt, font: "DejaVu Sans Mono")[A])))
      place(top + left, draw-arrow((52pt, 32pt), (78pt, 32pt), color: hl, thickness: 1.2pt))
      place(top + left, dx: 80pt, dy: 24pt, box(width: 50pt, height: 16pt, radius: 3pt, fill: luma(246), stroke: (paint: luma(160), dash: "dashed"), align(center + horizon, text(size: 8pt, font: "DejaVu Sans Mono")[B])))
      place(top + left, dy: 50pt, box(width: 130pt, text(size: 8pt)[*B waits for A*: B starts only after A is started \ #v(4pt) each arrow comes from one line of a unit file: we follow them one by one]))
    })))
    #only(2, why-card[
      #fpart("NetworkManager.service", fline("After=... ", "dbus.service"))
      #fnote[NetworkManager waits for `dbus`]
    ])
    #only(3, why-card[
      #fpart("NetworkManager.service", fline("After=... dbus.service", ""), fline("Before=", "network.target"))
      #fnote[`Before=`: the *other* unit waits; the line is in the file of the first one]
    ])
    #only(4, why-card[
      #fpart("sshd.service", fline("After=", "network.target", after: " ..."))
      #fpart("systemd-user-sessions.service", fline("After=... ", "network.target", after: " ..."))
      #fnote[both wait for the network]
    ])
    #only(5, why-card[
      #fpart("gdm.service", fline("After=... \\", ""), fline("", "systemd-user-sessions.service"))
      #fnote[the login screen waits until users may log in]
    ])
    #only(6, why-card[
      #fpart("graphical.target", fline("After=", "multi-user.target", after: " \\"), fline("... ", "display-manager.service"))
      #fnote[`display-manager.service` is another name of `gdm.service`. And `multi-user.target` waits for `sshd`: systemd adds an `After=` to a target for each unit it wants]
    ])
    #only(7, why-card[
      #fpart("almost every .service", fline("After=", "basic.target"))
      #fnote[nobody writes this line: systemd adds it to almost every service, the _default dependencies_]
    ])
    #only(8, why-card[
      #fnote[*the rows*: a unit is one row below the last unit it waits for]
      #fnote[*the same row*, no arrow between them: they start *at the same time*]
    ])
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the same units, without an order yet: arrows will say who waits for whom]
    #only(2)[💡 `NetworkManager.service` has `After=dbus.service`: it waits for `dbus`]
    #only(3)[💡 it also has `Before=network.target`: the target waits for it]
    #only(4)[💡 `sshd` and `systemd-user-sessions` have `After=network.target`]
    #only(5)[💡 the login screen waits until the users may log in]
    #only(6)[💡 a target waits for the units it wants: it is reached when they are started]
    #only(7)[💡 almost every service waits for `basic.target` (not the early ones, like `systemd-journald`)]
    #only(8)[💡 now every unit has its *row*: it starts when the units it waits for are started]
  ])
]

// ---------------------------------------------------------------------------
// 3. Start! The boot, row by row
// ---------------------------------------------------------------------------

// the state of every unit at each step: (step, names that are starting,
// names that are started); every other unit waits
#let boot-steps = (
  ((), ()),
  (("basic.target",), ()),
  (("dbus.service", "systemd-logind.service"), ("basic.target",)),
  (("NetworkManager.service",), ("basic.target", "dbus.service", "systemd-logind.service")),
  (("network.target",), ("basic.target", "dbus.service", "systemd-logind.service", "NetworkManager.service")),
  (("systemd-user-sessions.service", "sshd.service"), ("basic.target", "dbus.service", "systemd-logind.service", "NetworkManager.service", "network.target")),
  (("gdm.service", "multi-user.target"), ("basic.target", "dbus.service", "systemd-logind.service", "NetworkManager.service", "network.target", "systemd-user-sessions.service", "sshd.service")),
  (("graphical.target",), ("basic.target", "dbus.service", "systemd-logind.service", "NetworkManager.service", "network.target", "systemd-user-sessions.service", "sshd.service", "gdm.service", "multi-user.target")),
  ((), order-units.map(u => u.at(0))),
)

#slide[
  == Start!
  every unit starts as soon as the units it waits for are started

  #drawing(width: 480pt, height: 172pt)[
    #time-axis
    #for (step, a, b) in order-edges { after(a, b, color: luma(185)) }
    #for (i, (starting, started)) in boot-steps.enumerate() {
      only(str(i + 1), for (n, c, r) in order-units {
        order-unit(n, if n in started { "on" } else if n in starting { "start" } else { "wait" })
      })
    }
    // the legend
    #at(430pt, 0pt, box(width: 50pt, text(size: 6.5pt)[
      #box(width: 8pt, height: 8pt, radius: 1pt, stroke: (paint: luma(160), dash: "dashed")) waits \
      #box(width: 8pt, height: 8pt, radius: 1pt, fill: starting-c.fill, stroke: starting-c.stroke) starts \
      #box(width: 8pt, height: 8pt, radius: 1pt, fill: unit-c.service.fill, stroke: unit-c.service.stroke) started
    ]))
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 everything waits; the units before `basic.target` (disks, sockets, logs) are left out]
    #only(2)[💡 `basic.target` is reached: the services may start]
    #only(3)[💡 `dbus` and `systemd-logind` wait only for `basic.target`: they start *at the same time*]
    #only(4)[💡 `dbus` is ready: `NetworkManager` starts]
    #only(5)[💡 `NetworkManager` is ready: `network.target` is reached]
    #only(6)[💡 two services were waiting for `network.target`: they start together]
    #only(7)[💡 the login screen starts, `multi-user.target` is reached]
    #only(8)[💡 the default target is reached: the boot is done]
  ])

  #only(9)[#popup("🧮", [nobody wrote this order], sub: [systemd computed it from `Wants=`, `Requires=` (*what* to start) and `After=`, `Before=` (*when*)], width: 235pt, dx: 124pt, dy: 68pt)]
]
