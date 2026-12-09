#import "/src/slides.typ": *
#import "common.typ": *

// connecting to Wi-Fi with nmcli, moved from 09 - Network Infrastructure

#section-cover([Wi-Fi Connections], [connect, disconnect, saved connections], layers: ("link",), note: [`nmcli`])

#slide[
  == Bibliography
  for this section

  + #ward
    - Chapter 9 - _Understanding Your Network and Its Configuration_
      - Section 9.13 - _Network Configuration Managers_
  + #uso-book
    - Chapter 11 - _Rețelistică și Internet_
]

// a word of the command (not of the output) in an explanation: monospace in
// the accent color, without the highlight of the output parts (the command
// itself is never highlighted)
#let cmd-term(s) = text(font: "DejaVu Sans Mono", size: 0.9em, fill: accent, weight: "bold", s)

// `nmcli device wifi connect`, disconnect, connect back, radio off and on
#let uuid = "6e2c8d5b-1f0a-4c3e-9b7d-2a51c0e8f913"
#let activated = ((none, "Device '"), ("dev", "wlp2s0"), (none, "' successfully activated with '"), ("uuid", uuid), (none, "'."))
#let con-steps = (
  (
    lines: ("$ nmcli device wifi connect HomeWiFi password 'my secret' ifname wlp2s0", activated),
    keys: ("uuid",),
    body: explain(
      [*connect* the card `wlp2s0` to the `HomeWiFi` network],
      (cmd-term("ifname wlp2s0"), [in the command: which Wi-Fi card to use; without it, `nmcli` picks one for you]),
      ([`6e2c8d5b-...`], [a *connection* is saved, with this ID: next time the card connects by itself]),
    ),
  ),
  (
    // the same shell, continued after the connect
    lines: (
      "$ nmcli device wifi connect HomeWiFi password 'my secret' ifname wlp2s0",
      activated,
      "$ nmcli device disconnect wlp2s0",
      ((none, "Device '"), ("dev2", "wlp2s0"), (none, "' successfully "), ("off", "disconnected"), (none, ".")),
    ),
    keys: ("off",),
    body: explain(
      [*disconnect* the card],
      (cmd-term("wlp2s0"), [in the command: here the name of the card is *required*]),
      ([`disconnected`], [only this card; the connection stays saved]),
    ),
  ),
  (
    lines: ("$ nmcli device connect wlp2s0", activated),
    keys: ("uuid",),
    body: explain(
      [*connect back*],
      (cmd-term("wlp2s0"), [in the command: here the name of the card is *required*]),
      ([`6e2c8d5b-...`], [the same saved connection: no password needed]),
    ),
  ),
  (
    lines: (
      "$ nmcli connection show",
      ..(
        ("NAME", "UUID", "TYPE", "DEVICE"),
        ("HomeWiFi", uuid, "wifi", "wlp2s0"),
        ("lo", "8d3b5f0e-6a41-4d2c-9e7b-1c0a2f4d6e85", "loopback", "lo"),
        ("CafeFree", "3f1d7c92-b5e4-4a08-8c6d-9e2f0a1b7c43", "wifi", "--"),
        ("Wired connection 1", "b7e2a419-0c5d-3f86-a1e4-6d9c2b8f0e57", "ethernet", "--"),
      ).map(((n, u, t, d)) => tab((20, 38, 10, 7), ("name", n), (none, u), (none, t), ("device", d))),
    ),
    keys: ("name", "device"),
    body: explain(
      [the *saved connections*],
      ([*NAME*], [the name to use in commands]),
      ([*DEVICE*], [the card that uses it now; `--`: not in use]),
    ),
  ),
  (
    lines: (
      "$ nmcli connection up CafeFree ifname wlp2s0",
      ((none, "Connection "), ("ok", "successfully activated"), (none, " (D-Bus active path:")),
      ((none, "/org/freedesktop/NetworkManager/ActiveConnection/7)"),),
    ),
    keys: ("ok",),
    body: explain(
      [*pick* a saved connection],
      (cmd-term("up CafeFree"), [connect with the saved connection `CafeFree`; `down` disconnects it]),
      (cmd-term("ifname wlp2s0"), [which Wi-Fi card to use; without it, `nmcli` picks one for you]),
    ),
  ),
  (
    lines: (
      "$ nmcli connection up HomeWiFi ifname wlp0s20f0u2",
      ((none, "Connection "), ("ok", "successfully activated"), (none, " (D-Bus active path:")),
      ((none, "/org/freedesktop/NetworkManager/ActiveConnection/8)"),),
    ),
    keys: ("ok",),
    body: explain(
      [after plugging in a *USB Wi-Fi dongle*: the same connection on *another Wi-Fi card*],
      (cmd-term("wlp0s20f0u2"), [the dongle: `u2` is USB port 2; the saved connection works on it too]),
    ),
  ),
  (
    lines: (
      "$ nmcli connection up HomeWiFi ifname enp0s31f6",
      ((none, "Error: Connection activation failed: No suitable device"),),
      ((none, "found for this connection (device enp0s31f6 not available"),),
      ((none, "because profile is not compatible with device"),),
      ((none, "("), ("bad", "mismatching connection type"), (none, "))."),),
    ),
    keys: ("bad",),
    body: explain(
      [the same connection on the *Ethernet card*],
      (cmd-term("enp0s31f6"), [refused: a Wi-Fi connection needs a Wi-Fi card]),
    ),
  ),
  (
    lines: (
      "$ nmcli radio wifi off",
      "$ nmcli radio wifi",
      (("radio", "disabled"),),
      "$ nmcli radio wifi on",
    ),
    keys: ("radio",),
    body: explain(
      [turn the Wi-Fi *radio* off and on],
      (cmd-term("radio wifi"), [no card name: *all* the Wi-Fi cards; only Wi-Fi, not airplane mode (`nmcli radio all off`)]),
      ([`disabled`], [the radio is off]),
    ),
  ),
)

// the steps of a slide: a terminal and an explanation for each step
#let con-slide(steps) = for (i, st) in steps.enumerate() {
  only(i + 1)[
    #parts-terminal(st.lines, hl: ((st.keys, ip-peach),), size: 1em)
    #st.body
  ]
}

#slide[
  == Connecting to Wi-Fi
  choose the network, type the password

  #con-slide(con-steps.slice(0, 2))
]

#slide[
  == Reconnecting to Wi-Fi
  to the previously connected network

  #con-slide(con-steps.slice(2, 3))
]

#slide[
  == Listing Connections
  the settings `nmcli` saved

  #con-slide(con-steps.slice(3, 4))
]

#slide[
  == Activating a Connection
  a saved connection, on the card you choose

  #con-slide(con-steps.slice(4, 7))
]

#slide[
  == Wi-Fi Radio
  turn all the Wi-Fi cards off and on

  #con-slide(con-steps.slice(7))
]
