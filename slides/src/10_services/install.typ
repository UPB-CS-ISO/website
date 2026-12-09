#import "/src/slides.typ": *
#import "common.typ": *

// How a service is started at boot: the target does not name it, a link in
// the target's .wants/ folder does; [Install] says where the link goes, and
// systemctl enable makes it.

#slide[
  = Boot Dependencies #text(size: 10pt, weight: "regular")[\ _`[Install]`, `WantedBy=` and `systemctl enable`_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3.3 - _systemd Configuration_
      - Section 6.3.6 - _systemd Dependencies_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// Who wants NetworkManager?
// ---------------------------------------------------------------------------

// the real multi-user.target of systemd, without its license comment
#let mu-target = ```ini
[Unit]
Description=Multi-User System
Documentation=man:systemd.special(7)
Requires=basic.target
Conflicts=rescue.service rescue.target
After=basic.target rescue.service rescue.target
AllowIsolate=yes
```

// the folder that answers "who wants NetworkManager?", drawn like tree;
// the target's name in blue (as in the title of its file), the links in orange
#let wants-tree = block(
  width: 100%,
  radius: 5pt,
  fill: sd-c.fill.lighten(55%),
  stroke: 1pt + sd-c.stroke,
  inset: (x: 9pt, y: 8pt),
  {
    set text(font: "DejaVu Sans Mono", size: 7.6pt)
    set par(leading: 0.85em)
    [/etc/systemd/system/]
    linebreak()
    [└── ] + tok("dep", "multi-user.target") + h(0.15em) + ".wants/"
    linebreak()
    h(2.4em) + [├── ] + tok("target", "NetworkManager.service") + h(0.3em) + " -> /usr/lib/..."
    linebreak()
    h(2.4em) + [└── ] + tok("target", "sshd.service") + h(0.3em) + " -> /usr/lib/..."
  },
)

// the line systemd reads from the links, under the target's file: dashed,
// as it is not in the file
#let ghost-line = block(
  width: 100%,
  radius: (bottom: 5pt),
  fill: hl-bg,
  stroke: (paint: hl, thickness: 1pt, dash: "dashed"),
  inset: (x: 9pt, y: 7pt),
  {
    text(font: "DejaVu Sans Mono", size: 7.6pt)[Wants=#h(0.3em)#tok("target", "NetworkManager.service")#h(0.6em)#tok("target", "sshd.service")]
    v(0.1em)
    text(size: 7.5pt, fill: hl, style: "italic")[read from the links, as if it were here: the file does not change]
  },
)

#slide[
  == Who Wants NetworkManager?
  `multi-user.target` starts it at every boot, but its file never names it

  #toolbox.side-by-side(columns: (1fr, 1fr), gutter: 1.4em)[
    #text(size: 8.5pt, weight: "bold", fill: accent)[📦 the target, from the systemd package]
    #v(-0.2em)
    #{
      set text(size: 0.72em)
      code-file(
        [/usr/lib/systemd/system/#h(0.15em)#only("1-2")[multi-user.target]#only("3-")[#tok("dep", "multi-user.target")]],
        mu-target,
      )
    }
    #v(-0.62em)
    #uncover("4-")[#ghost-line]
  ][
    #uncover("2-")[
      #block(width: 100%, inset: (x: 9pt, y: 7pt), radius: 5pt, fill: rgb("ffebee"), stroke: (left: 3pt + bad-color), text(size: 9pt)[
        ❓ no `Wants=NetworkManager.service` in it: \ who tells systemd to start NetworkManager?
      ])
    ]
    #v(0.5em)
    #uncover("3-")[
      #text(size: 8.5pt, weight: "bold", fill: accent)[📂 the answer: a folder in *your* `/etc`]
      #v(-0.2em)
      #wants-tree
      #v(-0.3em)
      #text(size: 7.5pt, fill: luma(90), style: "italic")[the *same name* as the target, plus `.wants`; each entry is a link to a unit file]
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a target is a unit file too: here is all of it]
    #only(2)[💡 it requires `basic.target`, and that is all; not one service of yours]
    #only(3)[💡 systemd looks for `multi-user.target.wants/` in `/etc/systemd/system/` (and in `/usr/lib/...`)]
    #only(4)[💡 every link in `<unit>.wants/` is one more `Wants=` line of `<unit>`]
  ])
]

// ---------------------------------------------------------------------------
// Where the files are
// ---------------------------------------------------------------------------

// the "where" drawing: two folders drawn as file trees (like the output of
// tree, with drawn branches); a link is orange (🔗), with a curved arrow to
// the file it points to
#let ch = 4.82pt   // the width of a character of DejaVu Sans Mono at 8pt
#let icon-w = 14pt // the width of an icon and its space
#let row-h = 18pt
// the top of row r, and its middle
#let ry(r) = 6pt + r * row-h
#let rm(r) = ry(r) + 5pt
// an entry of the tree at x, on row r: icon, name; it ends at ent-end(x, name)
#let entry(x, r, icon, name, link: false, bold: false) = at(x, ry(r) - 1pt, text(size: 8pt)[#text(size: 9.5pt, icon)#h(2pt)#text(
    font: "DejaVu Sans Mono",
    fill: if link { hl.darken(10%) } else { luma(15) },
    weight: if link or bold { "bold" } else { "regular" },
    name,
  )])
#let ent-end(x, name) = x + icon-w + name.len() * ch
// the branches of a folder: from its icon at x on row r, down to the rows of
// its entries (a vertical line and one short line per entry)
#let branches(x, r, kids) = {
  let st = 0.8pt + luma(120)
  wire((x + 4pt, rm(r) + 6pt), (x + 4pt, rm(kids.last())), stroke: st)
  for k in kids { wire((x + 4pt, rm(k)), (x + 16pt, rm(k)), stroke: st) }
}
// a curved arrow from a to b, through the control points c1 and c2
#let link-arrow(a, c1, c2, b, color: hl) = {
  let h = 5.5
  let dx = (b.at(0) - c2.at(0)).pt()
  let dy = (b.at(1) - c2.at(1)).pt()
  let len = calc.sqrt(dx * dx + dy * dy)
  let (ux, uy) = (dx / len, dy / len)
  let base = (b.at(0) - ux * h * 1pt, b.at(1) - uy * h * 1pt)
  place(top + left, curve(stroke: (paint: color, thickness: 1.3pt, cap: "round"), curve.move(a), curve.cubic(c1, c2, base)))
  place(top + left, polygon(
    fill: color,
    (b.at(0), b.at(1)),
    (base.at(0) - uy * h * 0.6pt, base.at(1) + ux * h * 0.6pt),
    (base.at(0) + uy * h * 0.6pt, base.at(1) - ux * h * 0.6pt),
  ))
}
// the card behind a tree, and its caption at the bottom
#let tree-panel(x, w, c, caption) = {
  at(x, 0pt, box(width: w, height: 150pt, radius: 6pt, fill: c.fill.lighten(55%), stroke: 1pt + c.stroke))
  at(x, 135pt, box(width: w, align(center, text(size: 8pt, fill: luma(60), caption))))
}

#slide[
  == Where the Files Are
  the packages bring the unit files; your choices are links in `/etc`, to those files

  #let lx = 10pt  // the folder /usr/lib
  #let rx = 280pt // the folder /etc
  #drawing(width: 480pt, height: 150pt)[
    // /usr/lib: the files of the packages
    #tree-panel(0pt, 212pt, file-c, [📦 from the packages (`dnf install`)])
    #entry(lx, 0, "📁", "/usr/lib/systemd/system/", bold: true)
    #only(1, branches(lx, 0, (1, 2, 3, 4)))
    #only("2-", branches(lx, 0, (1, 2, 3, 4, 5)))
    #entry(lx + 22pt, 1, "📄", "multi-user.target")
    #entry(lx + 22pt, 2, "📄", "NetworkManager.service")
    #entry(lx + 22pt, 3, "📄", "sshd.service")
    #entry(lx + 22pt, 4, "📄", "systemd-logind.service")
    #uncover("2-")[
      #entry(lx + 22pt, 5, "📁", "multi-user.target.wants/", bold: true)
      #branches(lx + 22pt, 5, (6,))
      #entry(lx + 44pt, 6, "🔗", "systemd-logind.service", link: true)
      #link-arrow(
        (ent-end(lx + 44pt, "systemd-logind.service") + 4pt, rm(6)),
        (204pt, rm(6)), (204pt, rm(4)),
        (ent-end(lx + 22pt, "systemd-logind.service") + 4pt, rm(4)),
      )
    ]

    // /etc: yours
    #uncover("3-")[
      #tree-panel(268pt, 212pt, sd-c, [✍️ yours: your units, and the links of `enable`])
      #entry(rx, 0, "📁", "/etc/systemd/system/", bold: true)
      #branches(rx, 0, (1, 2))
      #entry(rx + 22pt, 1, "📄", "hello.service")
      #entry(rx + 22pt, 2, "📁", "multi-user.target.wants/", bold: true)
      #branches(rx + 22pt, 2, (3, 4, 5))
      #entry(rx + 44pt, 3, "🔗", "NetworkManager.service", link: true)
      #entry(rx + 44pt, 4, "🔗", "sshd.service", link: true)
      #entry(rx + 44pt, 5, "🔗", "hello.service", link: true)
      // to the files of the packages, across
      #link-arrow((rx + 42pt, rm(3)), (240pt, rm(3)), (228pt, rm(2)), (ent-end(lx + 22pt, "NetworkManager.service") + 4pt, rm(2)))
      #link-arrow((rx + 42pt, rm(4)), (240pt, rm(4)), (228pt, rm(3)), (ent-end(lx + 22pt, "sshd.service") + 4pt, rm(3)))
      // to your own file, around the right side
      #link-arrow(
        (ent-end(rx + 44pt, "hello.service") + 4pt, rm(5)),
        (472pt, rm(5)), (472pt, rm(1)),
        (ent-end(rx + 22pt, "hello.service") + 4pt, rm(1)),
      )
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `dnf install` puts the unit files here: the target and the services, each from its own package]
    #only(2)[💡 a package may bring links too (🔗): these are always wanted, you cannot `disable` them]
    #only(3)[💡 your folder: your own units, and a link (🔗) for each unit *you* want at boot, to its file]
  ])
]

// ---------------------------------------------------------------------------
// Why [Install]
// ---------------------------------------------------------------------------

#slide[
  == Why `[Install]`?
  the target does not know the services; each service says where it belongs

  #drawing(width: 480pt, height: 176pt)[
    #node(165pt, 0pt, 150pt, [`multi-user.target`], sub: [from the systemd package], c: unit-c.target, h: 34pt)
    #let pkgs = (([NetworkManager], "NetworkManager.service"), ([openssh-server], "sshd.service"), ([you], "hello.service"))
    #for (i, (pkg, unit-name)) in pkgs.enumerate() {
      let x = i * 165pt
      node(x, 92pt, 150pt, raw(unit-name), sub: [📦 #pkg], c: svc-c, h: 34pt)
    }
    // the wrong way: every package changes the target
    #only(1)[
      #for i in range(3) { draw-arrow((i * 165pt + 75pt, 90pt), (240pt, 36pt), color: bad-color, thickness: 1.2pt) }
      #at(330pt, 44pt, box(width: 150pt, text(size: 8pt, fill: bad-color)[❌ each package adds its line to `multi-user.target`: three packages, one file]))
    ]
    // the right way: each service says where it belongs
    #only("2-")[
      #for i in range(3) {
        at(i * 165pt, 132pt, box(width: 150pt, height: 18pt, radius: 3pt, fill: white, stroke: 0.8pt + unit-c.target.stroke, align(center + horizon, text(size: 7pt)[`[Install]` `WantedBy=multi-user.target`])))
      }
      #at(330pt, 44pt, box(width: 150pt, text(size: 8pt, fill: ok-color)[✅ the target file never changes; every service carries its own `WantedBy=`]))
    ]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 without `[Install]`, every package would edit the same file: updates would undo each other]
    #only(2)[💡 with `[Install]`: the service brings its file and *says* which target should want it; *you* decide if it does]
  ])
]

// ---------------------------------------------------------------------------
// [Unit] and [Install]
// ---------------------------------------------------------------------------

// a note card of the [Install] slide
#let install-card(c, body) = box(
  width: 100%,
  radius: 5pt,
  fill: c.fill.lighten(40%),
  stroke: 1pt + c.stroke,
  inset: 8pt,
  text(size: 8.5pt, body),
)

#slide[
  == `Wants=` or `WantedBy=`?
  `[Unit]` is used every time the unit starts; `[Install]` only by `enable` and `disable`

  #toolbox.side-by-side(columns: (5fr, 6fr), gutter: 1em)[
    #set text(size: 0.66em)
    #debug-code(name: "NetworkManager.service (shortened)", (
      (4, 5, 6, 7),
      (17, 18),
    ))[#nm-unit]
  ][
    #only(1)[#install-card(unit-c.service)[
      📇 *`[Unit]`: always used* \
      #v(2pt)
      every time NetworkManager starts, systemd starts `network.target` (`Wants=`) and `dbus` (`BindsTo=`), and waits for `dbus` (`After=`)
    ]]
    #only("2-")[#install-card(unit-c.target)[
      🎯 *`[Install]`: not used when it starts* \
      #v(2pt)
      only #cmd("systemctl enable") and #cmd("systemctl disable") read it
    ]]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `[Unit]` describes the unit itself: what it needs and its order; it always applies]
    #only(2)[💡 `WantedBy=` is not a dependency of NetworkManager: it is a *suggestion* for `enable`]
  ])
]

// ---------------------------------------------------------------------------
// What enable does
// ---------------------------------------------------------------------------

// the [Install] section of NetworkManager.service (from NetworkManager,
// the same on Fedora and Ubuntu), shortened: without its Also= lines,
// explained on the next slide
#let nm-install = ```ini
[Install]
WantedBy=multi-user.target
```
// /etc/systemd/system/ after enable, then after disable
#let enable-trees = (
  ```
  /etc/systemd/system/
  └── multi-user.target.wants/
      ├── NetworkManager.service -> ...
      └── ...
  ```,
  ```
  /etc/systemd/system/
  └── multi-user.target.wants/
      └── ...
  ```,
)

#slide[
  == What `enable` Does
  it reads `[Install]` and makes *links*; it starts nothing

  // the command of the step, big, with its real output (shortened) under it
  #let big-cmd(c, ..out) = block(width: 100%, height: 44pt, inset: (x: 10pt, y: 6pt), radius: 4pt, fill: luma(240), {
    text(size: 12.5pt)[#text(fill: luma(120), font: "DejaVu Sans Mono")[\$] #cmd(c)]
    v(-2pt)
    set par(leading: 0.4em)
    text(font: "DejaVu Sans Mono", size: 6.6pt, fill: luma(90), out.pos().join(linebreak()))
  })
  #only(1, big-cmd("sudo systemctl enable NetworkManager", "Created symlink '/etc/systemd/system/multi-user.target.wants/NetworkManager.service' → '/usr/lib/...'", "..."))
  #only(2, big-cmd("sudo systemctl disable NetworkManager", "Removed '/etc/systemd/system/multi-user.target.wants/NetworkManager.service'.", "..."))
  #v(0.2em)
  #toolbox.side-by-side(columns: (4fr, 5fr), gutter: 1em)[
    #block(height: 46pt, {
      set text(size: 0.7em)
      debug-code(name: "NetworkManager.service: [Install] (part)", ((2,), ()))[#nm-install]
    })
    #set text(size: 0.8em)
    #only(1)[#explain([🔗 `enable`: makes a link], ([reads], [`WantedBy=multi-user.target`]), ([link], [in `multi-user.target.wants/`]))]
    #only(2)[#explain([✂️ `disable`: deletes the links], ([delete], [the links to it]), ([others], [the other links stay]))]
  ][
    #v(4pt)
    #tree-text(size: 9pt)[#tree-steps(enable-trees)]
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 `WantedBy=` becomes a link; the unit file does not change]
    #only(2)[💡 `enable` and `disable` only change links; starting and stopping are `start` and `stop` (Managing Services)]
  ])
]

// ---------------------------------------------------------------------------
// Also=: enable a helper too
// (real files and output: NetworkManager on the Fedora 44 lab VM)
// ---------------------------------------------------------------------------

// a part of a unit file, placed in a drawing
#let unit-part(x, y, w, name, steps, body) = at(x, y, block(width: w, {
  set text(size: 0.7em)
  debug-code(name: name, steps, body)
}))

// a folder of links, drawn like tree, placed in a drawing
#let links-box(x, y, w, body) = at(x, y, block(
  width: w,
  radius: 4pt,
  fill: sd-c.fill.lighten(55%),
  stroke: 1pt + sd-c.stroke,
  inset: 6pt,
  tree-text(size: 7.6pt, body),
))

#slide[
  == `Also=`: Enable a Helper Too
  one `enable`, two units: NetworkManager comes with a helper that must be enabled with it

  #drawing(width: 480pt, height: 130pt)[
    #at(0pt, 0pt, text(size: 8pt, weight: "bold", fill: accent)[📦 two units of the NetworkManager package])
    #unit-part(0pt, 14pt, 262pt, "NetworkManager.service: [Install] (part)", ((), (1,), (2,), ()), ```ini
    WantedBy=multi-user.target
    Also=NetworkManager-wait-online.service
    ```)
    #unit-part(0pt, 84pt, 262pt, "NetworkManager-wait-online.service: [Install]", ((), (), (1,), ()), ```ini
    WantedBy=network-online.target
    ```)
    #at(0pt, 122pt, text(size: 7pt, fill: luma(80), style: "italic")[the helper: it waits until the network is up, then ends (`nm-online`)])

    #uncover("2-")[
      #draw-arrow((262pt, 38pt), (296pt, 38pt), color: hl)
      #links-box(298pt, 24pt, 182pt, ```
      multi-user.target.wants/
      └── NetworkManager.service
      ```)
    ]
    #uncover("3-")[
      #draw-arrow((200pt, 58pt), (200pt, 82pt), color: hl)
      #at(206pt, 62pt, text(size: 7pt, fill: hl, weight: "bold")[enable it too])
      #draw-arrow((262pt, 108pt), (296pt, 108pt), color: hl)
      #links-box(298pt, 90pt, 182pt, ```
      network-online.target.wants/
      └── NetworkManager-wait-online.service
      ```)
    ]
  ]

  #uncover("4-")[
    #block({
      set text(size: 0.66em)
      ```terminal
      $ sudo systemctl enable NetworkManager
      Created symlink '/etc/systemd/system/multi-user.target.wants/NetworkManager.service' → ...
      ...
      Created symlink '/etc/systemd/system/network-online.target.wants/NetworkManager-wait-online.service' → ...
      ```
    })
  ]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a helper: services that need the network at boot wait for it (`After=network-online.target`)]
    #only(2)[💡 `enable` reads `WantedBy=` of NetworkManager: the first link, as before]
    #only(3)[💡 `Also=`: "enable this one too": `enable` reads *its* `[Install]`, and its `WantedBy=` makes the second link]
    #only(4)[💡 one command, two links, as if you enabled both units; `disable` removes both]
  ])
]
