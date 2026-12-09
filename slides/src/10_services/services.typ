#import "/src/slides.typ": *
#import "common.typ": *

#slide[
  = Services #text(size: 10pt, weight: "regular")[\ _programs that wait in the background_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.1 - _Introduction to init_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// A program and a service
// ---------------------------------------------------------------------------

// the rows of the comparison: (question, a program, a service)
#let compare-rows = (
  ([started by], [you, from the shell], [PID 1, at boot (or when needed)]),
  ([parent], [`bash`], [PID 1 (`systemd`)]),
  ([terminal], [yes: `pts/0`], [*none*: `ps` shows `?`]),
  ([stops], [when you quit it], [at shutdown, or when it is not needed]),
  ([waits for], [your keys], [*requests*: network, clock, devices, programs]),
)

#slide[
  == What Is a Service?
  a program that runs in the background, without a terminal

  #let cell(body, c: none) = box(
    width: 100%,
    height: 22pt,
    inset: (x: 6pt),
    fill: if c == none { none } else { c.fill.lighten(40%) },
    align(left + horizon, text(size: 9pt, body)),
  )
  #grid(
    columns: (70pt, 1fr, 1fr),
    column-gutter: 6pt,
    row-gutter: 4pt,
    [],
    align(center, text(weight: "bold")[#icon("🧑", size: 13pt) a program \ #text(size: 9pt, weight: "regular")[`nano notes.txt`]]),
    align(center, text(weight: "bold")[#icon("⚙️", size: 13pt) a service \ #text(size: 9pt, weight: "regular")[`NetworkManager`]]),
    ..compare-rows.enumerate().map(((i, (q, prog, svc))) => (
      uncover(str(i + 2) + "-", cell(text(weight: "bold", fill: accent, q))),
      uncover(str(i + 2) + "-", cell(prog, c: user-c)),
      uncover(str(i + 2) + "-", cell(svc, c: svc-c)),
    )).flatten(),
  )

  #v(0.5em)
  #only(1)[💡 both are processes; the difference is *who* starts them and *how long* they live]
  #only(2)[💡 a service is started by `init`: during the boot, or later, when something needs it]
  #only(3)[💡 its parent is PID 1: systemd itself forks and execs it]
  #only(4)[💡 nobody types into a service: it has *no terminal*]
  #only(5)[💡 most services run until shutdown; some run only while needed (a timer, a socket: in Units)]
  #only(6)[💡 another name: *daemon*, many names end in `d`: `sshd`, `crond`, `systemd-journald`]
]

// the processes of the Fedora lab VM, just started, with the parent and
// terminal columns highlighted (real output, cut)
#let ps-lines = (
  "$ ps -e -o pid,ppid,tty,comm",
  ((none, "    PID    PPID TT       COMMAND"),),
  ((none, "      1       0 ?        systemd"),),
  ((none, "      2       0 ?        kthreadd"),),
  ((none, "..."),),
  ((none, "    631       "), ("ppid", "1"), (none, " "), ("tty", "?"), (none, "        "), ("svc", "systemd-journal")),
  ((none, "    667       "), ("ppid", "1"), (none, " "), ("tty", "?"), (none, "        "), ("svc", "systemd-resolve")),
  ((none, "    763       "), ("ppid", "1"), (none, " "), ("tty", "?"), (none, "        "), ("svc", "dbus-broker-lau")),
  ((none, "    800       "), ("ppid", "1"), (none, " "), ("tty", "?"), (none, "        "), ("svc", "systemd-logind")),
  ((none, "    910       "), ("ppid", "1"), (none, " "), ("tty", "?"), (none, "        "), ("svc", "NetworkManager")),
  ((none, "    952       "), ("ppid", "1"), (none, " "), ("tty", "?"), (none, "        "), ("svc", "crond")),
  ((none, "..."),),
)

#slide[
  == Services on Your Computer
  the Fedora lab VM, just started

  #toolbox.side-by-side(columns: (1fr, 1fr), gutter: 1.2em)[
    #only(1)[#parts-terminal(ps-lines, size: 0.85em)]
    #only(2)[#parts-terminal(ps-lines, hl: ((("ppid",), ip-peach),), size: 0.85em)]
    #only(3)[#parts-terminal(ps-lines, hl: ((("tty",), ip-peach),), size: 0.85em)]
    #only("4-")[#parts-terminal(ps-lines, hl: ((("svc",), ip-blue),), size: 0.85em)]
  ][
    #set text(size: 0.8em)
    #uncover("4-")[
      #table(
        columns: (auto, 1fr),
        stroke: 0.5pt + luma(200),
        inset: (x: 0.4em, y: 0.28em),
        [*`systemd-journald`*], [keeps the logs],
        [*`systemd-resolved`*], [asks DNS for names],
        [*`dbus-broker`*], [messages between programs],
        [*`systemd-logind`*], [the logins and the sessions],
        [*`NetworkManager`*], [connects to the network],
        [*`crond`*], [runs commands at given times],
      )
    ]
  ]

  #v(0.5em)
  #only(1)[💡 `ps -e`: every process; `-o`: only these columns; cut: the kernel threads (children of `kthreadd`)]
  #only(2)[💡 `PPID 1`: they were all started by `systemd`]
  #only(3)[💡 `TT ?`: none of them has a terminal]
  #only(4)[💡 `comm` keeps only 15 characters: `systemd-journal` is `systemd-journald`]
]

// ---------------------------------------------------------------------------
// What a service waits for
// ---------------------------------------------------------------------------

// a source of requests: an emoji, a name, an example, placed around the service
#let source(x, y, e, name, example) = at(x, y, box(
  width: 150pt,
  height: 48pt,
  radius: 5pt,
  fill: luma(248),
  stroke: 0.8pt + luma(190),
  inset: 5pt,
  grid(
    columns: (auto, 1fr),
    column-gutter: 5pt,
    align: (center + horizon, left + horizon),
    icon(e, size: 16pt),
    stack(spacing: 4pt, text(size: 9pt, weight: "bold", name), text(size: 7.5pt, example)),
  ),
))

#slide[
  == What Does a Service Wait For?
  most of the time, a service *sleeps* until something happens

  #drawing(width: 480pt, height: 180pt)[
    #node(185pt, 72pt, 110pt, [⚙️ a service], sub: [sleeps, then answers], c: svc-c, h: 40pt)

    #uncover("2-")[
      #source(0pt, 0pt, "🌐", [the network], [`httpd`: a browser asks \ for a web page])
      #draw-arrow((150pt, 30pt), (185pt, 76pt), color: hl)
    ]
    #uncover("3-")[
      #source(330pt, 0pt, "⏰", [the clock], [`cron`: it is 08:00, \ run the backup])
      #draw-arrow((330pt, 30pt), (295pt, 76pt), color: hl)
    ]
    #uncover("4-")[
      #source(0pt, 130pt, "🔌", [the kernel], [`systemd-udevd`: a USB \ stick was plugged in])
      #draw-arrow((150pt, 150pt), (185pt, 108pt), color: hl)
    ]
    #uncover("5-")[
      #source(330pt, 130pt, "💬", [another program], [`NetworkManager`: `nmcli` \ asks it to connect])
      #draw-arrow((330pt, 150pt), (295pt, 108pt), color: hl)
    ]
  ]

  #only(1)[💡 a service waiting uses *no processor time*: it is a _sleeping_ process (03 - Processes)]
  #only(2)[💡 a *server* is a computer that runs services for the network: web, mail, SSH]
  #only(3)[💡 some services wait for a moment in time]
  #only(4)[💡 the kernel creates `/dev/sdb1`; `systemd-udevd` loads its driver, sets its permissions, tells systemd]
  #only(5)[💡 programs talk to services with messages, on the *system bus* (more in the D-Bus section)]
]

// ---------------------------------------------------------------------------
// Example: a web server (httpd, the Apache web server of Fedora)
// ---------------------------------------------------------------------------

#slide[
  == Example: a Web Server
  `httpd` sleeps until a browser asks for a page

  #drawing(width: 480pt, height: 166pt)[
    // the server
    #at(190pt, 0pt, box(width: 290pt, height: 166pt, radius: 6pt, stroke: (paint: luma(170), thickness: 1pt, dash: "dashed")))
    #at(198pt, 5pt, text(size: 8pt, weight: "bold", fill: accent)[💻 the server (Fedora)])
    #node(205pt, 24pt, 110pt, [`systemd`], sub: [PID 1], c: sd-c, h: 30pt)
    #v-arrow(260pt, 54pt, 75pt, body: [starts it at boot])
    #node(205pt, 76pt, 110pt, [⚙️ `httpd`], sub: [port 80 · parent: PID 1], c: svc-c, h: 40pt)
    #label(260pt, 124pt, text(fill: luma(70))[
      #only(1)[😴 sleeps: waits for a connection]
      #only(2)[⏰ woken up by the kernel]
      #only(3)[🔍 finds the file]
      #only("4-")[😴 sleeps again]
    ], size: 7.5pt)

    // a browser asks for a page
    #uncover("2-")[
      #node(0pt, 70pt, 120pt, [🌐 a browser], sub: [`http://server/`], c: user-c, h: 52pt)
      #h-arrow(120pt, 204pt, 88pt, body: [`GET /index.html`], color: hl)
    ]
    // it reads the file
    #uncover("3-")[
      #node(345pt, 76pt, 125pt, [📄 `/var/www/html/`], sub: [`index.html`: the pages], c: file-c, h: 40pt)
      #h-arrow(315pt, 344pt, 96pt, body: [reads])
    ]
    // and sends it back
    #uncover("4-")[
      #h-arrow(204pt, 120pt, 106pt, color: ok-color)
      #label(162pt, 114pt, text(fill: ok-color, style: "italic")[the page], size: 7pt)
    ]
    // how it is configured
    #uncover("5-")[
      #node(345pt, 24pt, 125pt, [⚙️ `/etc/httpd/conf/`], sub: [`httpd.conf`: its settings], c: file-c, h: 30pt)
      #draw-arrow((345pt, 50pt), (316pt, 78pt), color: luma(110), dash: "dashed")
      #node(205pt, 134pt, 265pt, [📜 `httpd.service`], sub: [its unit file: how systemd starts it], c: sd-c, h: 26pt, dash: "dashed")
    ]
  ]

  #place(bottom + left, block(width: 100%)[
  #only(1)[💡 `httpd` (the Apache web server) starts at boot and waits for connections on port 80]
  #only(2)[💡 a browser connects to port 80 and asks for a page: the kernel wakes `httpd` up]
  #only(3)[💡 the pages are files in `/var/www/html/`]
  #only(4)[💡 it sends the page back, then waits for the next browser: it never ends]
  #only(5)[💡 install and start it: `sudo dnf install httpd`, then `sudo systemctl enable --now httpd`]
  ])
]

// ---------------------------------------------------------------------------
// SysV init and systemd
// ---------------------------------------------------------------------------

// one bar of the boot timeline: a service started at `t0` that takes `len`,
// on the row `y`; 1 unit of time = 26pt
#let bar(t0, len, y, name, c: starting-c) = at(70pt + t0 * 26pt, y, box(
  width: len * 26pt - 2pt,
  height: 18pt,
  radius: 3pt,
  fill: c.fill,
  stroke: 0.8pt + c.stroke,
  align(center + horizon, text(size: 7.5pt, weight: "bold", name)),
))
// the login flag at the end of a row
#let login-at(t, y) = at(70pt + t * 26pt + 2pt, y - 2pt, text(size: 9pt)[🔑 *login*])

#slide[
  == Starting Services: Then and Now
  from one after another to all at once

  #drawing(width: 480pt, height: 170pt)[
    // time axis
    #draw-arrow((70pt, 160pt), (470pt, 160pt), color: luma(120))
    #label(455pt, 168pt, text(fill: luma(90))[time], size: 7.5pt)

    // SysV init: scripts in /etc/init.d/, one after the other
    #at(0pt, 4pt, text(size: 8.5pt, weight: "bold")[SysV init])
    #at(0pt, 16pt, text(size: 7pt, fill: luma(80))[one script \ after another])
    #uncover("1-")[
      #bar(0, 2, 6pt, [udev])
      #bar(2, 2, 6pt, [dbus])
      #bar(4, 3, 6pt, [network])
      #bar(7, 1, 6pt, [cron])
      #bar(8, 2, 6pt, [ssh])
      #bar(10, 3, 6pt, [gdm])
      #login-at(13, 8pt)
    ]

    // systemd: all at once, a service waits only for what it needs;
    // on step 3, dbus and the services that need it change color
    #uncover("2-")[
      #at(0pt, 70pt, text(size: 8.5pt, weight: "bold")[systemd])
      #at(0pt, 82pt, text(size: 7pt, fill: luma(80))[all at once])
      #bar(0, 2, 60pt, [udev])
      #bar(0, 1, 104pt, [cron])
      #bar(0, 2, 126pt, [ssh])
      #login-at(5, 84pt)
    ]
    #only(2)[
      #bar(0, 2, 82pt, [dbus])
      #bar(2, 3, 60pt, [network])
      #bar(2, 3, 82pt, [gdm])
    ]
    #only("3-")[
      #bar(0, 2, 82pt, [dbus], c: unit-c.socket)
      #bar(2, 3, 60pt, [network])
      #bar(2, 3, 82pt, [gdm])
      #at(70pt + 3 * 26pt, 108pt, box(width: 200pt, text(size: 8pt)[
        *network* and *gdm* need #text(fill: unit-c.socket.stroke, weight: "bold")[dbus] (blue): \ they wait *only* for it, the others start at once
      ]))
    ]
  ]

  #only(1)[💡 _SysV init_ (from System V Unix, 1983): `/etc/init.d/` scripts, started in a fixed order]
  #only(2)[💡 _systemd_ (2010; Fedora 2011, Debian and Ubuntu 2015): starts the services *in parallel*]
  #only(3)[💡 systemd knows the *dependencies*: a service starts as soon as what it needs is ready]
]
