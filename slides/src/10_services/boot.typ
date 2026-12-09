#import "/src/slides.typ": *
#import "common.typ": *
// the boot sequence drawn in 03 - Processes
#import "/src/03_processes/process.typ": linux-boot

#slide[
  = How Linux Starts #text(size: 10pt, weight: "regular")[\ _the first process_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.1 - _Introduction to init_
      - Section 6.2 - _Identifying Your init_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// the boot tree of 03 - Processes, and a short version of it for the recap
#let boot-tree = linux-boot.last().text
#let boot-tree-short = ```
[kernel]
├── [PID 1]  systemd
│     ├── systemd-udevd
│     ├── NetworkManager
│     ├── gdm
│     └── user@1000.service
│           ├── bash
│           └── gnome-shell
└── kernel threads
```.text

#slide[
  == Remember: The First Process
  from 03 - Processes

  #toolbox.side-by-side(columns: (3fr, 2fr), gutter: 1.5em)[
    #only(1)[#marked-tree(boot-tree-short, (), size: 12pt)]
    #only("2-")[#marked-tree(boot-tree-short, (("[kernel]", hw-c, [the kernel]), ("[PID 1]", sd-c, [`init`])), size: 12pt)]
  ][
    #set text(size: 0.9em)
    #uncover("2-")[
      #block[- the *kernel* starts *one* program]
      #block[- it is *PID 1*: `init`]
      #block[- `init` starts everything else]
    ]
  ]

  #only(3)[#popup("⚠️", [init cannot stop], sub: [if PID 1 ends, the kernel panics: the whole system stops], width: 250pt, color: bad-color, dx: 115pt, dy: 55pt)]
]

// ---------------------------------------------------------------------------
// Who is PID 1
// ---------------------------------------------------------------------------

// an init system: its name, where it is used; on: the one of this course
#let init-chip(x, name, where, on: false) = at(x, 118pt, box(
  width: 90pt,
  height: 44pt,
  radius: 5pt,
  fill: if on { sd-c.fill } else { luma(246) },
  stroke: 1pt + if on { sd-c.stroke } else { luma(185) },
  align(center + horizon, stack(spacing: 4pt, text(size: 9pt, weight: "bold", name), text(size: 7pt, fill: luma(70), where))),
))

#slide[
  == Who Is PID 1?
  `init` is a *role*: the kernel runs whatever program is at `/sbin/init`

  #drawing(width: 480pt, height: 166pt)[
    #node(0pt, 20pt, 86pt, [🐧 kernel], sub: [at the end of the boot], c: hw-c, h: 44pt)
    #h-arrow(88pt, 120pt, 42pt, body: [runs])
    #node(122pt, 20pt, 100pt, [`/sbin/init`], sub: [🔗 only a link], c: file-c, h: 44pt)
    #uncover("2-")[
      #h-arrow(224pt, 256pt, 42pt, body: [points to], dash: "dashed")
      #node(258pt, 20pt, 120pt, [`/usr/lib/systemd/` \ `systemd`], sub: [the program], c: file-c, h: 44pt)
    ]
    #uncover("3-")[
      #h-arrow(380pt, 404pt, 42pt)
      #pin(442pt, 42pt, circle(radius: 34pt, fill: sd-c.fill, stroke: 1.5pt + sd-c.stroke, inset: 0pt, align(center + horizon, stack(spacing: 3pt, text(size: 13pt, weight: "bold")[PID 1], text(size: 8pt)[`systemd`]))))
    ]

    #uncover("4-")[
      #at(0pt, 96pt, text(size: 8.5pt, weight: "bold", fill: accent)[programs that can be `init`])
      #init-chip(0pt, [systemd], [Fedora, Ubuntu, Debian, Arch], on: true)
      #init-chip(97pt, [SysV init], [the old Unix one, 1983])
      #init-chip(194pt, [Upstart], [old Ubuntu, until 2015])
      #init-chip(291pt, [OpenRC], [Alpine, Gentoo])
      #init-chip(388pt, [runit], [Void Linux])
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the kernel does not know systemd: it only runs the file `/sbin/init`]
    #only(2)[💡 a soft link, like the ones from 03 - Processes, to the real program]
    #only(3)[💡 the program becomes the first process, PID 1; check it: `ps -p 1 -o comm=`]
    #only(4)[💡 any program can be `init`, if it starts the system and never stops; this course uses systemd]
  ])
]

#slide[
  == The Children of PID 1
  most of them are *services*

  #only(1)[#marked-tree(boot-tree, ())]
  #only(2)[#marked-tree(boot-tree, (
    ("systemd-udevd", svc-c, [service]),
    ("NetworkManager", svc-c, [service]),
    ("gdm", svc-c, [service]),
  ))]
  #only("3-")[#marked-tree(boot-tree, (
    ("systemd-udevd", svc-c, [service]),
    ("NetworkManager", svc-c, [service]),
    ("gdm", svc-c, [service]),
    ("user@1000", sd-c, [your services]),
  ))]

  #place(bottom + right, dy: -0.5em, box(width: 150pt)[
    #set text(size: 0.85em)
    #only(1)[💡 the tree after the login, from 03 - Processes]
    #only(2)[💡 *services*: started by PID 1, they run in the background, *without a terminal*]
    #only(3)[💡 `user@1000.service`: systemd starts a small systemd *for you*, it runs your session]
  ])
]
