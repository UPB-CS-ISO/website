# 10. Services

In the ninth lab you looked at the network of your computer, and you met programs that wait for others: a web server, a
DHCP server, NetworkManager. In this lab you will see who starts these programs and keeps them running. You will meet
**`init`**, the first process, and the **services** that it starts; **systemd**, the `init` of Fedora and Ubuntu, with
its **units** and **unit files**; `systemctl`, which starts, stops and **enables** a service; and **D-Bus**, the bus on
which programs talk to services. You will read the logs of the services in the **journal**, with `journalctl`, write
**your own service**. At the end, you will configure
the network: **temporarily**, with `ip`, and **permanently**, through the service NetworkManager, with `nmcli`.

The most important idea of this lab is that a **service** is a program that **systemd** (PID 1) starts, watches and
restarts, as its **unit file** says. You do not start a service yourself: you **ask** systemd, with `systemctl`, and
you read what happened in the **journal**, with `journalctl`. A permanent setting, such as the address of a network
card, is the configuration of a service: a file that the service reads at every boot.

## Objectives

- Find the first process, PID 1, and the program behind `/sbin/init`
- Understand what a **service** is, and find the services among the processes with `ps`
- Understand what **systemd** does, what a **unit** is, and where the **unit files** are
- Read the state of a service with `systemctl status`, `is-active` and `is-enabled`, and its unit file with
  `systemctl cat`
- List the services that run and the ones that start at boot with `systemctl list-units` and `list-unit-files`
- Find the name of a service on the system bus with `busctl list`, and the tool that talks to it
- Start, stop and restart a service, and make it start at every boot with `systemctl enable` and `disable`
- Read the logs of a service and of the whole system with `journalctl`, filtered by unit, boot, priority and time
- Write a unit file for your own service, start it, and find out why it crashed or failed
- Configure a network card temporarily with `ip address`, `ip route` and `/etc/resolv.conf`
- Configure a network card permanently with NetworkManager: `nmcli connection add`, `modify` and `up`

## Resources

1. _[Razvan Deaconescu, Razvan Rughinis, Mihai Carabas, Alexandru Radovici, Utilizarea Sistemelor de
   Operare, Printech 2021](https://github.com/systems-cs-pub-ro/carte-uso/releases/download/uso-ed1-2021/uso.pdf)_
   - Chapter 9 - _Pornirea sistemului_, section 9.6
   - Chapter 11 - _Rețelistică și Internet_, section 11.6
2. _Brian Ward, How LINUX Works, 3rd Edition, No Starch Press, 2021_
   - Chapter 6 - _How User Space Starts_, sections 6.1 - 6.3
   - Chapter 7 - _System Configuration: Logging, System Time, Batch Jobs, and Users_, section 7.1
   - Chapter 9 - _Understanding Your Network and Its Configuration_, sections 9.10, 9.11 and 9.13
3. _[systemd](https://systemd.io/)_; _[NetworkManager](https://networkmanager.dev/docs/)_;
   _[Netplan](https://netplan.readthedocs.io/)_ (Ubuntu)
4. The lecture slides: [10. Services](/docs/lectures/10)
5. The manual pages: `man systemctl`, `man journalctl`, `man systemd.unit`, `man systemd.service`, `man systemd.exec`
   (search for `User=` and `Environment=`), `man systemd.timer`, `man systemd-analyze`, `man busctl`, `man logger`,
   `man ps`, `man ip-address`, `man ip-route`, `man resolv.conf`, `man nmcli`, `man nm-settings-nmcli`,
   `man nm-settings-keyfile`, `man podman-run` and `man podman-exec`

## Fedora and Ubuntu

The examples come from the Fedora computers of the lab. On Ubuntu, the commands are the same, with a few differences:

|                                                                        | Fedora                                                                  | Ubuntu                                                    |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------- | --------------------------------------------------------- |
| the SSH server, the service of `cron`                                  | `sshd.service`, `crond.service`                                         | `ssh.service`, `cron.service`                             |
| a new unit file, in `systemctl status`                                 | `disabled; preset: disabled`                                            | `disabled; preset: enabled`                               |
| a drop-in of every service (see [Drop-ins](#changing-a-unit-drop-ins)) | `/usr/lib/systemd/system/service.d/10-timeout-abort.conf`               | none                                                      |
| who can read the whole journal without `sudo`                          | the groups `wheel`, `adm` and `systemd-journal`                         | the groups `adm` and `systemd-journal`                    |
| logs as text files                                                     | only a few (`/var/log/audit/`): the system log is the journal           | also `/var/log/syslog`                                    |
| the service of the network                                             | NetworkManager                                                          | NetworkManager (Desktop); `systemd-networkd` (Server)     |
| where `nmcli` saves a connection                                       | `/etc/NetworkManager/system-connections/<NAME>.nmconnection`            | `/etc/netplan/90-NM-<UUID>.yaml` (Ubuntu 23.10 and later) |
| a script copied into `/usr/local/bin`                                  | with `cp`, not `mv` (see [The Program](#the-program-and-the-unit-file)) | `cp` or `mv`                                              |

Fedora 43 has systemd 258, Ubuntu 24.04 has systemd 255 (`systemctl --version`): on Ubuntu, `systemctl status` shows a
few lines less (`Invocation`, `CPU`). The containers of this lab use the image `lab09` of
[lab 09](/docs/labs/09#running-containers-podman).

## The First Process: `init`

When the computer starts, the kernel loads into memory, then runs **one** program: `/sbin/init`. It becomes the first
process, with the PID `1`, and it starts every other process. On Fedora and Ubuntu, `/sbin/init` is a link to
**systemd**. Think of PID 1 as the manager of a hotel: it opens the building in the morning, starts the reception and
the kitchen, and calls someone when one of them stops working.

```shell-session
[student@fedora ~]$ ps -p 1 -o pid,comm
    PID COMMAND
      1 systemd
[student@fedora ~]$ readlink -f /sbin/init
/usr/lib/systemd/systemd
```

- `ps -p 1` showed only the process with the PID `1`; `-o` chose the columns. `readlink -f` followed the link to the
  real file.

PID 1 never stops: if it ends, the kernel stops the whole system (a _kernel panic_). It also adopts the orphans (see
[Closing the Terminal](/docs/labs/04#closing-the-terminal-sighup-and-nohup) in lab 04). Other programs can be `init`
(SysV init, OpenRC, runit), but this lab uses systemd.

## Services

A **service**, also called a **daemon**, is a program that runs in the background, **without a terminal**, and waits for
something to happen: a request from the network, a time of the clock, a new device, a message from another program.
Most of the time it sleeps, and uses no processor time. PID 1 starts it, at boot or when it is needed, and it runs until
the computer stops. The names of many services end in `d`: `sshd`, `crond`, `systemd-journald`.

|              | A program: `nano notes.txt` | A service: `NetworkManager`                               |
| ------------ | --------------------------- | --------------------------------------------------------- |
| started by   | you, from the shell         | PID 1, at boot or when it is needed                       |
| its parent   | `bash`                      | PID 1                                                     |
| a terminal   | yes: `pts/0`                | none: `ps` shows `?`                                      |
| it stops     | when you quit it            | when the computer stops                                   |
| it waits for | your keys                   | requests: the network, the clock, devices, other programs |

```shell-session
[student@fedora ~]$ ps --ppid 1 -o pid,ppid,tty,comm
    PID    PPID TT       COMMAND
    612       1 ?        systemd-journal
    660       1 ?        systemd-udevd
    845       1 ?        systemd-resolve
    897       1 ?        dbus-broker-lau
    921       1 ?        chronyd
    934       1 ?        systemd-logind
   1032       1 ?        NetworkManager
...
```

- `--ppid 1` kept only the children of PID 1: none of them has a terminal (`?` in the column `TT`). `comm` keeps only 15
  characters: `systemd-journal` is `systemd-journald`.

| Service            | What it does                                                      |
| ------------------ | ----------------------------------------------------------------- |
| `systemd-journald` | keeps the logs of the system: the journal                         |
| `systemd-udevd`    | finds the new devices and creates their files in `/dev`           |
| `systemd-resolved` | turns names into IP addresses (DNS, lab 09)                       |
| `systemd-logind`   | the logins and the sessions of the users                          |
| `dbus-broker`      | carries messages between programs                                 |
| `chronyd`          | keeps the clock right, with the help of servers on the Internet   |
| `NetworkManager`   | configures the network cards                                      |
| `sshd`             | lets other computers log in over the network (if it is turned on) |

## systemd and Units

**systemd** is the `init` of most Linux distributions. It starts the services **in parallel**, knows which service needs
which, restarts the ones that crash, keeps the processes of each service together, and sends everything they print to
the **journal**. It is a family of programs: `systemd` (PID 1), `systemd-journald`, `systemd-logind`, `systemctl`,
`journalctl` and others.

### Units

systemd takes care of **units**: anything that it can start and stop. The name of a unit ends with its **type**:

| Type       | What it is                                               | Example                                 |
| ---------- | -------------------------------------------------------- | --------------------------------------- |
| `.service` | a program, usually a service                             | `NetworkManager.service`                |
| `.socket`  | a socket that starts its service at the first connection | `cups.socket` (printing)                |
| `.timer`   | starts a service at given times, like an alarm clock     | `fstrim.timer`                          |
| `.target`  | a group of units, and a step of the boot                 | `multi-user.target`, `graphical.target` |
| `.mount`   | a file system mounted on a folder                                    | `tmp.mount`                             |
| `.device`  | a device that the kernel found                           | `dev-nvme0n1.device`, `dev-sda.device`  |

A unit is **active** (it runs, or it is in effect), **inactive**, or **failed** (it stopped because of an error).
Something **activates** it: the boot, you (`systemctl start`), or another unit (a socket, a timer). In the commands,
you may leave out `.service`: `systemctl status NetworkManager` is `systemctl status NetworkManager.service`.

### Unit Files

A **unit file** is a text file that describes a unit, and has its name. `systemctl cat` prints it:

```shell-session
[student@fedora ~]$ systemctl cat NetworkManager
# /usr/lib/systemd/system/NetworkManager.service
[Unit]
Description=Network Manager
Documentation=man:NetworkManager(8)
Wants=network.target
After=network-pre.target dbus.service
...

[Service]
Type=dbus
...
ExecStart=/usr/sbin/NetworkManager --no-daemon
Restart=on-failure
...

[Install]
WantedBy=multi-user.target
...
```

- The first line is the path of the file that systemd really uses.

| Section     | What it says                             | Some keys                                       |
| ----------- | ---------------------------------------- | ----------------------------------------------- |
| `[Unit]`    | **what** the unit is, and what it needs  | `Description=`, `Wants=`, `After=`              |
| `[Service]` | **how** to run the program               | `ExecStart=` (the command), `User=`, `Restart=` |
| `[Install]` | **when** to start it, if you `enable` it | `WantedBy=`                                     |

`Wants=` and `After=` are the **dependencies** of the unit: NetworkManager wants `network.target`, and starts after
`dbus.service`. The First Steps do not need them; the exercises at home and the challenges do, and they are explained in
[D-Bus, Drop-ins and Dependencies](#d-bus-drop-ins-and-dependencies).

The unit files are in three folders. When the same name is in two of them, the file of the higher folder wins:

| Folder                     | Who writes there                                                          |
| -------------------------- | ------------------------------------------------------------------------- |
| `/etc/systemd/system/`     | **you**, the administrator: your own units, and your changes              |
| `/run/systemd/system/`     | programs, while the system runs; lost at reboot                           |
| `/usr/lib/systemd/system/` | the **packages**: never change these files, the next update replaces them |

## Managing Services: `systemctl`

`systemctl` does not start a program itself: it sends a **message** to PID 1 ("please start `hello.service`", see
[Talking to Services](#talking-to-services-d-bus)), and systemd starts the program with `fork` and `exec` (see
[Logging In](/docs/labs/05#logging-in) in lab 05), as it does at boot. So the program is a child of PID 1, not of your
shell, and it has no terminal. The commands that change something need `sudo`; the ones
that only look do not.

![What happens when you start a service](./images/service-start.svg)

When the output is longer than the screen, `systemctl` and `journalctl` show it in `less`, like `man`: <kbd>q</kbd>
quits, `--no-pager` prints everything at once.

### The State of a Service: `systemctl status`

```shell-session
[student@fedora ~]$ systemctl status NetworkManager
● NetworkManager.service - Network Manager
     Loaded: loaded (/usr/lib/systemd/system/NetworkManager.service; enabled; preset: enabled)
    Drop-In: /usr/lib/systemd/system/service.d
             └─10-timeout-abort.conf
     Active: active (running) since Tue 2026-12-08 08:02:11 EET; 2h 12min ago
 Invocation: 5b1e0c9a7d3f4e2b8c6a1f0e9d8c7b6a
       Docs: man:NetworkManager(8)
   Main PID: 1032 (NetworkManager)
      Tasks: 4 (limit: 18905)
     Memory: 11.4M (peak: 13.9M)
        CPU: 1.204s
     CGroup: /system.slice/NetworkManager.service
             └─1032 /usr/sbin/NetworkManager --no-daemon

Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1842] device (enp3s0): Activation: successful, device activated.
Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1851] manager: startup complete
```

| Line           | What it says                                                                                        |
| -------------- | --------------------------------------------------------------------------------------------------- |
| `●`            | `●` (green): it runs; `○`: it does not run; `×` (red): it failed                                    |
| `Loaded`       | the unit file; `enabled`: it starts at every boot; `preset`: what the distribution chose for it     |
| `Drop-In`      | files that change the unit ([Drop-ins](#changing-a-unit-drop-ins)); Fedora adds this one everywhere |
| `Active`       | the state, and since when: `active (running)`, `inactive (dead)`, `failed`                          |
| `Main PID`     | the PID of the program of `ExecStart=`, and its name                                                                     |
| `CGroup`       | **every** process of the service, its children too: `stop` stops them all                           |
| the last lines | the last lines of its log ([Logs](#logs-journalctl))                                                |

The other lines count what the service uses: processes (`Tasks`), memory and processor time. For one answer only:

| Command                          | What it prints                                                              |
| -------------------------------- | --------------------------------------------------------------------------- |
| `systemctl is-active <UNIT>`     | `active`, `inactive` or `failed`                                            |
| `systemctl is-enabled <UNIT>`    | `enabled`, `disabled`, `static`, `masked` ([Listing Units](#listing-units)) |
| `systemctl cat <UNIT>`           | the unit file and its drop-ins, as systemd reads them                       |
| `systemctl show -p <KEY> <UNIT>` | one setting, as systemd uses it: `systemctl show -p MainPID hello`          |

### Start, Stop, Restart, Reload

| Command                               | What it does                                                                             |
| ------------------------------------- | ---------------------------------------------------------------------------------------- |
| `sudo systemctl start <UNIT>`         | starts it now                                                                            |
| `sudo systemctl stop <UNIT>`          | stops it now: `SIGTERM` to all its processes, then `SIGKILL` if they do not stop in time |
| `sudo systemctl restart <UNIT>`       | `stop`, then `start`: a **new** process, with a new PID                                  |
| `sudo systemctl reload <UNIT>`        | asks it to read its configuration again: the **same** process; only some services can    |
| `sudo systemctl kill -s <SIG> <UNIT>` | sends a signal to the processes of the service (lab 04)                                  |
| `sudo systemctl reset-failed <UNIT>`  | forgets that it failed                                                                   |

### Now or at Every Boot: `enable`

`start` and `stop` act **now**; `enable` and `disable` act at **every boot**, from the next one. The two are
independent. Think of an alarm clock: `start` is getting up now, `enable` is setting the alarm for every morning.

|     | now                           | at every boot                   |
| --- | ----------------------------- | ------------------------------- |
| on  | `sudo systemctl start <UNIT>` | `sudo systemctl enable <UNIT>`  |
| off | `sudo systemctl stop <UNIT>`  | `sudo systemctl disable <UNIT>` |

`--now` does both: `sudo systemctl enable --now <UNIT>` enables and starts, `disable --now` disables and stops.

`enable` reads the line `WantedBy=` of `[Install]`, and makes a link that says "the target `multi-user.target` wants
this unit". At every boot, systemd starts this target, and everything it wants. The details are in
[What `enable` Does](#what-enable-does).

### Listing Units

```shell-session
[student@fedora ~]$ systemctl list-units --type=service --state=running
  UNIT                     LOAD   ACTIVE SUB     DESCRIPTION
  auditd.service           loaded active running Security Audit Logging Service
  chronyd.service          loaded active running NTP client/server
  dbus-broker.service      loaded active running D-Bus System Message Bus
  NetworkManager.service   loaded active running Network Manager
  systemd-journald.service loaded active running Journal Service
...
[student@fedora ~]$ systemctl list-unit-files --type=service | grep -E '^(chronyd|dbus|sshd|systemd-journald)\.'
chronyd.service                              enabled         enabled
dbus.service                                 alias           -
sshd.service                                 disabled        disabled
systemd-journald.service                     static          -
```

- `list-units` listed what systemd has in memory now; `--state=running` kept the services that run. `ACTIVE` is the
  state, `SUB` the detail: `running`, `exited` (a job that ended well), `waiting` (a timer).
- `list-unit-files` listed every unit file, with its `STATE` at boot; `PRESET` is what the distribution wanted.

| `STATE`    | What it means                                                                        |
| ---------- | ------------------------------------------------------------------------------------ |
| `enabled`  | it starts at every boot (`systemctl enable`)                                         |
| `disabled` | it does not start at boot by itself                                                  |
| `static`   | it has no `[Install]`, you cannot enable it: another unit starts it when it needs it |
| `alias`    | another name of a unit: `dbus.service` is `dbus-broker.service`                      |
| `masked`   | forbidden: nobody can start it (`systemctl mask`; `unmask` allows it again)          |

## Talking to Services: D-Bus

A service has no terminal and no window, so the other programs talk to it with **messages**, on a **bus**: every
program connects to the bus once, and the bus carries each message to the right program. **D-Bus** is the set of rules
of these messages, and the **system bus** is the bus of the services (on Fedora, the service `dbus-broker`). Think of
the switchboard of a company: you ask for a department by its name, and the switchboard connects you.

Each service takes a **name** on the bus: `org.freedesktop.NetworkManager`, or `org.freedesktop.systemd1` for systemd
itself. This is how the tools of a service work: `nmcli` and the _Settings_ window send messages to NetworkManager, and
`systemctl` sends messages to systemd. Many services of systemd come with a tool named `...ctl`:

| Service             | Its tool      |
| ------------------- | ------------- |
| `systemd` (PID 1)   | `systemctl`   |
| `systemd-logind`    | `loginctl`    |
| `systemd-hostnamed` | `hostnamectl` |
| `systemd-timedated` | `timedatectl` |
| `systemd-resolved`  | `resolvectl`  |
| `NetworkManager`    | `nmcli`       |

`busctl list` prints the names on the system bus, with the process that has each one:

```shell-session
[student@fedora ~]$ busctl list | grep -E '^NAME|^org\.freedesktop\.(NetworkManager|systemd1) '
NAME                             PID PROCESS         USER CONNECTION    UNIT                   SESSION DESCRIPTION
org.freedesktop.NetworkManager  1032 NetworkManager  root :1.9          NetworkManager.service -       -
org.freedesktop.systemd1           1 systemd         root :1.2          init.scope             -       -
```

- The name `org.freedesktop.NetworkManager` belongs to the process `NetworkManager`, PID `1032`, of the unit
  `NetworkManager.service`; `systemctl` sends its messages to `org.freedesktop.systemd1`, PID 1.

The messages themselves, the services that start at the first message, and how to watch the bus are for the exercises
at home and the challenges: they are in [The Bus in Depth](#the-bus-in-depth).

## Logs: `journalctl`

A service has no terminal, so what it writes to its standard output and error (see
[lab 03](/docs/labs/03#standard-input-output-and-error)) goes to the **journal**: systemd collects it, together with
the messages of systemd itself and of the kernel. The service `systemd-journald` saves each line with **who** wrote it,
the **time** and a **priority**, in binary files in `/var/log/journal/`; `journalctl` reads them. Think of the logbook
of a ship: every event, with the time and the name of the one who wrote it.

```shell-session
[student@fedora ~]$ journalctl -u NetworkManager -n 3
Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1803] policy: set 'Wired connection 1' (enp3s0) as default for IPv4 routing and DNS
Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1842] device (enp3s0): Activation: successful, device activated.
Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1851] manager: startup complete
```

- Each line has the time, the name of the computer, the program and its PID (`NetworkManager[1032]`), and the message.
  NetworkManager writes its own priority (`<info>`) and time in the message, too.

| Option                                  | What it shows                                                                  |
| --------------------------------------- | ------------------------------------------------------------------------------ |
| `-u <UNIT>`                             | only the messages of the specified unit; you may give several `-u`                          |
| `-n 20`                                 | only the last 20 lines                                                         |
| `-e`                                    | jumps to the end, in `less`                                                    |
| `-f`                                    | follows: prints the new lines as they come, until <kbd>Ctrl</kbd>+<kbd>C</kbd> |
| `-b`                                    | messages from a specific boot; `-b -1`: the previous boot                                 |
| `-p err`                                | only the errors, and worse; `-p warning`: the warnings too                     |
| `--since "1 hour ago"`, `--since 10:00` | only the messages from that time, or newer                                     |
| `--until 10:30`                         | only the messages up to that time, or older                                    |
| `-t <NAME>`                             | only the lines of one program name, the word before `[PID]`                    |
| `-g <TEXT>`                             | only the lines that contain the text, like `grep`                              |

The filters work together: `journalctl -u hello -b -f`. The priorities, from the worst, are `emerg`, `alert`, `crit`,
`err`, `warning`, `notice`, `info` and `debug`; `journalctl` shows the errors in red. You can write in the journal
yourself, with `logger <TEXT>`: the name is your user name, `-t <NAME>` chooses another one, `-p err` the priority.

On Fedora, `student` sees the whole journal, because it is in the group `wheel`; a user outside these groups sees only
their own lines, and needs `sudo` for the rest. Before the journal, the logs were text files in `/var/log/`; Ubuntu
still writes `/var/log/syslog` too.

## Your Own Service

### The Program and the Unit File

A service is an ordinary program that runs forever and writes to its standard output. This script says hello every 5
seconds:

```bash title="~/lab10/hello.sh"
#!/bin/bash
while true; do
    echo "${GREETING:-hello} from $(hostname)"
    sleep 5
done
```

- `${GREETING:-hello}` is the value of the variable `GREETING`, or `hello` when it is empty.

Every unit file of a service has the same shape. Start from this template, and replace each `<...>` with a value; the
lines that start with `#` are comments, and systemd ignores them:

```ini title="~/lab10/unit.template"
[Unit]
# the name of the service, in systemctl status and in the journal
Description=<DESCRIPTION>

[Service]
# the command: the full path of the program, then its arguments
ExecStart=<PROGRAM>
# the user that runs the program
User=<USER>
# when systemd starts the program again
Restart=<WHEN>

[Install]
# the target that wants the service, after systemctl enable
WantedBy=<TARGET>
```

| Key                          | What it means                                                                                               |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `Description=`               | a short description, shown next to the name of the unit in `systemctl status` and in the journal;                                            |
| `ExecStart=`                 | the command; write the **full path** of the program                                                         |
| `User=`                      | the user that runs it; without it, `root`                                                                   |
| `Restart=on-failure`         | when the program crashes or fails, systemd starts it again (`no`: never; `always`: also after a clean exit) |
| `WantedBy=multi-user.target` | `enable` will link it to `multi-user.target`, which starts at every boot                                    |

The unit file of a service of yours goes in the folder of the administrator, `/etc/systemd/system/`, with the name of
the service: you write `/etc/systemd/system/hello.service` for `hello.sh` in [exercise 7](#first-steps). Check a new
unit file with `systemd-analyze verify <FILE>` before you start it: systemd **skips** a line that it cannot read (a
forgotten `Restart=<WHEN>`), and starts the service without it.

A service that does not need `root` should not run as `root`: a bug in it could then change the whole system. The
programs of the administrator go in `/usr/local/bin/`.

:::caution

On Fedora, put a program in `/usr/local/bin/` with `sudo cp`, not with `sudo mv`. **SELinux**, a guard of Fedora, gives
every file a label: a file moved from your home directory keeps the label of the home directory, and systemd may not
run it (`status=203/EXEC`, `Permission denied`). `cp` makes a new file, with the label of `/usr/local/bin/`.

:::

### Starting It

```shell-session
[student@fedora lab10]$ sudo cp hello.sh /usr/local/bin/
[student@fedora lab10]$ sudo cp unit.template /etc/systemd/system/hello.service
[student@fedora lab10]$ sudo nano /etc/systemd/system/hello.service
[student@fedora lab10]$ sudo systemctl daemon-reload
[student@fedora lab10]$ sudo systemctl start hello
[student@fedora lab10]$ systemctl status hello
● hello.service - Say hello every 5 seconds
     Loaded: loaded (/etc/systemd/system/hello.service; disabled; preset: disabled)
    Drop-In: /usr/lib/systemd/system/service.d
             └─10-timeout-abort.conf
     Active: active (running) since Tue 2026-12-08 10:14:05 EET; 8s ago
 Invocation: 0d6f3a8e2c9b4f71a5e8d2c4b6a1f3e9
   Main PID: 2817 (hello.sh)
      Tasks: 2 (limit: 18905)
     Memory: 1.1M (peak: 1.6M)
        CPU: 9ms
     CGroup: /system.slice/hello.service
             ├─2817 /bin/bash /usr/local/bin/hello.sh
             └─2903 sleep 5

Dec 08 10:14:05 fedora systemd[1]: Started hello.service - Say hello every 5 seconds.
Dec 08 10:14:05 fedora hello.sh[2817]: hello from fedora
Dec 08 10:14:10 fedora hello.sh[2817]: hello from fedora
[student@fedora lab10]$ sudo systemctl enable hello
Created symlink '/etc/systemd/system/multi-user.target.wants/hello.service' → '/etc/systemd/system/hello.service'.
```

- `cp` and `nano` made the unit file from the template, with the values of `hello.sh`.
- `daemon-reload` made systemd read all the unit files again. Run it every time you write or change a unit file:
  systemd keeps in memory the version that it read first.
- `start` started the script: its process (PID `2817`) and its child, `sleep 5`, are in the `CGroup`. What the script
  printed went to the journal, with its name and its PID.
- `disabled`: it runs now, but it would not start after a reboot. `enable` made the link that starts it at every boot.

### When It Crashes or Fails

systemd is the parent of the service, so it knows **at once** when the service dies, and how:

```shell-session
[student@fedora lab10]$ sudo kill -9 2817
[student@fedora lab10]$ journalctl -u hello -n 6
Dec 08 10:16:21 fedora systemd[1]: hello.service: Main process exited, code=killed, status=9/KILL
Dec 08 10:16:21 fedora systemd[1]: hello.service: Failed with result 'signal'.
Dec 08 10:16:21 fedora systemd[1]: hello.service: Consumed 25ms CPU time, 1.6M memory peak.
Dec 08 10:16:21 fedora systemd[1]: hello.service: Scheduled restart job, restart counter is at 1.
Dec 08 10:16:21 fedora systemd[1]: Started hello.service - Say hello every 5 seconds.
Dec 08 10:16:21 fedora hello.sh[2950]: hello from fedora
```

- `kill -9` killed the main process, as if it had crashed. `Restart=on-failure` started it again, as a new process
  (PID `2950`). A `systemctl stop` is not a failure: after it, systemd does not start the service again.

A mistake in the unit file makes the service **fail**. Here `ExecStart=` names `helo.sh`, a file that does not exist:

```shell-session
[student@fedora lab10]$ sudo nano /etc/systemd/system/hello.service
[student@fedora lab10]$ sudo systemctl restart hello
Warning: The unit file, source configuration file or drop-ins of hello.service changed on disk. Run 'systemctl daemon-reload' to reload units.
[student@fedora lab10]$ sudo systemctl daemon-reload
[student@fedora lab10]$ sudo systemctl restart hello
[student@fedora lab10]$ systemctl status hello
× hello.service - Say hello every 5 seconds
     Loaded: loaded (/etc/systemd/system/hello.service; enabled; preset: disabled)
...
     Active: failed (Result: exit-code) since Tue 2026-12-08 10:18:40 EET; 3s ago
...
    Process: 3051 ExecStart=/usr/local/bin/helo.sh (code=exited, status=203/EXEC)
...
Dec 08 10:18:40 fedora systemd[1]: hello.service: Scheduled restart job, restart counter is at 4.
Dec 08 10:18:40 fedora systemd[1]: hello.service: Start request repeated too quickly.
Dec 08 10:18:40 fedora systemd[1]: hello.service: Failed with result 'exit-code'.
Dec 08 10:18:40 fedora systemd[1]: Failed to start hello.service - Say hello every 5 seconds.
```

- The first `restart` used the **old** unit file, still in memory: systemd only warned that the file had changed.
- After `daemon-reload`, the second `restart` printed nothing, and its exit code (`echo $?`) was `0`: systemd started
  the program, which failed a moment later. A quiet `restart` does not mean that the service works: always check it
  with `systemctl status`.
- `203/EXEC` means that systemd could not run the program of `ExecStart=`. The journal says why, a few lines above:
  `No such file or directory`.
- `Restart=on-failure` tried again, 5 times in a row, then gave up: `Start request repeated too quickly`. After you fix
  the file, `sudo systemctl reset-failed hello` makes systemd forget the failures, and `start` works again.

| Exit status | Who set it  | What it means                                                                                                             |
| ----------- | ----------- | ------------------------------------------------------------------------------------------------------------------------- |
| `203/EXEC`  | systemd     | the program never ran: a wrong path, no `x` permission, no `#!` line                   |
| `217/USER`  | systemd     | the program never ran: the user of `User=` does not exist                                                                 |
| `1/FAILURE` | the program | the program ran, and exited with the code `1`; another code shows as a number (`3`): read its own messages in the journal |
| `9/KILL`    | a signal    | the program was killed by a signal (`code=killed`): `9/KILL` is `SIGKILL`                        |

## The Network Is a Service

In lab 09 you saw that **NetworkManager** configures the cards of the lab computers. It is a service, enabled at every
boot, and its configuration is in files: `/etc/NetworkManager/NetworkManager.conf` says how it works, and each
**connection** (the settings of a card, with a name) is a file. `nmcli` and the _Settings_ window do not change the
cards themselves: they send messages to the service, which saves the connection and configures the card. Its journal
says what it did.

```shell-session
[student@fedora ~]$ systemctl is-enabled NetworkManager
enabled
[student@fedora ~]$ nmcli -f NAME,DEVICE,FILENAME connection show
NAME                DEVICE  FILENAME
Wired connection 1  enp3s0  /run/NetworkManager/system-connections/Wired connection 1.nmconnection
lo                  lo      /run/NetworkManager/system-connections/lo.nmconnection
[student@fedora ~]$ nmcli -f ipv4.method,ipv4.addresses,ipv4.gateway,ipv4.dns connection show "Wired connection 1"
ipv4.method:                            auto
ipv4.addresses:                         --
ipv4.gateway:                           --
ipv4.dns:                               --
```

- A connection file is in `/etc/NetworkManager/system-connections/` when it was saved by someone, or in
  `/run/NetworkManager/system-connections/` when NetworkManager made it by itself, in memory, as here.
- `ipv4.method auto`: the card asks a DHCP server for its address, gateway and DNS server (lab 09), so the connection
  holds none of them (`--`).

There are four ways to give a card its settings:

|                                 | temporary: lost at reboot, or when the service changes it back      | permanent: saved, used at every boot                          |
| ------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------- |
| **static**: written by hand     | `ip address add`, `ip route add`, `/etc/resolv.conf`                | `nmcli connection add` or `modify`, with `ipv4.method manual` |
| **dynamic**: from a DHCP server | `dhclient` ([lab 09](/docs/labs/09#asking-for-an-address-dhclient)) | `ipv4.method auto`, the default                               |

![Who configures the network](./images/network-config.svg)

:::danger

Never change the connection of the card of the lab computer: no `nmcli connection modify`, `up` or `down` on it, and no
`ip` command that changes it. You and your colleagues need the network. In this lab you change only the containers, and
the connections `lab10` and `lab10b`, which have their own, invented cards.

:::

## Temporary Configuration: `ip`

`ip` changes the settings of the kernel directly: nothing is saved, and a service (NetworkManager, or podman in a
container) may set them back at any time. So you try it in a container, which has its own network (see
[Working in a Container](/docs/labs/09#working-in-a-container) in lab 09). `--cap-add NET_ADMIN` lets the container
change its own network; `--dns 192.0.2.53` gives it a DNS server that does not exist:

```bash
sudo podman run -d --name pc1 --hostname pc1 --ip 10.88.0.11 --dns 192.0.2.53 --cap-add NET_ADMIN lab09 sleep infinity
```

| Command                                 | What it does                                                            |
| --------------------------------------- | ----------------------------------------------------------------------- |
| `ip -4 address flush dev <IF>`          | deletes all the IPv4 addresses of the card, and the routes through them |
| `ip address add <IP>/<MASK> dev <IF>`   | adds an address and its mask; `ip address del` deletes one              |
| `ip link set <IF> up`                   | turns the card on; `down` turns it off                                  |
| `ip route add default via <GATEWAY>`    | sets the default gateway; `ip route del default` deletes it             |
| `nameserver <IP>` in `/etc/resolv.conf` | the DNS server that the programs ask                                    |

```shell-session
[student@fedora lab10]$ sudo podman exec -it pc1 bash
root@pc1:/# ip -4 address flush dev eth0
root@pc1:/# ip route
root@pc1:/# ping -c 1 10.88.0.1
ping: connect: Network is unreachable
root@pc1:/# ip address add 10.88.0.50/16 dev eth0
root@pc1:/# ip route add default via 10.88.0.1
root@pc1:/# ip route
default via 10.88.0.1 dev eth0
10.88.0.0/16 dev eth0 proto kernel scope link src 10.88.0.50
root@pc1:/# ping -c 1 8.8.8.8 | grep from
64 bytes from 8.8.8.8: icmp_seq=1 ttl=116 time=11.2 ms
root@pc1:/# host upb.ro
;; communications error to 192.0.2.53#53: timed out
;; communications error to 192.0.2.53#53: timed out
;; no servers could be reached
root@pc1:/# echo 'nameserver 10.41.1.1' > /etc/resolv.conf
root@pc1:/# host upb.ro
upb.ro has address 141.85.220.33
```

- `flush` deleted the address of `eth0`, and with it every route: `pc1` could not reach anybody.
- `address add` gave `eth0` an address and a mask; the kernel added the route to the local network by itself
  (`proto kernel`). `route add default` added the gateway, your computer, for every other network.
- The DNS server `192.0.2.53` did not answer; `10.41.1.1`, the DNS server of the lab computer (`resolvectl dns`), did.
- `sudo podman restart -t 0 pc1` would give `pc1` back its address from podman, and its bad DNS server: nothing of this
  configuration was saved.

Old systems, and macOS, have `ifconfig` and `route` instead of `ip`: `ifconfig eth0 10.88.0.50 netmask 255.255.0.0`,
`route add default gw 10.88.0.1`.

## Permanent Configuration: `nmcli`

### A Connection of Your Own

A permanent configuration is a connection of NetworkManager. To try it without touching the card of the lab computer,
you make a **dummy** card: a virtual card, made by the kernel, connected to nothing. NetworkManager makes it when it
activates the connection:

```shell-session
[student@fedora lab10]$ sudo nmcli connection add type dummy ifname lab10 con-name lab10 ipv4.method manual ipv4.addresses 192.168.10.50/24
Connection 'lab10' (9a3c6e1f-2b7d-4f80-8c5e-1d4a7b9e0f62) successfully added.
[student@fedora lab10]$ ip -br address show lab10
lab10            UNKNOWN        192.168.10.50/24 fe80::8d4e:1f2a:6b0c:93e7/64
[student@fedora lab10]$ sudo cat /etc/NetworkManager/system-connections/lab10.nmconnection
[connection]
id=lab10
uuid=9a3c6e1f-2b7d-4f80-8c5e-1d4a7b9e0f62
type=dummy
interface-name=lab10

[dummy]

[ipv4]
address1=192.168.10.50/24
method=manual

[ipv6]
addr-gen-mode=default
method=auto

[proxy]
```

- `connection add` saved the connection `lab10` in a file, then activated it: NetworkManager made the card `lab10` and
  gave it the address. The `fe80::` address is the automatic IPv6 one (lab 09).
- The file is readable only by `root`: a connection may hold a Wi-Fi password.

| Setting          | What it is                                  | Example                       |
| ---------------- | ------------------------------------------- | ----------------------------- |
| `ipv4.method`    | `manual` (static) or `auto` (DHCP)          | `manual`                      |
| `ipv4.addresses` | the addresses and their masks               | `192.168.10.50/24`            |
| `ipv4.gateway`   | the default gateway                         | `192.168.10.1`                |
| `ipv4.dns`       | the DNS servers                             | `1.1.1.1`                     |
| `ipv4.routes`    | routes to other networks, through a gateway | `"10.10.0.0/16 192.168.10.1"` |

### Changing a Connection

| Command                                                 | What it does                                                   |
| ------------------------------------------------------- | -------------------------------------------------------------- |
| `nmcli connection show`                                 | lists the connections; `show <NAME>` prints all their settings |
| `sudo nmcli connection modify <NAME> <SETTING> <VALUE>` | changes a setting **in the file**; `+<SETTING>` adds to a list |
| `sudo nmcli connection up <NAME>`                       | **applies** the connection to its card now                     |
| `sudo nmcli connection down <NAME>`                     | turns the connection off                                       |
| `sudo nmcli connection delete <NAME>`                   | deletes the connection and its file                            |
| `sudo nmcli connection reload`                          | reads the files again, after you changed them by hand          |

`modify` only saves: the card gets the new settings at the next `up` (or the next boot). `up` sets the card exactly as
the connection says, so it also deletes the addresses that you added with `ip`. On a real card, the static
configuration of the lecture looks like this (do **not** run it in the lab):

```bash
sudo nmcli connection modify "Wired connection 1" ipv4.method manual ipv4.addresses 192.168.1.50/24 \
    ipv4.gateway 192.168.1.1 ipv4.dns 1.1.1.1
sudo nmcli connection up "Wired connection 1"
```

### A Connection File

You can also write the file by hand, in `/etc/NetworkManager/system-connections/`, with a name that ends in
`.nmconnection`:

```ini title="/etc/NetworkManager/system-connections/lab10b.nmconnection"
[connection]
id=lab10b
type=dummy
interface-name=lab10b

[ipv4]
method=manual
address1=192.168.20.50/24
```

Then `sudo chmod 600` the file, `sudo nmcli connection reload`, and `sudo nmcli connection up lab10b`. NetworkManager
ignores a connection file that other users can read; the reason is in its journal. `man nm-settings-keyfile` lists the
keys (`gateway=`, `dns=`, `route1=`).

### Ubuntu Server: netplan

Ubuntu Server has no NetworkManager: the service `systemd-networkd` configures the cards, from a YAML file that you
write in `/etc/netplan/`. `sudo netplan apply` turns it into the files of `systemd-networkd`, and makes the service read
them. Ubuntu Desktop uses netplan too, and `nmcli` saves its connections there.

```yaml title="/etc/netplan/50-lab.yaml"
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: false
      addresses: [192.168.1.50/24]
      routes:
        - to: default
          via: 192.168.1.1
      nameservers:
        addresses: [1.1.1.1]
```

- For DHCP, the card needs only `dhcp4: true`. `sudo netplan try` applies the file, and goes back to the old settings
  after 120 seconds unless you confirm: useful when you configure a computer from far away.

## D-Bus, Drop-ins and Dependencies

:::note

**Going deeper**

You do not need this section for the exercises of the lab, the 🧪 First Steps. Read it at home: the 🏠 Going Further
exercises and the 📝 Challenges use it.

:::

### The Bus in Depth

A message on the bus is a **call** or a **signal**:

| Message  | What it does                                                                         | Example                                           |
| -------- | ------------------------------------------------------------------------------------ | ------------------------------------------------- |
| a call   | asks **one** service to do something, and always gets an answer: a reply or an error | `nmcli` asks NetworkManager for its devices       |
| a signal | announces news to **every** program that listens; nobody answers                     | NetworkManager announces that a card is connected |

A call names the service (`org.freedesktop.NetworkManager`), an **object** of it (the service itself, a card, a
connection: `/org/freedesktop/NetworkManager`), an **interface** (a group of methods) and a **method** (the action, like
a function of another program), with its values. Every value has a type: `u` a number, `s` a text, `b` true or false.
`ExecReload=` of NetworkManager is such a call, sent with `busctl`; `systemctl reload NetworkManager` runs it:

```ini
ExecReload=/usr/bin/busctl call org.freedesktop.NetworkManager /org/freedesktop/NetworkManager org.freedesktop.NetworkManager Reload u 0
```

There are two kinds of buses: the **system bus**, of the services, and a **session bus** for each logged-in user, for
the programs of the session (`busctl --user`). A name may be `(activatable)`: it has no process yet, and the first call
for it makes systemd start its service, which stops again when nobody needs it:

```shell-session
[student@fedora ~]$ busctl list | grep -E '^org\.freedesktop\.hostname1 '
org.freedesktop.hostname1          - -               -    (activatable) -                      -       -
[student@fedora ~]$ hostnamectl > /dev/null
[student@fedora ~]$ busctl list | grep -E '^org\.freedesktop\.hostname1 '
org.freedesktop.hostname1       4517 systemd-hostnam root :1.412        systemd-hostnamed.service -       -
```

This is also why the unit file of NetworkManager has `Type=dbus` and `BusName=org.freedesktop.NetworkManager`: systemd
considers it started when its name appears on the bus. `Type=` tells systemd when a service is ready: the default,
`simple`, as soon as its program started; `oneshot`, when its program ended; `dbus`, when its name appears; `notify`,
when the program says so.

`sudo busctl monitor <NAME>` prints every message to and from a name, as it passes, until <kbd>Ctrl</kbd>+<kbd>C</kbd>.
Here, `nmcli device status` runs in another terminal:

```shell-session
[student@fedora ~]$ sudo busctl monitor org.freedesktop.NetworkManager
Monitoring bus message stream.
‣ Type=method_call  Endian=l  Flags=2  Version=1 Cookie=10  Timestamp="Wed 2026-12-09 10:31:07.551663 EET"
  Sender=:1.415  Destination=:1.9  Path=/org/freedesktop  Interface=org.freedesktop.DBus.ObjectManager  Member=GetManagedObjects
  ...
‣ Type=method_return  Endian=l  Flags=1  Version=1 Cookie=114  ReplyCookie=10  Timestamp="Wed 2026-12-09 10:31:07.552351 EET"
  Sender=:1.9  Destination=:1.415
  ...
```

- `nmcli` (`:1.415`) called the method `GetManagedObjects` of NetworkManager (`:1.9`, the connection of
  `busctl list`); the `method_return` with `ReplyCookie=10` is the reply to the call with `Cookie=10`. A signal shows
  as `Type=signal`.

| Command                                                             | What it does                                                         |
| ------------------------------------------------------------------- | -------------------------------------------------------------------- |
| `busctl list`, `busctl --user list`                                 | the names on the system bus, on your session bus                     |
| `sudo busctl monitor <NAME>`                                        | every message to and from a name, until <kbd>Ctrl</kbd>+<kbd>C</kbd> |
| `busctl tree <NAME>`                                                | the objects of a service                                             |
| `busctl call <NAME> <OBJECT> <INTERFACE> <METHOD> <TYPES> <VALUES>` | sends a call, and prints the reply                                   |

### Configuring a Service

A service has two kinds of settings:

| What                                                     | Where                                                                           | After a change                                     |
| -------------------------------------------------------- | ------------------------------------------------------------------------------- | -------------------------------------------------- |
| **how** systemd runs it: the command, the user, restarts | its unit file, changed with a drop-in                                           | `sudo systemctl daemon-reload`, then `restart`     |
| **what** the program does: ports, folders, connections   | the files of the program, in `/etc`: `/etc/ssh/sshd_config`, `/etc/chrony.conf` | `sudo systemctl reload`, or `restart` if it cannot |

The settings of each program are different: its manual describes them (`man sshd_config`, `man chrony.conf`).

### Changing a Unit: Drop-ins

Never edit a unit file of `/usr/lib/systemd/system/`: the next update of the package replaces it. Write only your
changes, in a **drop-in**: a `.conf` file in a folder named after the unit, with `.d` at the end, in
`/etc/systemd/system/`. systemd reads the unit file, then its drop-ins. Think of a sticky note on a page of a printed
book: the page stays as it was, and the note says what changed.

![A unit file and its drop-ins](./images/drop-in.svg)

`sudo systemctl edit <UNIT>` makes the folder and the file `override.conf`, opens an editor (`nano`), and runs
`daemon-reload` when you save. Write your lines between the two comments at the top of the file:

```ini title="/etc/systemd/system/hello.service.d/override.conf"
[Service]
Environment=GREETING=salut
```

```shell-session
[student@fedora lab10]$ sudo systemctl edit hello
Successfully installed edited file '/etc/systemd/system/hello.service.d/override.conf'.
[student@fedora lab10]$ sudo systemctl restart hello
[student@fedora lab10]$ systemctl status hello
● hello.service - Say hello every 5 seconds
     Loaded: loaded (/etc/systemd/system/hello.service; enabled; preset: disabled)
    Drop-In: /usr/lib/systemd/system/service.d
             └─10-timeout-abort.conf
             /etc/systemd/system/hello.service.d
             └─override.conf
     Active: active (running) since Tue 2026-12-08 10:25:31 EET; 4s ago
...
Dec 08 10:25:31 fedora hello.sh[3210]: salut from fedora
[student@fedora lab10]$ systemctl cat hello
# /etc/systemd/system/hello.service
[Unit]
Description=Say hello every 5 seconds
...

# /usr/lib/systemd/system/service.d/10-timeout-abort.conf
...

# /etc/systemd/system/hello.service.d/override.conf
[Service]
Environment=GREETING=salut
```

- `Environment=` set the variable `GREETING` for the program, so the script said `salut`.
- `systemctl cat` printed every file of the unit, in the order in which systemd reads them. The drop-in
  `10-timeout-abort.conf` comes from Fedora, for every service: ignore it.
- `sudo systemctl revert hello` deletes your drop-ins: the unit is again as its file says.

:::tip

`systemctl edit` uses the editor of the variable `SYSTEMD_EDITOR`: `sudo SYSTEMD_EDITOR=nvim systemctl edit hello`
(see [The Default Editor](/docs/labs/06#the-default-editor-editor) in lab 06).

:::

### Replace or Add

Some keys hold **one** value, others a **list**. A drop-in replaces the first ones, and adds to the second ones:

| Kind of key | Examples                                         | A line in a drop-in                                                          |
| ----------- | ------------------------------------------------ | ---------------------------------------------------------------------------- |
| one value   | `User=`, `Restart=`, `Type=`                     | **replaces** the old value                                                   |
| a list      | `ExecStart=`, `Environment=`, `Wants=`, `After=` | is **added** to the list; an empty line, such as `ExecStart=`, **clears** it |

A service has only one command, so a drop-in that changes it first clears the list, then writes the new command:

```ini title="/etc/systemd/system/NetworkManager.service.d/override.conf"
[Service]
ExecStart=
ExecStart=/usr/sbin/NetworkManager --no-daemon --log-level=DEBUG
```

Without the empty line, the unit has two commands, and systemd refuses it: `systemctl restart` prints
`Unit NetworkManager.service has a bad unit file setting`, and the journal explains:
`Service has more than one ExecStart= setting`. The old process keeps running.

### The Edit Cycle

Every change to a service goes the same way:

1. **edit**: a drop-in with `sudo systemctl edit <UNIT>`, or the file of the program in `/etc`;
2. **reload**: `systemctl edit` already ran `daemon-reload`; for a file of the program, `sudo systemctl reload <UNIT>`;
3. **restart**: `sudo systemctl restart <UNIT>`, if the change is about how the service runs, or it cannot `reload`;
4. **check**: `systemctl status <UNIT>` for the state, `journalctl -u <UNIT> -e` for the reason. Not right? Edit again.

### Targets

A **target** is a unit with no program: a group of units, and a step of the boot. systemd boots **towards** one target,
`default.target`, and starts everything it wants, and everything that they want, as a tree:

```shell-session
[student@fedora ~]$ systemctl get-default
graphical.target
[student@fedora ~]$ systemctl list-dependencies graphical.target
graphical.target
● ├─...
● └─multi-user.target
●   ├─auditd.service
●   ├─chronyd.service
●   ├─hello.service
●   ├─NetworkManager.service
...
●   ├─basic.target
...
```

| Target              | What is ready when it is reached                      |
| ------------------- | ----------------------------------------------------- |
| `sysinit.target`    | the basics: the journal, the devices, the local disks |
| `basic.target`      | the sockets and the timers: the services may start    |
| `multi-user.target` | all the services, and the logins in a text console    |
| `graphical.target`  | the graphical login, on top of `multi-user.target`    |

`systemctl list-dependencies --reverse <UNIT>` goes the other way: the units that want this one.

### What and When: `Wants=` and `After=`

A dependency says **what** must start too, or **when** a unit starts. The two are independent: `Wants=` alone starts
both units at the same time, `After=` alone changes nothing if the other unit is not started. So a unit usually has
both: `Wants=db.service` and `After=db.service`.

| Key           | In the unit A, it means                                                                    |
| ------------- | ------------------------------------------------------------------------------------------ |
| `Wants=B`     | starting A starts B too; if B fails, A starts anyway                                       |
| `Requires=B`  | starting A starts B too; if B fails, A does not start (with `After=B`); stopping B stops A |
| `BindsTo=B`   | like `Requires=`, and A stops whenever B stops, for any reason (a USB stick pulled out)    |
| `Conflicts=B` | starting A stops B, and the other way round                                                |
| `After=B`     | if both start, A waits until B is ready                                                    |
| `Before=B`    | if both start, B waits until A is ready                                                    |

When in doubt, use `Wants=`: what happens to B never stops A. A `Type=oneshot` service (a job that ends, such as a
backup) is ready when its program ends; a usual service, as soon as it started. Every service also waits for
`basic.target`, without writing it: `systemctl show -p After <UNIT>` shows it.

### What `enable` Does

`WantedBy=multi-user.target`, in `[Install]`, is not a dependency of the unit: it is a suggestion for `enable`. `enable`
turns it into a link, in the folder `multi-user.target.wants/`; each link there is one more `Wants=` of the target:

```shell-session
[student@fedora ~]$ ls -l /etc/systemd/system/multi-user.target.wants/
...
lrwxrwxrwx. 1 root root 39 Oct 20 14:02 chronyd.service -> /usr/lib/systemd/system/chronyd.service
lrwxrwxrwx. 1 root root 33 Dec  8 10:15 hello.service -> /etc/systemd/system/hello.service
lrwxrwxrwx. 1 root root 46 Oct 20 14:02 NetworkManager.service -> /usr/lib/systemd/system/NetworkManager.service
...
```

- `disable` deletes the link; the unit file never changes. A unit without `[Install]` is `static`: `enable` cannot make
  a link for it, and says `The unit files have no installation config`.
- `Also=` in `[Install]` enables another unit at the same time: `enable NetworkManager` also enables
  `NetworkManager-wait-online.service`.

### The Time of the Boot: `systemd-analyze`

Since systemd knows what waits for what, it starts in parallel everything that can start, and measures each unit:

```shell-session
[student@fedora ~]$ systemd-analyze
Startup finished in 1.203s (kernel) + 2.876s (initrd) + 6.112s (userspace) = 10.191s
graphical.target reached after 6.084s in userspace.
[student@fedora ~]$ systemd-analyze blame | head -n 3
3.204s NetworkManager-wait-online.service
 812ms systemd-journal-flush.service
 455ms firewalld.service
[student@fedora ~]$ systemd-analyze critical-chain
graphical.target @6.084s
└─multi-user.target @6.083s
  └─...
```

- `blame` sorts the units by the time they took to start; `critical-chain` shows the chain of units that the default
  target waited for (`@` is when the unit was ready, `+` how long it took). Your times are different.

## Troubleshooting

| Problem                                                                                    | Solution                                                                                                                                                  |
| ------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `systemctl` or `journalctl` waits, with `:` or `lines 1-20` at the bottom                  | The output is in `less`: <kbd>q</kbd> quits; `--no-pager` prints everything                                                                               |
| `Interactive authentication required`, or `AUTHENTICATING FOR org.freedesktop.systemd1...` | A command that changes the system needs `sudo`: `sudo systemctl start <UNIT>`                                                                             |
| `systemctl start` printed nothing, but the service does not work                           | `start` and `restart` only start the program: `systemctl status <UNIT>` and `journalctl -u <UNIT> -e` say what happened next                              |
| A setting of your unit file has no effect                                                  | systemd skipped a line that it could not read: `systemd-analyze verify <FILE>` names it                                                                   |
| `Unit hello.service could not be found.`                                                   | A wrong name, the file is not in `/etc/systemd/system/`, or its name does not end in `.service`                                                           |
| `journalctl` says `You are currently not seeing messages from other users and the system`  | Your user is not in `wheel`, `adm` or `systemd-journal`: use `sudo journalctl`                                                                            |
| `Warning: The unit file ... changed on disk`                                               | systemd still uses the old version: `sudo systemctl daemon-reload`, then `restart`                                                                        |
| `status=203/EXEC`                                                                          | The program of `ExecStart=` cannot run: check the path, the `x` permission, the `#!` line; on Fedora, a file moved with `mv`: `sudo restorecon -v <FILE>` |
| `status=217/USER`                                                                          | The user of `User=` does not exist: `getent passwd <USER>`                                                                                                |
| `Start request repeated too quickly`                                                       | The service failed 5 times in 10 seconds: fix it, then `sudo systemctl reset-failed <UNIT>` and start it again                                            |
| `Unit ... has a bad unit file setting`                                                     | `journalctl -u <UNIT> -e` says which line: `Unknown key name`, or `more than one ExecStart=` (the empty `ExecStart=` is missing)                          |
| `The unit files have no installation config`                                               | The unit has no `[Install]` section: add `WantedBy=multi-user.target`, or start it from another unit                                                      |
| `Failed to start ...: Unit ... is masked.`                                                 | Someone forbade it: `sudo systemctl unmask <UNIT>`                                                                                                        |
| The script prints nothing in the journal, or its lines come late                           | The program keeps its output in a buffer when it is not a terminal (Python): `Environment=PYTHONUNBUFFERED=1`                                             |
| `RTNETLINK answers: Operation not permitted`, in a container                               | The container may not change its network: start it again with `--cap-add NET_ADMIN`                                                                       |
| `RTNETLINK answers: File exists`                                                           | The address or the route is already there: `ip address`, `ip route`; `ip route replace` changes a route                                                   |
| `ping: connect: Network is unreachable`                                                    | The card has no address, or there is no route to that network (no `default via`)                                                                          |
| `nmcli connection reload` does not list your connection file                               | The file must be owned by `root`, with the permissions `600`, and end in `.nmconnection`; `journalctl -u NetworkManager -e` says why                      |
| `Error: Connection activation failed`                                                      | `journalctl -u NetworkManager -e` gives the reason; `nmcli connection show <NAME>` shows the settings                                                     |

## Exercises

- 🧪 [First Steps](#first-steps) (exercises 1 - 12): one idea at a time, in the order of the lab, to do in the lab;
- 🏠 [Going Further](#going-further) (exercises 13 - 35): longer exercises, to do at home; many of them use the **bus**,
  the **drop-ins** and the **dependencies** of the units, explained in
  [D-Bus, Drop-ins and Dependencies](#d-bus-drop-ins-and-dependencies);
- 📝 [Challenges](#challenges) (exercises 36 - 44): the hardest ones, like the ones at the exam.

:::danger

Use `sudo systemctl` only on the services that you create: never stop, disable or mask the services of the system (the
only exceptions are `restart NetworkManager`, in exercise 12 and challenge 43, and `reload NetworkManager`, in
exercise 15). Change the network only inside the containers and in the connections `lab10`, `lab10b` and `exam`, never
on the card of your computer.

:::

### 🧪 First Steps {/* #first-steps */}

Do these exercises in order, during the lab. Each one starts with what it wants you to achieve, and tries **one** idea
from the lab: read the section linked under its goal if you get stuck. Run the commands in `~/lab10`, unless the
exercise says otherwise.

1. **The practice tree**: Create the files that the other exercises use, in `~/lab10`, and check that the image of the
    containers is ready. <small>→ [Fedora and Ubuntu](#fedora-and-ubuntu)</small>

    1. run these commands (copy them from the browser with <kbd>Ctrl</kbd>+<kbd>C</kbd> and paste them in the terminal
       with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>):

       ```bash
       mkdir -p ~/lab10
       cd ~/lab10
       cat > hello.sh << 'END'
       #!/bin/bash
       while true; do
           echo "${GREETING:-hello} from $(hostname)"
           sleep 5
       done
       END
       chmod +x hello.sh
       cat > unit.template << 'END'
       [Unit]
       # the name of the service, in systemctl status and in the journal
       Description=<DESCRIPTION>

       [Service]
       # the command: the full path of the program, then its arguments
       ExecStart=<PROGRAM>
       # the user that runs the program
       User=<USER>
       # when systemd starts the program again
       Restart=<WHEN>

       [Install]
       # the target that wants the service, after systemctl enable
       WantedBy=<TARGET>
       END
       sudo podman image exists lab09 || { sudo podman pull ghcr.io/upb-cs-iso/lab09:latest &&
           sudo podman tag ghcr.io/upb-cs-iso/lab09:latest lab09 &&
           sudo podman untag localhost/lab09:latest ghcr.io/upb-cs-iso/lab09:latest; }
       ```

    2. list the files of `~/lab10` with their permissions, and the images of `sudo podman`.

    <details className="reveal">
    <summary>Check</summary>

    2. `ls -l`: `hello.sh` (`-rwxr-xr-x`) and `unit.template` (`-rw-r--r--`); `sudo podman images`: `localhost/lab09`
       (`latest`).

    </details>

**Services**

2. **The first process**: Find the program that runs as PID 1, and show that the services are its children, without a
    terminal. <small>→ [The First Process](#the-first-process-init) · [Services](#services)</small>

    1. print the name of the process with the PID `1`, and the real file behind `/sbin/init`;
    2. list the children of PID 1, with their terminal;
    3. print the parent and the terminal of `NetworkManager`, then of your shell.

    <details className="reveal">
    <summary>Hint</summary>

    `man ps`: search for `--ppid`, `-C` and `-o`; `man readlink`: search for `-f`; `$$` is the PID of your shell
    (lab 04).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ps -p 1 -o comm=`: `systemd`; `readlink -f /sbin/init`: `/usr/lib/systemd/systemd`.
    2. `ps --ppid 1 -o pid,tty,comm`: a few dozen processes, almost all with `?` in the column `TT`; `login` or
       `agetty` show a console (`tty2`), because they wait there for a user to log in.
    3. `ps -C NetworkManager -o ppid,tty`: `1 ?`; `ps -p $$ -o ppid,tty`: the PID of your terminal emulator, and
       `pts/0` (or another number).

    **Why:** a program that you start is a child of your shell, in your terminal; a service is a child of PID 1, with
    no terminal.

    </details>

3. **A service up close**: Find out everything about NetworkManager: does it run, since when, does it start at boot,
    which file describes it and which command it runs. <small>→ [Unit Files](#unit-files) ·
    [The State of a Service](#the-state-of-a-service-systemctl-status)</small>

    1. show the state of NetworkManager; write down its unit file, whether it starts at boot, since when it runs and its
       main PID;
    2. print the unit file that systemd uses, and find the command that it runs;
    3. with one command each, ask only whether NetworkManager runs, and whether `sshd` starts at boot.

    <details className="reveal">
    <summary>Check</summary>

    1. `systemctl status NetworkManager`: `/usr/lib/systemd/system/NetworkManager.service`, `enabled`,
       `active (running) since` the time when the computer started, and the same `Main PID` as the `NetworkManager`
       of exercise 2.
    2. `systemctl cat NetworkManager`: `ExecStart=/usr/sbin/NetworkManager --no-daemon`.
    3. `systemctl is-active NetworkManager`: `active`; `systemctl is-enabled sshd`: `disabled` on a new Fedora, or
       `enabled` if the administrators turned it on (Ubuntu: the service is `ssh`, often not installed:
       `Failed to get unit file state for ssh.service: No such file or directory`).

    </details>

4. **What runs here**: Find which services run on your computer now, and which ones start at boot.
    <small>→ [Listing Units](#listing-units)</small>

    1. list the services that run now, and count them;
    2. in the list of the service unit files, find one that is `enabled`, one `disabled` and one `static`;
    3. find out, from its unit file, why `systemd-journald` is `static`.

    <details className="reveal">
    <summary>Hint</summary>

    `man systemctl`: search for `list-units`, `--state` and `--no-legend`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `systemctl list-units --type=service --state=running`: the count is on the last line (`25 loaded units listed.`,
       or another number); `--no-legend ... | wc -l` prints only the number.
    2. `systemctl list-unit-files --type=service`: for example `chronyd.service enabled`, `sshd.service disabled`,
       `systemd-journald.service static`.
    3. `systemctl cat systemd-journald`: the file has `[Unit]` and `[Service]`, but no `[Install]` section.

    **Why:** a `static` unit has no `[Install]`: systemd starts it when another unit needs it, never by `enable`.

    </details>

5. **Who is on the bus**: Find the names of NetworkManager and of systemd on the system bus, and the processes that
    have them. <small>→ [Talking to Services](#talking-to-services-d-bus)</small>

    1. list the names on the system bus, and keep only the lines of `org.freedesktop.NetworkManager` and of
       `org.freedesktop.systemd1`;
    2. which process has each name? Compare the PID of NetworkManager with its `Main PID` from exercise 3.

    <details className="reveal">
    <summary>Hint</summary>

    `man busctl`: search for `list`; `grep` keeps the lines (lab 03).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `busctl list | grep -E '^org\.freedesktop\.(NetworkManager|systemd1) '`: two lines.
    2. `NetworkManager`, with the same PID as its `Main PID`, and `systemd`, PID `1`.

    **Why:** `nmcli` and `systemctl` send their messages to these names, and the bus finds the process.

    </details>

**Logs**

6. **Reading the journal**: Find the last messages of NetworkManager, the errors of this boot, and watch new lines
    arrive. <small>→ [Logs](#logs-journalctl)</small>

    1. print the last 5 lines of the log of NetworkManager, without `less`;
    2. print the errors (and worse) of the whole system, since this boot; how many lines are there?
    3. in a second terminal, follow the whole journal; in the first one, write a message in the journal, then run
       `sudo true`; which lines appear?
    4. print only the lines of `sudo` from the last 10 minutes.

    <details className="reveal">
    <summary>Hint</summary>

    `man journalctl`: search for `--no-pager`, `--priority`, `--follow`, `--identifier` and `--since`; `man logger`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `journalctl -u NetworkManager -n 5 --no-pager`: 5 lines of `NetworkManager[<PID>]`, with the main PID of
       exercise 3.
    2. `journalctl -b -p err --no-pager | wc -l`: any number is right, often a few dozen lines from the kernel (a
       firmware, a driver); `-- No entries --` if there is none.
    3. `journalctl -f`; `logger "hi from the lab"` adds `fedora student[<PID>]: hi from the lab`; `sudo true` adds 3
       lines of `sudo[<PID>]`: the command (`student : TTY=pts/1 ; ... ; COMMAND=/usr/bin/true`),
       `session opened for user root` and `session closed for user root`.
    4. `journalctl -t sudo --since "10 min ago"`: the same 3 lines, and those of the `sudo` commands that you ran
       before.

    </details>

**Your own service**

7. **Your first service**: Write the unit file of `hello.sh`, and run it as a service, in the background, as
    `student`. <small>→ [The Program and the Unit File](#the-program-and-the-unit-file) ·
    [Starting It](#starting-it)</small>

    1. copy `hello.sh` to the folder of the programs of the administrator;
    2. from `unit.template`, write the unit file of the service `hello`, in the folder of your unit files: its
       description is `Say hello every 5 seconds`, it runs `hello.sh` as `student`, systemd starts it again when it
       fails, and `enable` can make it start at every boot; then let systemd check the file;
    3. make systemd read the unit files, then start `hello`;
    4. check that it runs, then print the user, the parent and the terminal of its main process;
    5. follow its log for 15 seconds.

    <details className="reveal">
    <summary>Hint</summary>

    Copy the template to its place with `sudo cp`, then edit it with `sudo nano` (lab 06); the table of
    [The Program and the Unit File](#the-program-and-the-unit-file) has a value for every `<...>`;
    `man systemd-analyze`: search for `verify`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo cp hello.sh /usr/local/bin/` (on Fedora, `cp`, not `mv`).
    2. `systemd-analyze verify /etc/systemd/system/hello.service` prints no line about `hello.service`, and
       `grep '<' /etc/systemd/system/hello.service` prints nothing (no placeholder left); `systemctl cat hello` prints
       these lines (the comments of the template may stay):

       ```ini
       [Unit]
       Description=Say hello every 5 seconds

       [Service]
       ExecStart=/usr/local/bin/hello.sh
       User=student
       Restart=on-failure

       [Install]
       WantedBy=multi-user.target
       ```

    3. `sudo systemctl daemon-reload`, then `sudo systemctl start hello`: they print nothing. A mistake in the file
       shows in the next step: `systemctl status hello` and `journalctl -u hello -e` say which line is wrong.
    4. `systemctl status hello`: `active (running)`, `disabled; preset: disabled` (Ubuntu: `preset: enabled`);
       `ps -o user,ppid,tty -p <MAIN PID>`: `student 1 ?`.
    5. `journalctl -u hello -f`: a line `hello from fedora` every 5 seconds; <kbd>Ctrl</kbd>+<kbd>C</kbd> stops
       `journalctl`, not the service.

    </details>

8. **At every boot**: Make `hello` start at every boot, then see that running now and starting at boot are two
    different things. <small>→ [Now or at Every Boot](#now-or-at-every-boot-enable)</small>

    1. make `hello` start at every boot, without stopping it; which file did `systemctl` create?
    2. stop `hello`; will it start at the next boot?
    3. start it again, and check both states, with one command each.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo systemctl enable hello`: `Created symlink`, in
       `/etc/systemd/system/multi-user.target.wants/hello.service`, to `/etc/systemd/system/hello.service`.
    2. `sudo systemctl stop hello`: `systemctl is-active hello` prints `inactive`, `systemctl is-enabled hello` prints
       `enabled`: yes, it will.
    3. `sudo systemctl start hello`: `active` and `enabled`.

    </details>

9. **Crash and fail**: See what systemd does when `hello` crashes, when you stop it, and when its unit file is wrong.
    <small>→ [When It Crashes or Fails](#when-it-crashes-or-fails)</small>

    1. kill the main process of `hello` with `SIGKILL`; what did systemd do? Compare the main PID before and after;
    2. stop `hello`; did systemd start it again?
    3. in `/etc/systemd/system/hello.service`, write `helo.sh` instead of `hello.sh`; restart `hello` **without**
       `daemon-reload`, then with it; print the exit code of the last `restart`, then the state and the exit status
       of the service;
    4. fix the unit file, make systemd forget the failures, and start `hello` again.

    <details className="reveal">
    <summary>Hint</summary>

    `systemctl show -p MainPID hello`; `sudo nano` edits the unit file (lab 06).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo kill -9 <MAIN PID>`; `journalctl -u hello -n 6`: `code=killed, status=9/KILL`,
       `Scheduled restart job, restart counter is at 1`, then `hello from fedora` with a **new** PID.
    2. `sudo systemctl stop hello`: `inactive (dead)`; the journal has `Stopped hello.service`, and no restart.
    3. Without `daemon-reload`: `Warning: The unit file ... changed on disk`, and `hello` runs with the old file
       (`active`). With it: `echo $?` prints `0`, but the service is `failed (Result: exit-code)`, with
       `status=203/EXEC` and `Start request repeated too quickly`.
    4. `sudo nano /etc/systemd/system/hello.service`, `sudo systemctl daemon-reload`,
       `sudo systemctl reset-failed hello`, `sudo systemctl start hello`: `active (running)`.

    **Why:** systemd restarts a service that died by itself, never one that you stopped; a `restart` that prints
    nothing only says that the program was started, not that it works.

    </details>

**The network**

10. **The network is a service**: Find the service that configures your card, its connections and their files, and
    what it did at boot. <small>→ [The Network Is a Service](#the-network-is-a-service)</small>

    1. list the connections of NetworkManager, with their card and their file;
    2. find how the connection of your card gets its address;
    3. print the lines of the log of NetworkManager that name your card, since this boot.

    <details className="reveal">
    <summary>Hint</summary>

    `man nmcli`: search for `connection show` and `--fields`; `man journalctl`: search for `--grep`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `nmcli -f NAME,DEVICE,FILENAME connection show`: `Wired connection 1` (or the name of the card, `enp3s0`), with
       a file in `/run/NetworkManager/system-connections/` or in `/etc/NetworkManager/system-connections/`, and `lo`.
    2. `nmcli -f ipv4.method connection show "Wired connection 1"`: `auto`, from DHCP.
    3. `journalctl -u NetworkManager -b -g enp3s0`: the steps of the activation, a line
       `dhcp4 (enp3s0): state changed new lease, address=10.41.1.27`, and `Activation: successful`.

    </details>

11. **By hand, for now**: In the container `pc1`, delete the configuration of the network, and set it again by hand:
    the address `10.88.0.50/16`, the gateway and a DNS server that works. <small>→
    [Temporary Configuration](#temporary-configuration-ip) ·
    [Working in a Container](/docs/labs/09#working-in-a-container)</small>

    ```bash
    sudo podman rm -f -t 0 pc1 &> /dev/null
    sudo podman run -d --name pc1 --hostname pc1 --ip 10.88.0.11 --dns 192.0.2.53 --cap-add NET_ADMIN lab09 sleep infinity
    ```

    1. open a shell in `pc1`, and delete the IPv4 address of `eth0`; what do `ip route` and a ping to `10.88.0.1` say?
    2. give `eth0` the address `10.88.0.50/16`; ping `10.88.0.1`, then `8.8.8.8`;
    3. set the default gateway, `10.88.0.1`; ping `8.8.8.8` again, then ask DNS for `upb.ro`;
    4. make DNS work, with the DNS server of your computer;
    5. from your computer, restart `pc1` (`sudo podman restart -t 0 pc1`); which of your settings are left?

    <details className="reveal">
    <summary>Hint</summary>

    `man ip-address`: search for `flush`; `man ip-route`; `resolvectl dns` on your computer (lab 09);
    `man resolv.conf`: search for `nameserver`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ip -4 address flush dev eth0`: `ip route` prints nothing; `ping: connect: Network is unreachable`.
    2. `ip address add 10.88.0.50/16 dev eth0`: `10.88.0.1` answers; `8.8.8.8`: `Network is unreachable`.
    3. `ip route add default via 10.88.0.1`: `8.8.8.8` answers; `host upb.ro`: `no servers could be reached`.
    4. `echo 'nameserver 10.41.1.1' > /etc/resolv.conf` (your DNS server): `upb.ro has address 141.85.220.33`.
    5. `ip -br address`: `10.88.0.11/16` again, and `/etc/resolv.conf` has `192.0.2.53` again: none of them.

    **Why:** `ip` changes only the kernel, now; nothing is saved, and podman sets the network of `pc1` again at every
    start.

    </details>

12. **A permanent connection**: Give the dummy card `lab10` a static address that NetworkManager saves, and see when the
    card gets the changes. <small>→ [A Connection of Your Own](#a-connection-of-your-own) ·
    [Changing a Connection](#changing-a-connection)</small>

    1. add the connection `lab10`, on a new dummy card `lab10`, with the static address `192.168.10.50/24`; check the
       card, and find the file of the connection;
    2. add the address `192.168.10.99/24` to the card `lab10` with `ip`, then activate the connection `lab10` again;
       which addresses are left?
    3. change the address of the connection to `192.168.10.60/24`; check the card before and after you activate the
       connection;
    4. restart NetworkManager; check the card, and find the lines that name `lab10` in the log of NetworkManager.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo nmcli connection add type dummy ifname lab10 con-name lab10` with `ipv4.method manual` and
       `ipv4.addresses 192.168.10.50/24`; `ip -br address show lab10`: `192.168.10.50/24`; the file is
       `/etc/NetworkManager/system-connections/lab10.nmconnection` (Ubuntu: `/etc/netplan/90-NM-<UUID>.yaml`).
    2. `sudo ip address add 192.168.10.99/24 dev lab10`, then `sudo nmcli connection up lab10`: only
       `192.168.10.50/24`.
    3. `sudo nmcli connection modify lab10 ipv4.addresses 192.168.10.60/24`: the card still has `.50`; after
       `sudo nmcli connection up lab10`, `.60`.
    4. `sudo systemctl restart NetworkManager`: `lab10` still has `192.168.10.60/24`;
       `journalctl -u NetworkManager -b -g lab10`: the lines of `connection add`, of each `up`, and of the restart.

    **Why:** `modify` only changes the file; `up` applies the whole connection, and nothing else; NetworkManager reads
    the file again at every start, so the setting is permanent.

    </details>

### 🏠 Going Further {/* #going-further */}

Each exercise starts with its **goal**; you choose the commands. At the end, check the goal itself, not only that each
command worked. The exercises use the service `hello`, the connection `lab10` and the files of `~/lab10` from the First
Steps.

**The bus**

13. **Started by a message**: Some services do not run until a program asks for them. Find them on the system bus,
    start one with its tool, and find the buses of your session. <small>→ [The Bus in Depth](#the-bus-in-depth)</small>

    1. list the names of the system bus that have no process; how many are there?
    2. run `hostnamectl`, then find `org.freedesktop.hostname1` in the list, at once and a minute later;
    3. find whether `systemd-hostnamed.service` starts at boot, and what started it now;
    4. list the names on your session bus, and find the process that has `org.freedesktop.systemd1` there.

    <details className="reveal">
    <summary>Hint</summary>

    `man busctl`: search for `activatable` and `--user`; `systemctl list-unit-files`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `busctl list | grep -c activatable`: a few dozen, such as `org.freedesktop.hostname1`,
       `org.freedesktop.timedate1` and `org.freedesktop.locale1`.
    2. At once: a PID, the process `systemd-hostnam` (15 characters of `systemd-hostnamed`), the unit
       `systemd-hostnamed.service`; a minute later: `(activatable)` again.
    3. `systemctl is-enabled systemd-hostnamed`: `static`, so it never starts at boot by itself; the bus asked systemd
       to start it, for the call of `hostnamectl`.
    4. `busctl --user list`: the names of the programs of your session; `org.freedesktop.systemd1` is your own
       `systemd --user` (`ps -o pid,user,args -p <PID>`), not PID 1.

    </details>

14. **Watch `nmcli` at work**: `nmcli` does no work itself. Watch the messages that it sends to NetworkManager, and the
    news that NetworkManager announces. <small>→ [The Bus in Depth](#the-bus-in-depth)</small>

    1. in a second terminal, watch the messages of NetworkManager; in the first one, run `nmcli device status`;
    2. find the call of `nmcli`, its method, and the reply to it;
    3. now run `sudo nmcli connection up lab10`; find a signal of NetworkManager.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo busctl monitor org.freedesktop.NetworkManager`.
    2. `Type=method_call`, with `Sender=` the connection of `nmcli`, `Destination=` the connection of NetworkManager,
       and `Member=GetManagedObjects`; then a `Type=method_return` with `ReplyCookie=` equal to the `Cookie=` of the
       call.
    3. Blocks `Type=signal` with `Sender=` NetworkManager and no `Destination=`, such as `Member=StateChanged` or
       `Member=PropertiesChanged`, while `lab10` is activated.

    **Why:** a call has one sender, one receiver and a reply; a signal goes to everybody who listens.

    </details>

15. **A reload, by hand**: `systemctl reload NetworkManager` runs the `ExecReload=` of NetworkManager. Find out what it
    sends, then send the same call yourself. <small>→ [The Bus in Depth](#the-bus-in-depth)</small>

    1. print the line `ExecReload=` of NetworkManager; name each of its parts: the service, the object, the interface,
       the method, and the type and the value;
    2. watch the messages of NetworkManager while you run `sudo systemctl reload NetworkManager`; who sent the call?
    3. send the same call yourself, with `sudo busctl call`, and find it in the journal of NetworkManager.

    <details className="reveal">
    <summary>Check</summary>

    1. `systemctl cat NetworkManager | grep ExecReload`: `org.freedesktop.NetworkManager` (the service),
       `/org/freedesktop/NetworkManager` (the object), `org.freedesktop.NetworkManager` (the interface), `Reload` (the
       method), `u` and `0` (a number, zero).
    2. A `Type=method_call` with `Member=Reload`, sent by `busctl`, which systemd ran; then its `method_return`.
    3. `sudo busctl call`, followed by the 6 parts of step 1, prints nothing: the reply is empty;
       `journalctl -u NetworkManager -n 5` has the lines of a reload.

    **Why:** a tool, `systemctl` or yours, only sends a call; the service does the work.

    </details>

**The journal**

16. **Your own messages**: Your backup script should write its progress and its errors in the journal, like a service,
    so that you can filter them later. <small>→ [Logs](#logs-journalctl)</small>

    1. write `backup started` in the journal, with the name `backup`, then `disk full`, with the name `backup` and the
       priority of an error;
    2. print only the lines of `backup`; which one is red?
    3. print only the errors of `backup`, from the last 15 minutes;
    4. print the lines of `backup` without the time and the name: only the messages.

    <details className="reveal">
    <summary>Hint</summary>

    `man logger`: search for `--tag` and `--priority`; `man journalctl`: search for `--output` and `cat`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `logger -t backup "backup started"`, `logger -t backup -p user.err "disk full"`.
    2. `journalctl -t backup`: the two lines; `disk full` is red.
    3. `journalctl -t backup -p err --since "15 min ago"`: only `disk full`.
    4. `journalctl -t backup -o cat`: `backup started` and `disk full`.

    </details>

17. **Who wrote it**: Every line of the journal has hidden fields. Find them for a line of `hello`, and use them to find
    the lines of all the processes of `student`. <small>→ [Logs](#logs-journalctl)</small>

    1. print the last line of `hello` with all its fields;
    2. find the fields that hold the PID, the UID, the unit and the priority;
    3. print the last 5 lines written by processes of the UID `1000`, since this boot;
    4. list the boots that the journal remembers, and print the first 3 lines of the boot before this one.

    <details className="reveal">
    <summary>Hint</summary>

    `man journalctl`: search for `verbose`, `--list-boots` and `MATCHES`; `man systemd.journal-fields`: search for
    `_UID=`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `journalctl -u hello -n 1 -o verbose`: the time, then many lines `FIELD=value`.
    2. `_PID=`, `_UID=1000`, `_SYSTEMD_UNIT=hello.service`, `PRIORITY=6` (`info`), and `MESSAGE=hello from fedora`.
    3. `journalctl _UID=1000 -b -n 5`: lines of `hello.sh`, and of the programs of your session.
    4. `journalctl --list-boots`: one line per boot, the current one has the index `0`;
       `journalctl -b -1 | head -n 3`: the first lines of the kernel. A computer that never rebooted has only one boot:
       `Data from the specified boot (-1) is not available`.

    </details>

**Your own services**

18. **A web server for your notes**: You want your notes served on port `8080`, all the time, by a service that runs as
    `student`.
    <small>→ [Your Own Service](#your-own-service) · [Listening Programs](/docs/labs/09#listening-programs-ss)</small>

    1. create `/srv/lab10/www/`, owned by `student`, with an `index.html` that holds `<h1>My notes</h1>`;
    2. write `notes.service`, which runs `/usr/bin/python3 -m http.server 8080 --directory /srv/lab10/www` as
       `student`, starts it again when it fails, and can start at boot;
    3. start it, and make it start at every boot, with **one** command;
    4. ask for the page, and for a page that does not exist, with `curl`; find the two requests in the journal;
    5. find the program that listens on port `8080`; is it the main process of `notes`?

    <details className="reveal">
    <summary>Check</summary>
    1. `sudo mkdir -p /srv/lab10/www`, `sudo chown student /srv/lab10/www`,
       `echo '<h1>My notes</h1>' > /srv/lab10/www/index.html`.
    2. `systemctl cat notes` (any description is right):

       ```ini
       [Unit]
       Description=My notes on port 8080

       [Service]
       ExecStart=/usr/bin/python3 -m http.server 8080 --directory /srv/lab10/www
       User=student
       Restart=on-failure

       [Install]
       WantedBy=multi-user.target
       ```
    3. `sudo systemctl enable --now notes`.
    4. `curl -s http://localhost:8080/`: `<h1>My notes</h1>`; `journalctl -u notes`: `"GET / HTTP/1.1" 200 -`,
       `code 404, message File not found` and `"GET /missing.html HTTP/1.1" 404 -`.
    5. `sudo ss -tlnp | grep 8080`: `users:(("python3",pid=<PID>,...))`, the same PID as
       `systemctl show -p MainPID notes`.

    </details>

19. **A drop-in**: A Romanian colleague wants `hello` to greet in Romanian. Make it say `salut`, without changing
    `hello.service`, then undo the change. <small>→ [Changing a Unit](#changing-a-unit-drop-ins)</small>

    1. set the variable `GREETING` to `salut` for `hello`, with a drop-in, and restart it;
    2. check the change in `systemctl status` and in the journal;
    3. print every file that systemd reads for `hello`, in order;
    4. delete your drop-in, restart `hello`, and check that it says `hello` again.

    <details className="reveal">
    <summary>Hint</summary>

    `man systemd.exec`: search for `Environment=`; `man systemctl`: search for `edit` and `revert`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo systemctl edit hello`, with `[Service]` and `Environment=GREETING=salut`; `sudo systemctl restart hello`.
    2. `Drop-In: ... /etc/systemd/system/hello.service.d └─override.conf`; `salut from fedora`.
    3. `systemctl cat hello`: `/etc/systemd/system/hello.service`,
       `/usr/lib/systemd/system/service.d/10-timeout-abort.conf` (only on Fedora) and
       `/etc/systemd/system/hello.service.d/override.conf`.
    4. `sudo systemctl revert hello`: `Removed '/etc/systemd/system/hello.service.d/override.conf'.` and the folder;
       after `sudo systemctl restart hello`: `hello from fedora`.

    </details>

20. **The missing line**: In a terminal, `python3 -m http.server` first prints `Serving HTTP on ...`; the journal of
    `notes` does not have this line. Find out why, and fix it without changing `notes.service`.
    <small>→ [Changing a Unit](#changing-a-unit-drop-ins) · [Troubleshooting](#troubleshooting)</small>

        1. run the command of `notes` in your terminal, on port `8081`, then stop it with <kbd>Ctrl</kbd>+<kbd>C</kbd>;
    2. look for the line `Serving HTTP` in the journal of `notes`;
    3. set the variable `PYTHONUNBUFFERED` to `1` for `notes`, restart it, and look again.

    <details className="reveal">
    <summary>Hint</summary>

    `man python3`: search for `PYTHONUNBUFFERED`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `Serving HTTP on 0.0.0.0 port 8081 (http://0.0.0.0:8081/) ...`.
    2. `journalctl -u notes -g Serving` prints `-- No entries --`.
    3. `sudo systemctl edit notes`, with these lines; after `sudo systemctl restart notes`, the journal has
       `Serving HTTP on 0.0.0.0 port 8080 ...`:

       ```ini
       [Service]
       Environment=PYTHONUNBUFFERED=1
       ```

    **Why:** when the output is not a terminal, Python keeps the standard output in a buffer, and writes it only when
    the buffer is full or the program ends; the requests go to the standard error, which it writes at once.

    </details>

21. **Another port**: Another program needs port `8080`: move `notes` to port `8081`, with a drop-in.
    <small>→ [Replace or Add](#replace-or-add)</small>

    1. add to the drop-in of `notes` only the new `ExecStart=` line, with `8081`, and restart `notes`; what does
       `systemctl` say, and why?
    2. fix the drop-in, and restart `notes`;
    3. check which port is open now, and ask for the page.

    <details className="reveal">
    <summary>Check</summary>

    1. `Failed to restart notes.service: Unit notes.service has a bad unit file setting.`; `journalctl -u notes -e`:
       `Service has more than one ExecStart= setting, ...`; `ss -tln` shows that the old process still listens on
       `8080`.
        2. An empty `ExecStart=` line before the new one; `PYTHONUNBUFFERED=1` stays:

       ```ini
       [Service]
       Environment=PYTHONUNBUFFERED=1
       ExecStart=
       ExecStart=/usr/bin/python3 -m http.server 8081 --directory /srv/lab10/www
       ```
    3. `ss -tln`: `8081`, and no `8080`; `curl -s http://localhost:8081/`: `<h1>My notes</h1>`.

    </details>

22. **A gentle stop**: `systemctl stop` sends `SIGTERM` first, so that a service can clean up. Write a service that uses
    it, and one that ignores it. <small>→ [Start, Stop, Restart, Reload](#start-stop-restart-reload) ·
    [Cleaning Up](/docs/labs/08#cleaning-up-trap)</small>

    1. write `/usr/local/bin/polite.sh`, which prints `started`, then sleeps in a loop, and prints `bye` and exits
       when it gets `SIGTERM`; write `polite.service` for it; start it and stop it, then read its journal;
    2. write `/usr/local/bin/stubborn.sh` and `stubborn.service`: the same, but the script only prints `no` when it
       gets `SIGTERM`; make systemd wait only 5 seconds for it; measure how long `systemctl stop` takes, and read the
       journal;
    3. find how long systemd would wait without your setting.

    <details className="reveal">
    <summary>Hint</summary>

    `trap` (lab 08); `man systemd.service`: search for `TimeoutStopSec=`; `time` measures a command;
    `systemctl show -p TimeoutStopUSec <UNIT>`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `started`, then, at the stop: `Terminated` (the `sleep`, which got `SIGTERM` too), `bye`,
       `Deactivated successfully`.
    2. `TimeoutStopSec=5`: `stop` takes about 5 seconds; `State 'stop-sigterm' timed out`, then systemd ends it by
       force: `Killing` and `status=9/KILL` on Ubuntu, `Aborting` and `status=6/ABRT` on Fedora (the drop-in
       `10-timeout-abort.conf` sends `SIGABRT`, which also saves a core dump).
    3. `systemctl show -p TimeoutStopUSec polite`: `45s` on Fedora, `1min 30s` on Ubuntu.

    </details>

23. **A crash loop**: A service that crashes at once, with `Restart=always`: how often does systemd try again, and when
    does it give up? <small>→ [When It Crashes or Fails](#when-it-crashes-or-fails)</small>

    1. write `loop.service`, which runs `/bin/false`, with `Restart=always`; start it; what does the journal say, and
       what is its state after a few seconds?
    2. find, in the manual, the limit: how many starts, in how many seconds;
    3. add `RestartSec=5` with a drop-in, start it again, and watch the journal for 30 seconds;
    4. stop it, and make systemd forget its failure.

    <details className="reveal">
    <summary>Hint</summary>

    `man systemd.unit`: search for `StartLimitIntervalSec=`; `man systemd.service`: search for `RestartSec=`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. 5 starts, then `Start request repeated too quickly` and `failed`.
    2. `StartLimitBurst=` starts in `StartLimitIntervalSec=`: by default, 5 in 10 seconds.
    3. A start every 5 seconds (`restart counter is at 1, 2, 3, ...`: a start by hand begins the count again): it
       never reaches the limit, it tries forever.
    4. `sudo systemctl stop loop`, `sudo systemctl reset-failed loop`: `systemctl is-failed loop` prints `inactive`.

    </details>

24. **At a given time**: Write the date in `/srv/lab10/stamps.txt` at every minute, with a timer.
    <small>→ [Units](#units)</small>

    1. write `stamp.service`, of `Type=oneshot`, which adds the output of `date` to `/srv/lab10/stamps.txt`;
    2. write `stamp.timer`, which starts it at every minute, as exactly as it can, and is wanted by `timers.target`;
       enable and start the **timer**;
    3. list the timers; after 2 minutes, read the file, and the states of the timer and of the service;
    4. disable and stop the timer.

    <details className="reveal">
    <summary>Hint</summary>

    `man systemd.timer`: search for `OnCalendar=` and `AccuracySec=`; `man systemd.time`: search for `minutely`;
    `ExecStart=/bin/bash -c '...'` runs a redirect.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    2. `OnCalendar=minutely`, `AccuracySec=1s`, `WantedBy=timers.target`; `sudo systemctl enable --now stamp.timer`.
    3. `systemctl list-timers stamp.timer`: `NEXT` is the next minute, `ACTIVATES stamp.service`; 2 new lines in the
       file, at `:00`; the timer is `active (waiting)`, the service `inactive (dead)`, with `status=0/SUCCESS` and
       `TriggeredBy: ● stamp.timer`.
    4. `sudo systemctl disable --now stamp.timer`.

    **Why:** a job that ends is a `oneshot` service; the timer, not the service, is enabled and waits.

    </details>

**Dependencies and the boot**

25. **Who wants it**: Find out, from the units, why NetworkManager starts at every boot.
    <small>→ [Targets](#targets) · [What `enable` Does](#what-enable-does)</small>

    1. print the default target;
    2. list the units that want NetworkManager, up to the default target;
    3. find the link that makes a target want NetworkManager;
    4. print the `Wants=` and `After=` of NetworkManager, as systemd uses them.

    <details className="reveal">
    <summary>Check</summary>

    1. `systemctl get-default`: `graphical.target`.
    2. `systemctl list-dependencies --reverse NetworkManager`: `multi-user.target`, then `graphical.target`.
    3. `ls -l /etc/systemd/system/multi-user.target.wants/`:
       `NetworkManager.service -> /usr/lib/systemd/system/NetworkManager.service`.
    4. `systemctl show -p Wants -p After NetworkManager`: `network.target` is wanted; `dbus.service`,
       `network-pre.target` and `basic.target` are in `After=`.

    </details>

26. **What `enable` does**: Do by hand what `systemctl enable` does for `hello`, and see why some units cannot be
    enabled. <small>→ [What `enable` Does](#what-enable-does)</small>

    1. disable `hello`; check that the link is gone;
    2. make the link yourself, then ask systemd whether `hello` is enabled;
    3. write `quiet.service`, which runs `/bin/sleep infinity` and has no `[Install]`; try to enable it, and find its
       state in the list of the unit files.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo systemctl disable hello`: `Removed '/etc/systemd/system/multi-user.target.wants/hello.service'.`
    2. `sudo ln -s /etc/systemd/system/hello.service /etc/systemd/system/multi-user.target.wants/`, then
       `sudo systemctl daemon-reload`: `systemctl is-enabled hello` prints `enabled`.
    3. `The unit files have no installation config ...`; `systemctl list-unit-files quiet.service`: `static`.

    </details>

27. **First, then second**: A web application must start only after its database is ready. Try it with two small jobs.
    <small>→ [What and When](#what-and-when-wants-and-after)</small>

    1. write `first.service` (`Type=oneshot`), which prints `first: start`, sleeps 3 seconds and prints `first: done`;
       and `second.service` (`Type=oneshot`), which prints `second: start`, and wants `first.service` and starts after
       it;
    2. start **only** `second`; read the journal of both, with the times in microseconds;
    3. delete the `After=` line, start `second` again, and compare.

    <details className="reveal">
    <summary>Hint</summary>

    `ExecStart=/bin/bash -c 'echo first: start; sleep 3; echo first: done'`; `man journalctl`: search for
    `short-precise`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    2. `journalctl -u first -u second -o short-precise`: `first: start`, 3 seconds later `first: done`, then
       `second: start`.
    3. After `sudo systemctl daemon-reload`, `second: start` comes at the same time as `first: start`.

    **Why:** `Wants=` says **what** starts, `After=` says **when**.

    </details>

28. **A must**: The database is broken: with `Wants=`, the application starts anyway. Make it refuse to start.
    <small>→ [What and When](#what-and-when-wants-and-after)</small>

    1. put back `After=first.service` in `second.service`; make `first` fail (its command becomes `/bin/false`), and
       start `second`;
    2. change `Wants=` to `Requires=`, and start `second` again;
    3. fix `first`, and start `second` once more.

    <details className="reveal">
    <summary>Check</summary>

    1. After `sudo systemctl daemon-reload`: `first` is `failed`, `second` printed `second: start` anyway.
    2. After `sudo systemctl daemon-reload`: `A dependency job for second.service failed. See 'journalctl -xe' for
       details.`; the journal has
    3. `first: start`, `first: done`, `second: start`.

    </details>

29. **Together or never**: A web application must stop when its database crashes, and two programs that use the same
    port must never run together. Try both with small services.
    <small>→ [What and When](#what-and-when-wants-and-after)</small>

    1. write `back.service` and `app.service`, both running `/bin/sleep infinity`; `app` requires `back` and starts
       after it; start `app`, then make `back` crash with `SIGKILL`; what is the state of `app`?
    2. change `Requires=` to `BindsTo=` in `app`, start `app` again, and crash `back` again;
    3. write `day.service` and `night.service`, both running `/bin/sleep infinity`, where `night` conflicts with `day`;
       start `day`, then `night`, then `day` again: which one runs each time?

    <details className="reveal">
    <summary>Hint</summary>

    `man systemd.unit`: search for `BindsTo=` and `Conflicts=`; `sudo systemctl kill -s KILL <UNIT>` crashes a
    service.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `back` is `failed`, `app` is still `active`: `Requires=` stops `app` only when `back` is stopped on purpose
       (`sudo systemctl stop back` stops `app` too).
    2. After `daemon-reload` and `start app`: the crash of `back` stops `app` (`inactive`); its journal has
       `Stopped app.service`.
    3. `start night` stops `day`; `start day` stops `night`: only one of them runs, the last one started.

    **Why:** `BindsTo=` follows the other unit for any reason, `Requires=` only for a stop on purpose; a conflict goes
    both ways.

    </details>

30. **The slowest at boot**: Find how long your computer took to start, and which units made it wait.
    <small>→ [The Time of the Boot](#the-time-of-the-boot-systemd-analyze)</small>

    1. print the time of the last boot, in parts;
    2. print the 5 slowest units;
    3. print the chain of units that the default target waited for; is the slowest unit in it?

    <details className="reveal">
    <summary>Check</summary>

    1. `systemd-analyze`: `Startup finished in ...`; your times differ.
    2. `systemd-analyze blame | head -n 5`: often `NetworkManager-wait-online.service` first.
    3. `systemd-analyze critical-chain`: not always: a unit that nobody waits for is slow without delaying the boot.

    </details>

**The network**

31. **A connection file**: Write the connection `lab10b`, on the dummy card `lab10b`, with the static address
    `192.168.20.50/24`, by hand, without `nmcli connection add`.
    <small>→ [A Connection File](#a-connection-file)</small>

    1. write the file with `sudo nano`, and make NetworkManager read the files; is `lab10b` in the list of the
       connections?
    2. if it is not, find the reason in the journal of NetworkManager, and fix it;
    3. activate `lab10b`, and check the card.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo nmcli connection reload`: `lab10b` is missing (`nano` made the file `-rw-r--r--`).
    2. `journalctl -u NetworkManager -e`: the permissions of the file are `insecure`; `sudo chmod 600` the file, then
       `reload` again.
    3. `sudo nmcli connection up lab10b`: `Connection successfully activated`; `ip -br address show lab10b`:
       `192.168.20.50/24`.

    </details>

32. **A route through a gateway**: The network `10.10.0.0/16` is behind a router, `192.168.10.1`, which you reach
    through `lab10`. Add the route to the connection `lab10`, permanently.
    <small>→ [A Connection of Your Own](#a-connection-of-your-own) · [The Routing Table](/docs/labs/09#the-routing-table-ip-route)</small>

    1. **first** write down your guess: which card does the kernel use now for `10.10.1.1`? Check it;
    2. add the route to `lab10`, and apply it;
    3. check the routing table, and the card for `10.10.1.1`.

    <details className="reveal">
    <summary>Hint</summary>

    `man nm-settings-nmcli`: search for `ipv4.routes`; a `+` before the setting adds to the list.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ip route get 10.10.1.1`: `via 10.41.1.1 dev enp3s0`, the default gateway.
    2. `sudo nmcli connection modify lab10 +ipv4.routes "10.10.0.0/16 192.168.10.1"`, `sudo nmcli connection up lab10`.
    3. `ip route`: `10.10.0.0/16 via 192.168.10.1 dev lab10 proto static`; `ip route get 10.10.1.1`:
       `via 192.168.10.1 dev lab10`. A ping gets no answer: a dummy card is connected to nothing.

    </details>

33. **What NetworkManager did at boot**: From the journal of this boot, find when your card got its address from
    DHCP, which address, and for how long. <small>→ [The Network Is a Service](#the-network-is-a-service) ·
    [What Your Computer Received](/docs/labs/09#what-your-computer-received)</small>

    1. print the DHCP lines of your card, since this boot;
    2. compare the address and the lease time with what NetworkManager shows for the card now.

    <details className="reveal">
    <summary>Check</summary>

    1. `journalctl -u NetworkManager -b -g 'dhcp4 \(enp3s0\)'`: `state changed new lease, address=10.41.1.27`, at the
       time of the boot, and again at each renewal.
    2. `nmcli -f DHCP4 device show enp3s0`: the same `ip_address`, and `dhcp_lease_time` (`86400`, 24 hours).

    </details>

34. **DHCP, both ways**: Get an address from a DHCP server by hand, in a container; then make NetworkManager the DHCP
    client of `lab10`, and see what it does when no server answers.
    <small>→ [The Network Is a Service](#the-network-is-a-service) ·
[Asking for an Address](/docs/labs/09#asking-for-an-address-dhclient)</small>

    ```bash
    sudo podman rm -f -t 0 dhcp client &> /dev/null
    sudo podman run -d --name dhcp --hostname dhcp --ip 10.88.0.10 --cap-add NET_ADMIN,NET_RAW lab09 \
        dnsmasq -d --conf-file=/dev/null --user=root --no-ping --dhcp-range=10.88.0.200,10.88.0.209,10m \
        --dhcp-option=option:router,10.88.0.1
    sudo podman run -d --name client --hostname client --ip 10.88.0.12 --cap-add NET_ADMIN,NET_RAW lab09 sleep infinity
    ```

    1. in `client`, ask for an address with `dhclient`, check it, then give it back;
    2. make the connection `lab10` ask for its IPv4 address from DHCP, with no static address and no IPv6; apply it,
       and follow the journal of NetworkManager in a second terminal; what happens?
    3. put `lab10` back as it was: the static address `192.168.10.60/24`, and IPv6 `auto`.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo podman exec client dhclient -v eth0`: `DHCPOFFER of 10.88.0.20x`, `bound to 10.88.0.20x`;
       `ip -br address` in `client` has this second address; `dhclient -r -v eth0` gives it back.
    2. `sudo nmcli connection modify lab10 ipv4.method auto ipv4.addresses "" ipv6.method disabled`, then
       `sudo nmcli connection up lab10`: it waits, then `Error: Connection activation failed`; the journal has
       `dhcp4 (lab10): activation: beginning transaction (timeout in 45 seconds)`, and 45 seconds later the activation
       fails: nobody answers on a card that is connected to nothing.
    3. `sudo nmcli connection modify lab10 ipv4.method manual ipv4.addresses 192.168.10.60/24 ipv6.method auto`,
       `sudo nmcli connection up lab10`.

    **Why:** `dhclient` is a DHCP client that you run once, by hand; `ipv4.method auto` makes NetworkManager the DHCP
    client of the card, at every activation and every boot.

    </details>

35. **Clean up**: Remove everything that the lab created: the services and their files, the connections, the
    container and the files. <small>→ [Exercises](#exercises)</small>

    1. stop and disable the services, delete their unit files, drop-ins and scripts, and make systemd forget them:

       ```bash
       for u in hello notes stamp.timer loop polite stubborn app back day night; do
           sudo systemctl disable --now "$u" &> /dev/null
       done
       sudo rm -rf /etc/systemd/system/{hello,notes,stamp,loop,polite,stubborn,first,second,quiet}.service* \
           /etc/systemd/system/{app,back,day,night}.service \
           /etc/systemd/system/stamp.timer
       sudo rm -f /usr/local/bin/{hello,polite,stubborn}.sh
       sudo systemctl daemon-reload
       sudo systemctl reset-failed
       ```

    2. delete the connections `lab10` and `lab10b`, and the containers `pc1`, `dhcp` and `client`;
    3. delete `/srv/lab10` and `~/lab10`.

    <details className="reveal">
    <summary>Check</summary>

    1. `systemctl list-unit-files 'hello*' 'notes*' 'stamp*'`: `0 unit files listed.`
    2. `sudo nmcli connection delete lab10 lab10b`; `ip link show lab10`: `Device "lab10" does not exist.`;
       `sudo podman rm -f -t 0 pc1 dhcp client`.
    3. `sudo rm -rf /srv/lab10`, `rm -rf ~/lab10`.

    </details>

### 📝 Challenges {/* #challenges */}

These exercises are like the ones at the exam: each one gives a **result** to reach, not the steps, and ends with the
**Check** that will grade it. Several need [D-Bus, Drop-ins and Dependencies](#d-bus-drop-ins-and-dependencies). They
all start from this setup; then each challenge creates its own files, with commands that you can run again to start
over:

```bash
for u in bob carol; do id "$u" &> /dev/null || sudo useradd -m -s /bin/bash "$u"; done
sudo mkdir -p /srv/exam
sudo podman image exists lab09 || { sudo podman pull ghcr.io/upb-cs-iso/lab09:latest &&
    sudo podman tag ghcr.io/upb-cs-iso/lab09:latest lab09 &&
    sudo podman untag localhost/lab09:latest ghcr.io/upb-cs-iso/lab09:latest; }
```

At the end, clean up:

```bash
sudo systemctl unmask exam-tick &> /dev/null
for u in exam-tick exam-web exam-pkg exam-counter exam-db exam-app exam-a exam-b exam-c; do
    sudo systemctl disable --now "$u" &> /dev/null
done
sudo rm -rf /etc/systemd/system/exam-* /usr/lib/systemd/system/exam-* /usr/local/bin/exam-*
sudo systemctl daemon-reload
sudo systemctl reset-failed
sudo nmcli connection delete exam &> /dev/null
sudo rm -f /etc/NetworkManager/system-connections/exam*.nmconnection
sudo podman rm -f -t 0 exam-pc &> /dev/null
sudo rm -rf /srv/exam
```

36. **Predict the state**: On paper, write the output of `systemctl is-active exam-tick` and of
    `systemctl is-enabled exam-tick` after each command, then prove each line. The unit comes from a "package":

    ```bash
    printf '[Service]\nExecStart=/bin/sleep infinity\n\n[Install]\nWantedBy=multi-user.target\n' |
        sudo tee /usr/lib/systemd/system/exam-tick.service > /dev/null
    sudo systemctl daemon-reload
    sudo systemctl unmask exam-tick &> /dev/null; sudo systemctl disable --now exam-tick &> /dev/null
    ```

    `start`, `enable`, `stop`, `disable --now`, `enable --now`, `disable`, `mask`, `stop`, `start` (each one is
    `sudo systemctl <COMMAND> exam-tick`).

    <details className="reveal">
    <summary>Check</summary>

    | Command         | `is-active` | `is-enabled` |
    | --------------- | ----------- | ------------ |
    | `start`         | `active`    | `disabled`   |
    | `enable`        | `active`    | `enabled`    |
    | `stop`          | `inactive`  | `enabled`    |
    | `disable --now` | `inactive`  | `disabled`   |
    | `enable --now`  | `active`    | `enabled`    |
    | `disable`       | `active`    | `disabled`   |
    | `mask`          | `active`    | `masked`     |
    | `stop`          | `inactive`  | `masked`     |
    | `start`         | `inactive`  | `masked`     |

    The last `start` fails: `Failed to start exam-tick.service: Unit exam-tick.service is masked.` A mask does not
    stop a unit that runs.

    </details>

37. **The broken web server**: Make `exam-web` serve the page of `/srv/exam/site/` on port `8090`, as `bob`, now and
    at every boot. Change only `/etc/systemd/system/exam-web.service`.

    ```bash
    sudo mkdir -p /srv/exam/site
    echo '<h1>exam</h1>' | sudo tee /srv/exam/site/index.html > /dev/null
    sudo tee /etc/systemd/system/exam-web.service > /dev/null << 'END'
    [Unit]
    Description=The web site of the exam

    [Service]
    ExecStrat=/usr/bin/python3 -m http.server 8090 --directory /srv/exam/sites
    User=bobby
    Restart=on-failure
    END
    sudo systemctl daemon-reload
    ```

    <details className="reveal">
    <summary>Check</summary>

    `systemctl is-active exam-web`: `active`; `systemctl is-enabled exam-web`: `enabled`;
    `curl -s http://localhost:8090/`: `<h1>exam</h1>`;
    `ps -o user= -p $(systemctl show -p MainPID --value exam-web)`: `bob`.

    </details>

38. **Without touching the package**: `exam-pkg` comes from a package. Without changing its files, make it run as
    `carol`, say `tock` instead of `tick`, start again after **any** exit, and start at every boot.

    ```bash
    printf '#!/bin/bash\nwhile true; do echo "${WORD:-tick} as $(whoami)"; sleep 2; done\n' |
        sudo tee /usr/local/bin/exam-pkg.sh > /dev/null
    sudo chmod 755 /usr/local/bin/exam-pkg.sh
    printf '[Service]\nExecStart=/usr/local/bin/exam-pkg.sh\n\n[Install]\nWantedBy=multi-user.target\n' |
        sudo tee /usr/lib/systemd/system/exam-pkg.service > /dev/null
    sha256sum /usr/lib/systemd/system/exam-pkg.service /usr/local/bin/exam-pkg.sh | sudo tee /srv/exam/pkg.sha256
    sudo systemctl daemon-reload
    ```

    <details className="reveal">
    <summary>Check</summary>

    `sha256sum -c /srv/exam/pkg.sha256`: two `OK`; `systemctl cat exam-pkg` shows a drop-in in
    `/etc/systemd/system/exam-pkg.service.d/`; `journalctl -u exam-pkg -n 1 -o cat`: `tock as carol`;
    `systemctl show -p Restart --value exam-pkg`: `always`; `systemctl is-enabled exam-pkg`: `enabled`.

    </details>

39. **A counter of your own**: Write the service `exam-counter`, which adds to `/srv/exam/counter.txt` a number every
    second (`1`, `2`, `3`, ...), as `carol`. It starts at every boot; after a crash, systemd starts it again, and it
    goes on from the last number in the file, not from `1`. You may change the owner or the permissions of
    `/srv/exam` so that `carol` can write there.

    <details className="reveal">
    <summary>Check</summary>

    `stat -c %U /srv/exam/counter.txt`: `carol`; `tail -n 1 /srv/exam/counter.txt`, twice, 3 seconds apart: the
    number grew by about 3; `sudo kill -9 $(systemctl show -p MainPID --value exam-counter)`, then, 2 seconds later,
    `systemctl is-active exam-counter`: `active`, and the numbers go on without starting from `1`;
    `systemctl is-enabled exam-counter`: `enabled`.

    </details>

40. **First the database**: Write two `oneshot` services. `exam-db` sleeps 3 seconds, then adds `db ready` to
    `/srv/exam/order.log`; `exam-app` adds `app started`. `sudo systemctl start exam-app` must start `exam-db`, wait
        for it, then start `exam-app`, every time; if `exam-db` fails, `exam-app` must not start.

    <details className="reveal">
    <summary>Check</summary>

    `sudo truncate -s 0 /srv/exam/order.log; sudo systemctl start exam-app; cat /srv/exam/order.log`: `db ready`, then
    `app started`. A drop-in for `exam-db` with `ExecStart=` and `ExecStart=/bin/false`, then the same commands:
    `A dependency job for exam-app.service failed.`, and the file stays empty. `sudo systemctl revert exam-db` at the
    end.

    </details>

41. **Find the culprit**: Three services start; one fails, one says a secret word once, one is quiet. Using only
    `systemctl` and `journalctl`, write in `/srv/exam/answers.txt`, one per line: the failed unit, its exit status
    (a number), the secret word, and the PID of the process that said it.

    ```bash
    printf '%s\n' '#!/bin/bash' 'case "$1" in' \
        '    fail) echo "checking the disk"; sleep 1; echo "disk full" >&2; exit $((RANDOM % 7 + 3)) ;;' \
        '    word) echo "the word is $(shuf -n 1 -e apple cherry plum quince)"; exec sleep infinity ;;' \
        '    *) exec sleep infinity ;;' 'esac' | sudo tee /usr/local/bin/exam-job.sh > /dev/null
    sudo chmod 755 /usr/local/bin/exam-job.sh
    roles=($(shuf -e fail word quiet))
    for i in 0 1 2; do
        u=exam-$(echo a b c | cut -d ' ' -f $((i + 1)))
        printf '[Service]\nExecStart=/usr/local/bin/exam-job.sh %s\n' "${roles[$i]}" |
            sudo tee /etc/systemd/system/$u.service > /dev/null
    done
    sudo systemctl daemon-reload
        sudo systemctl restart exam-a exam-b exam-c
    ```

    <details className="reveal">
    <summary>Check</summary>

    `systemctl --failed`: the failed unit; `systemctl show -p ExecMainStatus --value <UNIT>`: its status; the **last**
    line of `journalctl -u exam-a -u exam-b -u exam-c -g 'the word'`: the word, and the PID in `exam-job.sh[<PID>]`
    (the lines above it are from earlier runs). The 4 lines of `answers.txt` match.

    </details>

42. **Back on the network**: The container `exam-pc` lost its configuration. Working only **inside** it, give it the
    address `10.88.0.177/16`, and no other IPv4 address, so that it reaches `8.8.8.8` and finds `upb.ro`.

    ```bash
    sudo podman rm -f -t 0 exam-pc &> /dev/null
    sudo podman run -d --name exam-pc --hostname exam-pc --ip 10.88.0.77 --dns 192.0.2.53 --cap-add NET_ADMIN lab09 \
        sleep infinity
    sudo podman exec exam-pc ip -4 address flush dev eth0
    ```

    <details className="reveal">
    <summary>Check</summary>

    `sudo podman exec exam-pc ip -br -4 address show eth0`: only `10.88.0.177/16`;
    `sudo podman exec exam-pc ping -c 1 8.8.8.8`: `1 received`; `sudo podman exec exam-pc host upb.ro`:
    `upb.ro has address ...`.

    </details>

43. **A permanent connection, by hand**: Write, by hand, the NetworkManager connection `exam`, on the dummy card
    `exam0`, with the addresses `192.168.77.1/24` and `192.168.78.1/24`, and a route to `10.77.0.0/16` through
    `192.168.77.254`. Do not use `nmcli connection add` or `modify`. It must still work after
    `sudo systemctl restart NetworkManager`.

    <details className="reveal">
    <summary>Check</summary>

    `ip -br address show exam0`: `192.168.77.1/24 192.168.78.1/24`; `ip route show 10.77.0.0/16`:
    `10.77.0.0/16 via 192.168.77.254 dev exam0 proto static ...`; `sudo stat -c '%a %U' <FILE>`: `600 root`; the same
    after `sudo systemctl restart NetworkManager`.

    </details>

44. **Who answers**: On paper, write, for each command, the name on the system bus that it calls, and the process
    that has this name. Prove each answer with `busctl` (run the commands **without** `sudo`).

    `hostnamectl`, `timedatectl`, `loginctl`, `nmcli general`, `systemctl status NetworkManager`, `resolvectl`.

    <details className="reveal">
    <summary>Check</summary>

    | Command                           | Name on the bus                  | Process             |
    | --------------------------------- | -------------------------------- | ------------------- |
    | `hostnamectl`                     | `org.freedesktop.hostname1`      | `systemd-hostnamed` |
    | `timedatectl`                     | `org.freedesktop.timedate1`      | `systemd-timedated` |
    | `loginctl`                        | `org.freedesktop.login1`         | `systemd-logind`    |
    | `nmcli general`                   | `org.freedesktop.NetworkManager` | `NetworkManager`    |
    | `systemctl status NetworkManager` | `org.freedesktop.systemd1`       | `systemd` (PID 1)   |
    | `resolvectl`                      | `org.freedesktop.resolve1`       | `systemd-resolved`  |

    The proof: `sudo busctl monitor <NAME>` while the command runs shows its `method_call` (enough as a proof: for a
    name that starts its service at the first call, the monitor may miss the reply); `busctl list`, right after the
    command, gives the process of the name.

    </details>

## Wrap-up Questions

Use the **last 5 minutes** of the lab to answer these questions together with your colleagues and the teaching
assistant. There are no wrong answers for the last two.

1. Who is **PID 1**, and what does it do? What happens if it stops?
2. How is a **service** different from a program that you start in the terminal? How does `nmcli` talk to it?
3. What is a **unit file**? Why do you write yours in `/etc/systemd/system/`, and never in `/usr/lib/systemd/system/`?
4. What is the difference between `start` and `enable`? Between `stop` and `disable`?
5. Where do the messages of a service go? How do you see only the errors of one service, since the boot?
6. Why did systemd start `hello` again after `kill -9`, but not after `systemctl stop`? When do you need
   `daemon-reload`?
7. What does systemd do with a line of a unit file that it cannot read? How do you find such a line?
8. What is the difference between `ip address add` and `nmcli connection modify`? Which one survives a reboot, and why?
9. Which service of your computer surprised you, and what does it do?
10. Which command of today will you use first, the next time something on your computer does not start?

## Extra

1. **Services of your own user**: `systemctl --user` manages the services of your session, without `sudo`, from
   `~/.config/systemd/user/`. <small>→ `man systemd.unit`, search for `--user`</small>
2. **Socket activation**: `systemctl list-sockets` shows the sockets that systemd keeps open for services that do not
   run yet. <small>→ `man systemd.socket`</small>
3. **Template units**: `getty@tty2.service` is a copy of the unit `getty@.service`, with `tty2` as a parameter.
   <small>→ `man systemd.unit`, search for `template`</small>
4. **How safe is a service**: `systemd-analyze security hello` scores the walls around a service, and names the keys
   that build them (`ProtectSystem=`, `PrivateTmp=`). <small>→ `man systemd.exec`, search for `SANDBOXING`</small>
5. **`nmtui`**: a menu, in the terminal, for the connections of NetworkManager. <small>→ `man nmtui`</small>
