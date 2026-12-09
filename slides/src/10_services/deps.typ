#import "/src/slides.typ": *
#import "common.typ": *

// The dependency keys of a unit file, one slide each. Every key is played
// on two example units, A and B, in three small panels: start A, B cannot
// start, B stops. The names (web, db, cache) are only examples.

#slide[
  = Dependencies #text(size: 10pt, weight: "regular")[\ _`Wants=`, `Requires=`, `After=`, and the others_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3.6 - _systemd Dependencies_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

#slide[
  == What and When
  two different questions, two kinds of keys

  #toolbox.side-by-side(columns: (1fr, 1fr), gutter: 1.5em)[
    #align(center, text(weight: "bold")[🔗 *what* must run too])
    #drawing(width: 220pt, height: 90pt)[
      #node(0pt, 30pt, 90pt, [`A.service`], c: svc-c, h: 28pt)
      #node(130pt, 30pt, 90pt, [`B.service`], c: svc-c, h: 28pt)
      #h-arrow(92pt, 128pt, 44pt, body: [`Wants=B`])
      #label(110pt, 76pt, text(fill: luma(70))[starting A starts B too], size: 8pt)
    ]
    #set text(size: 0.8em)
    - `Wants=`: start B too, A runs even if B fails
    - `Requires=`: A cannot run without B
  ][
    #uncover("2-")[
      #align(center, text(weight: "bold")[⏳ *when*: the order])
      #drawing(width: 220pt, height: 90pt)[
        #node(0pt, 30pt, 90pt, [`dbus.service`], c: file-c, h: 28pt)
        #node(130pt, 30pt, 90pt, [`NetworkManager`], c: svc-c, h: 28pt)
        #h-arrow(92pt, 128pt, 44pt, body: [first])
        #label(110pt, 76pt, text(fill: luma(70))[`After=dbus.service`], size: 8pt)
      ]
      #set text(size: 0.8em)
      - `After=B`: wait until B has started
      - `Before=B`: B waits for this one
    ]
  ]

  #v(0.3em)
  #only(1)[💡 `Wants=` says *what* starts, not in which order: both may start at the same time]
  #only(2)[💡 they are independent: usually a unit has both, `Wants=X` *and* `After=X`; now each key, one by one]
]

// ---------------------------------------------------------------------------
// The panels: what happens to A and B
// ---------------------------------------------------------------------------

#let failed-c = (fill: rgb("ffebee"), stroke: bad-color)
#let panel-w = 150pt

// a unit of a panel in a state: "on", "off", "fail"
#let p-unit(x, y, name, st) = {
  if st == "on" { unit(x, y, 130pt, name, h: 28pt, state: "active (running)") }
  else if st == "fail" { unit(x, y, 130pt, name, h: 28pt, state: "failed", c: failed-c) }
  else { unit(x, y, 130pt, name, h: 28pt, on: false, state: "inactive (dead)") }
}

// a panel at x: one card with what happens (emoji, text) in a header band,
// the unit A and the unit B in their states after it, the key on the arrow
// between them, and the result (good: green, otherwise red)
#let panel(x, e, event, a, a-st, b, b-st, key, result, good: true) = {
  at(x, 0pt, box(width: panel-w, height: 150pt, radius: 6pt, fill: luma(251), stroke: 0.8pt + luma(210)))
  at(x, 0pt, box(width: panel-w, height: 24pt, radius: (top: 6pt), fill: luma(236), align(center + horizon, text(size: 8pt, weight: "bold")[#e #event])))
  p-unit(x + 10pt, 34pt, a, a-st)
  draw-arrow((x + 75pt, 63pt), (x + 75pt, 93pt), color: accent, thickness: 1.2pt)
  pin(x + 75pt, 78pt, box(fill: white, stroke: 0.6pt + accent, radius: 2pt, inset: (x: 3pt, y: 2pt), text(size: 7pt, fill: accent, weight: "bold", key)))
  p-unit(x + 10pt, 94pt, b, b-st)
  at(x, 131pt, box(width: panel-w, align(center, text(size: 8.5pt, weight: "bold", fill: if good { ok-color } else { bad-color })[#if good [✅] else [⛔] #result])))
}

// the example from a real unit file, under the panels
#let real(body) = text(size: 8pt, fill: luma(70))[📄 a real one: #body]

// ---------------------------------------------------------------------------
// Wants=
// ---------------------------------------------------------------------------

#slide[
  == `Wants=`: Start It Too
  a wish: start B too, but A runs without it

  #drawing(width: 480pt, height: 150pt)[
    #panel(0pt, "🚀", [`systemctl start web`], "web.service", "on", "cache.service", "on", raw("Wants="), [cache starts too])
    #uncover("2-")[#panel(165pt, "💥", [cache cannot start], "web.service", "on", "cache.service", "fail", raw("Wants="), [web starts anyway])]
    #uncover("3-")[#panel(330pt, "⏹️", [`systemctl stop cache`], "web.service", "on", "cache.service", "off", raw("Wants="), [web keeps running])]
  ]
  #align(right, real[`NetworkManager.service` has `Wants=network.target`])

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `web.service` has `Wants=cache.service`: starting web starts cache too]
    #only(2)[💡 a cache is nice to have: without it, the site is slower, but it works]
    #only(3)[💡 what happens to B never stops A: the most used dependency, when in doubt use `Wants=`]
  ])
]

// ---------------------------------------------------------------------------
// Requires=
// ---------------------------------------------------------------------------

#slide[
  == `Requires=`: a Must
  A cannot run without B

  #drawing(width: 480pt, height: 150pt)[
    #panel(0pt, "🚀", [`systemctl start web`], "web.service", "on", "db.service", "on", raw("Requires="), [db starts too])
    #uncover("2-")[#panel(165pt, "💥", [db cannot start], "web.service", "off", "db.service", "fail", raw("Requires="), [web does not start], good: false)]
    #uncover("3-")[#panel(330pt, "⏹️", [`systemctl stop db`], "web.service", "off", "db.service", "off", raw("Requires="), [web is stopped too], good: false)]
  ]
  #align(right, real[`dbus.service` has `Requires=dbus.socket`])

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `web.service` has `Requires=db.service` (and `After=db.service`): a site needs its database]
    #only(2)[💡 db did not start: web is not started either (when web also has `After=db.service`)]
    #only(3)[💡 db is stopped (or restarted): web too; use it only if A really cannot work without B]
  ])
]

// ---------------------------------------------------------------------------
// BindsTo=
// ---------------------------------------------------------------------------

#slide[
  == `BindsTo=`: Together
  like `Requires=`, and A stops whenever B stops, for any reason

  #drawing(width: 480pt, height: 150pt)[
    #panel(0pt, "🚀", [`systemctl start web`], "web.service", "on", "db.service", "on", raw("BindsTo="), [db starts too])
    #uncover("2-")[#panel(165pt, "💀", [db crashes], "web.service", "off", "db.service", "fail", raw("BindsTo="), [web is stopped too], good: false)]
    #uncover("3-")[#panel(330pt, "🔌", [the stick is pulled out], "run-media-alice-STICK.mount", "off", "dev-sdb1.device", "off", raw("BindsTo="), [the mount stops too], good: false)]
  ]
  #align(right, real[`NetworkManager.service` has `BindsTo=dbus.service`; a USB stick's mount, its `.device`])

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `BindsTo=` also starts B, like `Requires=`]
    #only(2)[💡 `Requires=` keeps web running when db crashes; `BindsTo=` stops it]
    #only(3)[💡 made for devices: when the device is gone, everything bound to it stops]
  ])
]

// ---------------------------------------------------------------------------
// Conflicts=
// ---------------------------------------------------------------------------

#slide[
  == `Conflicts=`: Never Together
  starting one stops the other

  #drawing(width: 480pt, height: 150pt)[
    #panel(0pt, "🚀", [`systemctl start firewalld`], "firewalld.service", "on", "iptables.service", "off", raw("Conflicts="), [iptables is stopped], good: false)
    #uncover("2-")[#panel(165pt, "🚀", [`systemctl start iptables`], "firewalld.service", "off", "iptables.service", "on", raw("Conflicts="), [firewalld is stopped], good: false)]
    #uncover("3-")[
      // why: both programs write the same rules in the kernel
      #at(330pt, 0pt, box(width: panel-w, height: 150pt, radius: 6pt, fill: luma(251), stroke: 0.8pt + luma(210)))
      #at(330pt, 0pt, box(width: panel-w, height: 24pt, radius: (top: 6pt), fill: luma(236), align(center + horizon, text(size: 8pt, weight: "bold")[❓ why?])))
      #node(337pt, 34pt, 66pt, [`firewalld`], c: svc-c, h: 26pt, size: 8pt)
      #node(407pt, 34pt, 66pt, [`iptables`], c: svc-c, h: 26pt, size: 8pt)
      #draw-arrow((370pt, 61pt), (390pt, 92pt), color: hl, thickness: 1.2pt)
      #draw-arrow((440pt, 61pt), (420pt, 92pt), color: hl, thickness: 1.2pt)
      #pin(405pt, 77pt, text(size: 7pt, fill: hl, style: "italic")[write])
      #node(340pt, 94pt, 130pt, [🔥 the firewall rules], sub: [one set, in the kernel], c: hw-c, h: 30pt, size: 8pt)
      #at(330pt, 131pt, box(width: panel-w, align(center, text(size: 8.5pt, weight: "bold", fill: bad-color)[⛔ they undo each other])))
    ]
  ]
  #align(right, real[on Fedora, `firewalld.service` has `Conflicts=iptables.service`])

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `firewalld.service` has `Conflicts=iptables.service`: two programs for the same firewall]
    #only(2)[💡 starting iptables stops firewalld: a conflict goes both ways]
    #only(3)[💡 both change the same rules, each one would delete what the other wrote: only one may run]
  ])
]

// ---------------------------------------------------------------------------
// Wants= without After=
// ---------------------------------------------------------------------------

// the timelines: time t (in seconds) at x; a bar from t0 to t1 on the row y
#let tx(t) = 138pt + t * 64pt
#let tbar(t0, t1, y, body, c, dash: none) = at(tx(t0), y, box(
  width: tx(t1) - tx(t0) - 2pt,
  height: 18pt,
  radius: 3pt,
  fill: c.fill,
  stroke: (paint: c.stroke, thickness: 0.8pt, dash: dash),
  align(center + horizon, text(size: 7pt, font: "DejaVu Sans Mono", body)),
))
// the keys of web, on the left of a row
#let keys-card(y, body) = at(0pt, y, box(
  width: 124pt,
  height: 54pt,
  radius: 4pt,
  fill: luma(245),
  stroke: 0.6pt + luma(200),
  inset: 6pt,
  stack(spacing: 4pt, text(size: 7pt, weight: "bold", fill: luma(80))[web.service], text(size: 7.5pt, body)),
))
// web tries to talk to db, at the time t: an arrow from the top of the web
// bar (at y) up to the db bar above it, and what happened, next to it
#let connect(t, y, ok, body) = {
  let c = if ok { ok-color } else { bad-color }
  draw-arrow((tx(t), y - 1pt), (tx(t), y - 15pt), color: c, thickness: 1.4pt)
  at(tx(t) + 5pt, y - 13pt, text(size: 7.5pt, fill: c, weight: "bold", body))
}
#let ready-t = 2.5
#let waiting-c = (fill: luma(246), stroke: luma(160))

#slide[
  == Wants Without After
  `Wants=` starts both at once; `After=` makes web wait until db is *ready*

  #drawing(width: 480pt, height: 156pt)[
    // when db is ready, on both rows
    #place(top + left, line(start: (tx(ready-t), 0pt), end: (tx(ready-t), 140pt), stroke: (paint: ok-color, thickness: 0.8pt, dash: "dashed")))
    #label(tx(ready-t), 148pt, text(fill: ok-color, weight: "bold")[db is ready], size: 7pt)
    // the time axis
    #draw-arrow((tx(0), 140pt), (478pt, 140pt), color: luma(130))
    #label(tx(0), 148pt, text(fill: luma(90))[boot], size: 7pt)
    #label(465pt, 148pt, text(fill: luma(90))[time], size: 7pt)

    // only Wants=
    #keys-card(2pt, raw(lang: "ini", "[Unit]\nWants=db.service"))
    #tbar(0, ready-t, 2pt, "db.service: starting", starting-c)
    #tbar(ready-t, 5, 2pt, "db: running", unit-c.service)
    #tbar(0, 1, 36pt, "web: starting", starting-c)
    #uncover("2-")[
      #tbar(1, 2.2, 36pt, "web: running", unit-c.service)
      #connect(1.1, 36pt, false)[✗ db not ready]
    ]

    // Wants= and After=
    #uncover("3-")[
      #keys-card(72pt, raw(lang: "ini", "[Unit]\nWants=db.service\nAfter=db.service"))
      #tbar(0, ready-t, 72pt, "db.service: starting", starting-c)
      #tbar(ready-t, 5, 72pt, "db: running", unit-c.service)
      #tbar(0, ready-t, 106pt, "web: waiting", waiting-c, dash: "dashed")
      #tbar(ready-t, 3.6, 106pt, "web: starting", starting-c)
    ]
    #uncover("4-")[
      #tbar(3.6, 5, 106pt, "web: running", unit-c.service)
      #connect(3.75, 106pt, true)[✓ connected]
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 web only *wants* db: systemd starts both *at the same time*]
    #only(2)[💡 web is up before db is ready: its first connection fails]
    #only(3)[💡 with `After=db.service`, web *waits* until db is ready, then starts]
    #only(4)[💡 `Wants=` says *what*, `After=` says *when*: this is why units usually have both]
  ])
]

// ---------------------------------------------------------------------------
// Summary
// ---------------------------------------------------------------------------

// a cell of the summary: an emoji and a short text
#let cell(e, body, c: luma(248)) = box(width: 100%, height: 27pt, fill: c, radius: 4pt, inset: (x: 5pt), align(left + horizon, text(size: 8pt)[#e #h(1pt) #body]))

#slide[
  == At a Glance
  A has the key for B: what happens to the other one

  #let ok = rgb("e8f5e9")
  #let bad = rgb("ffebee")
  #let same = luma(248)
  #let head(body) = align(center + bottom, text(size: 8pt, weight: "bold", body))
  // each row: the key, then the cells of the columns below; the first three
  // columns come row by row, the last two (A stops, A fails) on the last step
  #let rows = (
    ("Wants=", ("✅", [B starts too], ok), ("✅", [A starts anyway], ok), ("✅", [A keeps running], ok), ("➖", [B keeps running], same), ("➖", [B keeps running], same)),
    ("Requires=", ("✅", [B starts too], ok), ("⛔", [A does not start¹], bad), ("⛔", [stopped by hand: A stops], bad), ("➖", [B keeps running], same), ("➖", [B keeps running], same)),
    ("BindsTo=", ("✅", [B starts too], ok), ("⛔", [A does not start¹], bad), ("⛔", [for any reason: A stops], bad), ("➖", [B keeps running], same), ("➖", [B keeps running], same)),
    ("Conflicts=", ("⛔", [B is stopped], bad), ("—", [nothing], same), ("—", [nothing], same), ("—", [B stays stopped], same), ("—", [B stays stopped], same)),
    ("After=", ("⏳", [A waits for B; starts nothing], same), ("—", [A starts after B gives up], same), ("—", [nothing], same), ("—", [nothing], same), ("—", [nothing], same)),
  )
  #grid(
    columns: (66pt, 1fr, 1fr, 1fr, 1fr, 1fr),
    column-gutter: 4pt,
    row-gutter: 4pt,
    [],
    head[🚀 start A],
    head[💥 B cannot start],
    head[⏹️ B stops],
    uncover("6-", head[⏹️ A stops]),
    uncover("6-", head[💥 A fails]),
    ..rows.enumerate().map(((i, (key, ..cells))) => (
      uncover(str(i + 1) + "-", box(height: 27pt, align(horizon, text(size: 9pt, weight: "bold", raw(key))))),
      ..cells.enumerate().map(((j, (e, t, c))) => uncover(if j < 3 { str(i + 1) + "-" } else { "6-" }, cell(e, t, c: c))),
    )).flatten(),
  )
  #v(3pt)
  #grid(
    columns: (1fr, auto),
    uncover("6-", text(size: 8pt)[💡 A stops or fails: B is not touched (only `Conflicts=` works both ways); to react when A fails: `OnFailure=`]),
    text(size: 7.5pt, fill: luma(90))[¹ when A also has `After=` B],
  )
]
