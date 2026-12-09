#import "/src/slides.typ": *
#import "common.typ": *

#slide[
  = systemd #text(size: 10pt, weight: "regular")[\ _the system and service manager_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3 - _systemd_
        - 6.3.3 - _systemd Configuration_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// What systemd does
// ---------------------------------------------------------------------------

// the example of a job, in a monospace font: a command gets the terminal
// colors, a word of a unit file or a path stays plain
#let ex-cmd(c) = text(font: "DejaVu Sans Mono", highlight-shell(c))
#let ex-word(w) = text(font: "DejaVu Sans Mono", fill: luma(50), w)

// the jobs of systemd, around it: (emoji, title, what it means, example, colors)
#let jobs = (
  ("🚀", [starts the services], [in parallel, at boot or when asked], ex-cmd("systemctl start crond"), (fill: rgb("d5e8d4"), stroke: rgb("82b366"))),
  ("🔗", [knows what needs what], [the *dependencies* between units], ex-word("After=dbus.service"), (fill: rgb("dae8fc"), stroke: rgb("6c8ebf"))),
  ("🔁", [restarts what crashed], [it is the parent: it sees it die], ex-word("Restart=on-failure"), (fill: rgb("fff2cc"), stroke: rgb("d6b656"))),
  ("🧺", [tracks every process], [a _control group_ per service], ex-word("/system.slice/crond.service"), (fill: rgb("e1d5e7"), stroke: rgb("9673a6"))),
  ("📒", [keeps the logs], [all the output, in the _journal_], ex-cmd("journalctl -u crond"), (fill: rgb("ffe6cc"), stroke: rgb("d79b00"))),
  ("⏰", [mounts and timers], [disks, and jobs at given times], ex-word(".mount  .timer"), (fill: rgb("f8cecc"), stroke: rgb("b85450"))),
)

// where things are in the drawing: the center of systemd, its radius, the
// size of a card and the top left corner of each card (three on the left,
// three on the right)
#let sd-center = (240pt, 76pt)
#let sd-radius = 40pt
#let job-w = 156pt
#let job-h = 46pt
#let job-at = ((0pt, 0pt), (0pt, 54pt), (0pt, 108pt), (324pt, 0pt), (324pt, 54pt), (324pt, 108pt))

// a job card: a round badge with the emoji, a title, a line and an example;
// `new`: the card of this step, drawn with an orange border (only the color
// changes, so nothing moves)
#let job-card(x, y, e, title, sub, example, c, new: false) = at(x, y, box(
  width: job-w,
  height: job-h,
  radius: 6pt,
  fill: c.fill.lighten(45%),
  stroke: 1.2pt + if new { hl } else { c.stroke },
  inset: (x: 8pt),
  // the whole content centered in the card, the text lines aligned left
  align(left + horizon, grid(
    columns: (26pt, 1fr),
    column-gutter: 8pt,
    align: (center + horizon, left + horizon),
    circle(radius: 13pt, fill: c.fill, stroke: 1pt + c.stroke, inset: 0pt, align(center + horizon, text(size: 12pt, e))),
    stack(
      spacing: 4pt,
      text(size: 8.5pt, weight: "bold", fill: accent, title),
      text(size: 7pt, fill: luma(60), sub),
      text(size: 6.5pt, example),
    ),
  )),
))

// the line from a card to the circle of systemd, in the color of the card
#let job-link(i, c) = {
  let (x, y) = job-at.at(i)
  let left = i < 3
  let a = (if left { x + job-w } else { x }, y + job-h / 2)
  let (cx, cy) = sd-center
  let (dx, dy) = ((a.at(0) - cx).pt(), (a.at(1) - cy).pt())
  let len = calc.sqrt(dx * dx + dy * dy)
  let b = (cx + sd-radius * dx / len, cy + sd-radius * dy / len)
  wire(a, b, stroke: (paint: c.stroke, thickness: 1.5pt, dash: "dashed"))
  pin(b.at(0), b.at(1), circle(radius: 2.5pt, fill: c.stroke, stroke: none))
}

// the programs of the systemd family, at the bottom
#let family = ("systemd-journald", "systemd-logind", "systemd-resolved", "systemd-udevd", "systemd-networkd", "systemctl", "journalctl")

#slide[
  == What `systemd` Does
  much more than starting programs

  #drawing(width: 480pt, height: 186pt)[
    // systemd in the middle
    #pin(sd-center.at(0), sd-center.at(1), circle(radius: sd-radius, fill: hl-bg, stroke: 2pt + hl, inset: 0pt, align(center + horizon, stack(
      spacing: 4pt,
      text(size: 13pt, weight: "bold", fill: accent, font: "DejaVu Sans Mono")[systemd],
      text(size: 8pt, fill: luma(70))[PID 1],
    ))))

    // the jobs, one per step
    #for (i, (e, title, sub, example, c)) in jobs.enumerate() {
      let (x, y) = job-at.at(i)
      only(str(i + 2), { job-link(i, c); job-card(x, y, e, title, sub, example, c, new: true) })
      only(str(i + 3) + "-", { job-link(i, c); job-card(x, y, e, title, sub, example, c) })
    }

    // the family of programs
    #uncover("8-")[
      // the label and the chips on one line, centered vertically
      #at(0pt, 162pt, box(width: 480pt, align(center, stack(
        dir: ltr,
        spacing: 3pt,
        box(height: 14pt, align(horizon, text(size: 7.5pt, weight: "bold", fill: luma(80))[the family:])),
        h(2pt),
        ..family.map(p => box(height: 14pt, fill: luma(240), stroke: 0.6pt + luma(190), radius: 3pt, inset: (x: 3pt), align(horizon, text(size: 6.5pt, raw(p))))),
      ))))
    ]
  ]

  #place(bottom + left, block(width: 100%, text(size: 0.9em)[
    #only(1)[💡 systemd is the `init` of most distributions: the _system and service manager_]
    #only(2)[💡 it starts a service when it is needed: at boot, or when someone asks for it]
    #only(3)[💡 a service may start only after another one: `NetworkManager` needs `dbus`]
    #only(4)[💡 a service may crash: systemd notices at once and can start it again, by itself]
    #only(5)[💡 a service may make child processes: systemd keeps them together, so `stop` stops them all]
    #only(6)[💡 everything the services print goes to the journal, the logs of the system]
    #only(7)[💡 it also mounts the disks and starts jobs at given times, like `cron`]
    #only(8)[💡 not one program, a family: each one does a job, `systemctl` and `journalctl` talk to them]
  ]))
]

// ---------------------------------------------------------------------------
// A unit file, then where the unit files are
// ---------------------------------------------------------------------------

#slide[
  == A Unit File
  a text file with three sections: what it is, how to run it, when to start it

  #toolbox.side-by-side(columns: (3fr, 2fr), gutter: 1em)[
    #set text(size: 0.72em)
    #debug-code(name: "NetworkManager.service (shortened)", (
      (1, 2, 3, 4, 5, 6, 7),
      (9, 10, 11, 12, 13, 14, 15),
      (17, 18),
    ))[#nm-unit]
  ][
    #set text(size: 0.85em)
    #only(1)[#explain(
      [📇 `[Unit]`: *what* it is],
      ([`Description`], [its name in `systemctl status`]),
      ([`Wants`, `After`, ...], [what it needs: the dependencies, later]),
    )]
    #only(2)[#explain(
      [⚙️ `[Service]`: *how* to run it],
      ([`ExecStart`], [the command systemd runs]),
      ([the others], [when it is ready, restarts, limits: in Units]),
    )]
    #only(3)[#explain(
      [🎯 `[Install]`: *when* to start it],
      ([`WantedBy`], [not used when it runs: only `systemctl enable` reads it, to hook it to a target]),
    )]
  ]
]

// a folder of unit files in the "where" drawing: the path, what it is, and
// some of its files on the right (each one a chip, from `files`)
#let unit-dir(y, path, sub, files, c: file-c, h: 42pt) = at(22pt, y, box(
  width: 252pt,
  height: h,
  radius: 4pt,
  fill: c.fill.lighten(30%),
  stroke: 1pt + c.stroke,
  inset: (x: 6pt, y: 4pt),
  grid(
    columns: (110pt, 1fr),
    align: (left + horizon, left + horizon),
    stack(spacing: 4pt, text(size: 8pt, weight: "bold", raw(path)), text(size: 7pt, fill: luma(60), sub)),
    stack(spacing: 3pt, ..files),
  ),
))
// a unit file in a folder; hidden: the one systemd does not use
#let unit-chip(name, new: false, hidden: false) = box(
  radius: 2pt,
  inset: (x: 3pt, y: 2pt),
  fill: white,
  stroke: 0.7pt + if new { hl } else if hidden { luma(190) } else { luma(150) },
  text(size: 7pt, fill: if hidden { luma(160) } else { black }, if hidden { strike(raw(name)) } else { raw(name) }),
) + if hidden { h(3pt) + text(size: 6.5pt, fill: bad-color, style: "italic")[ignored] }
// the order in which systemd looks: a round number on the left of a folder
#let order-badge(y, n) = pin(9pt, y, circle(radius: 7pt, fill: accent, stroke: none, align(center + horizon, text(size: 7.5pt, weight: "bold", fill: white, str(n)))))

#slide[
  == Where Are the Unit Files?
  three folders; systemd looks in them in order and takes the first file with that name

  #toolbox.side-by-side(columns: (274pt, 1fr), gutter: 0.7em)[
    #drawing(width: 274pt, height: 150pt)[
      #uncover("3-")[
        #unit-dir(0pt, "/etc/systemd/system/", [✍️ *yours*: you write here], (
          unit-chip("hello.service"),
          only(4, unit-chip("NetworkManager.service", new: true)),
        ), c: sd-c)
        #order-badge(21pt, 1)
        #order-badge(73pt, 2)
        #order-badge(125pt, 3)
      ]
      #uncover("2-")[
        #unit-dir(52pt, "/run/systemd/system/", [⏳ made while running, gone at reboot], (text(size: 7pt, fill: luma(110))[(made by programs)],), c: off-c)
      ]
      #unit-dir(104pt, "/usr/lib/systemd/system/", [📦 from the *packages*], (
        only("-3", unit-chip("NetworkManager.service")),
        only(4, unit-chip("NetworkManager.service", hidden: true)),
        only("5-", unit-chip("NetworkManager.service")),
        unit-chip("sshd.service"),
      ))
    ]
  ][
    #set text(size: 0.64em)
    #only(4)[
      ```terminal
      $ cd /usr/lib/systemd/system/
      $ sudo cp NetworkManager.service \
        /etc/systemd/system/
      $ sudo systemctl daemon-reload
      $ systemctl cat NetworkManager
      # /etc/systemd/system/NetworkManager.service
      [Unit]
      Description=Network Manager
      ...
      ```
    ]
    #only(5)[
      ```terminal
      $ sudo systemctl revert NetworkManager
      Removed '/etc/systemd/system/NetworkManager.service'.
      $ systemctl cat NetworkManager
      # /usr/lib/systemd/system/NetworkManager.service
      ...
      ```
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `dnf install NetworkManager` puts `NetworkManager.service` here; the next update overwrites it]
    #only(2)[💡 programs may create units while the system runs; they are gone at the next boot]
    #only(3)[💡 your own units go in `/etc`; systemd looks there *first*, then in `/run`, then in `/usr/lib`]
    #only(4)[💡 the same name in two folders: systemd uses the copy from `/etc` and ignores the package's file]
    #only(5)[💡 `systemctl revert`: delete your copy, back to the package's file; to change a few lines, use a drop-in]
  ])
]


