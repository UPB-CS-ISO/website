#import "/src/slides.typ": *
#import "common.typ": *

#slide[
  = Managing Services #text(size: 10pt, weight: "regular")[\ _`systemctl`_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3.4 - _systemd Operation_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// How systemctl works: it asks PID 1
// ---------------------------------------------------------------------------

// a note on the right of a row: an emoji and a short text
#let row-note(x, y, e, body) = at(x, y, text(size: 7.5pt)[#e #body])

#slide[
  == How `systemctl` Works
  `systemctl` does not start the service, it *asks* PID 1 to do it

  #drawing(width: 480pt, height: 176pt)[
    // from the shell
    #at(0pt, 0pt, text(size: 8.5pt, weight: "bold", fill: accent)[from the shell])
    #node(0pt, 14pt, 100pt, [`bash`], sub: [alice, on `pts/0`], c: user-c)
    #h-arrow(102pt, 168pt, 31pt, body: [fork + exec])
    #node(170pt, 14pt, 100pt, [`./hello.sh &`], sub: [parent: `bash`], c: user-c)
    #row-note(290pt, 12pt, "🖥️", [it has the terminal])
    #row-note(290pt, 26pt, "❌", [the terminal closes: it stops])
    #row-note(290pt, 40pt, "💀", [it crashes: nobody notices])

    // from systemd
    #uncover("2-")[
      #at(0pt, 80pt, text(size: 8.5pt, weight: "bold", fill: accent)[as a service])
      #node(0pt, 94pt, 100pt, [`systemctl`], sub: [`start hello`], c: user-c)
      #h-arrow(102pt, 168pt, 111pt, body: [asks (D-Bus)], color: hl)
      #node(170pt, 94pt, 100pt, [`systemd`], sub: [PID 1], c: sd-c, h: 30pt)
    ]
    #uncover("3-")[
      #v-arrow(220pt, 125pt, 144pt)
      #at(226pt, 129pt, text(size: 7pt, fill: luma(80), style: "italic")[fork + exec])
      #node(170pt, 145pt, 100pt, [`hello.sh`], sub: [parent: PID 1], c: svc-c, h: 30pt)
    ]
    #uncover("4-")[
      #row-note(290pt, 120pt, "🚫", [no terminal: closing yours changes nothing])
      #row-note(290pt, 134pt, "📒", [its output goes to the journal])
      #row-note(290pt, 148pt, "🔁", [it crashes: systemd starts it again])
      #row-note(290pt, 162pt, "🧑‍🔧", [the same, whoever asks and from where])
    ]
  ]

  #only(1)[💡 a program started from the shell is a *child of the shell* (03 - Processes, 04 - Command Line)]
  #only(2)[💡 `systemctl` only sends a *message* to PID 1: "please start `hello.service`"]
  #only(3)[💡 systemd itself does `fork` and `exec`, as it does at boot]
  #only(4)[💡 this is why `sudo systemctl start` is the way to start a service, not `sudo ./hello.sh &`]
]

// ---------------------------------------------------------------------------
// systemctl status
// ---------------------------------------------------------------------------

#let status-lines = (
  "$ systemctl status NetworkManager",
  (("dot", "●"), (none, " "), ("name", "NetworkManager.service"), (none, " - Network Manager")),
  ((none, "     Loaded: loaded ("), ("file", "/usr/lib/systemd/system/NetworkManager.service"), (none, "; "), ("en", "enabled"), (none, "; preset: enabled)")),
  ((none, "    "), ("drop", "Drop-In: /usr/lib/systemd/system/service.d")),
  ((none, "             "), ("drop", "└─10-timeout-abort.conf")),
  ((none, "     Active: "), ("active", "active (running) since Tue 2026-12-08 23:17:14 EET; 3min 50s ago")),
  ((none, "        ..."),),
  ((none, "   Main PID: "), ("pid", "910"), (none, " (NetworkManager)")),
  ((none, "        ..."),),
  ((none, "     CGroup: "), ("cg", "/system.slice/NetworkManager.service")),
  ((none, "             └─"), ("cg", "910 /usr/bin/NetworkManager --no-daemon")),
  ((none, ""),),
  ((none, "..."),),
  ((none, "Dec 08 23:17:17 localhost.localdomain "), ("log", "NetworkManager[910]"), (none, ": <info>  [1796764637.1853] manager: startup complete")),
  ((none, "..."),),
)

#slide[
  == `systemctl status`
  everything about one service, on one screen

  #term-steps(status-lines, (
    (14, ("dot", "name"), explain[the unit; `●` (green in the terminal): it runs, `○`: it does not, `×`: it failed]),
    (14, ("file", "en"), explain(
      [`Loaded`: systemd has read the unit file],
      ([`/usr/lib/...`], [the unit file: from the package]),
      ([`enabled`], [it starts at every boot]),
    )),
    (14, ("drop",), explain[`Drop-In`: files that change the unit; Fedora adds this one to every service (Configuring Services)]),
    (14, ("active",), explain[`Active`: the *state*, and since when; `inactive (dead)` when it does not run]),
    (14, ("pid",), explain[`Main PID`: the process of `fork` and `exec`, its parent is PID 1]),
    (14, ("cg",), explain[`CGroup`: *all* the processes of the service, the children too; `stop` stops them all]),
    (14, ("log",), explain[the last lines of its *log*: what it wrote (`journalctl` shows more)]),
  ), size: 0.68em)
]

// ---------------------------------------------------------------------------
// The states of a service
// ---------------------------------------------------------------------------

// an arrow between two states, with a command on it
#let cmd-arrow(a, b, cmd, at-label, color: accent) = {
  draw-arrow(a, b, color: color, thickness: 1.4pt)
  pin(at-label.at(0), at-label.at(1), box(fill: white, inset: 1pt, text(size: 8pt, cmd)))
}

#slide[
  == Start, Stop, Restart, Reload
  `sudo systemctl` + a command + the name of the service

  #drawing(width: 480pt, height: 160pt)[
    #state(70pt, 50pt, "○", [inactive], "inactive (dead)")
    #state(300pt, 50pt, "●", [active], "active (running)", c: svc-c)
    #cmd-arrow((120pt, 40pt), (250pt, 40pt), [`start`], (185pt, 40pt))

    #uncover("2-")[
      #cmd-arrow((250pt, 62pt), (120pt, 62pt), [`stop`], (185pt, 62pt))
    ]
    #uncover("3-")[
      #tag(420pt, 30pt, [🔄 `restart`: `stop` + `start`, \ a *new* process, a new PID], width: 118pt, size: 7.5pt, stroke: 0.8pt + accent)
      #wire((350pt, 42pt), (361pt, 36pt), stroke: (paint: accent, thickness: 1pt, dash: "dotted"))
    ]
    #uncover("4-")[
      #tag(420pt, 74pt, [♻️ `reload`: reads its config \ again, the *same* process], width: 118pt, size: 7.5pt, stroke: 0.8pt + accent)
      #wire((350pt, 60pt), (361pt, 70pt), stroke: (paint: accent, thickness: 1pt, dash: "dotted"))
    ]
    #uncover("5-")[
      #state(185pt, 135pt, "×", [failed], "failed (Result: ...)", c: (fill: rgb("ffebee"), stroke: bad-color))
      #cmd-arrow((290pt, 75pt), (230pt, 118pt), text(fill: bad-color)[crashes], (275pt, 100pt), color: bad-color)
      #cmd-arrow((140pt, 118pt), (85pt, 75pt), [`reset-failed`], (95pt, 100pt), color: luma(120))
    ]
  ]

  #only(1)[💡 `sudo systemctl start NetworkManager`: start it *now*; it needs `sudo`, it changes the system]
  #only(2)[💡 `stop`: systemd sends `SIGTERM` to its processes, then `SIGKILL` if they do not stop]
  #only(3)[💡 `restart`: use it after you change how a service runs]
  #only(4)[💡 `reload`: only if the service can do it (`ExecReload=`); usually it sends `SIGHUP`]
  #only(5)[💡 a service that crashes too often is left `failed`; `start` tries again]
]

// ---------------------------------------------------------------------------
// Now or at every boot
// ---------------------------------------------------------------------------

#let when-head(e, title, sub) = align(center, stack(
  spacing: 3pt,
  text(size: 12pt, weight: "bold")[#icon(e, size: 13pt) #title],
  text(size: 8.5pt, fill: luma(90), sub),
))
#let when-card(c, body) = block(
  width: 100%,
  height: 46pt,
  inset: (x: 8pt, y: 6pt),
  radius: 5pt,
  fill: c.fill,
  stroke: 1pt + c.stroke,
  align(center + horizon, text(size: 10pt, body)),
)

#slide[
  == Now or at Every Boot?
  `start` and `enable` are different things

  #grid(
    columns: (92pt, 1fr, 1fr),
    column-gutter: 8pt,
    row-gutter: 8pt,
    align: (right + horizon, center, center),
    [],
    when-head("⚡", [now], [until it stops or the reboot]),
    when-head("💾", [at every boot], [does *not* touch it now]),
    text(size: 11pt)[*on* ✅],
    uncover("1-", when-card(svc-c)[`sudo systemctl start hello`]),
    uncover("2-", when-card(svc-c)[`sudo systemctl enable hello`]),
    text(size: 11pt)[*off* ⛔],
    uncover("3-", when-card(off-c)[`sudo systemctl stop hello`]),
    uncover("4-", when-card(off-c)[`sudo systemctl disable hello`]),
  )
  #v(0.5em)
  #uncover("5-")[
    #align(center)[both at once: #h(0.5em) `sudo systemctl enable --now hello` #h(1em) `sudo systemctl disable --now hello`]
  ]

  #v(0.3em)
  #only(1)[💡 `start`: it runs now, but after a reboot it does not start again]
  #only(2)[💡 `enable`: it starts at the next boot, but it does *not* start now]
  #only(3)[💡 `stop`: it stops now; an enabled service starts again at the next boot (or at a connection, with a socket)]
  #only(4)[💡 `disable`: no link, no start at boot by itself (another unit may want it); if it runs, it keeps running]
  #only(5)[💡 `--now`: `enable` + `start`, `disable` + `stop`]
]


// ---------------------------------------------------------------------------
// Listing
// ---------------------------------------------------------------------------

// real output (the Fedora lab VM): the services that run now, cut
#let units-lines = (
  "$ systemctl list-units --type=service --state=running | cut -c1-60",
  tab((36, 7, 7, 8), (none, "  UNIT"), (none, "LOAD"), ("act", "ACTIVE"), ("act", "SUB")) + ((none, "DE"),),
  ((none, "  ..."),),
  tab((36, 7, 7, 8), (none, "  chronyd.service"), ("load", "loaded"), ("act", "active"), ("act", "running")) + ((none, "NT"),),
  tab((36, 7, 7, 8), (none, "  crond.service"), ("load", "loaded"), ("act", "active"), ("act", "running")) + ((none, "Co"),),
  tab((36, 7, 7, 8), (none, "  dbus-broker.service"), ("load", "loaded"), ("act", "active"), ("act", "running")) + ((none, "D-"),),
  tab((36, 7, 7, 8), (none, "  firewalld.service"), ("load", "loaded"), ("act", "active"), ("act", "running")) + ((none, "fi"),),
  ((none, "  ..."),),
  tab((36, 7, 7, 8), (none, "  NetworkManager.service"), ("load", "loaded"), ("act", "active"), ("act", "running")) + ((none, "Ne"),),
  ((none, "  ..."),),
  ((none, "28 loaded units listed."),),
)
// real output (the Fedora lab VM): every installed service, cut
#let files-lines = (
  "$ systemctl list-unit-files --type=service",
  tab((32, 12), (none, "UNIT FILE"), ("state", "STATE")) + ((none, "PRESET"),),
  ((none, "..."),),
  tab((32, 12), (none, "chronyd.service"), ("en", "enabled")) + ((none, "enabled"),),
  ((none, "..."),),
  tab((32, 12), (none, "NetworkManager.service"), ("en", "enabled")) + ((none, "enabled"),),
  ((none, "..."),),
  tab((32, 12), (none, "nftables.service"), ("dis", "disabled")) + ((none, "disabled"),),
  ((none, "..."),),
  tab((32, 12), (none, "systemd-hostnamed.service"), ("static", "static")) + ((none, "-"),),
  ((none, "..."),),
)

#slide[
  == Listing the Services
  what runs now, and what starts at boot

  // the terminal keeps the same height on every step, so the card under it
  // does not move
  #let term(lines, keys) = parts-terminal(lines, hl: ((keys, ip-peach),), size: 0.84em)
  #block(height: 134pt, {
    only(1, term(units-lines, ()))
    only(2, term(units-lines, ("act",)))
    only(3, term(files-lines, ("state",)))
    only(4, term(files-lines, ("en", "dis")))
    only(5, term(files-lines, ("static",)))
    only(6, term(files-lines, ()))
  })
  #place(bottom + left, block(width: 100%)[
    #set text(size: 0.85em)
    #only(1)[#explain([`list-units`: what systemd has loaded *now*], ([`--type=service`], [only the services, not the other units]), ([`--state=running`], [only those that run; `cut`: the first 60 characters]))]
    #only(2)[#explain([`ACTIVE` and `SUB`: the state, as in `systemctl status`], ([`active running`], [a process runs]), ([`active exited`], [done: a `oneshot` with `RemainAfterExit=yes`]))]
    #only(3)[#explain([`list-unit-files`: every installed unit file, running or not], ([`STATE`], [will it start at boot?]), ([`PRESET`], [what the distribution chose for it]))]
    #only(4)[#explain([`enabled` / `disabled`], ([`enabled`], [there is a link: it starts at boot (`systemctl enable`)]), ([`disabled`], [no link: it waits (`systemctl disable`)]))]
    #only(5)[#explain([`static`: no `[Install]` section], ([why], [it cannot be enabled: it starts when needed (`systemd-hostnamed`: when a program asks for it, D-Bus)]))]
    #only(6)[#explain([`masked`: forbidden], ([how], [`systemctl mask`: nobody can start it, not even by hand; `unmask` undoes it (none on the lab VM)]))]
  ])
]

