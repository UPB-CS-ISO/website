#import "/src/slides.typ": *
#import "common.typ": *

// D-Bus: how programs talk to services. It comes after systemd, and
// before the units and dependencies, which use it (Type=dbus, After=dbus.service).
// The words: D-Bus is the set of rules; a bus is a program that carries the
// messages; there is one system bus, and one session bus per user.

#slide[
  = D-Bus #text(size: 10pt, weight: "regular")[\ _how programs talk to services_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 14 - _A Brief Survey of the Linux Desktop and Printing_
      - Section 14.5 - _Exploring D-Bus_
  + _D-Bus Specification_, freedesktop.org, #link("https://dbus.freedesktop.org/doc/dbus-specification.html")[online]
]

#let bus-c = (fill: rgb("e1d5e7"), stroke: rgb("9673a6"))

// a program of the drawings: a name and an optional bus name below it
#let prog(x, y, w, name, bus: none, c: user-c, h: 28pt) = at(x, y, box(
  width: w,
  height: h,
  radius: 4pt,
  fill: c.fill,
  stroke: 1pt + c.stroke,
  align(center + horizon, stack(
    spacing: 3pt,
    text(size: 8pt, weight: "bold", name),
    if bus != none { text(size: 6.5pt, font: "DejaVu Sans Mono", fill: luma(60), bus) },
  )),
))

// ---------------------------------------------------------------------------
// Why a bus
// ---------------------------------------------------------------------------

#let clients = ([`nmcli`], [_Settings_], [`systemctl`], [`hostnamectl`])
#let servers = ([NetworkManager], [systemd], [`systemd-logind`], [`systemd-hostnamed`])
#let row-y = (8pt, 50pt, 92pt, 134pt)

#slide[
  == Programs Talk to Services
  one bus instead of a wire between every two programs

  #drawing(width: 480pt, height: 166pt)[
    #for (i, n) in clients.enumerate() { prog(0pt, row-y.at(i), 110pt, n) }
    #for (i, n) in servers.enumerate() { prog(370pt, row-y.at(i), 110pt, n, c: svc-c) }

    #only(1)[
      #for a in row-y { for b in row-y {
        wire((112pt, a + 14pt), (368pt, b + 14pt), stroke: 0.8pt + luma(170))
      } }
      #label(240pt, 82pt, box(fill: white, inset: 3pt, text(fill: bad-color)[16 ways to talk?]), size: 8pt)
    ]
    #only("2-")[
      #at(225pt, 0pt, box(width: 30pt, height: 166pt, radius: 4pt, fill: bus-c.fill, stroke: 1pt + bus-c.stroke, align(center + horizon, rotate(-90deg, reflow: true, text(size: 10pt, weight: "bold")[a bus]))))
      #for y in row-y {
        wire((112pt, y + 14pt), (223pt, y + 14pt), stroke: 1.2pt + bus-c.stroke)
        wire((257pt, y + 14pt), (368pt, y + 14pt), stroke: 1.2pt + bus-c.stroke)
      }
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 without help, every program needs its own way to talk to every service]
    #only(2)[💡 with a *bus*, everyone connects once; the bus finds a service by its *name*, starts it, checks who may ask]
  ])
]

// ---------------------------------------------------------------------------
// D-Bus, and the buses
// ---------------------------------------------------------------------------

// a bus: a running program, its socket, who is on it
#let bus-card(x, title, how-many, socket, members) = at(x, 70pt, box(
  width: 228pt,
  height: 92pt,
  radius: 6pt,
  fill: bus-c.fill.lighten(55%),
  stroke: 1.2pt + bus-c.stroke,
  inset: 8pt,
  stack(
    spacing: 6pt,
    text(size: 10.5pt, weight: "bold", title),
    text(size: 8pt)[#how-many],
    text(size: 7.5pt)[🔌 #raw(socket)],
    text(size: 8pt, members),
  ),
))

#slide[
  == D-Bus and Its Buses
  D-Bus is the *rules*; a bus is a *program* that carries the messages

  #drawing(width: 480pt, height: 172pt)[
    // the rules
    #at(90pt, 0pt, box(width: 300pt, height: 44pt, radius: 6pt, fill: luma(245), stroke: 1.2pt + luma(150), inset: 6pt, align(center + horizon, stack(
      spacing: 5pt,
      text(size: 11pt, weight: "bold")[📜 D-Bus: the rules],
      text(size: 8pt)[how a message looks, how programs are named, calls and signals],
    ))))

    #uncover("2-")[
      #draw-arrow((180pt, 46pt), (114pt, 68pt), color: bus-c.stroke, thickness: 1.4pt)
      #label(128pt, 54pt, text(fill: luma(80), style: "italic")[follows], size: 7pt)
      #bus-card(0pt, [🖥️ the system bus], [*one* for the whole computer], "/run/dbus/system_bus_socket", [the services: NetworkManager, systemd, `systemd-logind`])
    ]
    #uncover("3-")[
      #draw-arrow((300pt, 46pt), (366pt, 68pt), color: bus-c.stroke, thickness: 1.4pt)
      #label(352pt, 54pt, text(fill: luma(80), style: "italic")[follows], size: 7pt)
      #bus-card(252pt, [🧑 a session bus], [*one for every user* that logged in], "/run/user/1000/bus", [the programs of that user: the desktop, _Files_, the browser])
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 *D-Bus* is not a program: it is a set of rules (a _protocol_), like the rules of the post]
    #only(2)[💡 the *system bus* is a program, a service: `dbus.service` (on Fedora the program is _dbus-broker_)]
    #only(3)[💡 the same rules, two buses: two programs, two sockets, and they never mix]
  ])
]

// ---------------------------------------------------------------------------
// A service and its tools: a CLI and/or a UI, both on the bus
// ---------------------------------------------------------------------------

// a box with an emoji, a bold name and a small line
#let tool-box(x, y, w, h, e, name, sub, c) = at(x, y, box(
  width: w,
  height: h,
  radius: 5pt,
  fill: c.fill,
  stroke: 1pt + c.stroke,
  inset: 6pt,
  align(center + horizon, stack(spacing: 4pt, text(size: 9pt, weight: "bold")[#e #name], text(size: 7pt, sub))),
))
// a message traveling on a wire, with a word on it
#let msg(x, y, body) = label(x, y, box(fill: hl-bg, stroke: 0.6pt + hl, radius: 2pt, inset: (x: 3pt, y: 2pt), text(fill: hl, body)), size: 7pt)

#slide[
  == A Service and Its Tools
  the service does the work, its tools only send it messages

  #drawing(width: 480pt, height: 170pt)[
    // the service, and the kernel it changes
    #tool-box(330pt, 36pt, 150pt, 66pt, "⚙️", [NetworkManager], [the *service*: runs as root, all the time, \ no window, no terminal], svc-c)
    #v-arrow(405pt, 103pt, 128pt, body: [configures])
    #tool-box(330pt, 130pt, 150pt, 36pt, "🐧", [the kernel], [the network cards, the addresses], hw-c)

    // the system bus
    #at(255pt, 0pt, box(width: 24pt, height: 170pt, radius: 4pt, fill: bus-c.fill, stroke: 1pt + bus-c.stroke, align(center + horizon, rotate(-90deg, reflow: true, text(size: 8pt, weight: "bold")[system bus]))))
    #wire((281pt, 69pt), (328pt, 69pt), stroke: 1.2pt + bus-c.stroke)

    #uncover("2-")[
      #tool-box(0pt, 8pt, 170pt, 50pt, "🖥️", [`nmcli`], [a *CLI*: a command for the terminal], user-c)
      #wire((172pt, 33pt), (253pt, 33pt), stroke: 1.2pt + bus-c.stroke)
      #msg(212pt, 22pt)[connect!]
    ]
    #uncover("3-")[
      #tool-box(0pt, 112pt, 170pt, 50pt, "🪟", [_Settings_ › _Network_], [a *UI*: windows and buttons], user-c)
      #wire((172pt, 137pt), (253pt, 137pt), stroke: 1.2pt + bus-c.stroke)
      #msg(212pt, 126pt)[connect!]
    ]
    #uncover("4-")[
      #msg(304pt, 58pt)[connect!]
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a service has no window and no terminal: nobody can click or type into it]
    #only(2)[💡 so it comes with a *CLI*: `nmcli` sends a message on the bus, shows the reply and exits]
    #only(3)[💡 and often with a *UI*: _Settings_ sends the *same* messages]
    #only(4)[💡 the service does the work for both: the same connections in `nmcli` and in _Settings_]
  ])
]

// a row of the examples: its CLI, the service in the middle, its UI (none:
// it has none); both tools are linked to the service by the bus
#let tool-row(y, service, cli, ui) = {
  tool-box(0pt, y, 140pt, 24pt, "🖥️", cli, [], user-c)
  wire((142pt, y + 12pt), (168pt, y + 12pt), stroke: 2pt + bus-c.stroke)
  tool-box(170pt, y, 140pt, 24pt, "⚙️", service, [], svc-c)
  if ui != none {
    wire((312pt, y + 12pt), (338pt, y + 12pt), stroke: 2pt + bus-c.stroke)
    tool-box(340pt, y, 140pt, 24pt, "🪟", ui, [], user-c)
  }
}

#slide[
  == Services and Their Tools
  a CLI and maybe a UI around every service; the purple links are the system bus

  #drawing(width: 480pt, height: 184pt)[
    #at(0pt, 0pt, box(width: 140pt, align(center, text(size: 8.5pt, weight: "bold", fill: accent)[its CLI])))
    #at(170pt, 0pt, box(width: 140pt, align(center, text(size: 8.5pt, weight: "bold", fill: accent)[the service])))
    #at(340pt, 0pt, box(width: 140pt, align(center, text(size: 8.5pt, weight: "bold", fill: accent)[its UI])))
    #tool-row(16pt, [NetworkManager], [`nmcli`], [_Settings_ › _Network_])
    #uncover("2-")[
      #tool-row(45pt, [systemd], [`systemctl`], none)
      #tool-row(74pt, [`systemd-logind`], [`loginctl`], none)
      #tool-row(103pt, [`systemd-hostnamed`], [`hostnamectl`], [_Settings_ › _About_])
      #tool-row(132pt, [`systemd-timedated`], [`timedatectl`], [_Settings_ › _Date & Time_])
    ]
    #uncover("3-")[
      #tool-row(161pt, [`firewalld`], [`firewall-cmd`], [_firewall-config_])
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the pattern of the previous slide]
    #only(2)[💡 the services of systemd come with a `...ctl` command, from #strong[c]on#strong[t]ro#strong[l], and some have no UI]
    #only(3)[💡 to learn a service, find its CLI: `man nmcli`, `man firewall-cmd`]
  ])
]

#slide[
  == Calls and Signals
  a question with an answer, or news for everyone who listens

  #drawing(width: 480pt, height: 140pt)[
    // a method call
    #at(0pt, 0pt, text(size: 9pt, weight: "bold", fill: accent)[📞 a call])
    #prog(0pt, 20pt, 90pt, [`nmcli`])
    #prog(130pt, 20pt, 100pt, [NetworkManager], c: svc-c)
    #draw-arrow((92pt, 28pt), (128pt, 28pt), color: hl, thickness: 1.4pt)
    #draw-arrow((128pt, 42pt), (92pt, 42pt), color: ok-color, thickness: 1.4pt)
    #at(0pt, 60pt, box(width: 230pt, text(size: 8pt)[
      #text(fill: hl)[*call*]: connect (`nmcli connection up`) \
      #text(fill: ok-color)[*reply*]: done, or the error
    ]))

    // a signal
    #uncover("2-")[
      #place(top + left, line(start: (250pt, 0pt), end: (250pt, 135pt), stroke: (paint: luma(190), dash: "dotted")))
      #at(265pt, 0pt, text(size: 9pt, weight: "bold", fill: accent)[📢 a signal])
      #prog(265pt, 20pt, 100pt, [NetworkManager], c: svc-c)
      #for (i, n) in ([the network icon], [_Settings_], [`nmcli monitor`]).enumerate() {
        prog(390pt, 4pt + i * 34pt, 90pt, n, h: 26pt)
        draw-arrow((367pt, 34pt), (388pt, 17pt + i * 34pt), color: hl, thickness: 1.2pt)
      }
      #at(265pt, 60pt, box(width: 115pt, text(size: 8pt)[#text(fill: hl)[*signal*]: "connected!" \ nobody answers]))
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a *call*: one program asks one service, and waits for the reply]
    #only(2)[💡 a *signal*: a service announces news, every program that listens gets it]
  ])
]

// ---------------------------------------------------------------------------
// D-Bus and systemd
// ---------------------------------------------------------------------------

// a step of the panels: a box with a small text
#let pstep(x, y, body, c: luma(248), stroke: luma(185)) = at(x, y, box(
  width: 150pt,
  height: 30pt,
  radius: 4pt,
  fill: c,
  stroke: 0.8pt + stroke,
  inset: 4pt,
  align(center + horizon, text(size: 7.5pt, body)),
))
#let pdown(x, y) = draw-arrow((x + 75pt, y), (x + 75pt, y + 12pt), color: luma(110))

#slide[
  == The System Bus and systemd
  `systemctl` sends D-Bus calls to systemd, and systemd watches the bus

  #drawing(width: 480pt, height: 140pt)[
    #at(0pt, 0pt, text(size: 8.5pt, weight: "bold", fill: accent)[1. `systemctl` asks systemd])
    #pstep(0pt, 18pt, cmd("systemctl start crond"))
    #pdown(0pt, 49pt)
    #pstep(0pt, 62pt, [a call to systemd: \ `StartUnit("crond.service")`], c: hl-bg, stroke: hl)
    #pdown(0pt, 93pt)
    #pstep(0pt, 106pt, [systemd starts `crond`], c: unit-c.service.fill, stroke: unit-c.service.stroke)

    #uncover("2-")[
      #at(165pt, 0pt, text(size: 8.5pt, weight: "bold", fill: accent)[2. is the service ready?])
      #pstep(165pt, 18pt, [systemd starts NetworkManager])
      #pdown(165pt, 49pt)
      #pstep(165pt, 62pt, [it takes its name on the bus], c: hl-bg, stroke: hl)
      #pdown(165pt, 93pt)
      #pstep(165pt, 106pt, [systemd sees the name: \ ready, `active (running)`], c: unit-c.service.fill, stroke: unit-c.service.stroke)
    ]

    #uncover("3-")[
      #at(330pt, 0pt, text(size: 8.5pt, weight: "bold", fill: accent)[3. started by a message])
      #pstep(330pt, 18pt, [`hostnamectl` calls \ a service that does not run])
      #pdown(330pt, 49pt)
      #pstep(330pt, 62pt, [the bus asks systemd \ to start it], c: hl-bg, stroke: hl)
      #pdown(330pt, 93pt)
      #pstep(330pt, 106pt, [systemd starts \ `systemd-hostnamed`], c: unit-c.service.fill, stroke: unit-c.service.stroke)
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `systemctl` only sends a D-Bus call: on the system bus, or as root on systemd's own socket `/run/systemd/private`]
    #only(2)[💡 `Type=dbus` and `BusName=` in a unit file: this is why NetworkManager has `After=dbus.service`]
    #only(3)[💡 a service can start when the first message for it comes: no message, no process]
  ])
]
