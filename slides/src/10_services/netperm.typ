#import "/src/slides.typ": *
#import "common.typ": *
// the drawings and the logos of the first part
#import "netconfig.typ": fedora-logo, ubuntu-logo, redhat-logo, who-configures, way-c

#slide[
  = Example: Permanent Network Configuration #text(size: 10pt, weight: "regular")[\ _the configuration of a service_]
]

#slide[
  == Bibliography
  for this section

  + #ward
    - Chapter 9 - _Understanding Your Network and Its Configuration_
      - Section 9.10 - _Introduction to Network Interface Configuration_
      - Section 9.11 - _Boot-Activated Network Configuration_
      - Section 9.13 - _Network Configuration Managers_
  + #uso-book
    - Chapter 11 - _Rețelistică și Internet_
      - Section 11.6 - _Configurarea rețelei în Linux_
]

// ---------------------------------------------------------------------------
// Permanent
// ---------------------------------------------------------------------------

#let perm-static = (
  "$ sudo nmcli connection modify \"Wired connection 1\" \\",
  "    ipv4.method manual \\",
  "    ipv4.addresses 192.168.1.50/24 \\",
  "    ipv4.gateway 192.168.1.1 \\",
  "    ipv4.dns 1.1.1.1",
  "$ sudo nmcli connection up \"Wired connection 1\"",
)
#let perm-dhcp = (
  "$ sudo nmcli connection modify \"Wired connection 1\" \\",
  "    ipv4.method auto \\",
  "    ipv4.addresses \"\" \\",
  "    ipv4.gateway \"\" \\",
  "    ipv4.dns \"\"",
  "$ sudo nmcli connection up \"Wired connection 1\"",
)

#who-configures(permanent: true)

#slide[
  == Permanent on Fedora
  #place(top + right, dy: -3pt, fedora-logo(height: 16pt))
  NetworkManager saves the configuration in the *connection*

  #only(1)[
    #parts-terminal(perm-static, size: 1em)
    #explain(
      [✍️ *static*: `ipv4.method manual`],
      ([`ipv4.addresses`], [the IP address and the mask]),
      ([`ipv4.gateway`], [the gateway]),
      ([`ipv4.dns`], [the DNS server]),
    )
  ]
  #only(2)[
    #parts-terminal(perm-dhcp, size: 1em)
    #explain(
      [🔄 *dynamic*: `ipv4.method auto`, ask a DHCP server],
      ([`""`], [delete the static values]),
      ([`connection up`], [use the new configuration now]),
    )
  ]
  #place(bottom + left, text(size: 10pt)[💾 saved in `/etc/NetworkManager/system-connections/`, used at every boot])
]

#let nm-file = ```ini
[connection]
id=lab
type=ethernet
interface-name=enp0s31f6

[ipv4]
method=manual
address1=192.168.1.50/24
gateway=192.168.1.1
dns=1.1.1.1;
```
#let nm-file-lines = (
  "$ cd /etc/NetworkManager/system-connections/",
  "$ sudo nano lab.nmconnection",
  "$ sudo chmod 600 lab.nmconnection",
  "$ sudo nmcli connection reload",
  "$ nmcli -f NAME,TYPE,DEVICE connection show",
  tab((20, 10), (none, "NAME"), (none, "TYPE")) + ((none, "DEVICE"),),
  tab((20, 10), (none, "Wired connection 1"), (none, "ethernet")) + ((none, "enp0s31f6"),),
  tab((20, 10), ("new", "lab"), (none, "ethernet")) + ((none, "--"),),
  "$ sudo nmcli connection up lab",
)

#slide[
  == A New Connection, with a File
  on Fedora: write the connection by hand
  #place(top + right, dy: -3pt, fedora-logo(height: 16pt))

  // each step shows more of the shell
  #let steps = (
    (2, (), [📝 write the file: any name that ends in `.nmconnection`, `id` is the name of the connection]),
    (3, (), [🔒 only root may read it, NetworkManager *ignores* the file otherwise (it may hold a Wi-Fi password)]),
    (8, ("new",), [🔄 `reload`: NetworkManager reads the files again, the new connection `lab` is in the list]),
    (9, (), [▶️ use it now and at every boot; for DHCP: `method=auto`, without `address1`, `gateway` and `dns`]),
  )
  #toolbox.side-by-side(columns: (2fr, 3fr), gutter: 1em)[
    #align(center, text(size: 9pt, weight: "bold")[`lab.nmconnection`])
    #v(-4pt)
    #text(size: 0.85em, nm-file)
  ][
    #for (i, (n, keys, body)) in steps.enumerate() {
      only(i + 1, parts-terminal(nm-file-lines.slice(0, n), hl: ((keys, ip-peach),), size: 0.8em))
    }
  ]
  #place(bottom + left, block(width: 100%, text(size: 10.5pt)[
    #for (i, (n, keys, body)) in steps.enumerate() { only(i + 1, explain(body)) }
  ]))
]

#let netplan-static = ```yaml
network:
  version: 2
  ethernets:
    enp0s31f6:
      dhcp4: false
      addresses: [192.168.1.50/24]
      routes:
        - to: default
          via: 192.168.1.1
      nameservers:
        addresses: [1.1.1.1]
```
#let netplan-dhcp = ```yaml
network:
  version: 2
  ethernets:
    enp0s31f6:
      dhcp4: true
```

#slide[
  == Permanent on Ubuntu
  #place(top + right, dy: -3pt, ubuntu-logo(height: 15pt))
  _netplan_: a YAML file in `/etc/netplan/`

  #toolbox.side-by-side(columns: (1fr, 1fr), gutter: 1.5em)[
    #align(center, text(weight: "bold")[✍️ static])
    #netplan-static
  ][
    #uncover("2-")[
      #align(center, text(weight: "bold")[🔄 dynamic (DHCP)])
      #netplan-dhcp
    ]
    #uncover("3-")[
      ```terminal
      $ sudo netplan apply
      ```
      #text(size: 10pt)[- 💾 used now *and* at every boot]
      #text(size: 10pt)[- Ubuntu Desktop uses NetworkManager too: the `nmcli` commands work]
    ]
  ]
]

// ---------------------------------------------------------------------------
// The service view
// ---------------------------------------------------------------------------

#slide[
  == The Service Way
  what each command does, in the words of this lecture

  #block(width: 100%, {
    set text(size: 0.8em)
    set table(inset: (x: 0.5em, y: 0.34em))
    table(
      columns: (auto, 1fr),
      stroke: 0.5pt + luma(200),
      table.header([*what we did*], [*what really happens*]),
      uncover("1-")[`ip address add`, `dhclient`], uncover("1-")[⏳ no service: the kernel is changed directly, lost at reboot],
      uncover("2-")[`nmcli connection modify`], uncover("2-")[💬 a message to the *NetworkManager* service, it saves the connection and applies it],
      uncover("3-")[a `.nmconnection` file + \ `nmcli connection reload`], uncover("3-")[📄 the files of the service, and a request to *read them again*, like `systemctl reload`],
      uncover("4-")[`netplan apply`], uncover("4-")[📄 writes the files of `systemd-networkd` (or NetworkManager) and makes it read them],
      uncover("5-")[at every boot], uncover("5-")[🎯 `multi-user.target` wants `NetworkManager.service` (or `systemd-networkd.service`), it configures the cards again],
    )
  })

  #v(0.3em)
  #only(1)[💡 temporary: nothing remembers it]
  #only(2)[💡 permanent: a *service* remembers it, and does it again at every boot]
  #only(3)[💡 the same edit cycle: change the file, make the service read it, check]
  #only(4)[💡 netplan is not a service: it only writes the configuration of one]
  #only(5)[💡 network down? `systemctl status NetworkManager` and `journalctl -u NetworkManager`]
]
