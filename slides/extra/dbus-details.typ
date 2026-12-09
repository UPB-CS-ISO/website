#import "/src/slides.typ": *
#import "/src/10_services/common.typ": *

// Cut from 10 - Services (D-Bus section): a message in detail (busctl call)
// and the busctl commands, kept for a deeper lecture.

// ---------------------------------------------------------------------------
// Names and messages
// ---------------------------------------------------------------------------

// the parts of a message: (role, its colors, the text in the command, the
// emoji, the title of its card, what it means); a part is colored from the
// step of its card on
#let who-c = (fill: rgb("d5e8d4"), stroke: rgb("82b366"))
#let where-c = (fill: luma(236), stroke: luma(160))
#let what-c = (fill: rgb("ffe6cc"), stroke: rgb("d79b00"))
#let with-c = (fill: rgb("dae8fc"), stroke: rgb("6c8ebf"))
#let msg-parts = (
  ("who", who-c, "🏢", [to whom], [the *name* of the service on the bus, like a domain name]),
  ("where", where-c, "📍", [where, inside it], [an _object_ of the service and its list of methods; ignore it for now]),
  ("what", what-c, "⚙️", [what], [a _method_: `Reload` reads the configuration again]),
  ("with", with-c, "📦", [with what], [the arguments: `u` a number, `0` its value]),
)
#let part-step = (who: 2, where: 3, what: 4, with: 5)

// a part of the command: colored from its step on, otherwise plain; the box
// is the same in both cases, so nothing moves
#let seg(role, c, body, step) = box(
  fill: if step >= part-step.at(role) { c.fill } else { none },
  stroke: 0.8pt + if step >= part-step.at(role) { c.stroke } else { luma(248) },
  radius: 2pt,
  inset: (x: 2pt, y: 2pt),
  body,
)
// the whole command, as on step `step`
#let msg-command(step) = block(width: 100%, inset: (x: 10pt, y: 8pt), radius: 4pt, fill: luma(248), stroke: 0.6pt + luma(210), {
  set text(font: "DejaVu Sans Mono", size: 9pt)
  set par(leading: 0.9em)
  [#text(fill: luma(120))[\$] #highlight-shell("busctl call") #seg("who", who-c, [org.freedesktop.NetworkManager], step) \\ \
  #h(3em)#seg("where", where-c, [/org/freedesktop/NetworkManager org.freedesktop.NetworkManager], step) \\ \
  #h(3em)#seg("what", what-c, [Reload], step) #seg("with", with-c, [u 0], step)]
})

// the card of a part
#let msg-card(c, e, title, body) = box(
  width: 100%,
  height: 66pt,
  radius: 5pt,
  fill: c.fill.lighten(30%),
  stroke: 1pt + c.stroke,
  inset: 7pt,
  stack(spacing: 6pt, text(size: 9pt, weight: "bold")[#e #title], text(size: 8pt, body)),
)

// a possible reply to the message: a title, a line, a short session
#let reply-card(color, title, body, session) = box(
  width: 100%,
  height: 80pt,
  radius: 5pt,
  fill: color.lighten(92%),
  stroke: 1pt + color,
  inset: 7pt,
  stack(
    spacing: 5pt,
    text(size: 9pt, weight: "bold", fill: color.darken(20%), title),
    text(size: 8pt, body),
    block(width: 100%, text(size: 0.66em, session)),
  ),
)

#slide[
  == A Message
  to *whom*, *what* to do, *with* what

  #for step in range(1, 7) { only(step, msg-command(step)) }

  #v(0.5em)
  #only("-5")[#grid(
    columns: (1fr, 1fr, 1fr, 1fr),
    column-gutter: 6pt,
    ..msg-parts.map(((role, c, e, title, body)) => uncover(str(part-step.at(role)) + "-", msg-card(c, e, title, body))),
  )]
  // the last step: the two possible replies, instead of the cards
  #only(6)[#grid(
    columns: (1fr, 1fr),
    column-gutter: 8pt,
    reply-card(ok-color, [✅ a reply: done], [run with `sudo`: `Reload` returns nothing, the exit code is `0`], ```terminal
    $ sudo busctl call org.freedesktop.NetworkManager ...
    $ echo $?
    0
    ```),
    reply-card(bad-color, [❌ an error reply], [run as a normal user: NetworkManager checks who asks], ```terminal
    $ busctl call org.freedesktop.NetworkManager ...
    Call failed: Not authorized to reload configuration
    ```),
  )]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a real line: `ExecReload=` of `NetworkManager.service`; `systemctl reload NetworkManager` runs it]
    #only(2)[💡 the message goes to the program that took this name on the system bus]
    #only(3)[💡 a service can have many objects (a card, a connection...); here the main one]
    #only(4)[💡 the method is the action: like calling a function, in another program]
    #only(5)[💡 every value has a type: `u` a number, `s` a text, `b` true or false]
    #only(6)[💡 a call always gets an answer: a reply (here empty) or an error, so the sender knows if it worked]
  ])
]

#slide[
  == Looking at the Buses
  `busctl`

  #let bus-cmd(c, body) = block(below: 0.7em, grid(
    columns: (210pt, 1fr),
    column-gutter: 10pt,
    align: horizon,
    box(width: 100%, fill: luma(240), radius: 3pt, inset: (x: 5pt, y: 5pt), text(size: 8pt, cmd(c))),
    text(size: 9.5pt, body),
  ))
  #v(0.5em)
  #uncover("1-")[#bus-cmd("busctl list", [the names on the *system bus*])]
  #uncover("2-")[#bus-cmd("busctl --user list", [the names on *your session bus*])]
  #uncover("3-")[#bus-cmd("sudo busctl monitor", [every message on the system bus, live])]

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 the services, each with its name: `org.freedesktop.NetworkManager`, ...]
    #only(2)[💡 `--user`: the same command, the other bus]
    #only(3)[💡 run it, then `nmcli connection up ...` in another terminal: you see the call, the reply and the signals]
  ])
]
