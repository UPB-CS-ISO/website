#import "common.typ": *

#section-cover([DNS Configuration], [how the computer finds a name], layers: ("application",), note: [DNS])

#slide[
  == Bibliography
  for this section

  + #ward
    - Chapter 9 - _Understanding Your Network and Its Configuration_
      - Section 9.14 - _Resolving Hostnames_
  + #tanenbaum
    - Section 7.1 - _DNS, the Domain Name System_
  + #uso-book
    - Section 11.2.2 - _Nume în Internet. DNS_
]

#let name-files = (
  "$ cat /etc/resolv.conf",
  "# This is /run/systemd/resolve/stub-resolv.conf managed by man:systemd-resolved(8).",
  "# Do not edit.",
  ((none, "nameserver "), ("ns", "127.0.0.53")),
  "options edns0 trust-ad",
  "search .",
  "$ cat /etc/hosts",
  "# Loopback entries; do not change.",
  "# For historical reasons, localhost precedes localhost.localdomain:",
  (("host", "127.0.0.1"), (none, "   localhost localhost.localdomain localhost4 localhost4.localdomain4")),
  (("host", "::1"), (none, "         localhost localhost.localdomain localhost6 localhost6.localdomain6")),
  "# See hosts(5) for proper format and other examples:",
  "# 192.168.1.10 foo.example.org foo",
  "# 192.168.1.13 bar.example.org bar",
)

#slide[
  == Where Do Names Come From?

  #only(1)[
    #parts-terminal(name-files.slice(0, 6), hl: ((("ns",), ip-peach),), size: 0.78em)
    #explain(
      [`/etc/resolv.conf`: the DNS server the programs ask],
      ([`127.0.0.53`], [the local `systemd-resolved`, which asks the real DNS server]),
      ([`#`], [a comment: the file is written by `systemd-resolved`, do not edit it]),
    )
  ]
  #only("2-")[
    #parts-terminal(name-files, hl: ((("host",), ip-peach),), size: 0.78em)
    #explain(
      [`/etc/hosts`: names written by hand, checked *before* DNS],
      ([add], [a line `192.168.1.20 printer`, then `ping printer` works]),
    )
  ]
]

// who answers a name: the program, /etc/hosts, systemd-resolved, the DNS server;
// under each one, where it is configured
#let resolve-box(x, e, name, sub, cfg, c: layer-colors.application) = {
  at(x, 20pt, box(width: 100pt, height: 46pt, radius: 5pt, fill: c.fill, stroke: 1pt + c.stroke, align(center + horizon, stack(
    spacing: 3pt,
    text(size: 9pt, weight: "bold")[#icon(e, size: 11pt) #name],
    text(size: 7.5pt, sub),
  ))))
  at(x, 74pt, box(width: 100pt, text(size: 7.5pt, fill: luma(60), cfg)))
}
#let resolve-drawing(n) = drawing(width: 470pt, height: 150pt)[
  #let xs = (0pt, 123pt, 246pt, 369pt)
  #let boxes = (
    ("🦊", [program], [`ping`, Firefox, `ssh`], [asks with `getaddrinfo()`; the order: `/etc/nsswitch.conf`]),
    ("📒", [`/etc/hosts`], [names written by hand], [checked *first*; edit it with `sudo`]),
    ("🧭", [`systemd-resolved`], [`127.0.0.53`, remembers answers], [`/etc/resolv.conf` sends the programs here]),
    ("📖", [DNS server], [`192.168.1.1`, the router], [from *DHCP*, or set by hand with `nmcli`]),
  )
  #label(235pt, 8pt, text(size: 8pt, fill: luma(90))[🔎 `upb.ro`? each one asks the next, until one knows the answer])
  #for (i, (e, name, sub, cfg)) in boxes.enumerate() {
    if i < n {
      resolve-box(xs.at(i), e, name, sub, cfg)
      if i > 0 { draw-arrow((xs.at(i) - 21pt, 43pt), (xs.at(i) - 2pt, 43pt), color: hl, thickness: 1.4pt) }
    }
  }
  #if n >= 4 {
    draw-arrow((419pt, 120pt), (50pt, 120pt), color: ok-color, thickness: 1.4pt)
    label(235pt, 131pt, text(size: 8pt, fill: ok-color)[`141.85.220.33` comes back to the program])
  }
]

#slide[
  == Who Answers a Name?
  four places, and where each one is configured

  #for n in range(1, 4) { only(n, resolve-drawing(n)) }
  #only("4-", resolve-drawing(4))

  #place(bottom + left, block(width: 100%, text(size: 10pt)[
    #only(1, fact("🦊", [a program does not talk to DNS itself: it asks the C library (`getaddrinfo()`)]))
    #only(2, fact("📒", [`/etc/hosts` first: a name written there never reaches DNS]))
    #only(3, fact("🧭", [then `systemd-resolved`, a local service: it remembers the answers (a *cache*)]))
    #only("4-", fact("📖", [it asks the *DNS server* of the card: usually the home router, received with DHCP]))
  ]))
]

#let dns-cfg = (
  "$ resolvectl status wlp2s0",
  "Link 3 (wlp2s0)",
  "    Current Scopes: DNS",
  ((none, "Current DNS Server: "), ("cur", "192.168.1.1")),
  ((none, "       DNS Servers: "), ("cur", "192.168.1.1")),
  "$ sudo nmcli connection modify HomeWiFi \\",
  ((none, "    "), ("dns", "ipv4.dns \"1.1.1.1 8.8.8.8\""), (none, " \\")),
  ((none, "    "), ("auto", "ipv4.ignore-auto-dns yes")),
  "$ sudo nmcli connection up HomeWiFi",
  "$ resolvectl dns wlp2s0",
  ((none, "Link 3 (wlp2s0): "), ("new", "1.1.1.1 8.8.8.8")),
  "$ sudo resolvectl dns wlp2s0 9.9.9.9",
)

#slide[
  == Configuring DNS
  see it with `resolvectl`, change it with `nmcli`

  #let steps = (
    (5, ("cur",), explain(
      [`resolvectl status`: the DNS server of each card],
      ([`192.168.1.1`], [the home router: it came with *DHCP*, together with the IP address]),
    )),
    (9, ("dns", "auto"), explain(
      [💾 *permanent*: in the NetworkManager connection],
      ([`ipv4.dns`], [one or more DNS servers, in order]),
      ([`ignore-auto-dns`], [do not use the DNS server from DHCP]),
      ([`connection up`], [use the new configuration now]),
    )),
    (11, ("new",), explain[`resolvectl dns`: the card uses the new DNS servers]),
    (12, (), explain(
      [⏳ *temporary*: `resolvectl dns` with an address changes it now, until the card reconnects],
      ([Ubuntu], [_netplan_: `nameservers: addresses: [1.1.1.1]`]),
    )),
  )
  #for (i, (n, keys, body)) in steps.enumerate() {
    only(i + 1)[
      #parts-terminal(dns-cfg.slice(0, n), hl: ((keys, ip-peach),), size: 0.8em)
      #body
    ]
  }
]

#let resolv-edit = (
  "$ ls -l /etc/resolv.conf",
  ((none, "lrwxrwxrwx. 1 root root 39 Oct  6 09:12 /etc/resolv.conf -> "), ("link", "../run/systemd/resolve/stub-resolv.conf")),
  "$ echo \"nameserver 1.1.1.1\" | sudo tee /etc/resolv.conf",
  ((none, "nameserver "), ("new", "1.1.1.1")),
  "$ ping -c 1 upb.ro",
  ((none, "PING upb.ro ("), ("ok", "141.85.220.33"), (none, ") 56(84) bytes of data.")),
  "$ sudo nmcli connection up HomeWiFi",
  "Connection successfully activated (D-Bus active path: /org/freedesktop/NetworkManager/ActiveConnection/7)",
  "$ tail -n 3 /etc/resolv.conf",
  ((none, "nameserver "), ("old", "127.0.0.53")),
  "options edns0 trust-ad",
  "search .",
)

#slide[
  == Editing /etc/resolv.conf
  it works, until a service writes it again

  #let bad = (hl: bad-color.lighten(75%), bg: bad-color.lighten(93%), bar: bad-color)
  #let steps = (
    (2, ("link",), explain(
      [`/etc/resolv.conf` is a *link* to a file of `systemd-resolved`],
      ([`->`], [the service writes the real file, in `/run` (lost at reboot)]),
    )),
    (6, ("new", "ok"), explain(
      [you *can* edit it (as `root`): the change is used *now*],
      ([`1.1.1.1`], [the programs ask this DNS server directly, without `systemd-resolved`]),
    )),
    (12, ("old",), explain(
      colors: bad,
      [❌ after a reconnect (or a reboot) the file is *written again*],
      ([`127.0.0.53`], [`systemd-resolved` and NetworkManager own this file]),
    )),
    (12, (), explain(
      [🔧 to keep a DNS server: configure the service that writes the file],
      ([NetworkManager], [`nmcli connection modify ... ipv4.dns 1.1.1.1` (the slide before)]),
      ([`dns=none`], [in `/etc/NetworkManager/conf.d/`: NetworkManager leaves the file alone]),
      ([others], [`dhclient`, netplan, VPN clients may write it too]),
    )),
  )
  #for (i, (n, keys, body)) in steps.enumerate() {
    only(i + 1)[
      #parts-terminal(resolv-edit.slice(0, n), hl: ((("old",), bad), (keys, ip-peach)), size: 0.74em)
      #body
    ]
  }
]
