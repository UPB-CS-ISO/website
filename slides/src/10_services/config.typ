#import "/src/slides.typ": *
#import "common.typ": *

#slide[
  = Configuring Services #text(size: 10pt, weight: "regular")[\ _how systemd runs it, and what it does_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3.3 - _systemd Configuration_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// Two kinds of configuration
// ---------------------------------------------------------------------------

#slide[
  == Two Kinds of Configuration
  one file for systemd, one (or more) for the program

  #drawing(width: 480pt, height: 176pt)[
    // how to run it
    #at(0pt, 0pt, text(size: 9pt, weight: "bold", fill: accent)[1. how to *run* it])
    #node(0pt, 16pt, 170pt, [📄 `NetworkManager.service`], sub: [the unit file], c: file-c)
    #v-arrow(85pt, 52pt, 74pt, body: [reads])
    #node(0pt, 76pt, 170pt, [systemd], sub: [PID 1], c: sd-c)
    #at(0pt, 116pt, box(width: 170pt, text(size: 7.5pt)[the command, the user, the dependencies, restart or not, limits]))

    #uncover("2-")[
      #h-arrow(172pt, 296pt, 93pt, body: [fork + exec])
      #node(298pt, 76pt, 182pt, [NetworkManager], sub: [the service], c: svc-c)
    ]

    // what it does
    #uncover("3-")[
      #at(298pt, 0pt, text(size: 9pt, weight: "bold", fill: accent)[2. what it *does*])
      #node(298pt, 16pt, 182pt, [📄 `NetworkManager.conf`], sub: [in `/etc/NetworkManager/`], c: file-c)
      #v-arrow(389pt, 52pt, 74pt, body: [reads])
      #at(298pt, 116pt, box(width: 182pt, text(size: 7.5pt)[its own settings: which devices, which plugins; the saved connections are in other files, next to it]))
    ]

    #uncover("4-")[
      #at(0pt, 146pt, box(width: 170pt, height: 28pt, radius: 3pt, stroke: 0.8pt + hl, fill: hl-bg, inset: 4pt, align(horizon, text(size: 7.5pt)[changed? `systemctl daemon-reload`, \ then `systemctl restart`])))
      #at(298pt, 146pt, box(width: 182pt, height: 28pt, radius: 3pt, stroke: 0.8pt + hl, fill: hl-bg, inset: 4pt, align(horizon, text(size: 7.5pt)[changed? `systemctl reload` \ (or `restart`, if it cannot reload)])))
    ]
  ]

  #only(1)[💡 the *unit file* tells systemd how to start the program]
  #only(2)[💡 systemd starts the program, with the settings of the unit file]
  #only(3)[💡 the *program* reads its own configuration files, usually in `/etc`]
  #only(4)[💡 a service reads its files when it starts: after a change, tell it to read them again]
]

#slide[
  == The Program's Files
  every service has its own configuration, usually in `/etc`

  #toolbox.side-by-side(columns: (1fr, 1fr), gutter: 1em)[
    #set text(size: 0.72em)
    #code-file("/etc/NetworkManager/NetworkManager.conf (part)")[```ini
    # Configuration file for NetworkManager.
    ...
    [main]
    #plugins=keyfile,ifcfg-rh

    [logging]
    ...
    #level=TRACE
    #domains=ALL
    ```]
  ][
    #uncover("3-")[
      #set text(size: 0.85em)
      - `#`: a comment; here every setting is commented out, NetworkManager uses its defaults
      - `/etc/ssh/sshd_config`: the SSH server
      - `/etc/systemd/journald.conf`: the journal
      - `man NetworkManager.conf`: every setting
    ]
  ]
  #v(0.2em)
  #block(width: 100%, {
    set text(size: 0.64em)
    reveal-terminal(before: none, lines: (1, 5), full: false)[```terminal
    $ sudo systemctl reload NetworkManager
    $ journalctl -u NetworkManager -n 3
    Dec 08 23:21:06 localhost.localdomain NetworkManager[1630]: <info>  [1796764866.4960] config: signal: SIGHUP (no changes from disk)
    Dec 08 23:21:06 localhost.localdomain NetworkManager[1630]: <info>  [1796764866.4961] dns-mgr: init: dns=systemd-resolved ...
    Dec 08 23:21:06 localhost.localdomain systemd[1]: Reloaded NetworkManager.service - Network Manager.
    ```]
  })

  #v(0.3em)
  #only(1)[💡 change the file, then `reload`: it reads the file again, *without* stopping]
  #only(2)[💡 `ExecReload=` in the unit: NetworkManager read its files again, the *same* process, PID 1630]
  #only(3)[💡 the settings are different for every program: read its manual]
]

// ---------------------------------------------------------------------------
// Drop-ins: change a unit without editing it
// (real files and output: the Fedora 44 lab VM, NetworkManager and hello.service,
// with drop-ins made by `systemctl edit`)
// ---------------------------------------------------------------------------

// where the unit file and its drop-in are, drawn like tree:
// first the package's file, then the drop-in folder (new lines bold)
#let dropin-trees = (
  ```
  /usr/lib/systemd/system/
  └── NetworkManager.service
  ```,
  ```
  /usr/lib/systemd/system/
  └── NetworkManager.service
  /etc/systemd/system/
  └── NetworkManager.service.d/
      └── override.conf
  ```,
)

// a part of the real NetworkManager.service of the package
#let nm-pkg = ```ini
[Service]
Type=dbus
ExecStart=/usr/bin/NetworkManager --no-daemon
Restart=on-failure
```

// the drop-in: turn on the debug messages of NetworkManager
#let nm-dropin = ```ini
[Service]
ExecStart=
ExecStart=/usr/bin/NetworkManager --no-daemon --log-level=DEBUG
```

// a small label above a part of a slide
#let part-title(body) = text(size: 8.5pt, weight: "bold", fill: accent, body)

#slide[
  == Change a Unit Without Editing It
  never touch the package's file: add a _drop-in_, with only the lines you change

  #toolbox.side-by-side(columns: (2fr, 3fr), gutter: 1.2em)[
    #part-title[📂 the files]
    #v(-0.2em)
    #block(width: 100%, height: 60pt, radius: 5pt, fill: luma(245), stroke: 0.8pt + luma(190), inset: 8pt)[
      #tree-text(size: 8pt, tree-steps(dropin-trees))
    ]
    #v(-0.3em)
    #uncover("2-")[#text(size: 7.5pt, fill: luma(90), style: "italic")[the folder: the unit's name + `.d`, with `*.conf` files]]
  ][
    #set text(size: 0.66em)
    #debug-code(name: "/usr/lib/systemd/system/NetworkManager.service (part)", ((), (), (3,), (3,)))[#nm-pkg]
    #v(-0.2em)
    #uncover("2-")[
      #debug-code(name: "/etc/systemd/system/NetworkManager.service.d/override.conf", ((), (), (2, 3), (2, 3)))[#nm-dropin]
    ]
  ]

  #uncover("4-")[
    #block({
      set text(size: 0.6em)
      ```terminal
      $ sudo systemctl edit NetworkManager
      Successfully installed edited file '/etc/systemd/system/NetworkManager.service.d/override.conf'.
      ```
    })
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 ⚠️ this file belongs to the package: `dnf upgrade` replaces it, and your changes are lost]
    #only(2)[💡 your lines go in `/etc`, in a folder named after the unit: the package never touches it]
    #only(3)[💡 systemd reads the unit, then the drop-in: the empty `ExecStart=` forgets the package's command]
    #only(4)[💡 `systemctl edit` makes the folder and the file, opens an editor, then runs `daemon-reload`]
  ])
]

#let dropin-lines = (
  "$ systemctl cat hello",
  (("file", "# /etc/systemd/system/hello.service"),),
  ((none, "..."),),
  ((none, ""),),
  (("file", "# /usr/lib/systemd/system/service.d/10-timeout-abort.conf"),),
  ((none, "..."),),
  ((none, "TimeoutStopFailureMode=abort"),),
  ((none, ""),),
  (("file", "# /etc/systemd/system/hello.service.d/override.conf"),),
  ((none, "[Service]"),),
  (("new", "Environment=GREETING=salut"),),
  "$ sudo systemctl restart hello",
  "$ systemctl status hello",
  ((none, "● hello.service - Say hello every 5 seconds"),),
  ((none, "     Loaded: loaded (/etc/systemd/system/hello.service; enabled; preset: disabled)"),),
  ((none, "    "), ("drop", "Drop-In: /usr/lib/systemd/system/service.d")),
  ((none, "             "), ("drop", "└─10-timeout-abort.conf")),
  ((none, "             "), ("drop", "/etc/systemd/system/hello.service.d")),
  ((none, "             "), ("drop", "└─override.conf")),
  ((none, "..."),),
  ((none, "Dec 08 23:32:47 localhost.localdomain "), ("out", "hello.sh[3109]: salut from localhost.localdomain")),
)

#slide[
  == What systemd Reads
  `systemctl cat`: the unit file *and* its drop-ins, in the order systemd reads them

  #term-steps(dropin-lines, (
    (11, ("file",), explain[every file of the unit, in order: the unit file, a drop-in Fedora adds to every service, yours]),
    (11, ("new",), explain[your drop-in, from `sudo systemctl edit hello`: a variable for `hello.sh`, `${GREETING:-hello}`]),
    (19, ("drop",), explain[`status` lists the drop-ins: the unit is not only its file]),
    (21, ("out",), explain[after a `restart`: the script gets the variable, `salut` instead of `hello`]),
  ), size: 0.6em)
]

// a rule of the drop-ins: what happens to a setting found in both files
#let merge-rule(e, title, examples, body) = block(
  width: 100%,
  radius: 5pt,
  fill: luma(247),
  stroke: 0.8pt + luma(190),
  inset: (x: 8pt, y: 6pt),
  {
    text(size: 9pt, weight: "bold")[#e #title:]
    h(0.3em)
    text(size: 7.5pt)[#examples]
    linebreak()
    text(size: 8pt, body)
  },
)

#slide[
  == Replace or Add?
  a setting can hold *one* value or a *list*: the drop-in replaces the first and adds to the second

  #toolbox.side-by-side(columns: (4fr, 5fr), gutter: 1.2em)[
    #merge-rule("1️⃣", [one value], [`Type=`, `User=`, `Restart=`], [the drop-in's line *wins*])
    #v(-0.3em)
    #merge-rule("📋", [a list], [`ExecStart=`, `Environment=`, `Wants=`, `After=`], [the drop-in's line is *added*; an empty line (`ExecStart=`) clears the list; dependencies (`Wants=`, `After=`) can only be added])
  ][
    #uncover("2-")[
      #set text(size: 0.6em)
      #debug-code(name: "override.conf, ❌ without the empty line", ((), (2,), (2,), ()))[
        ```ini
        [Service]
        ExecStart=/usr/bin/NetworkManager --no-daemon --log-level=DEBUG
        ```
      ]
      #v(-0.2em)
      #text(size: 1.15em)[now the list has *two* commands: a service may have only one]
    ]
  ]

  #v(-0.4em)
  #block({
    set text(size: 0.6em)
    reveal-terminal(start: 3, before: none, lines: (6, 9), full: false)[```terminal
    $ sudo systemctl daemon-reload
    $ sudo systemctl restart NetworkManager
    Failed to restart NetworkManager.service: Unit NetworkManager.service has a bad unit file setting.
    See system logs and 'systemctl status NetworkManager.service' for details.
    $ journalctl -u NetworkManager -n 1
    ... systemd[1]: NetworkManager.service: Service has more than one ExecStart= setting, which is only allowed for Type=oneshot services. Refusing.
    $ sudo systemctl revert NetworkManager
    Removed '/etc/systemd/system/NetworkManager.service.d/override.conf'.
    Removed '/etc/systemd/system/NetworkManager.service.d'.
    ```]
  })

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the list settings are the ones you can write several times in a unit]
    #only(2)[💡 forgot the empty `ExecStart=`: the package's command stays, and yours is added]
    #only(3)[💡 systemd refuses the unit; the old NetworkManager keeps running, untouched]
    #only(4)[💡 `systemctl revert`: delete your drop-ins, back to the package's unit]
  ])
]

// ---------------------------------------------------------------------------
// The edit cycle
// ---------------------------------------------------------------------------

// a step of the cycle, centered on (x, y)
#let cycle-step(x, y, e, name, body, c: (fill: luma(248), stroke: luma(180))) = pin(x, y, box(
  width: 150pt,
  height: 50pt,
  radius: 6pt,
  fill: c.fill,
  stroke: 1pt + c.stroke,
  inset: 5pt,
  align(center + horizon, stack(spacing: 4pt, text(size: 9.5pt, weight: "bold")[#e #name], text(size: 7.5pt, body))),
))

#slide[
  == The Edit Cycle
  every change to a service goes the same way

  #drawing(width: 480pt, height: 176pt)[
    #cycle-step(240pt, 25pt, "✏️", [edit], [`sudo systemctl edit hello` \ or the program's file in `/etc`], c: file-c)
    #uncover("2-")[
      #cycle-step(400pt, 88pt, "🔄", [reload], [unit: `daemon-reload` \ config: `systemctl reload`], c: sd-c)
      #draw-arrow((316pt, 30pt), (400pt, 62pt), color: luma(110))
    ]
    #uncover("3-")[
      #cycle-step(240pt, 151pt, "🚀", [restart], [`sudo systemctl restart hello`], c: svc-c)
      #draw-arrow((400pt, 114pt), (316pt, 146pt), color: luma(110))
    ]
    #uncover("4-")[
      #cycle-step(80pt, 88pt, "🔍", [check], [`systemctl status hello` \ `journalctl -u hello -e`], c: user-c)
      #draw-arrow((164pt, 146pt), (80pt, 114pt), color: luma(110))
      #draw-arrow((80pt, 62pt), (164pt, 30pt), color: hl)
      #label(95pt, 38pt, text(fill: hl)[not right? edit again], size: 7.5pt)
    ]
  ]

  #only(1)[💡 change the unit with a drop-in, or the configuration file of the program]
  #only(2)[💡 a service does not see your change until it reads the file again]
  #only(3)[💡 `restart` when the change is about how it runs (the unit), or when it cannot `reload`]
  #only(4)[💡 *always* check: `status` for the state, `journalctl` for the reason (`-e`: jump to the end)]
]
