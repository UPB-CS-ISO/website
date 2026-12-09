#import "/src/slides.typ": *
#import "common.typ": *

#slide[
  = Logs #text(size: 10pt, weight: "regular")[\ _the journal, and `journalctl`_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 7 - _System Configuration: Logging, System Time, Batch Jobs, and Users_
      - Section 7.1 - _System Logging_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// The journal
// ---------------------------------------------------------------------------

// a line of the journal entry card: an emoji, the field, its value
#let jfield(e, name, value) = grid(
  columns: (12pt, 40pt, 1fr),
  align: (center + horizon, left + horizon, left + horizon),
  text(size: 7.5pt, e), text(size: 7pt, weight: "bold", fill: luma(70), name), text(size: 7pt, font: "DejaVu Sans Mono", value),
)

#slide[
  == The Journal
  one place for all the logs of the system

  #drawing(width: 480pt, height: 162pt)[
    // who writes
    #node(0pt, 0pt, 118pt, [⚙️ the services], sub: [what they print], c: svc-c, h: 36pt)
    #node(0pt, 50pt, 118pt, [`systemd` (PID 1)], sub: [started, stopped, failed], c: sd-c, h: 36pt)
    #node(0pt, 100pt, 118pt, [🐧 the kernel], sub: [devices, drivers], c: hw-c, h: 36pt)
    #draw-arrow((120pt, 18pt), (158pt, 56pt), color: luma(110))
    #draw-arrow((120pt, 68pt), (158pt, 66pt), color: luma(110))
    #draw-arrow((120pt, 118pt), (158pt, 76pt), color: luma(110))
    #label(154pt, 20pt, text(fill: luma(90), style: "italic")[stdout, stderr], size: 6.5pt)

    // journald keeps every line, with who, when and how important
    #uncover("2-")[
      #node(160pt, 44pt, 116pt, [📒 `systemd-journald`], sub: [a service, too], c: svc-c, h: 40pt)
      #at(140pt, 96pt, box(width: 160pt, radius: 4pt, fill: white, stroke: 0.8pt + luma(170), inset: 5pt, stack(
        spacing: 3pt,
        text(size: 7.5pt, weight: "bold", fill: accent)[one line of the journal],
        jfield("🕒", [when], [Dec 08 23:21:06]),
        jfield("🏷️", [who], [NetworkManager[1630]]),
        jfield("⚠️", [priority], [info]),
        jfield("💬", [text], [config: signal: SIGHUP]),
      )))
      #wire((218pt, 85pt), (218pt, 95pt), stroke: (paint: luma(150), thickness: 0.8pt, dash: "dotted"))
    ]
    // saved on disk
    #uncover("3-")[
      #h-arrow(278pt, 318pt, 64pt, body: [saves])
      #folder(320pt, 44pt, 160pt, "/var/log/journal/", [💾 binary files, kept after a reboot], c: file-c, h: 40pt)
      #v-arrow(380pt, 85pt, 109pt, body: [reads])
      #node(320pt, 110pt, 120pt, [🔎 `journalctl`], sub: [shows them as text], c: user-c, h: 32pt)
      #label(462pt, 126pt, icon("🧑", size: 16pt))
    ]
    // the old way, on some systems
    #uncover("4-")[
      #at(320pt, 0pt, box(width: 160pt, height: 34pt, radius: 4pt, stroke: (paint: luma(160), thickness: 0.8pt, dash: "dashed"), inset: 5pt, text(size: 7pt, fill: luma(60))[some systems also keep plain text logs: `/var/log/messages` or `/var/log/syslog` (_rsyslog_)]))
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a service writes to `stdout` or `stderr`: systemd sends it to the journal, not to a terminal]
    #only(2)[💡 every line is saved with *when*, *who* wrote it and its *priority* (info, warning, error)]
    #only(3)[💡 the files are not text: you read them with `journalctl`]
    #only(4)[💡 `/var/log` is the folder for the logs, from before the journal]
  ])
]

#slide[
  == Reading the Journal
  `journalctl` and its filters

  #block(width: 100%, {
    set text(size: 0.66em)
    reveal-terminal(before: none, lines: (4,), full: true)[```terminal
    $ journalctl -u NetworkManager -n 3
    Dec 08 23:21:06 localhost.localdomain NetworkManager[1630]: <info>  [1796764866.4960] config: signal: SIGHUP (no changes from disk)
    Dec 08 23:21:06 localhost.localdomain NetworkManager[1630]: <info>  [1796764866.4961] dns-mgr: init: dns=systemd-resolved ...
    Dec 08 23:21:06 localhost.localdomain systemd[1]: Reloaded NetworkManager.service - Network Manager.
    ```]
  })

  #uncover("2-")[
    #block(width: 100%, {
      set text(size: 0.8em)
      set table(inset: (x: 0.5em, y: 0.28em))
      table(
        columns: (auto, 1fr, auto, 1fr),
        stroke: 0.5pt + luma(200),
        [`-u NetworkManager`], [only one unit], [`-n 20`], [the last 20 lines],
        [`-f`], [follow: show new lines as they come], [`-b`], [only since this boot],
        [`-p err`], [only errors (and worse)], [`--since "1 hour ago"`], [only from that time],
      )
    })
  ]

  #v(0.2em)
  #only(1)[💡 `-u`: the unit; `-n 3`: the last 3 lines; the `reload` from before: `SIGHUP`]
  #only(2)[💡 the filters work together: `journalctl -u hello -b -f`; without `sudo` you may see less]
]
