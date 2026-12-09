#import "/src/slides.typ": *
#import "common.typ": ward, uso-book

#show: uso_slides.with(title: "10. Services")
// commands written as inline code get the terminal colors (`systemctl start hello`)
#show: shell-commands.with(extra: (
  // systemd and its tools
  "systemctl", "journalctl", "systemd-analyze", "busctl", "hostnamectl", "loginctl", "timedatectl", "resolvectl",
  // network
  "nmcli", "ip", "dhclient", "netplan", "ifconfig", "route", "ping", "firewall-cmd",
  // packages, files
  "dnf", "readlink",
))

#slide[
  == Bibliography

  #set text(size: 0.85em)
  #toolbox.side-by-side(columns: (1fr, 1fr), gutter: 1.5em)[
    1. #ward
      - Chapter 6 - _How User Space Starts_
        - Sections 6.1 - 6.3 - _Introduction to init_, _Identifying Your init_, _systemd_
      - Chapter 7 - _System Configuration: Logging, System Time, Batch Jobs, and Users_
        - Section 7.1 - _System Logging_
      - Chapter 9 - _Understanding Your Network and Its Configuration_
        - Sections 9.10, 9.11, 9.13
      - Chapter 14 - _A Brief Survey of the Linux Desktop and Printing_
        - Section 14.5 - _Exploring D-Bus_
  ][
    2. #uso-book
      - Chapter 9 - _Pornirea sistemului_
        - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
      - Chapter 11 - _Rețelistică și Internet_
        - Section 11.6 - _Configurarea rețelei în Linux_
  ]
]

#slide[
  // diatypst tracks a running header from the most recent level-2 heading;
  // an empty, non-outlined heading resets it so this slide shows no title.
  #heading(level: 2, outlined: false)[]

  #text(size: 20pt)[
    #align(center + horizon)[
      _Have you tried turning it off and on again?_

      #v(0.3em)
      `sudo systemctl restart it`

      #v(0.3em)
      #text(size: 11pt)[Roy, from _The IT Crowd_ (a British TV comedy about an IT department)]
    ]
  ]
  #v(0pt)
]

#slide[
  == Services

  #columns(2)[
    - How Linux Starts
    - Services
    - systemd
    - D-Bus
    - Units
    - Managing Services
    - Logs
    #colbreak()
    - Your Own Service
    - Dependencies
    - Boot Dependencies
    - The Start Order
    - Configuring Services
    - Example: the Network
    - Example: Permanent Network Configuration
  ]
]

#include "boot.typ"
#include "services.typ"
#include "systemd.typ"
#include "dbus.typ"
#include "units.typ"
#include "manage.typ"
#include "journal.typ"
#include "own.typ"
#include "deps.typ"
#include "install.typ"
#include "order.typ"
#include "config.typ"
#include "netconfig.typ"
#include "netperm.typ"

#slide[
  == We talked about

  #set text(size: 0.9em)
  - How Linux Starts: `init`, the first process (PID 1)
  - Services: programs that wait in the background, started by PID 1; a web server, `httpd`
  - systemd: what it does, unit files
  - D-Bus: the rules; the system bus and the session buses; a service and its tools; calls and signals
  - Units: services, sockets, targets, timers, devices and mounts, and what activates them
  - Managing Services: how `systemctl` asks PID 1; `status`, `start`, `stop`, `enable`, `disable`
  - Logs: the journal and `journalctl`
  - Your Own Service: a unit file, crashes, `daemon-reload`, and failures
  - Dependencies: `Wants=`, `Requires=`, `BindsTo=`, `Conflicts=`, `After=`
  - Boot Dependencies: `.wants/` links, `[Install]`, `WantedBy=`, `Also=`, what `enable` and `disable` do
  - The Start Order: targets, which target (`default.target`), what to start, who waits for whom, in parallel
  - Configuring Services: the program's files; changing a unit without editing it (drop-ins); the edit cycle
  - Example: the Network: a service, and the temporary way
  - Example: Permanent Network Configuration: NetworkManager on Fedora, netplan on Ubuntu
]
