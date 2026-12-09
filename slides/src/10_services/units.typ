#import "/src/slides.typ": *
#import "common.typ": *

// The types of units, one slide each: what the unit is, and what activates
// it.

#slide[
  = Units #text(size: 10pt, weight: "regular")[\ _what systemd takes care of, and what starts it_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3.1 - _Units and Unit Types_
      - Section 6.3.7 - _systemd On-Demand and Resource-Parallelized Startup_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// Overview
// ---------------------------------------------------------------------------

// the types of units: (type, what it is)
#let unit-types = (
  ("service", [a program]),
  ("socket", [a port or a socket file]),
  ("target", [a group, a goal]),
  ("timer", [a time]),
  ("mount", [a folder with a disk]),
  ("device", [a device of the kernel]),
)

// a part of a unit name, with a word below it
#let name-part(body, c, word) = stack(
  spacing: 5pt,
  box(fill: c.fill, stroke: 1pt + c.stroke, radius: 3pt, inset: (x: 6pt, y: 5pt), text(size: 14pt, font: "DejaVu Sans Mono", weight: "bold", body)),
  align(center, text(size: 8pt, fill: luma(70), word)),
)

#slide[
  == Units
  everything systemd takes care of is a _unit_

  #drawing(width: 480pt, height: 172pt)[
    // the name of a unit
    #at(0pt, 0pt, box(width: 480pt, align(center, grid(
      columns: 2,
      column-gutter: 2pt,
      name-part("NetworkManager", (fill: luma(240), stroke: luma(170)), [the name]),
      name-part(".service", unit-c.service, [the type]),
    ))))

    // the types
    #uncover("2-")[
      #for (i, (t, what)) in unit-types.enumerate() {
        let c = unit-c.at(t)
        at(i * 81pt, 56pt, box(
          width: 74pt,
          height: 58pt,
          radius: 5pt,
          fill: c.fill.lighten(40%),
          stroke: 1pt + c.stroke,
          align(center + horizon, stack(
            spacing: 4pt,
            icon(unit-emoji.at(t), size: 13pt),
            text(size: 8.5pt, font: "DejaVu Sans Mono", weight: "bold", "." + t),
            text(size: 7pt, what),
          )),
        ))
      }
    ]

    // inactive and active
    #uncover("3-")[
      #unit(60pt, 132pt, 110pt, "crond.service", on: false, state: "inactive (dead)")
      #h-arrow(174pt, 304pt, 147pt, body: [*activated*: at boot, by you, by an event], color: hl)
      #unit(308pt, 132pt, 110pt, "crond.service", state: "active (running)")
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the name of a unit ends with its *type*]
    #only(2)[💡 six types you will meet; each one is described by a *unit file*]
    #only(3)[💡 a unit is *inactive* or *active*; something has to *activate* it]
  ])
]

// ---------------------------------------------------------------------------
// .service
// ---------------------------------------------------------------------------

#slide[
  == `.service`: a Program
  active while its process runs

  #drawing(width: 480pt, height: 160pt)[
    #uncover("2-")[
      #trigger(0pt, 0pt, 160pt, "🎯", [at boot: a target wants it], sub: raw("WantedBy=multi-user.target"))
      #trigger(0pt, 45pt, 160pt, "🧑", [you ask for it], sub: cmd("systemctl start crond"))
      #trigger(0pt, 90pt, 160pt, "🔗", [another unit needs it], sub: [a socket, a timer, `Wants=`])
      #for y in (15pt, 60pt, 105pt) { draw-arrow((162pt, y), (198pt, 60pt), color: luma(110)) }
    ]

    #only("-2")[#unit(200pt, 45pt, 120pt, "crond.service", on: false, state: "inactive (dead)")]
    #only("3-")[
      #unit(200pt, 45pt, 120pt, "crond.service", state: "active (running)")
      #h-arrow(322pt, 358pt, 60pt, body: [fork + exec])
      #node(360pt, 45pt, 120pt, [⚙️ `crond`], sub: [the process], c: user-c, h: 30pt)
    ]
    #only("-1")[#label(260pt, 88pt, text(fill: luma(90))[only a file on the disk], size: 8pt)]

    #uncover("4-")[
      #at(200pt, 104pt, box(width: 280pt, text(size: 8pt)[
        #block(below: 6pt)[🛑 the process ends: `inactive (dead)`, or `failed` if it crashed]
        #block[⏱️ but *when* has it started? `Type=`, next]
      ]))
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `crond`, the service that runs commands at given times: the most common type of unit]
    #only(2)[💡 a service is activated at boot, by you, or by another unit]
    #only(3)[💡 activated: systemd forks and execs the program of `ExecStart=`]
    #only(4)[💡 the state of the unit follows its process]
  ])
]

// ---------------------------------------------------------------------------
// Type= of a service: when is it started?
// ---------------------------------------------------------------------------

// the timeline: the time t at x, a bar from t0 to t1 in the row r
#let ty-x(t) = 142pt + t * 60pt
#let ty-y(r) = r * 40pt
#let ty-bar(t0, t1, r, body, c) = at(ty-x(t0), ty-y(r) + 10pt, box(
  width: ty-x(t1) - ty-x(t0) - 1pt,
  height: 16pt,
  radius: 3pt,
  fill: c.fill,
  stroke: 0.8pt + c.stroke,
  align(center + horizon, text(size: 6.5pt, font: "DejaVu Sans Mono", body)),
))
// the moment systemd considers the service started, and why
#let ty-ready(t, r, why) = {
  place(top + left, line(start: (ty-x(t), ty-y(r) + 4pt), end: (ty-x(t), ty-y(r) + 32pt), stroke: 1.6pt + ok-color))
  at(ty-x(t) + 4pt, ty-y(r) - 1pt, text(size: 7pt, fill: ok-color, weight: "bold")[✅ #why])
}
// the row label: the type and an example
#let ty-label(r, type, example) = at(0pt, ty-y(r) + 2pt, box(
  width: 132pt,
  height: 32pt,
  radius: 4pt,
  fill: luma(245),
  stroke: 0.6pt + luma(205),
  inset: (x: 6pt),
  align(left + horizon, stack(spacing: 4pt, text(size: 8pt, weight: "bold", raw("Type=" + type)), text(size: 7pt, fill: luma(70), example))),
))
#let ty-row(r, type, example, bars, ready, why) = {
  ty-label(r, type, example)
  for (t0, t1, body, c) in bars { ty-bar(t0, t1, r, body, c) }
  ty-ready(ready, r, why)
}

#slide[
  == When Has a Service Started?
  `Type=` tells systemd when the service has *started*: the units after it may go

  #drawing(width: 480pt, height: 172pt)[
    // fork + exec, at the same moment for every type
    #place(top + left, line(start: (ty-x(0), 0pt), end: (ty-x(0), 160pt), stroke: (paint: luma(150), thickness: 0.8pt, dash: "dotted")))
    #draw-arrow((ty-x(0), 160pt), (478pt, 160pt), color: luma(130))
    #label(ty-x(0), 167pt, text(fill: luma(80))[fork + exec], size: 6.5pt)
    #label(462pt, 167pt, text(fill: luma(80))[time], size: 6.5pt)

    #ty-row(0, "simple", [the default], ((0, 5.5, "active (running)", svc-c),), 0, [started at once])
    #uncover("2-")[#ty-row(1, "oneshot", [a job to do once], ((0, 2.2, "activating (start)", starting-c),), 2.2, [started when it *exits*])]
    #uncover("3-")[#ty-row(2, "dbus", [NetworkManager], ((0, 1.6, "activating (start)", starting-c), (1.6, 5.5, "active (running)", svc-c)), 1.6, [started when it takes its bus name])]
    #uncover("4-")[#ty-row(3, "notify", [`systemd-journald`], ((0, 2.8, "activating (start)", starting-c), (2.8, 5.5, "active (running)", svc-c)), 2.8, [started when it says "ready"])]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the ✅: systemd considers it *started*; before, `systemctl status` says `activating (start)`]
    #only(2)[💡 `oneshot`: a job that ends; then it is `inactive`, or `active (exited)` with `RemainAfterExit=yes`]
    #only(3)[💡 `dbus`: systemd watches the bus until the name of `BusName=` appears]
    #only(4)[💡 the units with `After=` this one wait for its ✅; other types: `exec`, `forking`, `idle`]
  ])
]

// ---------------------------------------------------------------------------
// .socket
// ---------------------------------------------------------------------------

#slide[
  == `.socket`: on Demand
  start the service at the first connection

  #drawing(width: 480pt, height: 150pt)[
    // the socket, opened by systemd at boot
    #label(230pt, 30pt, text(fill: luma(70))[📮 `/run/cups/cups.sock`], size: 8pt)
    #unit(170pt, 45pt, 120pt, "cups.socket", h: 40pt, state: "active (listening)")

    #only("-2")[#unit(360pt, 45pt, 120pt, "cups.service", on: false, h: 40pt, state: "inactive (dead)")]
    #only("3-")[#unit(360pt, 45pt, 120pt, "cups.service", h: 40pt, state: "active (running)")]

    #uncover("2-")[
      #node(0pt, 45pt, 110pt, [🧑 a program], sub: [you press _Print_], c: user-c, h: 40pt)
      #h-arrow(112pt, 168pt, 65pt, body: [connects], color: hl)
    ]
    #uncover("3-")[
      #h-arrow(292pt, 358pt, 58pt, body: [starts], color: hl)
    ]
    #uncover("4-")[
      #h-arrow(292pt, 358pt, 76pt, color: hl)
      #label(325pt, 96pt, text(fill: hl, style: "italic")[hands over the socket], size: 7pt)
      // the answer, under the drawing
      #wire((420pt, 87pt), (420pt, 125pt), stroke: 1.2pt + ok-color)
      #wire((420pt, 125pt), (55pt, 125pt), stroke: 1.2pt + ok-color)
      #draw-arrow((55pt, 125pt), (55pt, 87pt), color: ok-color)
      #label(237pt, 133pt, text(fill: ok-color, style: "italic")[the page is printed], size: 7.5pt)
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 at boot, systemd opens the socket *itself*: the service does not have to run yet]
    #only(2)[💡 a program connects to the socket, the door of the printing service]
    #only(3)[💡 the first connection *activates* the service with the same name: `cups.socket` starts `cups.service`]
    #only(4)[💡 the service gets the socket from systemd, accepts the connection and answers; next time it already runs]
  ])
]

// ---------------------------------------------------------------------------
// .target
// ---------------------------------------------------------------------------

#slide[
  == `.target`: a Group
  no program: a group of units, and a milestone of the boot

  #drawing(width: 480pt, height: 158pt)[
    // a group
    #trigger(0pt, 0pt, 230pt, "🎯", [at boot: `graphical.target` requires it], h: 24pt)
    #v-arrow(115pt, 25pt, 33pt)
    #only("1")[#unit(55pt, 34pt, 120pt, "multi-user.target", on: false, h: 26pt)]
    #only("2-")[#unit(55pt, 34pt, 120pt, "multi-user.target", h: 26pt)]
    #area(0pt, 66pt, 230pt, 90pt, [wants])
    #let group = (("crond.service", 8pt, 80pt), ("sshd.service", 118pt, 80pt), ("NetworkManager.service", 8pt, 118pt), ("chronyd.service", 118pt, 118pt))
    #for (n, x, y) in group {
      only("1", unit(x, y, 104pt, n, on: false, h: 28pt))
      only("2-", unit(x, y, 104pt, n, h: 28pt))
    }

    // a milestone
    #uncover("3-")[
      #draw-arrow((262pt, 146pt), (478pt, 146pt), color: luma(120))
      #label(462pt, 154pt, text(fill: luma(90))[time], size: 7pt)
      #place(top + left, line(start: (370pt, 30pt), end: (370pt, 146pt), stroke: (paint: unit-c.target.stroke, thickness: 1.2pt, dash: "dashed")))
      #unit(315pt, 4pt, 110pt, "network.target", h: 24pt)
      #unit(262pt, 52pt, 104pt, "NetworkManager.service", h: 24pt)
      #label(314pt, 86pt, text(fill: luma(70))[`Before=network.target`], size: 7pt)
      #unit(374pt, 100pt, 104pt, "sshd.service", h: 24pt)
      #label(426pt, 134pt, text(fill: luma(70))[`After=network.target`], size: 7pt)
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a target has *no program*: its unit file only says what it wants and when]
    #only(2)[💡 activating a target activates *everything it wants*; it is active once they are started]
    #only(3)[💡 a target is also a *milestone*: units start before or after it, without naming each other]
  ])
]

// ---------------------------------------------------------------------------
// .timer
// ---------------------------------------------------------------------------

// the weeks of the timeline: the x of each Monday
#let mondays = (30pt, 170pt, 310pt, 450pt)

#slide[
  == `.timer`: at Given Times
  start a service at given times, like `cron`

  #drawing(width: 480pt, height: 160pt)[
    #unit(0pt, 10pt, 130pt, "fstrim.timer", h: 40pt, state: "active (waiting)")
    #h-arrow(132pt, 198pt, 30pt, body: [every week, starts])
    #unit(200pt, 10pt, 130pt, "fstrim.service", on: false, h: 40pt, state: "inactive (dead)")

    // a timeline of the weeks
    #uncover("2-")[
      #draw-arrow((0pt, 146pt), (478pt, 146pt), color: luma(120))
      #place(top + left, dx: 0pt, dy: 96pt, box(width: 478pt, height: 12pt, radius: 3pt, fill: unit-c.timer.fill, stroke: 0.8pt + unit-c.timer.stroke, align(left + horizon, pad(left: 4pt, text(size: 6.5pt, font: "DejaVu Sans Mono")[fstrim.timer: waiting]))))
      #for x in mondays {
        place(top + left, dx: x - 6pt, dy: 116pt, box(width: 12pt, height: 26pt, radius: 2pt, fill: unit-c.service.fill, stroke: 0.8pt + unit-c.service.stroke))
        label(x, 155pt, text(fill: luma(80))[Mon 00:00], size: 6.5pt)
      }
      #at(40pt, 124pt, text(size: 6.5pt, fill: luma(70))[`fstrim.service` runs, then stops])
    ]

    // the keys of a timer
    #uncover("3-")[
      #at(350pt, 0pt, box(width: 130pt, height: 84pt, radius: 4pt, fill: luma(248), stroke: 0.8pt + luma(185), inset: 6pt, text(size: 7pt)[
        *the keys of a timer* \
        #v(1pt)
        `OnCalendar=weekly` \ #h(6pt) a date and a time \
        `OnBootSec=15min` \ #h(6pt) some time after the boot \
        `Persistent=true` \ #h(6pt) missed? run it at the next boot
      ]))
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the timer is activated at boot (by `timers.target`), then it *waits*; the service is inactive]
    #only(2)[💡 at the time, the timer activates the service with the same name; the service does its job and stops]
    #only(3)[💡 `systemctl list-timers`: every timer, when it ran and when it runs next]
  ])
]

// ---------------------------------------------------------------------------
// .device and .mount
// ---------------------------------------------------------------------------

#slide[
  == `.device` and `.mount`
  a USB stick: the kernel finds a disk, a folder shows its files

  #drawing(width: 480pt, height: 162pt)[
    #pin(18pt, 30pt, icon("💾", size: 22pt))
    #label(18pt, 56pt, text(fill: luma(70))[plugged in], size: 7pt)
    #h-arrow(38pt, 68pt, 30pt)
    #node(70pt, 12pt, 76pt, [kernel], sub: [a new disk: `sdb1`], c: hw-c, h: 36pt)
    #h-arrow(148pt, 186pt, 30pt, body: [udev])
    #unit(188pt, 12pt, 120pt, "dev-sdb1.device", h: 36pt, state: "active (plugged)")

    #uncover("2-")[
      #h-arrow(310pt, 330pt, 30pt)
      #unit(332pt, 12pt, 148pt, "run-media-alice-STICK.mount", h: 36pt, state: "active (mounted)")
      #at(332pt, 62pt, box(width: 148pt, text(size: 7pt, raw(block: true, "/\n└── run/media/alice/\n    └── STICK/"))))
      #label(406pt, 112pt, text(fill: luma(70))[the files of the stick are here], size: 7pt)
    ]

    #uncover("3-")[
      #at(0pt, 80pt, box(width: 310pt, text(size: 8pt)[
        *the name is the path*, with `-` instead of `/`: \
        #h(8pt) `/run/media/alice/STICK` #arrow `run-media-alice-STICK.mount` \
        #h(8pt) `/dev/sdb1` #arrow `dev-sdb1.device` \
        #h(8pt) `/` #arrow `-.mount`
      ]))
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a device unit is activated by the *kernel*: udev tells systemd about the new device]
    #only(2)[💡 the desktop mounts the stick; every mounted folder is a mount unit]
    #only(3)[💡 at boot, every line of `/etc/fstab` becomes a mount unit; unplug the stick: both become inactive]
  ])
]

// ---------------------------------------------------------------------------
// How units are activated
// ---------------------------------------------------------------------------

// a row of the summary: what activates, the first unit, the second one
#let act-row(i, e, what, first, verb, second) = {
  let y = i * 31pt
  trigger(0pt, y, 120pt, e, what, h: 26pt)
  h-arrow(122pt, 156pt, y + 13pt)
  unit(158pt, y, 140pt, first, h: 26pt)
  if second != none {
    h-arrow(300pt, 336pt, y + 13pt, body: verb)
    unit(338pt, y, 142pt, second, h: 26pt)
  }
}

#slide[
  == Activating Units
  something happens, a unit becomes active, it activates the next one

  #drawing(width: 480pt, height: 152pt)[
    #act-row(0, "🎯", [the boot], "multi-user.target", [wants], "crond.service")
    #uncover("2-")[#act-row(1, "🧑", cmd("systemctl start"), "sshd.service", none, none)]
    #uncover("3-")[#act-row(2, "🔌", [a connection], "cups.socket", [starts], "cups.service")]
    #uncover("4-")[#act-row(3, "⏰", [a time], "fstrim.timer", [starts], "fstrim.service")]
    #uncover("5-")[#act-row(4, "💾", [a device], "dev-sdb1.device", [desktop], "run-media-alice-STICK.mount")]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the boot: systemd activates the default target, and everything it wants]
    #only(2)[💡 you: `systemctl start` activates one unit, and what it wants]
    #only(3)[💡 a connection to a socket activates its service]
    #only(4)[💡 a time activates the service of a timer]
    #only(5)[💡 a device appears: the desktop mounts it, a mount unit appears; most chains end with a `.service`]
  ])
]
