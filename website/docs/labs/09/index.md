# 09. Network Infrastructure

In the eighth lab you wrote shell scripts. In this lab you will look at how your computer talks to other computers. You
will first see what a **network** is and its **layers**, then the **network cards** and their **MAC addresses**, the
**IP address** and the **mask**, the **neighbors**, the **routing table** and the **default gateway**, the names of
**DNS** and of **`/etc/hosts`**, and the settings that **DHCP** gives. You will test the network with `ping` and
`traceroute`, build a small network of **containers** with **Podman**, find the **ports** of its programs and talk to
them with **`nc`**, log in to another computer with **`ssh`**, get an address with **`dhclient`**, and watch the packets
with **`tcpdump`**.

The most important idea of this lab is that a packet carries an address for each layer: the **MAC address** finds the
card in the local network, the **IP address** finds the computer across the networks, and the **port** finds the
program. A computer needs only an **IP address with its mask**, a **default gateway** and a **DNS server**, and DHCP
gives it all three.

## Objectives

- Understand what a network, a packet, a switch and a router are, and the address that each layer uses
- List the network cards and their MAC addresses with `ip link` and `nmcli`
- Print only one value of the output of a command (a MAC address, an IP address) with `awk` and `cut`
- Find the IP addresses and the masks of a computer with `ip address`, compute the network of an address, and tell
  private, public and special addresses apart
- Test if a computer answers with `ping`, understand why it fails, and find the MAC addresses of the neighbors with
  `ip neigh`
- Read the routing table with `ip route` and `ip route get`, find the default gateway, and the routers on the way with
  `traceroute`
- Turn a name into an IP address with `host`, find the DNS server of a computer with `resolvectl`, and give names to
  addresses without DNS in `/etc/hosts`
- Find what a computer received from DHCP with `nmcli`, and ask a DHCP server for an address with `dhclient`
- Run containers with `podman`, and inspect their network from inside and from outside
- List the TCP and UDP ports that wait for connections with `ss`, and test them or talk to them with `nc`
- Log in to another computer with `ssh`, copy files with `scp`, and give it a short name in `~/.ssh/config`
- Capture packets with `tcpdump`, choosing them with filters
- Find why a computer has no Internet, checking the layers from the bottom up

## Resources

1. _[Razvan Deaconescu, Razvan Rughinis, Mihai Carabas, Alexandru Radovici, Utilizarea Sistemelor de
   Operare, Printech 2021](https://github.com/systems-cs-pub-ro/carte-uso/releases/download/uso-ed1-2021/uso.pdf)_
   - Chapter 11 - _Rețelistică și Internet_, sections 11.1 - 11.6
2. _Brian Ward, How LINUX Works, 3rd Edition, No Starch Press, 2021_
   - Chapter 9 - _Understanding Your Network and Its Configuration_, sections 9.1 - 9.9, 9.13, 9.14, 9.16, 9.18,
     9.21 and 9.22
   - Chapter 10 - _Network Applications and Services_
3. _Andrew S. Tanenbaum, Nick Feamster, David Wetherall, Computer Networks, 6th Edition, Pearson, 2021_
   - Chapter 4 - _The Medium Access Control Sublayer_, sections 4.3 and 4.8
   - Chapter 5 - _The Network Layer_, section 5.6
   - Chapter 6 - _The Transport Layer_, sections 6.4 and 6.5
   - Chapter 7 - _The Application Layer_, section 7.1
4. _[Podman documentation](https://docs.podman.io/)_; _[tcpdump and pcap-filter](https://www.tcpdump.org/manpages/)_
5. The lecture slides: [09. Network Infrastructure](/docs/lectures/09)
6. The manual pages: `man ip-link`, `man ip-address`, `man ip-neighbour`, `man ip-route`, `man ping`,
   `man traceroute`, `man ss`, `man curl`, `man host`, `man resolvectl`, `man 5 hosts`, `man getent`,
   `man nsswitch.conf`, `man ssh`, `man scp`, `man ssh_config`, `man ssh-copy-id`, `man nmcli`, `man tcpdump`,
   `man pcap-filter`, `man podman-run`, `man podman-exec`,
   `man podman-logs`, and, online (the containers have no manual pages),
   _[`man nc`](https://manpages.debian.org/trixie/netcat-openbsd/nc.1.en.html)_,
   _[`man dhclient`](https://manpages.debian.org/trixie/isc-dhcp-client/dhclient.8.en.html)_,
   _[`man dhclient.leases`](https://manpages.debian.org/trixie/isc-dhcp-client/dhclient.leases.5.en.html)_ and
   _[`man dnsmasq`](https://manpages.debian.org/trixie/dnsmasq-base/dnsmasq.8.en.html)_

## Fedora and Ubuntu

The examples come from the Fedora computers of the lab. On Ubuntu, the commands are the same, with a few differences:

|                                      | Fedora                                                                | Ubuntu                                                                  |
| ------------------------------------ | --------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| install the tools of the lab         | `sudo dnf install podman tcpdump traceroute bind-utils netcat`        | `sudo apt install podman tcpdump traceroute bind9-host netcat-openbsd`  |
| the service that sets up the cards   | NetworkManager (`nmcli`)                                              | NetworkManager on Ubuntu Desktop; `systemd-networkd` on Ubuntu Server   |
| `ipcalc` (an exercise at home)       | installed                                                             | `sudo apt install ipcalc`; it prints the same values, in another layout |
| the `hosts:` line of `nsswitch.conf` | `files myhostname resolve [!UNAVAIL=return] dns`                      | `files mdns4_minimal [NOTFOUND=return] dns`                             |
| the virtual switch of `sudo podman`  | `podman0`                                                             | `podman0` (older versions of Podman: `cni-podman0`)                     |
| in a VirtualBox VM, with NAT         | the card `enp0s3`, the address `10.0.2.15/24`, the gateway `10.0.2.2` | the same                                                                |

The names and the addresses of your computer differ from the ones in the examples: compare your screen with the Checks.

## What Is a Network

A **network** is a group of computers connected so that they can send data to each other. The data travels in
**packets**: small blocks of bytes (at most about 1500), each with the address of the computer that sent it and of the
one that must receive it. Think of a long story sent by post as many letters, each in its own envelope.

| Device           | What it does                                                                      |
| ---------------- | --------------------------------------------------------------------------------- |
| **network card** | connects a computer to a network, with a cable or with radio waves (Wi-Fi)        |
| **switch**       | connects the computers of **one** local network (the lab room) with cables        |
| **router**       | connects **two or more** networks, and forwards the packets from one to the other |
| a home router    | a switch, a Wi-Fi access point and a router in one box                            |

:::note

The **Internet** is a network of networks, joined by routers.

:::

A **server** is a program that waits for requests (a web server); a **client** is a program that sends them (the
browser).

![The network of the lab](./images/lab-room.svg)

### The Layers

Sending data is split into **layers**. Each layer solves one problem, has its own kind of address, and uses the layer
below it:

| Layer          | The question it answers              | Address                      | Example             |
| -------------- | ------------------------------------ | ---------------------------- | ------------------- |
| 5. application | what does the program want?          | a name                       | `upb.ro`            |
| 4. transport   | which program, on that computer?     | a **port**                   | `443`               |
| 3. network     | which computer, across all networks? | an **IP address**            | `10.41.1.27`        |
| 2. link        | which card, in the local network?    | a **MAC address**            | `8c:16:45:a2:3b:91` |
| 1. physical    | how do the bits travel?              | none: a cable or radio waves |                     |

The card does not send the packet alone: it puts it inside a **frame**, which adds the MAC addresses of the card that
sends it and of the card that must receive it. A frame travels only inside one local network. Think of a letter put
in a second envelope, addressed only to the next stop.

This lab goes through the layers from the bottom up: the network cards and their MAC addresses (link), the IP
addresses and the routes (network), the ports (transport), and DNS (application).

## Network Cards

An **Ethernet** card uses a cable, a **Wi-Fi** card radio waves. Each frame has the MAC address of the card that sent it
and of the card that must receive it.

A **MAC address** has 48 bits, written as 6 bytes in hexadecimal: `8c:16:45:a2:3b:91`. The first 3 bytes name the
manufacturer. It makes sense only **in the local network**: the switch uses it to send each frame only on the cable of
its card. A frame sent to `ff:ff:ff:ff:ff:ff`, the **broadcast** address, reaches every card of the network.

### Network Interfaces: `ip link`

Linux names each card a **network interface**:

```shell-session
[student@fedora ~]$ ip -br link
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
enp3s0           UP             8c:16:45:a2:3b:91 <BROADCAST,MULTICAST,UP,LOWER_UP>
[student@fedora ~]$ cat /sys/class/net/enp3s0/address
8c:16:45:a2:3b:91
```

- `-br` (_brief_) printed one line for each interface: its name, its state, its MAC address and its flags; `/sys`
  has the same details, in files.

| Part of the line         | What it means                                                         |
| ------------------------ | --------------------------------------------------------------------- |
| `lo`                     | the **loopback**: a virtual card, the computer talks to itself        |
| `en...`, `wl...`         | an Ethernet card, a Wi-Fi card; `p3s0` is its place on the PCI bus    |
| `UP`, `DOWN`             | the card can send data now, or it cannot                              |
| `LOWER_UP`               | the cable (or the radio) is connected; `NO-CARRIER`: no cable         |
| `BROADCAST`, `MULTICAST` | the card can send to every card of the network, or to a group of them |

### Printing One Value

A script, or a Check, often needs only one value: a MAC address, an IP address. `ip -br` prints one line for each card,
with the values separated by spaces; `show <IF>` keeps only one card, and `-4` only the IPv4 addresses. Cut the value
out with the tools of lab 06: [`awk`](/docs/labs/06#computing-awk) and [`cut`](/docs/labs/06#cutting-columns-cut).

```shell-session
[student@fedora ~]$ ip -br link show enp3s0
enp3s0           UP             8c:16:45:a2:3b:91 <BROADCAST,MULTICAST,UP,LOWER_UP>
[student@fedora ~]$ ip -br link show enp3s0 | awk '{print $2}'
UP
```

| Command            | What it prints                                                                     |
| ------------------ | ---------------------------------------------------------------------------------- |
| `awk '{print $3}'` | the third word of each line; `$NF` is the last word                                |
| `cut -d/ -f1`      | what is before the first `/` (`-d` is the separator, `-f` the number of the field) |
| `grep <WORD>`      | only the lines that contain `<WORD>`                                               |

### NetworkManager: `nmcli`

On Fedora, the service **NetworkManager** sets up the cards; `nmcli` is its command. The settings of a card are a
**connection**, with a name:

```shell-session
[student@fedora ~]$ nmcli device status
DEVICE  TYPE      STATE                   CONNECTION
enp3s0  ethernet  connected               Wired connection 1
lo      loopback  connected (externally)  lo
```

| Command                  | What it does                                                  |
| ------------------------ | ------------------------------------------------------------- |
| `nmcli device status`    | the cards, their state and their connection                   |
| `nmcli device show <IF>` | every detail of a card: MAC address, IP address, gateway, DNS |
| `nmcli device wifi list` | the Wi-Fi networks around (on a computer with a Wi-Fi card)   |

:::danger

In this lab you only **look** at the network settings. Do not run `nmcli` commands that change them (`modify`, `up`,
`down`, `connect`, `disconnect`): your computer and your colleagues need the network.

:::

## IP Addresses

To reach a computer in **another** network, each computer also has an **IP address**: 32 bits, written as 4 numbers
from `0` to `255`, such as `10.41.1.27`. Think of a postal address: the street is the **network**, the number is the
**computer** on that street.

### Addresses and Masks: `ip address`

The **mask**, written after a `/`, says how many bits from the left name the network: in `10.41.1.27/24`, the network
is `10.41.1.0/24`, and the last 8 bits (`27`) name the computer. Computers of the same network talk directly; for any
other network, they need a router.

```shell-session
[student@fedora ~]$ ip -br address
lo               UNKNOWN        127.0.0.1/8 ::1/128
enp3s0           UP             10.41.1.27/24 fe80::6a1c:3e0f:7d24:9b11/64
[student@fedora ~]$ ip address show enp3s0
2: enp3s0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    link/ether 8c:16:45:a2:3b:91 brd ff:ff:ff:ff:ff:ff
    inet 10.41.1.27/24 brd 10.41.1.255 scope global dynamic noprefixroute enp3s0
       valid_lft 85127sec preferred_lft 85127sec
    inet6 fe80::6a1c:3e0f:7d24:9b11/64 scope link noprefixroute
       valid_lft forever preferred_lft forever
```

- `inet` is the IPv4 address and `brd` the broadcast address of the network; `dynamic` and `valid_lft` say that the
  address came from DHCP, for a limited time (see [Automatic Configuration: DHCP](#automatic-configuration-dhcp)).
- `inet6` is an **IPv6** address: 128 bits, in hexadecimal. This lab uses IPv4, and only looks at the `fe80::...`
  address that every card gives itself.

### Computing the Network

The First Steps use only `/24`, `/16` and `/8`, where the mask ends at a byte. The exercises at home and the exam also
use masks that end inside a byte, such as `/26`: write that byte in binary, keep the bits of the network, and set the
other bits to `0` for the **network** and to `1` for the **broadcast**. The addresses in between are for the computers:
with `n` bits for the computer, there are 2ⁿ - 2 of them.

| `192.168.10.77/26`: 24 + **2** bits of network | The last byte, in binary | Address                     |
| ---------------------------------------------- | ------------------------ | --------------------------- |
| the address                                    | `01` `001101`            | `192.168.10.77`             |
| the network: the other bits `0`                | `01` `000000`            | `192.168.10.64`             |
| the broadcast: the other bits `1`              | `01` `111111`            | `192.168.10.127`            |
| the computers                                  |                          | `.65` - `.126`: 2⁶ - 2 = 62 |

### Special Addresses

| Address                                         | What it means                                                          |
| ----------------------------------------------- | ---------------------------------------------------------------------- |
| `127.0.0.0/8` (usually `127.0.0.1`), `::1`      | the **loopback** (`localhost`): this computer                          |
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | **private** networks: free for anyone, **not routed** on the Internet  |
| `169.254.0.0/16`, `fe80::/10`                   | **link local**: only for the local network                             |
| `0.0.0.0`                                       | any address of this computer: a server that waits on all its addresses |
| the last address of a network (`10.41.1.255`)   | the **broadcast** of the network: every computer in it                 |

### Private Addresses and NAT

A home or a lab gets a single **public** address from its Internet provider. The computers inside use private
addresses, and the router replaces the source address of every packet that goes out with its public address, then
changes the replies back. This is **NAT** (_Network Address Translation_). Think of a company with one phone number:
the receptionist knows which desk each call is for.

```shell-session
[student@fedora ~]$ curl -s https://ifconfig.me; echo
141.85.227.12
```

- `ifconfig.me` answers with the address it sees: `141.85.227.12`, not `10.41.1.27`, because a router did NAT.

## Testing a Computer: `ping`

`ping` sends an ICMP _echo request_, and the other computer answers with an _echo reply_:

```shell-session
[student@fedora ~]$ ping -c 3 8.8.8.8
PING 8.8.8.8 (8.8.8.8) 56(84) bytes of data.
64 bytes from 8.8.8.8: icmp_seq=1 ttl=117 time=12.4 ms
64 bytes from 8.8.8.8: icmp_seq=2 ttl=117 time=12.1 ms
64 bytes from 8.8.8.8: icmp_seq=3 ttl=117 time=12.3 ms

--- 8.8.8.8 ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2003ms
rtt min/avg/max/mdev = 12.104/12.266/12.402/0.123 ms
```

- `-c 3` sent 3 packets; without it, `ping` runs until <kbd>Ctrl</kbd>+<kbd>C</kbd>. `time` is the **round trip time**,
  from the request to the reply; `ttl` is explained in [The Routers on the Way](#the-routers-on-the-way-traceroute).

| Message                           | What it means                                                                                   |
| --------------------------------- | ----------------------------------------------------------------------------------------------- |
| `Network is unreachable`          | no route to that network: usually no default gateway                                            |
| `Destination Host Unreachable`    | an address of your own network, but nobody has it: the computer is off, or the address is wrong |
| `100% packet loss`, no other line | no reply came: the computer is down, or a **firewall** drops `ping`, as many servers do         |

## Neighbors: `ip neigh`

To send a packet to `10.41.1.28`, in its own network, the computer needs the MAC address of that card. It asks the
whole network with a broadcast, "who has `10.41.1.28`?", and the card that has it answers. This is **ARP**. The answers
are kept in the **neighbor table**:

```shell-session
[student@fedora ~]$ ip neigh
10.41.1.1 dev enp3s0 lladdr 70:b5:e8:2d:91:4c REACHABLE
10.41.1.28 dev enp3s0 lladdr 8c:16:45:a2:3c:07 STALE
```

- Each line is an address of the local network and its MAC address (`lladdr`). `REACHABLE`: used just now; `STALE`: an
  older answer; `FAILED`: nobody answered. Ignore the IPv6 lines, with `fe80::` addresses.

For an address in **another** network, the frame goes to the MAC address of the **gateway** (see
[The Routing Table](#the-routing-table-ip-route)); the details are in [The Way of a Packet](#the-way-of-a-packet).

## Routing

A **router** is a computer with a card in each network that it joins (see [What Is a Network](#what-is-a-network)).

### The Routing Table: `ip route`

For every packet, the kernel looks in the **routing table**: one line for each network it can reach.

```shell-session
[student@fedora ~]$ ip route
default via 10.41.1.1 dev enp3s0 proto dhcp src 10.41.1.27 metric 100
10.41.1.0/24 dev enp3s0 proto kernel scope link src 10.41.1.27 metric 100
[student@fedora ~]$ ip route get 8.8.8.8
8.8.8.8 via 10.41.1.1 dev enp3s0 src 10.41.1.27 uid 1000
    cache
[student@fedora ~]$ ip route get 10.41.1.28
10.41.1.28 dev enp3s0 src 10.41.1.27 uid 1000
    cache
```

- `10.41.1.0/24 dev enp3s0`: the own network, reached **directly**.
- `default via 10.41.1.1`: every other address goes to the **default gateway**, the router `10.41.1.1`.
- `ip route get` printed the line chosen for one address: `8.8.8.8` goes `via` the gateway, `10.41.1.28` directly.

When several lines match, the kernel picks the **most specific** one, with the longest mask: for `10.41.1.28`, `/24`
beats `default` (`/0`). Think of the signs at a junction: "Bucharest center" beats "all directions".

### The Routers on the Way: `traceroute`

```shell-session
[student@fedora ~]$ traceroute -n 8.8.8.8
traceroute to 8.8.8.8 (8.8.8.8), 30 hops max, 60 byte packets
 1  10.41.1.1  0.512 ms  0.488 ms  0.471 ms
 2  141.85.241.1  1.203 ms  1.187 ms  1.164 ms
 3  * * *
 4  37.128.225.9  3.880 ms  3.871 ms  3.902 ms
 5  142.250.212.98  4.415 ms  4.402 ms  4.396 ms
 6  8.8.8.8  4.211 ms  4.198 ms  4.176 ms
```

- One line for each router, in order: line `1` is the default gateway, the last line the destination. `-n` printed
  addresses, not names; `* * *` is a router that did not answer, but still forwarded the packets.

Every IP packet has a **TTL** (_Time To Live_), which each router decreases by 1; a router that gets it to `0` drops the
packet and tells the sender (ICMP _time exceeded_). `traceroute` sends packets with TTL 1, 2, 3, ...: each one dies one
router further, and that router tells who it is. `tracepath -n` does almost the same, and is always installed. Some
firewalls drop the packets of `traceroute`: then every line after the last router that let them through is `* * *`.

## Names: DNS

**DNS** (_Domain Name System_) turns names, such as `upb.ro`, into IP addresses: the computer asks a **DNS server**,
which knows the answer or asks other DNS servers. Think of the contacts of your phone: you choose a name, the phone
dials the number.

```shell-session
[student@fedora ~]$ host upb.ro
upb.ro has address 141.85.220.33
upb.ro mail is handled by 0 ironport.upb.ro.
[student@fedora ~]$ resolvectl dns
Global:
Link 2 (enp3s0): 10.41.1.1
```

- A name has several **records**: here its IPv4 address (`A`) and its mail server (`MX`).
- `enp3s0` asks the DNS server `10.41.1.1`. `resolvectl` talks to `systemd-resolved`, the service that asks DNS for
  all the programs (the next lab sets it up).

| Command                 | What it does                                            |
| ----------------------- | ------------------------------------------------------- |
| `host <NAME>`           | the addresses and the mail server of a name             |
| `host -t <TYPE> <NAME>` | only one kind of record: `A`, `AAAA` (IPv6), `MX`, `NS` |
| `host <IP>`             | the name of an address                                  |
| `host <NAME> <SERVER>`  | asks another DNS server                                 |
| `resolvectl dns`        | the DNS servers of the computer                         |

:::caution

Without DNS, `ping 8.8.8.8` still works, but `ping google.com` says `Temporary failure in name resolution`: when "the
Internet does not work", test an address **and** a name.

:::

### Names Without DNS: `/etc/hosts`

Before DNS, a computer looks in **`/etc/hosts`**: one line for each address, then its names. It is the place for names
that DNS does not know, such as the computers of a small network. Think of a note on the fridge with the numbers of the
family: you read it before you search the contacts of your phone.

```shell-session
[student@fedora ~]$ cat /etc/hosts
# Loopback entries; do not change.
# For historical reasons, localhost precedes localhost.localdomain:
127.0.0.1   localhost localhost.localdomain localhost4 localhost4.localdomain4
::1         localhost localhost.localdomain localhost6 localhost6.localdomain6
...
[student@fedora ~]$ grep '^hosts' /etc/nsswitch.conf
hosts:      files myhostname resolve [!UNAVAIL=return] dns
[student@fedora ~]$ getent hosts localhost
::1             localhost localhost.localdomain localhost6 localhost6.localdomain6
```

- The `hosts:` line of `/etc/nsswitch.conf` (the order of the sources of names) starts with `files`: `/etc/hosts` comes
  first. Ubuntu has another line, with `files` first too (see [Fedora and Ubuntu](#fedora-and-ubuntu)).
- `getent hosts` finds a name the way every program does (`ping`, `curl`, the browser), in that order.

| Command or file                 | What it does                                                     |
| ------------------------------- | ---------------------------------------------------------------- |
| `/etc/hosts`                    | `<IP> <NAME> <OTHER NAMES>`, one address per line; `#` a comment |
| `getent hosts <NAME>`           | finds a name like every program: `/etc/hosts` first, then DNS    |
| `grep hosts /etc/nsswitch.conf` | the order of the sources of names                                |

:::caution

`host` asks **only** DNS: it does not read `/etc/hosts`. To find out what `ping` or the browser will use, run
`getent hosts`.

:::

`/etc/hosts` belongs to `root`: write in it with `sudo tee -a` (see [The Redirect Trap](/docs/labs/05#the-redirect-trap)
in lab 05). In this lab, you change it only in the containers, where you are `root`.

## Automatic Configuration: DHCP

The address, the mask, the gateway and the DNS server are written by hand (a **static** configuration, for servers), or
given by a **DHCP server**. The address is **leased** for a time, and the client renews it before it expires. At home,
the DHCP server is the home router. The client has no address yet, so it starts with a broadcast, over UDP (port `68` to
port `67`):

| Message    | From, to                  | What it says                                                       |
| ---------- | ------------------------- | ------------------------------------------------------------------ |
| `DISCOVER` | the client, to everybody  | is there a DHCP server?                                            |
| `OFFER`    | the server, to the client | I can give you `10.41.1.27/24`, the gateway, the DNS, for 24 hours |
| `REQUEST`  | the client, to everybody  | I take `10.41.1.27`, from the server `10.41.1.1`                   |
| `ACK`      | the server, to the client | it is yours                                                        |

### What Your Computer Received

On the lab computers, NetworkManager is the DHCP client:

```shell-session
[student@fedora ~]$ nmcli device show enp3s0 | grep IP4
IP4.ADDRESS[1]:                         10.41.1.27/24
IP4.GATEWAY:                            10.41.1.1
IP4.ROUTE[1]:                           dst = 10.41.1.0/24, nh = 0.0.0.0, mt = 100
IP4.ROUTE[2]:                           dst = 0.0.0.0/0, nh = 10.41.1.1, mt = 100
IP4.DNS[1]:                             10.41.1.1
```

- The same values as `ip -br address`, `ip route` and `resolvectl dns`. `nmcli -f DHCP4 device show enp3s0` adds the
  lease time (`dhcp_lease_time`, in seconds) and the server (`dhcp_server_identifier`).

You will ask for an address yourself, in a container, in [Asking for an Address](#asking-for-an-address-dhclient).

## Containers

A **container** is a lightweight virtual machine that shares the kernel of your computer. It has its own files, its own
processes and its **own network**: cards, addresses, routing table and ports. It runs no kernel of its own, so it starts
in a second and needs little memory. Think of a flat in a block of flats: its own door and address, but the same
building (the kernel). **Podman** builds images and runs containers.

![Virtual machines and containers](./images/containers-vm.svg)

In this lab, a container is only a tool: a small computer, inside yours, to test the network on. For the exercises,
[Working in a Container](#working-in-a-container) is all you need; [Running Containers](#running-containers-podman)
explains how a container is made.

### Working in a Container

Each container has a **name** (`pc1`, `web`, `dhcp`, `client`, `lost`), chosen by the command that starts it. The
exercises give you that command: copy it as it is. Then, from a terminal of your computer:

| What you want                                  | Command                             | The prompt                         |
| ---------------------------------------------- | ----------------------------------- | ---------------------------------- |
| type several commands **inside** the container | `sudo podman exec -it <NAME> bash`  | `root@<NAME>:/#`; `exit` goes back |
| run **one** command inside the container       | `sudo podman exec <NAME> <COMMAND>` | stays `[student@fedora lab09]$`    |
| list the containers that run, with their names | `sudo podman ps`                    |                                    |
| stop a container and delete it                 | `sudo podman rm -f <NAME>`          |                                    |

```shell-session
[student@fedora lab09]$ sudo podman exec -it pc1 bash
root@pc1:/# ip -br address
lo               UNKNOWN        127.0.0.1/8 ::1/128
eth0@if4         UP             10.88.0.11/16 fe80::6c2b:91ff:fe5a:c7d/64
root@pc1:/# exit
exit
[student@fedora lab09]$ sudo podman exec pc1 ip -br address
lo               UNKNOWN        127.0.0.1/8 ::1/128
eth0@if4         UP             10.88.0.11/16 fe80::6c2b:91ff:fe5a:c7d/64
```

- `sudo podman exec -it pc1 bash` opened a shell in `pc1`: the prompt became `root@pc1:/#`, and `ip` showed the
  network of `pc1`, not the one of your computer. `exit` went back to your computer.
- `sudo podman exec pc1 ip -br address` ran only that command in `pc1`, and printed the same thing.

:::caution

Look at the prompt before each command: `[student@fedora lab09]$` runs it on your computer, `root@pc1:/#` in `pc1`. The
same command prints different things in the two places. Keep one terminal for each place you work in.

:::

### Running Containers: `podman`

The image `lab09` is built from this file. On the lab computers it is ready; at home, [exercise 1](#first-steps) builds
it:

```bash title="~/lab09/Containerfile"
FROM docker.io/library/debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 iputils-ping bind9-host traceroute \
        curl ca-certificates python3 isc-dhcp-client dnsmasq-base netcat-openbsd openssh-server openssh-client && \
    rm -rf /var/lib/apt/lists/* /etc/ssh/ssh_host_* && \
    sed -i 's/^session\s\+required\s\+pam_loginuid.so/session optional pam_loginuid.so/' /etc/pam.d/sshd && \
    useradd -m -s /bin/bash bob && echo bob:uso2026 | chpasswd
```

- `FROM` is the image to start from: a minimal Debian, 30 MB. `RUN` downloads the list of packages, installs only the
  tools of the lab, then deletes the list, to keep the image small. The last lines prepare the SSH server of
  [Remote Connections](#remote-connections-ssh): no keys in the image, and a user `bob`.

The **image** is a template: files that never change, built once with `podman build`. A **container** is a running copy
of the image, started with `podman run`, with its own changes, its own program and its own network. `podman rm` deletes
a container, not its image. The image is like the file of a program, a container like a process (see
[Inspecting Processes](/docs/labs/03#inspecting-processes) in lab 03).

![An image and the containers started from it](./images/image-container.svg)

```shell-session
[student@fedora lab09]$ sudo podman run -d --name pc1 --hostname pc1 --ip 10.88.0.11 lab09 sleep infinity
3f9c2a7d1e5b8c04a6d2f1e9b7c3a5d8e0f2b4c6a8d1e3f5a7c9b2d4e6f8a0c1
[student@fedora lab09]$ sudo podman ps
CONTAINER ID  IMAGE                   COMMAND         CREATED        STATUS        PORTS       NAMES
3f9c2a7d1e5b  localhost/lab09:latest  sleep infinity  5 seconds ago  Up 5 seconds              pc1
```

- `podman run -d` started `pc1` in the background, with the address `10.88.0.11`. Its program, `sleep infinity`, does
  nothing, forever: a container lives as long as its program. In a shell in `pc1` you are `root`, but only inside the
  container.

| Command                                              | What it does                                                      |
| ---------------------------------------------------- | ----------------------------------------------------------------- |
| `sudo podman build -t <IMAGE> .`                     | builds an image from the `Containerfile` of the current directory |
| `sudo podman images`                                 | lists the images                                                  |
| `sudo podman run -d --name <NAME> <IMAGE> <PROGRAM>` | starts a container in the background, running `<PROGRAM>`         |
| `sudo podman ps -a`                                  | lists the containers, also the stopped ones                       |
| `sudo podman logs <NAME>`                            | prints the output of the program of the container                 |

| Option of `run`               | What it does                                                                 |
| ----------------------------- | ---------------------------------------------------------------------------- |
| `--hostname <NAME>`           | the name of the computer, inside the container                               |
| `--ip <IP>`                   | a fixed IP address                                                           |
| `--dns <IP>`                  | the DNS server of the container, instead of the one of your computer         |
| `--add-host <NAME>:<IP>`      | adds a line to `/etc/hosts` of the container                                 |
| `--cap-add NET_ADMIN,NET_RAW` | lets the container change its **own** network settings (`dhclient` needs it) |

:::caution

Always write `sudo podman`: only then does each container get its own address. The images of `root` and of `student`
are separate, so an image built without `sudo` is not seen by `sudo podman run`.

:::

### The Network of the Containers

`sudo podman` builds a **virtual switch**, `podman0`, and plugs into it each container and **your computer** too:

| Plugged into the switch | With the card                                         | The address     |
| ----------------------- | ----------------------------------------------------- | --------------- |
| your computer           | `podman0` (the same name as the switch)               | `10.88.0.1/16`  |
| `pc1`                   | `eth0` in `pc1`, joined by a virtual cable to `veth0` | `10.88.0.11/16` |

So your computer talks to the containers like any computer of their network. It is also their **router** (their
gateway is `10.88.0.1`) and does **NAT** for them, like a home router.

![The network of the lab, with the containers inside the computer](./images/lab-network.svg)

```shell-session
[student@fedora lab09]$ sudo podman exec pc1 ip -br address
lo               UNKNOWN        127.0.0.1/8 ::1/128
eth0@if4         UP             10.88.0.11/16 fe80::6c2b:91ff:fe5a:c7d/64
[student@fedora lab09]$ sudo podman exec pc1 ip route
default via 10.88.0.1 dev eth0 proto static metric 100
10.88.0.0/16 dev eth0 proto kernel scope link src 10.88.0.11
[student@fedora lab09]$ ip -br address
lo               UNKNOWN        127.0.0.1/8 ::1/128
enp3s0           UP             10.41.1.27/24 fe80::6a1c:3e0f:7d24:9b11/64
podman0          UP             10.88.0.1/16 fe80::cc5e:9aff:fe1b:2207/64
veth0@if2        UP             fe80::5812:6bff:fe40:9a1e/64
```

- `pc1` has its own card, address and routing table; its gateway, `10.88.0.1`, is your computer. `@if4` is the other
  end of the cable: interface number `4` of your computer, `veth0`.
- Your computer got `podman0`, its card on the switch, and `veth0`, the end of the cable of `pc1` (it has no IPv4
  address: it only carries frames). The new route `10.88.0.0/16 dev podman0` sends the packets for the containers
  through `podman0`.
- `pc1` asks the same DNS server as your computer: podman writes it in `/etc/resolv.conf` of the container (`--dns`
  chooses another one).

## Ports: TCP and UDP

A **port**, a number from `1` to `65535`, finds the program inside a computer. A server waits on a fixed port: `22` for
SSH, `53` for DNS, `80` and `443` for the Web; a client gets a random free port for each connection. Two protocols carry
the data:

|              | TCP (like a phone call)              | UDP (like a postcard)                     |
| ------------ | ------------------------------------ | ----------------------------------------- |
| a connection | yes: opened first, closed at the end | no: each datagram travels alone           |
| lost data    | noticed, and sent again              | lost: the program handles it, if it cares |
| used by      | the Web, SSH, e-mail                 | DNS, DHCP, video calls, games             |

### Listening Programs: `ss`

`ss` lists the **sockets**: what a program uses to send and receive on a port.

```shell-session
[student@fedora ~]$ ss -tuln
Netid State  Recv-Q Send-Q  Local Address:Port  Peer Address:Port Process
udp   UNCONN 0      0          127.0.0.54:53         0.0.0.0:*
udp   UNCONN 0      0       127.0.0.53%lo:53         0.0.0.0:*
udp   UNCONN 0      0           127.0.0.1:323        0.0.0.0:*
tcp   LISTEN 0      4096       127.0.0.54:53         0.0.0.0:*
tcp   LISTEN 0      4096    127.0.0.53%lo:53         0.0.0.0:*
tcp   LISTEN 0      4096        127.0.0.1:631        0.0.0.0:*
...
[student@fedora ~]$ sudo ss -tlnp
State  Recv-Q Send-Q  Local Address:Port  Peer Address:Port Process
LISTEN 0      4096       127.0.0.54:53         0.0.0.0:*     users:(("systemd-resolve",pid=812,fd=20))
LISTEN 0      4096    127.0.0.53%lo:53         0.0.0.0:*     users:(("systemd-resolve",pid=812,fd=18))
LISTEN 0      4096        127.0.0.1:631        0.0.0.0:*     users:(("cupsd",pid=1104,fd=7))
...
```

- `127.0.0.53%lo:53` is port `53` (DNS), only on the loopback: the DNS service of your computer. `0.0.0.0:22` would
  mean port `22` on **every** address.

| Option or column | What it means                                                            |
| ---------------- | ------------------------------------------------------------------------ |
| `-t`, `-u`       | TCP sockets, UDP sockets                                                 |
| `-l`             | only the sockets that wait for clients; without it, the open connections |
| `-n`             | numbers, not names: `53`, not `domain`                                   |
| `-p`             | the program of the socket (with `sudo`, for the programs of every user)  |
| `LISTEN`         | a TCP server waits for connections; `ESTAB`, an open connection          |
| `UNCONN`         | a UDP socket: UDP has no connections                                     |

A container has its own ports. [Exercise 10](#first-steps) starts a web server in the container `web`:

```bash
sudo podman run -d --name web --hostname web --ip 10.88.0.80 lab09 python3 -m http.server --bind 0.0.0.0 8080
```

```shell-session
[student@fedora lab09]$ sudo podman exec web ss -tln
State  Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
LISTEN 0      5            0.0.0.0:8080       0.0.0.0:*
[student@fedora lab09]$ ss -tln | grep 8080
[student@fedora lab09]$ curl -I http://10.88.0.80:8080
HTTP/1.0 200 OK
...
```

- Port `8080` is in the network of `web`, not of your computer. `curl -I` asked only for the headers of the page.

### Talking to a Port: `nc`

`nc` (_netcat_) opens a TCP connection to a port, or waits for one, and joins it to the terminal: what you type goes to
the other end, and what arrives is printed. A pipe (see [Pipes](/docs/labs/03#pipes-) in lab 03) joins two programs of
one computer; `nc` joins two programs across the network. It speaks no protocol of its own, so it can test any port.

Two terminals: `web` waits on port `9000`, and `pc1` connects to it. Each side then typed one line:

```shell-session title="terminal 1: your computer"
[student@fedora lab09]$ sudo podman exec -it web nc -l -v 9000
Listening on 0.0.0.0 9000
Connection received on 10.88.0.11 41934
hello, web
hello, pc1
^C
```

```shell-session title="terminal 2: a shell in pc1"
root@pc1:/# nc -zv 10.88.0.80 22 8080
nc: connect to 10.88.0.80 port 22 (tcp) failed: Connection refused
Connection to 10.88.0.80 8080 port [tcp/http-alt] succeeded!
root@pc1:/# nc 10.88.0.80 9000
hello, web
hello, pc1
^C
root@pc1:/# printf 'GET /notes.txt HTTP/1.0\r\n\r\n' | nc 10.88.0.80 8080 | head -2
HTTP/1.0 404 File not found
Server: SimpleHTTP/0.6 Python/3.13.5
```

- `nc -zv` tested two ports without sending anything: nobody waits on `22`, `8080` is open.
- `nc -l -v 9000` waited for one client, and printed its address and port. <kbd>Ctrl</kbd>+<kbd>C</kbd>, on either side,
  closed the connection.
- `printf ... | nc` sent a request of the Web by hand, the one that `curl` writes for you: `GET`, the page, then an
  empty line. `web` has no `notes.txt`, so it answered `404`.

| Command or option  | What it does                                                       |
| ------------------ | ------------------------------------------------------------------ |
| `nc <HOST> <PORT>` | connects to `<PORT>` of `<HOST>` (an address or a name)            |
| `nc -l <PORT>`     | waits for **one** client on `<PORT>`                               |
| `-v`               | prints what happens: the connection, or the error                  |
| `-z`               | only tests if the port is open; a range: `8000-8100`               |
| `-u`               | UDP instead of TCP                                                 |
| `-N`               | closes the connection at the end of the input (`< <FILE>`, a pipe) |
| `-w <SECONDS>`     | gives up after `<SECONDS>` of silence                              |
| `-k`               | with `-l`: waits for the next client, instead of ending            |

:::note

There are several programs called `nc`, with a few different options. The containers of the lab have the one of
OpenBSD (`netcat-openbsd`); Fedora calls it `netcat`, and also has `ncat`, from Nmap.

:::

Between two computers of the lab, `nc` works the same way: one computer waits with `nc -l 9000`, the other connects to
its IP address. A port above `1023` needs no `sudo`: only `root` may wait on the ports `1` - `1023`.

## Remote Connections: SSH

**SSH** (_Secure Shell_) opens a shell on another computer, over a TCP connection to port `22`. Unlike `nc`, it asks who
you are, and it **encrypts** everything: what you type and what the other computer prints. The other computer runs an
SSH server, `sshd`; you run the client, `ssh`. Think of a remote control: the TV is in another room, the buttons are in
your hand.

The lab computers do not run an SSH server (lab 10 shows how to turn on a service), so you log in to a container,
`remote`. Its image has a user `bob`, with the password `uso2026`. [Exercise 13](#first-steps) starts it:

```bash
sudo podman run -d --name remote --hostname remote --ip 10.88.0.30 lab09 \
    sh -c 'ssh-keygen -A && mkdir -p /run/sshd && exec /usr/sbin/sshd -D -e'
```

- `ssh-keygen -A` made the keys of the server, new for each container; `sshd -D -e` waits on port `22`, and writes its
  log for `sudo podman logs remote`.

### Logging In: `ssh`

```shell-session
[student@fedora lab09]$ ssh bob@10.88.0.30
The authenticity of host '10.88.0.30 (10.88.0.30)' can't be established.
ED25519 key fingerprint is SHA256:...
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
Warning: Permanently added '10.88.0.30' (ED25519) to the list of known hosts.
bob@10.88.0.30's password:
...
bob@remote:~$ hostname
remote
bob@remote:~$ exit
logout
Connection to 10.88.0.30 closed.
[student@fedora lab09]$ ssh bob@10.88.0.30 hostname
bob@10.88.0.30's password:
remote
```

- The first time, `ssh` did not know the key of the server, and asked. `yes` saved it in `~/.ssh/known_hosts`; from
  then on, `ssh` checks that the server still has the same key, so that nobody can pretend to be it.
- The prompt became `bob@remote:~$`: the commands ran on `remote`, until `exit`.
- With a command after the address, `ssh` ran only that command on `remote`, and came back.

| Command                       | What it does                                                           |
| ----------------------------- | ---------------------------------------------------------------------- |
| `ssh <USER>@<HOST>`           | logs in as `<USER>` on `<HOST>` (an address or a name)                 |
| `ssh <USER>@<HOST> <COMMAND>` | runs only `<COMMAND>` there, and prints its output here                |
| `ssh -p <PORT> <USER>@<HOST>` | a server that waits on another port than `22`                          |
| `ssh-copy-id <USER>@<HOST>`   | copies your public key to the server: the next logins need no password |
| `ssh-keygen -R <HOST>`        | forgets the key of a server, in `~/.ssh/known_hosts`                   |

Instead of a password, `ssh` can use the **SSH key** that you made for GitHub in
[lab 07](/docs/labs/07#working-with-github): `ssh-copy-id` adds your public key to `~/.ssh/authorized_keys` of the user
on the server. The exercises at home use it.

### Copying Files: `scp`

`scp` copies files over SSH, like `cp`: the source first, the destination last. A path on the other computer is written
`<USER>@<HOST>:<PATH>`; an empty `<PATH>` is the home directory of `<USER>`.

```shell-session
[student@fedora lab09]$ echo 'hello from fedora' > notes.txt
[student@fedora lab09]$ scp notes.txt bob@10.88.0.30:
bob@10.88.0.30's password:
notes.txt                                     100%   18    21.4KB/s   00:00
[student@fedora lab09]$ scp bob@10.88.0.30:/etc/hostname .
bob@10.88.0.30's password:
hostname                                      100%    7     8.6KB/s   00:00
[student@fedora lab09]$ cat hostname
remote
```

- `scp notes.txt bob@10.88.0.30:` copied `notes.txt` into `/home/bob`; the second `scp` brought `/etc/hostname` of
  `remote` into the current directory, `.`.

| Option      | What it does                                                 |
| ----------- | ------------------------------------------------------------ |
| `-r`        | copies a directory, with everything in it                    |
| `-P <PORT>` | a server on another port: a **capital** `P`, unlike `ssh -p` |

### Short Names: Aliases

Typing `bob@10.88.0.30` every time is long. There are three ways to make it shorter, and only one works everywhere:

| Short name                                                                                                   | What it gives                   | Who uses it                   |
| ------------------------------------------------------------------------------------------------------------ | ------------------------------- | ----------------------------- |
| a line in `/etc/hosts` (see [Names Without DNS](#names-without-dns-etchosts))                                | only the address                | every program                 |
| a shell alias, `alias rem='ssh bob@10.88.0.30'` (see [lab 04](/docs/labs/04#built-in-and-external-commands)) | a whole command line            | only the shell, as first word |
| an **SSH alias**, a `Host` in `~/.ssh/config`                                                                | the address, the user, the port | `ssh`, `scp`, `git`           |

An SSH alias is a block of `~/.ssh/config`. `Host` names the alias; the indented lines below it hold its settings:

```bash title="~/.ssh/config"
Host remote
    HostName 10.88.0.30
    User bob
```

```shell-session
[student@fedora lab09]$ ssh remote hostname
bob@10.88.0.30's password:
remote
[student@fedora lab09]$ scp notes.txt remote:copy.txt
bob@10.88.0.30's password:
notes.txt                                     100%   18    20.9KB/s   00:00
```

- `ssh remote` became `ssh bob@10.88.0.30`, and `scp` understood `remote:` too; the shell alias `rem` would work only
  for `ssh`. `ssh -G remote` prints every setting that `ssh` will use for the alias.

| Keyword                 | What it sets                              |
| ----------------------- | ----------------------------------------- |
| `Host <ALIAS>`          | the start of a block: the short name      |
| `HostName <IP or NAME>` | the real address                          |
| `User <USER>`           | the user on the server                    |
| `Port <PORT>`           | the port of the server, if it is not `22` |

:::caution

`ssh` refuses a `~/.ssh/config` that other users can change (`Bad owner or permissions`): the directory `~/.ssh` must
be `700` and the file `600` (see [`chmod`](/docs/labs/05#chmod) in lab 05).

:::

## Asking for an Address: `dhclient`

`dhclient` is a DHCP client: it sends the messages of [DHCP](#automatic-configuration-dhcp) for a card, and sets up the
address it gets. You cannot try it on your computer, where NetworkManager is already the client, so you try it in a
container. The containers of `podman0` have no DHCP server, so the lab gives you a **practice DHCP server**, ready-made:
the container `dhcp` runs `dnsmasq`, a small DHCP server, already set to lend the addresses `10.88.0.200` -
`10.88.0.209`, for 10 minutes, with the gateway `10.88.0.1`. You only start it, with the command below, and never change
it; you play the **client**, in the container `client`. [Exercise 14](#first-steps) starts both:

![The practice DHCP server and the client, in two containers](./images/dhcp-practice.svg)

```bash
sudo podman run -d --name dhcp --hostname dhcp --ip 10.88.0.10 --cap-add NET_ADMIN,NET_RAW lab09 \
    dnsmasq -d --conf-file=/dev/null --user=root --no-ping --dhcp-range=10.88.0.200,10.88.0.209,10m \
    --dhcp-option=option:router,10.88.0.1
sudo podman run -d --name client --hostname client --ip 10.88.0.12 --cap-add NET_ADMIN,NET_RAW lab09 sleep infinity
```

- The first command starts the practice server, `dhcp`, at `10.88.0.10`; you do not need to understand its options.
- The second one starts `client`, at `10.88.0.12`. This first address comes from podman, not from DHCP; `--cap-add`
  lets `dhclient` add a second one.

```shell-session
[student@fedora lab09]$ sudo podman exec -it client bash
root@client:/# dhclient -v eth0
Internet Systems Consortium DHCP Client 4.4.3-P1
...
DHCPDISCOVER on eth0 to 255.255.255.255 port 67 interval 5 (xid=0x5e2a1c07)
DHCPOFFER of 10.88.0.204 from 10.88.0.10
DHCPREQUEST for 10.88.0.204 on eth0 to 255.255.255.255 port 67 (xid=0x5e2a1c07)
DHCPACK of 10.88.0.204 from 10.88.0.10 (xid=0x5e2a1c07)
bound to 10.88.0.204 -- renewal in 274 seconds.
root@client:/# ip -br address
lo               UNKNOWN        127.0.0.1/8 ::1/128
eth0@if7         UP             10.88.0.12/16 10.88.0.204/16 fe80::a05c:17ff:fee8:4430/64
```

- `dhclient -v eth0` printed the four messages: `client` asked everybody (`DISCOVER`), `dhcp` offered `10.88.0.204`
  (`OFFER`), `client` took it (`REQUEST`), and `dhcp` confirmed (`ACK`). Then `dhclient` stayed in the background, to
  renew the lease before its 10 minutes end. If it also prints `mv: cannot move ... /etc/resolv.conf`, ignore it: podman
  manages that file.
- `eth0` had two addresses: `10.88.0.12`, from podman, and `10.88.0.204`, from DHCP.

| Command or file                 | What it does                                                             |
| ------------------------------- | ------------------------------------------------------------------------ |
| `dhclient -v <IF>`              | asks for an address, and prints the messages                             |
| `dhclient -r -v <IF>`           | gives the address back (_release_), and stops the `dhclient` of the card |
| `/var/lib/dhcp/dhclient.leases` | the leases that the client received                                      |
| `sudo podman logs dhcp`         | the log of the server: every message, with the MAC address of the client |

After `dhclient -r`, the card has **no** IPv4 address left, not even the one from podman: the Debian `dhclient-script`,
which sets up the card for `dhclient`, expects DHCP to be the only source of addresses.

:::danger

Run `dhclient` only in `client`: on your computer, NetworkManager is already the DHCP client. Start the practice server
only with the command of the lab: it answers only inside your computer, on `podman0`. With other options (such as
`--network host`), it would answer the computers of the whole lab.

:::

## Capturing Packets: `tcpdump`

`tcpdump` prints the packets that go through a card, one per line: `sudo tcpdump <OPTIONS> <FILTER>`. The options say
where to listen and how to print; the filter, last, chooses the packets.

```shell-session
[student@fedora ~]$ sudo tcpdump -i enp3s0 -n -t icmp
tcpdump: verbose output suppressed, use -v[v]... for full protocol decode
listening on enp3s0, link-type EN10MB (Ethernet), snapshot length 262144 bytes
IP 10.41.1.27 > 8.8.8.8: ICMP echo request, id 7, seq 1, length 64
IP 8.8.8.8 > 10.41.1.27: ICMP echo reply, id 7, seq 1, length 64
^C
2 packets captured
2 packets received by filter
0 packets dropped by kernel
```

- Meanwhile, `ping -c 1 8.8.8.8` ran in another terminal; `a > b` is a packet from `a` to `b`.
  <kbd>Ctrl</kbd>+<kbd>C</kbd> stopped the capture.

| Option      | What it does                                             |
| ----------- | -------------------------------------------------------- |
| `-i <IF>`   | the card to listen on (`any`: all); `-D` lists the cards |
| `-n`        | numbers, not names                                       |
| `-t`        | no time on each line                                     |
| `-c <N>`    | stops after `<N>` packets                                |
| `-e`        | adds the MAC addresses                                   |
| `-v`        | more details (the type of a DHCP message)                |
| `-w <FILE>` | saves the packets, for `-r <FILE>` or Wireshark          |

| Filter                      | Which packets                                          |
| --------------------------- | ------------------------------------------------------ |
| `icmp`, `arp`, `udp`, `tcp` | of one protocol                                        |
| `host <IP>`                 | from or to an address                                  |
| `port <N>`                  | from or to a port                                      |
| `not`, `and`, `or`, `( )`   | combine filters: `'host 10.88.0.11 and (icmp or arp)'` |

On your card you see your own packets and the broadcasts, but not the packets of your colleagues: the switch sends each
frame only to its card. The packets of the containers go through `podman0`. Quote a filter that has `(`, `)` or `!`.
**Wireshark** shows the same packets in a window, and opens the files of `tcpdump -w`.

## No Internet?

Check the layers **from the bottom up**: each check needs the ones before it.

| Check                                               | Command                  | If the answer is no                         |
| --------------------------------------------------- | ------------------------ | ------------------------------------------- |
| 1. is the card connected? (physical, link)          | `ip -br link`            | plug in the cable, turn the Wi-Fi on        |
| 2. do I have an IP address? (network)               | `ip -br address`         | DHCP failed: ask for an address again       |
| 3. do I have a default gateway? (network)           | `ip route`               | the settings are wrong (the next lab)       |
| 4. does the Internet answer? (network)              | `ping -c 2 8.8.8.8`      | the router or the provider has a problem    |
| 5. do the names work? (application: DNS)            | `host upb.ro`            | the DNS server is wrong or down             |
| 6. does the server answer? (transport, application) | `curl -I https://upb.ro` | the problem is the server, not your network |

## The Way of a Packet

:::note

**Going deeper**

You do not need this section for the exercises of the lab, the 🧪 First Steps. Read it at home: the 🏠 Going Further
exercises and the 📝 Challenges use it.

:::

To send a packet, the kernel finds the **next hop** in the routing table (the destination, if it is in the network of
the card, or else the gateway), finds its MAC address with ARP, and sends the packet in a **frame** to that MAC address.
Each router takes the packet out of the frame, decreases its TTL, and sends it in a **new** frame to its own next hop.
So the MAC addresses change at every router, and the IP addresses stay the same, except through **NAT**, which changes
the source address. Think of a parcel that crosses the country: the address on it stays the same, but every van has
another driver and another next stop.

![The frames of one ping, from pc1 to 8.8.8.8](./images/way-of-a-packet.svg)

```shell-session
[student@fedora ~]$ sudo tcpdump -i podman0 -n -t -e -c 1 icmp
6e:2b:91:5a:0c:7d > ce:5e:9a:1b:22:07, ethertype IPv4 (0x0800), length 98: 10.88.0.11 > 8.8.8.8: ICMP echo request, id 3, seq 1, length 64
[student@fedora ~]$ sudo tcpdump -i enp3s0 -n -t -e -c 1 icmp
8c:16:45:a2:3b:91 > 70:b5:e8:2d:91:4c, ethertype IPv4 (0x0800), length 98: 10.41.1.27 > 8.8.8.8: ICMP echo request, id 3, seq 1, length 64
```

- Both captures ran while `pc1` pinged `8.8.8.8`. On `podman0`, the frame went from `pc1` to `podman0`, with the source
  IP `10.88.0.11`; on `enp3s0`, a new frame went from your card to the lab gateway (see `ip neigh`), with the source IP
  `10.41.1.27`: your computer did NAT.

## Troubleshooting

| Problem                                                                                           | Solution                                                                                                                                                                        |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ping: connect: Network is unreachable`                                                           | `ip route` has no `default` line; a container started with `--network none` has no card at all                                                                                  |
| `Destination Host Unreachable`                                                                    | Nobody in your network has that address (`ip neigh` shows `FAILED`)                                                                                                             |
| `Temporary failure in name resolution`, `Could not resolve host` or `no servers could be reached` | DNS does not work: check the DNS server with `resolvectl dns` (in a container, `/etc/resolv.conf`)                                                                              |
| `host <NAME>` says `not found`, but `ping <NAME>` works                                           | The name is in `/etc/hosts`, which `host` does not read: look it up with `getent hosts <NAME>`                                                                                  |
| `sudo podman run` asks you to choose a registry, or does not find `lab09`                         | The image was not built, or was built without `sudo`: `sudo podman build -t lab09 .` in `~/lab09`                                                                               |
| `toomanyrequests: You have reached your pull rate limit`                                          | Docker Hub limits the downloads of each public address, and the whole lab (or your home) shares one: build the image later, or on the lab computers use the image that is ready |
| `the container name "pc1" is already in use` or `requested ip address ... is already allocated`   | An old container has that name or address: `sudo podman rm -f <NAME>`                                                                                                           |
| `nc` to a colleague waits, and nothing arrives                                                    | A firewall drops the packets: try `nc` with `127.0.0.1` on your own computer, then tell the teaching assistant                                                                  |
| `ss` on your computer does not show the port of a container                                       | Each container has its own ports: `sudo podman exec <NAME> ss -tln`                                                                                                             |
| `bash: nc: command not found`, in a container                                                     | The image is older than the lab: `sudo podman rmi -f lab09`, then download it again, as in [exercise 1](#first-steps)                                                           |
| `nc: getaddrinfo for host "<NAME>" ...: Name or service not known`                                | The name is neither in `/etc/hosts` nor in DNS: add it to `/etc/hosts` of the container, or use the address                                                                     |
| `curl: (7) Failed to connect to <IP> port <PORT>`                                                 | `curl -v` says why: `Connection refused`, nothing listens there (a server on `127.0.0.1` answers only its own computer); `No route to host`, nobody has that address            |
| `ssh: connect to host <HOST> port 22: Connection refused`                                         | No SSH server waits there: is `remote` running (`sudo podman ps`)? Its log: `sudo podman logs remote`                                                                           |
| `Permission denied, please try again.`                                                            | The wrong password: `bob` has `uso2026`                                                                                                                                         |
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!`                                                | The server has another key than the one in `~/.ssh/known_hosts`: for a container started again, `ssh-keygen -R <HOST>`; on a real server, ask its administrator first           |
| `Bad owner or permissions on ~/.ssh/config`                                                       | Other users can change the file: `chmod 600 ~/.ssh/config` and `chmod 700 ~/.ssh`                                                                                               |
| `Open a socket for LPF: Operation not permitted`                                                  | Start the container again with `--cap-add NET_ADMIN,NET_RAW`                                                                                                                    |
| `dhclient` repeats `DHCPDISCOVER`, then says `No DHCPOFFERS received`                             | No DHCP server answers: is `dhcp` running (`sudo podman ps`)?                                                                                                                   |
| `dhclient` prints `mv: cannot move ... '/etc/resolv.conf': Device or resource busy`               | Harmless: podman manages `/etc/resolv.conf` of the container, so `dhclient` cannot replace it                                                                                   |
| `tcpdump` prints nothing                                                                          | The wrong card (`sudo tcpdump -D`) or filter; the packets of the containers go through `podman0`                                                                                |
| `tcpdump: <FILE>: Permission denied`, with `-w`                                                   | `tcpdump` drops `root` after it starts: write the file in `/tmp`                                                                                                                |

## Exercises

- 🧪 [First Steps](#first-steps) (exercises 1 - 16): one idea at a time, in the order of the lab, to do in the lab;
- 🏠 [Going Further](#going-further) (exercises 17 - 40): longer exercises, to do at home; many of them look at the
  **frames** of a packet, explained in [The Way of a Packet](#the-way-of-a-packet);
- 📝 [Challenges](#challenges) (exercises 41 - 49): the hardest ones, like the ones at the exam.

:::danger

Only **look** at the network settings of your computer: no `nmcli` command that changes them, no `ip address add` or
`ip route add`, no change to `/etc/hosts`, no `dhclient` on your computer. Use `sudo` only for `podman`, `ss -p` and
`tcpdump`, to install packages, and to delete the files that `tcpdump` saved.

:::

### 🧪 First Steps {/* #first-steps */}

Do these exercises in order, during the lab. Each one starts with what it wants you to achieve, and tries **one** idea
from the lab: read the section linked under its goal if you get stuck. Run the commands in `~/lab09`, unless the
exercise says otherwise.

1. **Ready to start**: Check that the tools are installed and that the image of the containers of this lab is ready.
    <small>→ [Fedora and Ubuntu](#fedora-and-ubuntu) · [Running Containers](#running-containers-podman)</small>

    1. create `~/lab09`, and go into it;
    2. print the version of `podman`, `tcpdump` and `traceroute`, and check that `host` and `nc` exist;
    3. list the images of `sudo podman`.

    On the lab computers, the tools are installed; at home, install what is missing. Then download the image (copy the
    commands with <kbd>Ctrl</kbd>+<kbd>C</kbd>, paste them in the terminal with <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>):

    ```bash
    sudo podman pull ghcr.io/upb-cs-iso/lab09:latest
    sudo podman tag ghcr.io/upb-cs-iso/lab09:latest lab09
    sudo podman untag localhost/lab09:latest ghcr.io/upb-cs-iso/lab09:latest
    ```

    <details className="reveal">
    <summary>Hint</summary>

    Most commands print their version with `--version`; `host` alone and `nc -h` print how to use them.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    2. Each one prints its version (`podman` 5, `tcpdump` 4.99, `traceroute` 2.1); `host` alone prints
       `Usage: host ...`, and `nc -h` prints `OpenBSD netcat ...`.
    3. `localhost/lab09` (`latest`).

    </details>

**Network cards**

2. **Your network cards**: Find the cards of your computer, the one that connects it to the lab, and its MAC address.
    <small>→ [Network Interfaces](#network-interfaces-ip-link) · [NetworkManager](#networkmanager-nmcli)</small>

    1. list the cards, one per line, with their state;
    2. print the MAC address of the Ethernet card from `/sys`; which bytes name its manufacturer?
    3. find out, from NetworkManager, the connection that each card uses.

    <details className="reveal">
    <summary>Hint</summary>

    `man ip-link`: search for `-brief`; `ls /sys/class/net/`; `man nmcli`: search for `device status`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ip -br link`: `lo`, and a card that starts with `en` (`enp3s0`; VirtualBox: `enp0s3`), `UP`, with `LOWER_UP`.
    2. `cat /sys/class/net/enp3s0/address`: `8c:16:45:a2:3b:91`; the first 3 bytes name the manufacturer (VirtualBox:
       `08:00:27`).
    3. `nmcli device status`: the Ethernet card is `connected`, with a connection such as `Wired connection 1`.

    </details>

**IP addresses**

3. **Your address**: Find the IP address of your computer, its network, and the address that the Internet sees.
    <small>→ [Addresses and Masks](#addresses-and-masks-ip-address) · [Printing One Value](#printing-one-value) · [Special Addresses](#special-addresses) · [Private Addresses and NAT](#private-addresses-and-nat)</small>

    1. print the IPv4 address and the mask of your card; write down its network, and how many bits name the computer;
    2. print **only** the IPv4 address, without the mask, with one command line;
    3. is the address private or public?
    4. print the address that `ifconfig.me` sees, and compare.

    <details className="reveal">
    <summary>Hint</summary>

    [Printing One Value](#printing-one-value): `-4`, `awk` and `cut`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. For example `10.41.1.27/24`: the network `10.41.1.0/24`, 8 bits for the computer (VirtualBox: `10.0.2.15/24`).
    2. `ip -br -4 address show enp3s0 | awk '{print $3}' | cut -d/ -f1` prints `10.41.1.27`.
    3. Private (`10.0.0.0/8`, `172.16.0.0/12` or `192.168.0.0/16`).
    4. `curl -s https://ifconfig.me`: a public address, such as `141.85.227.12`: a router did NAT.

    </details>

**Ping and neighbors**

4. **Is anybody there?**: Test that other computers answer, and find their MAC addresses without asking them.
    <small>→ [Testing a Computer](#testing-a-computer-ping) · [Neighbors](#neighbors-ip-neigh)</small>

    1. ping the loopback twice, then `8.8.8.8` three times; compare the times;
    2. ping the computer of a colleague twice (ask them for its address; at home, in a VirtualBox VM, ping the gateway
       `10.0.2.2`);
    3. find the MAC address of that computer in the neighbor table, and compare it with the one that your colleague
       found in exercise 2;
    4. is `8.8.8.8` in the table?

    <details className="reveal">
    <summary>Hint</summary>

    `man ping`: search for `-c count`; `man ip-neighbour`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. Under `0.1 ms` for `127.0.0.1`, a few or tens of ms for `8.8.8.8`; `0% packet loss`.
    2. Two replies.
    3. `10.41.1.28 dev enp3s0 lladdr 8c:16:45:a2:3c:07 REACHABLE`: the same MAC address (VirtualBox:
       `10.0.2.2 dev enp0s3 lladdr 52:54:00:12:35:02`).
    4. No: only addresses of your network, such as the gateway `10.41.1.1`; frames for other networks go to it.

    </details>

**Routing**

5. **Which way?**: Find out where your computer sends the packets for each address.
    <small>→ [The Routing Table](#the-routing-table-ip-route)</small>

    1. print the routing table; find the default gateway;
    2. **first** guess which line each address uses, then ask the kernel: your colleague, `8.8.8.8`, `10.41.200.1`;
    3. ask the kernel about `127.0.0.1`: why is it not in the table?

    <details className="reveal">
    <summary>Hint</summary>

    `man ip-route`: search for `ip route get`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `default via 10.41.1.1 dev enp3s0` (VirtualBox: `10.0.2.2`).
    2. `10.41.1.28 dev enp3s0`: directly; `8.8.8.8` and `10.41.200.1` go `via 10.41.1.1`: `10.41.200.1` is not in
       `10.41.1.0/24`.
    3. `local 127.0.0.1 dev lo`: the addresses of the computer itself are in another table, `local`.

    </details>

6. **The routers on the way**: Find the routers between your computer and `8.8.8.8`.
    <small>→ [The Routers on the Way](#the-routers-on-the-way-traceroute)</small>

    1. print the routers to `8.8.8.8`, by address;
    2. find your default gateway in the list, and the routers that did not answer.

    <details className="reveal">
    <summary>Check</summary>

    1. `traceroute -n 8.8.8.8`: one line for each router.
    2. Line `1` is `10.41.1.1` (VirtualBox: `10.0.2.2`); the `* * *` lines did not answer. If every line after the
       first ones is `* * *`, a firewall drops the packets of `traceroute`.

    </details>

**DNS**

7. **Names and addresses**: Turn names into addresses and back, and find the DNS server that your computer asks.
    <small>→ [Names: DNS](#names-dns) · [Names Without DNS](#names-without-dns-etchosts)</small>

    1. find the IPv4 address and the mail server of `upb.ro`;
    2. find the DNS server of your computer;
    3. find the name of `8.8.8.8`;
    4. find the names that your computer knows without DNS, and where it looks first for a name.

    <details className="reveal">
    <summary>Check</summary>

    1. `upb.ro has address 141.85.220.33`, `mail is handled by 0 ironport.upb.ro.`
    2. `resolvectl dns`: `Link 2 (enp3s0): 10.41.1.1`.
    3. `host 8.8.8.8`: `dns.google.`
    4. `cat /etc/hosts`: `localhost`, for `127.0.0.1` and `::1`; the `hosts:` line of `/etc/nsswitch.conf` starts with
       `files`: `/etc/hosts` first.

    </details>

**DHCP**

8. **What DHCP gave you**: Find the settings that your computer received from DHCP, and for how long.
    <small>→ [Automatic Configuration: DHCP](#automatic-configuration-dhcp) · [What Your Computer Received](#what-your-computer-received)</small>

    1. find the address, the gateway and the DNS server that NetworkManager has for your card;
    2. find the DHCP server, and the lease time;
    3. find how many seconds your address has left.

    <details className="reveal">
    <summary>Hint</summary>

    `man nmcli`: search for `--fields`; `ip address show <IF>`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `nmcli device show enp3s0 | grep IP4`: `10.41.1.27/24`, gateway and DNS `10.41.1.1`: the same values as in
       exercises 3, 5 and 7.
    2. `nmcli -f DHCP4 device show enp3s0`: `dhcp_server_identifier = 10.41.1.1`, `dhcp_lease_time = 86400` (24 hours).
    3. `ip address show enp3s0`: `valid_lft 85127sec`, a little less than the lease time (a static address has no
       `DHCP4` lines and `valid_lft forever`).

    **Why:** the address is only lent; NetworkManager renews the lease before it expires.

    </details>

**Containers**

9. **A computer in your computer**: Start a container, and compare its network with the one of your computer.
    <small>→ [Working in a Container](#working-in-a-container) · [Running Containers](#running-containers-podman) · [The Network of the Containers](#the-network-of-the-containers)</small>

    ![The container pc1 inside your computer, and the way of its packets](./images/ex-pc1.svg)

    ```shell-session title="terminal 1: your computer (steps 1, 3, 4)"
    [student@fedora lab09]$ <COMMAND>
    ```

    ```shell-session title="terminal 2: a shell in pc1 (steps 2, 4)"
    [student@fedora lab09]$ sudo podman exec -it pc1 bash
    root@pc1:/# <COMMAND>
    ```

    1. start the container `pc1`:

       ```bash
       sudo podman run -d --name pc1 --hostname pc1 --ip 10.88.0.11 lab09 sleep infinity
       ```

    2. open a shell in `pc1` (in a second terminal), and print the cards, the addresses and the routing table of `pc1`;
    3. print them on your computer too, in the first terminal: what is new?
    4. ping `pc1` twice from your computer; from `pc1`, ping `8.8.8.8` twice and print the address that `ifconfig.me`
       sees.

    <details className="reveal">
    <summary>Check</summary>

    2. `eth0` with `10.88.0.11/16`; `default via 10.88.0.1 dev eth0`.
    3. `podman0` (`10.88.0.1/16`) and `veth0`; the route `10.88.0.0/16 dev podman0`.
    4. Replies both times; the same public address as in exercise 3: your computer does NAT for `pc1`.

    </details>

**Ports**

10. **Who is listening?**: Find the programs that wait for clients, on your computer and in a container.
    <small>→ [Working in a Container](#working-in-a-container) · [Ports](#ports-tcp-and-udp) · [Listening Programs](#listening-programs-ss)</small>

    ![The two clients of web and their addresses](./images/ex-web.svg)

    ```shell-session title="terminal 1: your computer (steps 1, 2, 3)"
    [student@fedora lab09]$ <COMMAND>
    [student@fedora lab09]$ sudo podman exec web <COMMAND>
    ```

    ```shell-session title="terminal 2: a shell in pc1 (step 3)"
    [student@fedora lab09]$ sudo podman exec -it pc1 bash
    root@pc1:/# <COMMAND>
    ```

    1. list the TCP and UDP ports that wait on your computer, with their programs; find the port of DNS;
    2. start `web`, and list its ports (run `ss` in `web`); is `8080` on your computer?

       ```bash
       sudo podman run -d --name web --hostname web --ip 10.88.0.80 lab09 python3 -m http.server --bind 0.0.0.0 8080
       ```

    3. ask `web` for the headers of its page, from your computer, then from a shell in `pc1`.

    <details className="reveal">
    <summary>Hint</summary>

    `man curl`: search for `--head`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo ss -tulnp`: `systemd-resolve` on `127.0.0.53%lo:53`, UDP and TCP, and others (`chronyd`, `cupsd`).
    2. `sudo podman exec web ss -tlnp`: `0.0.0.0:8080`, `python3`; not on your computer: a container has its own ports.
    3. `HTTP/1.0 200 OK` twice.

    </details>

11. **Talk to a port**: Give `web` a name in `pc1`, then talk to its ports by hand, without `curl`.
    <small>→ [Names Without DNS](#names-without-dns-etchosts) · [Talking to a Port](#talking-to-a-port-nc)</small>

    ```shell-session title="a shell in pc1 (steps 1, 2, 3)"
    [student@fedora lab09]$ sudo podman exec -it pc1 bash
    root@pc1:/# <COMMAND>
    ```

    1. in `pc1`, give the name `web` to `10.88.0.80`, then look it up with `getent hosts`, and with `host`;
    2. test, by name and without sending anything, if the ports `8080` and `8081` of `web` are open;
    3. ask `web` for its page by hand: send `GET / HTTP/1.0` and an empty line, and print only the first line of the
       answer.

    <details className="reveal">
    <summary>Hint</summary>

    `man 5 hosts`; `man nc` (see [Resources](#resources)): search for `-z`; `printf` understands `\r\n`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `echo '10.88.0.80 web' >> /etc/hosts`; `getent hosts web` prints `10.88.0.80      web`, but `host web` says
       `Host web not found`: `host` asks only DNS.
    2. `nc -zv web 8080 8081`: `Connection to web (10.88.0.80) 8080 port [tcp/http-alt] succeeded!`, then
       `nc: connect to web (10.88.0.80) port 8081 (tcp) failed: Connection refused`.
    3. `printf 'GET / HTTP/1.0\r\n\r\n' | nc web 8080 | head -1` prints `HTTP/1.0 200 OK`.

    **Why:** `nc` sends exactly what you type, and knows no protocol: `curl` and the browser write the request of step 3
    for you.

    </details>

12. **Talk to your colleague**: Work in pairs, and send messages between your two computers with `nc`.
    <small>→ [Addresses and Masks](#addresses-and-masks-ip-address) · [Listening Programs](#listening-programs-ss) · [Talking to a Port](#talking-to-a-port-nc)</small>

    1. find your IPv4 address and tell it to your colleague; one of you waits on TCP port `9000`, the other one
       connects to it;
    2. write a few lines each; from a second terminal, list the TCP connections of port `9000` on your computer;
    3. close the connection, then swap the roles.

    At home, in a VirtualBox VM, you have no colleague: play both roles in two terminals, with the address `127.0.0.1`.

    <details className="reveal">
    <summary>Hint</summary>

    [Exercise 3](#first-steps) prints only the address; `man nc`: search for `-l` and `-v`; `man ss`: search for `-n`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `nc -l -v 9000` prints `Listening on 0.0.0.0 9000`, then `Connection received on 10.41.1.28 <PORT>`, the address
       of the colleague; the other one ran `nc 10.41.1.27 9000`, with the address of the first one.
    2. Each line appears on the other computer. `ss -tn | grep 9000`: `ESTAB ... 10.41.1.27:9000 10.41.1.28:<PORT>`
       on the one that waits; the same, with the ends swapped, on the other one.
    3. <kbd>Ctrl</kbd>+<kbd>C</kbd> on either side ends both `nc`. `Connection refused` means that nobody waits yet; if
       `nc` waits forever, a firewall drops the packets: tell the teaching assistant.

    **Why:** the client got a random port, the server waits on a fixed one; neither needed `sudo`, since `9000` is above
    `1023`.

    </details>

**Remote connections**

13. **Log in from afar**: Log in to a container over SSH, copy files both ways, and give it a short name.
    <small>→ [Remote Connections: SSH](#remote-connections-ssh) · [Copying Files](#copying-files-scp) · [Short Names: Aliases](#short-names-aliases)</small>

    1. start `remote`, then log in to it as `bob`, print the name of the computer and your user, and come back;

       ```bash
       sudo podman run -d --name remote --hostname remote --ip 10.88.0.30 lab09 \
           sh -c 'ssh-keygen -A && mkdir -p /run/sshd && exec /usr/sbin/sshd -D -e'
       ```

    2. write `hello from fedora` in `~/lab09/notes.txt`, and copy it into the home directory of `bob`; then copy
       `/etc/os-release` of `remote` into `~/lab09/remote-os-release`, and print its `PRETTY_NAME`;
    3. make the alias `remote` for `bob` at `10.88.0.30`, and list the home directory of `bob` with **one** `ssh`
       command that uses it.

    <details className="reveal">
    <summary>Hint</summary>

    The password of `bob` is `uso2026`. `man scp`: search for `host:`; `man ssh_config`: search for `HostName`;
    `mkdir -m 700 -p ~/.ssh` if it does not exist.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ssh bob@10.88.0.30` asks about the key of the server the first time; the prompt becomes `bob@remote:~$`;
       `hostname` prints `remote`, `whoami` prints `bob`; `exit` prints `Connection to 10.88.0.30 closed.`
    2. `scp notes.txt bob@10.88.0.30:` and `scp bob@10.88.0.30:/etc/os-release remote-os-release` print `100%`;
       `grep PRETTY remote-os-release`: `PRETTY_NAME="Debian GNU/Linux 13 (trixie)"`.
    3. `~/.ssh/config` has `Host remote`, `HostName 10.88.0.30` and `User bob`; `ssh remote ls` asks only for the
       password, and prints `notes.txt`.

    **Why:** the alias gives `ssh` the address and the user; the key of `10.88.0.30` is already known, so `ssh remote`
    does not ask about it again.

    </details>

**Asking for an address**

14. **An address from DHCP**: Play a DHCP client: ask the practice server for an address, and see the server answer.
    <small>→ [Working in a Container](#working-in-a-container) · [Asking for an Address](#asking-for-an-address-dhclient)</small>

    ![The two terminals, the practice server and the client](./images/ex-dhcp.svg)

    ```shell-session title="terminal 1: your computer (steps 1, 4)"
    [student@fedora lab09]$ <COMMAND>
    ```

    ```shell-session title="terminal 2: a shell in client (steps 2, 3, 4)"
    [student@fedora lab09]$ sudo podman exec -it client bash
    root@client:/# <COMMAND>
    ```

    1. start the practice DHCP server, `dhcp`, and the container `client` (copy the commands as they are: you do not
       configure the server);

       ```bash
       sudo podman run -d --name dhcp --hostname dhcp --ip 10.88.0.10 --cap-add NET_ADMIN,NET_RAW lab09 \
           dnsmasq -d --conf-file=/dev/null --user=root --no-ping --dhcp-range=10.88.0.200,10.88.0.209,10m \
           --dhcp-option=option:router,10.88.0.1
       sudo podman run -d --name client --hostname client --ip 10.88.0.12 --cap-add NET_ADMIN,NET_RAW lab09 \
           sleep infinity
       ```

    2. open a shell in `client`, and print the addresses of `eth0`: where did this address come from?
    3. ask for an address for `eth0`, printing the four messages; which address did the server offer?
    4. print the addresses of `eth0` again, then, from another terminal, the log of `dhcp`.

    <details className="reveal">
    <summary>Hint</summary>

    `man dhclient` (see [Resources](#resources)): search for `-v`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    2. Only `10.88.0.12/16`: podman gave it when the container started.
    3. `dhclient -v eth0`: `DHCPDISCOVER`, `DHCPOFFER of 10.88.0.20x from 10.88.0.10` (`x` is a digit), `DHCPREQUEST`,
       `DHCPACK`, then `bound to 10.88.0.20x`.
    4. `10.88.0.12/16` and `10.88.0.20x/16`; `sudo podman logs dhcp` ends with `DHCPDISCOVER`, `DHCPOFFER`,
       `DHCPREQUEST` and `DHCPACK`, each with the MAC address of `client`.

    **Why:** DHCP added a second address, lent for 10 minutes; the one from podman stays.

    </details>

**Capturing packets**

15. **Watch the packets**: See the pings of `pc1` go through `podman0`, then through your card.
    <small>→ [Working in a Container](#working-in-a-container) · [Capturing Packets](#capturing-packets-tcpdump)</small>

    ![The two places where the ping of pc1 is captured](./images/ex-capture.svg)

    ```shell-session title="terminal 1: your computer (steps 1, 2)"
    [student@fedora lab09]$ <COMMAND>
    ```

    ```shell-session title="terminal 2: a shell in pc1 (steps 1, 2)"
    [student@fedora lab09]$ sudo podman exec -it pc1 bash
    root@pc1:/# <COMMAND>
    ```

    1. capture the ICMP packets of `podman0` on your computer, while a shell in `pc1` pings `8.8.8.8` twice;
    2. capture the ICMP packets of your card while `pc1` pings again; compare the source addresses.

    <details className="reveal">
    <summary>Hint</summary>

    Start the capture first, then the `ping`; <kbd>Ctrl</kbd>+<kbd>C</kbd> stops the capture.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo tcpdump -i podman0 -n -t icmp`: `IP 10.88.0.11 > 8.8.8.8: ICMP echo request`, then the reply, twice.
    2. `IP 10.41.1.27 > 8.8.8.8`: your computer replaced the address of `pc1` with its own (NAT).

    </details>

**Recap**

16. **Recap: no Internet?**: Find what is broken in the network of a container, checking the layers from the bottom up.
    <small>→ [Working in a Container](#working-in-a-container) · [No Internet?](#no-internet)</small>

    ![The containers lost and pc1 on the same virtual switch](./images/ex-lost.svg)

    ```shell-session title="terminal 1: your computer (steps 1, 3)"
    [student@fedora lab09]$ <COMMAND>
    ```

    ```shell-session title="terminal 2: a shell in lost (step 2)"
    [student@fedora lab09]$ sudo podman exec -it lost bash
    root@lost:/# <COMMAND>
    ```

    1. start `lost`:

       ```bash
       sudo podman run -d --name lost --hostname lost --ip 10.88.0.13 --dns 192.0.2.53 lab09 sleep infinity
       ```

    2. in a shell in `lost`, run the checks of [No Internet?](#no-internet), in order, until one fails;
    3. name the layer and the cause; then delete `lost`.

    <details className="reveal">
    <summary>Check</summary>

    2. Checks 1 - 4 work; `host upb.ro` says `no servers could be reached`.
    3. The application layer, DNS: the DNS server of `lost`, `192.0.2.53` (`/etc/resolv.conf`), does not answer.

    </details>

### 🏠 Going Further {/* #going-further */}

Each exercise starts with its **goal**; you choose the commands. At the end, check the goal itself, not only that each
command worked. The exercises use `pc1`, `web`, `dhcp`, `client` and `remote` from the First Steps; if they are gone,
start them again with the commands of exercises 9, 10, 13 and 14.

**Cards and addresses**

17. **One value at a time**: A script needs one value, not a table. Print each value below with one command line, and
    nothing else. <small>→ [Printing One Value](#printing-one-value)</small>

    1. the MAC address of your Ethernet card, from the output of `ip`;
    2. the mask of your IPv4 address, as a number (`24`);
    3. the name of the card of the default route;
    4. the address of the default gateway;
    5. the MAC address of the gateway;
    6. the DNS server of your card;
    7. the IPv4 address of `upb.ro`;
    8. the lease time of your address, in seconds;
    9. the TCP ports that wait for clients on your computer, as numbers, one per line, without repeats.

    <details className="reveal">
    <summary>Hint</summary>

    `awk '{print $N}'` and `$NF`; `awk -F:` cuts at `:`; `cut`, `grep` and `sort -un` (lab 06); `ss -H` prints no
    header.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    Any command line that prints the same value is right, for example:

    1. `ip -br link show enp3s0 | awk '{print $3}'`: `8c:16:45:a2:3b:91`.
    2. `ip -br -4 address show enp3s0 | awk '{print $3}' | cut -d/ -f2`: `24`.
    3. `ip route show default | awk '{print $5}'`: `enp3s0`.
    4. `ip route show default | awk '{print $3}'`: `10.41.1.1`.
    5. `ip neigh show 10.41.1.1 | awk '{print $5}'`: `70:b5:e8:2d:91:4c`.
    6. `resolvectl dns enp3s0 | awk '{print $NF}'`: `10.41.1.1`.
    7. `host -t A upb.ro | awk '{print $NF}'`: `141.85.220.33`.
    8. `nmcli -f DHCP4 device show enp3s0 | grep dhcp_lease_time | awk '{print $NF}'`: `86400`.
    9. `ss -tlnH | awk '{print $4}' | awk -F: '{print $NF}' | sort -un`: `53`, `631`, ...

    </details>

18. **Real or invented?**: A virtual card gets an invented MAC address, whose second hexadecimal digit is `2`, `6`, `a`
    or `e`. Find out which cards have invented addresses, and who made your card.
    <small>→ [Network Cards](#network-cards) · [Addresses and Masks](#addresses-and-masks-ip-address) · [Special Addresses](#special-addresses)</small>

    1. print the MAC addresses of `eth0` in `pc1`, of `podman0` and of your card, and look at their second digit;
    2. find the manufacturer of your card from its first three bytes;
    3. print the IPv6 addresses of your card and of `eth0` in `pc1`: what kind of addresses are they?

    <details className="reveal">
    <summary>Hint</summary>

    `/usr/share/hwdata/oui.txt` (Ubuntu: `/usr/share/ieee-data/oui.txt`) writes the bytes in capitals, with `-`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `pc1` and `podman0`: `2`, `6`, `a` or `e`; your card: another digit.
    2. `grep -i '^8C-16-45' /usr/share/hwdata/oui.txt` (with your bytes) prints the name of a company; VirtualBox:
       `PCS Systemtechnik GmbH`.
    3. `fe80::.../64` for both: **link local**, valid only in their own local network.

    </details>

19. **Masks on paper**: At the exam, you compute masks by hand. For each address, **first** write down the network, the
    broadcast, the first and last address of a computer, and how many computers fit; then check with `ipcalc`.
    <small>→ [Addresses and Masks](#addresses-and-masks-ip-address) · [Computing the Network](#computing-the-network)</small>

    1. `192.168.1.105/24` and `10.88.0.11/16`;
    2. `172.16.5.130/25`;
    3. `10.41.1.27/30`: can a computer have this address?
    4. are `172.16.5.100/25` and `172.16.5.130/25` in the same network?

    <details className="reveal">
    <summary>Hint</summary>

    Write the last byte in binary. The first address of a network names it; the last one is its broadcast.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `192.168.1.0`, `192.168.1.255`, `.1` - `.254`, 254; `10.88.0.0`, `10.88.255.255`, `10.88.0.1` -
       `10.88.255.254`, 65534.
    2. `172.16.5.128`, `172.16.5.255`, `.129` - `.254`, 126.
    3. `10.41.1.24`, `10.41.1.27`, `.25` - `.26`, 2: `10.41.1.27` is the broadcast, so no computer can have it.
    4. No: `172.16.5.0/25` and `172.16.5.128/25`.

    </details>

**The way of a packet**

20. **The next hop**: `bob` says that a ping to `8.8.8.8` goes to the MAC address of `8.8.8.8`. Prove him wrong, and
    follow one ping of `pc1` across your computer. <small>→ [The Way of a Packet](#the-way-of-a-packet)</small>

    1. capture one ICMP frame of your card, with its MAC addresses, while you ping `8.8.8.8`, then your colleague;
    2. capture one ICMP frame on `podman0` and one on your card, in two terminals, while `pc1` pings `8.8.8.8` from a
       third terminal;
    3. find whose each MAC address is.

    <details className="reveal">
    <summary>Hint</summary>

    `man tcpdump`: search for `-e`; `/sys/class/net/<IF>/address`; `ip neigh`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. To `8.8.8.8`, the destination MAC is the gateway's; to your colleague, it is your colleague's.
    2. On `podman0`: `pc1` > `podman0`, `10.88.0.11 > 8.8.8.8`; on your card: your card > the gateway,
       `10.41.1.27 > 8.8.8.8`.

    **Why:** each hop puts the packet in a new frame, to the MAC address of its next hop.

    </details>

21. **ARP on the wire**: Watch `pc1` ask for a MAC address, once with an answer and once without one.
    <small>→ [Neighbors](#neighbors-ip-neigh)</small>

    1. in a second terminal, capture the ARP frames of `podman0`, with their MAC addresses;
    2. from `pc1`, ping `dhcp` (`10.88.0.10`) once, then `10.88.0.99`, which nobody has; print the neighbor table of
       `pc1`.

    <details className="reveal">
    <summary>Check</summary>

    2. `Request who-has 10.88.0.10 tell 10.88.0.11` to `ff:ff:ff:ff:ff:ff`, and `Reply 10.88.0.10 is-at ...`; for
       `10.88.0.99`, three requests and no reply, `Destination Host Unreachable`; the table has
       `10.88.0.10 ... REACHABLE` and `10.88.0.99 dev eth0 FAILED`.

    </details>

22. **The routes of a container**: For `pc1`, the lab is "another network". **First** guess how `pc1` reaches each
    address, then check. <small>→ [The Routing Table](#the-routing-table-ip-route) · [The Routers on the Way](#the-routers-on-the-way-traceroute)</small>

    1. in `pc1`, ask the kernel about `10.88.0.80`, `10.41.1.27` (your computer) and `8.8.8.8`;
    2. print the routers between `pc1` and `8.8.8.8`, and compare them with exercise 6;
    3. from your computer, print the routers to `upb.ro`, and compare the first lines with exercise 6.

    <details className="reveal">
    <summary>Check</summary>

    1. `10.88.0.80 dev eth0`: directly; `10.41.1.27` and `8.8.8.8` go `via 10.88.0.1`, because they are not in
       `10.88.0.0/16`.
    2. One more line at the start: `1  10.88.0.1`, then `2  10.41.1.1`.
    3. The first lines are the same: every packet for another network leaves through the gateway.

    </details>

23. **`traceroute` by hand**: Find the first two routers with `ping` and a small TTL.
    <small>→ [The Routers on the Way](#the-routers-on-the-way-traceroute)</small>

    1. ping `8.8.8.8` once with a TTL of `1`, then of `2`, from your computer and from `pc1`.

    <details className="reveal">
    <summary>Hint</summary>

    `man ping`: search for `-t ttl`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. From your computer: `From 10.41.1.1 icmp_seq=1 Time to live exceeded`, then the second router of exercise 6;
       from `pc1`: `From 10.88.0.1 ...`, then `From 10.41.1.1 ...`.

    </details>

**DNS**

24. **More records**: Find the records that `host` does not print by default.
    <small>→ [Names: DNS](#names-dns)</small>

    1. find the IPv6 address of `google.com`, the mail servers of `gmail.com`, and the DNS servers of `upb.ro`;
    2. find the address of `upb.ro` from the server `8.8.8.8`.

    <details className="reveal">
    <summary>Check</summary>

    1. `host -t AAAA google.com`: `has IPv6 address 2a00:1450:...`; `host -t MX gmail.com`; `host -t NS upb.ro`.
    2. `host upb.ro 8.8.8.8`: `Using domain server: ... 8.8.8.8#53`, then `141.85.220.33` (or
       `no servers could be reached`, if the lab blocks other DNS servers).

    </details>

25. **The DNS service of your computer**: Programs on Fedora do not ask the DNS server of the network directly. Find
    out who they ask. <small>→ [Names: DNS](#names-dns)</small>

    1. find the program that listens on port `53`;
    2. print `/etc/resolv.conf`, and find out what kind of file it is;
    3. run `resolvectl query upb.ro` twice: where did each answer come from?
    4. print `/etc/resolv.conf` of `pc1`: which server does it ask, and why not `127.0.0.53`?

    <details className="reveal">
    <summary>Check</summary>

    1. `systemd-resolve`, on `127.0.0.53` and `127.0.0.54`.
    2. `nameserver 127.0.0.53`; a symbolic link to `../run/systemd/resolve/stub-resolv.conf`.
    3. `Data from: network`, then `Data from: cache`.
    4. `nameserver 10.41.1.1`: in `pc1`, `127.0.0.53` would be the loopback of `pc1`, where nobody answers DNS.

    </details>

26. **Names you choose**: `grace` wants `pc1` to stop reaching `ifconfig.me`, and her colleagues to open `web` as
    `www.lab`. Do it with `/etc/hosts` only. <small>→ [Names Without DNS](#names-without-dns-etchosts) ·
    [Running Containers](#running-containers-podman)</small>

    1. in `pc1`, send the name `ifconfig.me` to `0.0.0.0`; then try to open `https://ifconfig.me`, and ask `host`;
    2. give `web` a second name, `www.lab`, and ask it for the headers of its page by this name;
    3. start a container `pc2`, at `10.88.0.14`, that knows `web` from the start, without changing any of its files;
       print its `/etc/hosts`;
    4. remove the line of `ifconfig.me` from `/etc/hosts` of `pc1`, first with `sed -i`, then without it.

    <details className="reveal">
    <summary>Hint</summary>

    `man 5 hosts`; `man podman-run`: search for `--add-host`; `>` writes into a file that already exists.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `echo '0.0.0.0 ifconfig.me' >> /etc/hosts`; `curl https://ifconfig.me` says `Failed to connect to ifconfig.me
       port 443`, but `host ifconfig.me` still prints its real address.
    2. `echo '10.88.0.80 www.lab' >> /etc/hosts`; `curl -I http://www.lab:8080`: `HTTP/1.0 200 OK`.
    3. `sudo podman run -d --name pc2 --hostname pc2 --ip 10.88.0.14 --add-host web:10.88.0.80 lab09 sleep infinity`;
       `sudo podman exec pc2 cat /etc/hosts` has a line for `web`, and one for `pc2` itself.
    4. `sed -i '/ifconfig.me/d' /etc/hosts` says `Device or resource busy`; `grep -v ifconfig.me /etc/hosts > /tmp/h`,
       then `cat /tmp/h > /etc/hosts`, works: `curl -s https://ifconfig.me` prints the public address again.

    **Why:** a block in `/etc/hosts` stops the programs, not DNS. Podman mounts `/etc/hosts` into the container: you
    can write into it, but `sed -i` replaces the file with a new one, and a mounted file cannot be replaced.

    </details>

**Ports and connections**

27. **Both ends of a connection**: Keep a connection open from `pc1` to `web`, and look at it from both ends.
    <small>→ [Listening Programs](#listening-programs-ss)</small>

    1. in a shell in `pc1`, open a connection with `exec 3<>/dev/tcp/10.88.0.80/8080`;
    2. list the open TCP connections of `pc1` and of `web`;
    3. find the range of the ports of the clients;
    4. close it with `exec 3>&-`, and list the connections of `pc1` again;
    5. print the log of `web`: which client addresses does it show?

    <details className="reveal">
    <summary>Hint</summary>

    `man bash`: search for `/dev/tcp`; `ss -tn`; `/proc/sys/net/ipv4/ip_local_port_range`; `man podman-logs`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    2. `ESTAB ... 10.88.0.11:45312 10.88.0.80:8080` (another random port), and the same in `web`, with the ends
       swapped.
    3. `32768 60999`.
    4. `TIME-WAIT` for about a minute, then nothing.
    5. `sudo podman logs web`: `10.88.0.1` (your computer, on `podman0`, in exercise 10) and `10.88.0.11` (`pc1`); the
       connection of step 1 sent no request, so it is not in the log.

    </details>

28. **Refused or silent?**: `carol` cannot open a page. Find out how a client sees a closed port, and an address that
    nobody has. <small>→ [Ports](#ports-tcp-and-udp) · [Capturing Packets](#capturing-packets-tcpdump)</small>

    1. capture the TCP packets of `podman0`;
    2. from `pc1`, run `curl -v` on port `9999` of `web`, then on port `8080` of `10.88.0.99`.

    <details className="reveal">
    <summary>Check</summary>

    2. `failed: Connection refused` at once, with `Flags [S]` from `pc1` and `Flags [R.]` (a _reset_) from `web`; then,
       after a few seconds, `failed: No route to host`, with no TCP packet: ARP found nobody.

    </details>

29. **TCP or UDP?**: `dave` says that UDP is TCP without the checks. Watch the difference on the wire, with three
    terminals: the capture, `web` and `pc1`. <small>→ [Ports](#ports-tcp-and-udp) ·
    [Talking to a Port](#talking-to-a-port-nc) · [Capturing Packets](#capturing-packets-tcpdump)</small>

    1. capture the packets of port `9000` on `podman0`;
    2. make `web` wait on TCP port `9000`, connect from `pc1`, send `hello`, then close the connection;
    3. do the same over UDP;
    4. compare: which packets went before `hello`, and which after the end?

    <details className="reveal">
    <summary>Hint</summary>

    `man nc`: search for `-u`; `man pcap-filter`: search for `port`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo tcpdump -i podman0 -n -t port 9000`.
    2. `nc -l 9000` in `web`, `nc web 9000` in `pc1`: `Flags [S]` from `pc1`, `Flags [S.]` from `web` and `Flags [.]`
       from `pc1`, then `hello` in `Flags [P.] ... length 6`, then `Flags [F.]` from each side at the end.
    3. `nc -u -l 9000` and `nc -u web 9000`: only `IP 10.88.0.11.<PORT> > 10.88.0.80.9000: UDP, length 6`.
    4. TCP opened the connection with 3 packets (the _handshake_), acknowledged the data, and closed it; UDP sent one
       datagram, and nothing else.

    </details>

30. **A file over the network**: `bob` has no other tool than `nc`. Copy `/etc/os-release` of `pc1` to
    `/tmp/os-release` in `web`, and prove that the copy is identical.
    <small>→ [Talking to a Port](#talking-to-a-port-nc) · [Working in a Container](#working-in-a-container)</small>

    1. make `web` wait on port `9001`, and write what it receives into `/tmp/os-release` of `web`;
    2. send the file from `pc1`, so that both `nc` end by themselves at the end of the file;
    3. compare the hashes of the two files.

    <details className="reveal">
    <summary>Hint</summary>

    The redirect must run **inside** `web`: in a shell of `web`, not after `sudo podman exec`. `man nc`: search for
    `-N`; `man sha256sum`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. In a shell in `web`: `nc -l 9001 > /tmp/os-release`.
    2. `nc -N web 9001 < /etc/os-release`; without `-N`, both wait until <kbd>Ctrl</kbd>+<kbd>C</kbd>.
    3. `sha256sum /etc/os-release` in `pc1` and `sha256sum /tmp/os-release` in `web` print the same hash.

    **Why:** `nc` carries bytes and knows nothing of files: the shell opens the file on each side, as in lab 03.

    </details>

**SSH**

31. **Keys, not passwords**: `erin` is tired of typing the password of `bob`. Log in to `remote` with your SSH key,
    and prove that no password was used. <small>→ [Logging In](#logging-in-ssh) ·
    [Working with GitHub](/docs/labs/07#working-with-github)</small>

    1. check that you have an SSH key (from lab 07); if not, make one;
    2. put your public key on `remote`, for `bob`;
    3. run `hostname` on `remote`, **forbidding** `ssh` to ask for a password;
    4. print `~/.ssh/authorized_keys` of `bob`, and compare it with your public key.

    <details className="reveal">
    <summary>Hint</summary>

    `ls ~/.ssh`; `man ssh-copy-id`; `man ssh_config`: search for `PasswordAuthentication`; `ssh -o <OPTION>=<VALUE>`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ls ~/.ssh` shows `id_ed25519` and `id_ed25519.pub`; otherwise `ssh-keygen -t ed25519`, as in lab 07.
    2. `ssh-copy-id remote` asks for the password once, and ends with `Number of key(s) added: 1`.
    3. `ssh -o PasswordAuthentication=no remote hostname` prints `remote`, without a question.
    4. `ssh remote cat .ssh/authorized_keys` prints the same line as `cat ~/.ssh/id_ed25519.pub`.

    **Why:** the server keeps only your **public** key; the private one never leaves your computer.

    </details>

32. **A new face**: `mallory` could start a server at the address of `remote` and wait for your password. See how
    `ssh` notices that the server changed. <small>→ [Logging In](#logging-in-ssh)</small>

    1. delete `remote`, and start it again with the same command;
    2. log in with `ssh remote`: what does `ssh` say, and which line of which file does it name?
    3. make `ssh` forget the old key, then log in again.

    <details className="reveal">
    <summary>Check</summary>

    2. `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!`, then `Offending ED25519 key in
       /home/student/.ssh/known_hosts:<N>`; `ssh` stops, and does not ask for the password.
    3. `ssh-keygen -R 10.88.0.30`; `ssh remote` asks again about the key, then for the password: the new container
       does not have your key in `authorized_keys` either.

    **Why:** `ssh` cannot tell a new container from an attacker. On a real server, ask its administrator before you
    run `ssh-keygen -R`.

    </details>

33. **What the wire sees**: `grace` says that `nc` is as good as `ssh`. Show her what a colleague with `tcpdump` would
    read from each. <small>→ [Capturing Packets](#capturing-packets-tcpdump) ·
    [Talking to a Port](#talking-to-a-port-nc) · [Remote Connections: SSH](#remote-connections-ssh)</small>

    1. capture the packets of port `9000` on `podman0`, printing their content as text, while `pc1` sends
       `my password is uso2026` to `web` with `nc`;
    2. capture the packets of port `22` while you run `ssh remote hostname`;
    3. which text can you read in each capture?

    <details className="reveal">
    <summary>Hint</summary>

    `man tcpdump`: search for `-A`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo tcpdump -i podman0 -n -A port 9000`: `my password is uso2026`, in clear.
    2. `sudo tcpdump -i podman0 -n -A port 22`.
    3. With `nc`, the whole message; with `ssh`, only the first line of each side, such as `SSH-2.0-OpenSSH_...`, then
       bytes without meaning: the rest is encrypted.

    </details>

34. **Work from afar**: `dave` must check `remote` without staying logged in. Run commands on it from your computer.
    <small>→ [Logging In](#logging-in-ssh) · [Copying Files](#copying-files-scp) ·
    [The Redirect Trap](/docs/labs/05#the-redirect-trap)</small>

    1. count the lines of `/etc/passwd` of `remote` with one `ssh` command; then try `ssh remote wc -l < /etc/passwd`:
       whose file did it count?
    2. list the TCP connections of `remote`, with `ssh`: which address does `remote` see for your computer?
    3. make `~/lab09/photos` with the files `cat.jpg`, `dog.jpg` and `fish.jpg`, copy the whole directory to `remote`,
       and list it there;
    4. copy `notes.txt` to `remote` as `copy2.txt`, **without** `scp`.

    <details className="reveal">
    <summary>Check</summary>

    1. `ssh remote wc -l /etc/passwd`: the file of `remote`; `ssh remote wc -l < /etc/passwd` counted **your** file:
       your shell did the redirect, before `ssh` started.
    2. `ssh remote ss -tn`: `ESTAB ... 10.88.0.30:22 10.88.0.1:<PORT>`: your computer, on `podman0`.
    3. `scp -r photos remote:`; `ssh remote ls photos`: `cat.jpg  dog.jpg  fish.jpg`.
    4. `ssh remote 'cat > copy2.txt' < notes.txt`: your shell sends the file, `cat` on `remote` writes it;
       `ssh remote cat copy2.txt` prints `hello from fedora`.

    </details>

35. **Another door**: The administrator of `remote` opens a second SSH server, on port `2222`. Use it from your
    computer, by address and by alias. <small>→ [Logging In](#logging-in-ssh) · [Copying Files](#copying-files-scp) ·
    [Short Names: Aliases](#short-names-aliases)</small>

    1. start the second server, then list the TCP ports that wait on `remote`:

       ```bash
       sudo podman exec -d remote /usr/sbin/sshd -D -e -p 2222
       ```

    2. run `hostname` on `remote` through port `2222`, then copy `notes.txt` through it, as `copy3.txt`;
    3. make the alias `remote2222`, and use it for `ssh` and for `scp`;
    4. find out how `~/.ssh/known_hosts` names the server on port `2222`.

    <details className="reveal">
    <summary>Check</summary>

    1. `ssh remote ss -tln`: `0.0.0.0:22` and `0.0.0.0:2222`.
    2. `ssh -p 2222 bob@10.88.0.30 hostname`: `remote`, after a question about the key; `scp -P 2222 notes.txt
       bob@10.88.0.30:copy3.txt`.
    3. A block `Host remote2222`, with `HostName 10.88.0.30`, `User bob` and `Port 2222`; `ssh remote2222 hostname`,
       `scp notes.txt remote2222:`.
    4. `grep 2222 ~/.ssh/known_hosts`: `[10.88.0.30]:2222`: a server is a pair of an address and a port.

    </details>

**DHCP**

36. **The lease**: `dave` wants to know what the DHCP server gave, and for how long. Read the lease of `client`, from
    both ends. <small>→ [Asking for an Address](#asking-for-an-address-dhclient)</small>

    1. in `client`, print the file of the leases (if `client` was started again, ask for an address first);
    2. print `/var/lib/misc/dnsmasq.leases` in `dhcp`, and turn its first number into a date;
    3. give the address back, and print the addresses of `eth0`: which ones are left?

    <details className="reveal">
    <summary>Hint</summary>

    `man dhclient.leases` (see [Resources](#resources)); `man date`: search for `@`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. The last `lease { ... }` has `fixed-address 10.88.0.20x`, `subnet-mask 255.255.0.0`, `routers 10.88.0.1`,
       `domain-name-servers 10.88.0.10`, `dhcp-lease-time 600` and `dhcp-server-identifier 10.88.0.10`.
    2. `1795430400 a2:5c:17:e8:44:30 10.88.0.204 ...`: the end of the lease, 10 minutes later (`date -d @1795430400`),
       the MAC address and the address.
    3. `dhclient -r -v eth0`: `DHCPRELEASE of 10.88.0.20x`; `eth0` has no IPv4 address left, not even `10.88.0.12`.

    **Why:** on release, the Debian script removes every IPv4 address of the card, also the one from podman.

    </details>

37. **DHCP on the wire**: Watch a whole DHCP conversation, then read its fields in Wireshark.
    <small>→ [Asking for an Address](#asking-for-an-address-dhclient) · [Capturing Packets](#capturing-packets-tcpdump)</small>

    1. in a second terminal, capture the DHCP packets of `podman0`, with details; in `client`, delete the file of the
       leases (or `dhclient` asks for its old address directly), ask for an address, and give it back;
    2. install Wireshark;
    3. save the DHCP packets of `podman0` in `/tmp/dhcp.pcap`, while `client` does the same again;
    4. open the file in Wireshark; in the `Offer`, find the mask, the gateway, the DNS server and the lease time.

    <details className="reveal">
    <summary>Hint</summary>

    DHCP uses the ports `67` and `68`; with `-v`, the type of a message follows `DHCP-Message`; the file of the leases
    is in the table of [Asking for an Address](#asking-for-an-address-dhclient).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo tcpdump -i podman0 -n -v port 67 or port 68`: `Discover`, `Offer`, `Request`, `ACK`, `Release`.
    3. `sudo tcpdump -i podman0 -n -w /tmp/dhcp.pcap port 67 or port 68`.
    4. `(1) Subnet Mask (255.255.0.0)`, `(3) Router` (`10.88.0.1`), `(6) Domain Name Server` (`10.88.0.10`),
       `(51) IP Address Lease Time (10m)`.

    </details>

**Capturing**

38. **What the switch shows you**: Find out which frames reach your card.
    <small>→ [Capturing Packets](#capturing-packets-tcpdump)</small>

    1. capture 50 frames of your card with their MAC addresses, and count them by destination.

    <details className="reveal">
    <summary>Hint</summary>

    With `-t -e`, the destination is the third word; `awk`, `tr`, `sort` and `uniq -c` (lab 06).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo tcpdump -i enp3s0 -n -t -e -c 50 | awk '{print $3}' | tr -d , | sort | uniq -c`: almost only your card,
       the gateway, `ff:ff:ff:ff:ff:ff` and multicast (`01:00:5e:...`, `33:33:...`): the switch does not send you the
       frames of the others. A frame for another card can appear now and then: a switch sends a frame to every card
       while it does not know yet where its destination is.

    </details>

**Troubleshooting**

39. **From the bottom up**: `erin` says that the Internet does not work in `pc1`. Prove that it works, one layer at a
    time. <small>→ [No Internet?](#no-internet)</small>

    1. in `pc1`, run the six checks of [No Internet?](#no-internet), in order, and write down the layer of each one;
    2. for each check, write down which earlier exercise used the same command.

    <details className="reveal">
    <summary>Check</summary>

    1. Every check works; `curl -I https://upb.ro` prints a line that starts with `HTTP`.
    2. For example: `ip -br link`, exercise 2; `ip -br address`, exercise 3; `ip route`, exercise 5;
       `ping`, exercise 4; `host`, exercise 7; `curl -I`, exercise 10.

    </details>

**Clean up**

40. **Clean up**: Delete everything that this lab created.

    1. delete the containers `pc1`, `pc2`, `web`, `dhcp`, `client` and `remote`, then the image `lab09` (keep it if you
       will do the Challenges, which use `lab09` too);
    2. delete `~/lab09`, and `/tmp/dhcp.pcap`, which belongs to the user `tcpdump`;
    3. remove the blocks `remote` and `remote2222` from `~/.ssh/config`, and the keys of `10.88.0.30` from
       `~/.ssh/known_hosts`; keep your SSH key.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo podman ps -a` and `sudo podman images` print only their header; `podman0` is gone.
    2. `ls ~/lab09 /tmp/dhcp.pcap` says `No such file or directory` twice.
    3. `grep remote ~/.ssh/config` prints nothing; after `ssh-keygen -R 10.88.0.30` and
       `ssh-keygen -R '[10.88.0.30]:2222'`, `grep 10.88.0.30 ~/.ssh/known_hosts` prints nothing.

    </details>

### 📝 Challenges {/* #challenges */}

These exercises are like the ones at the exam: each one gives a **result** to reach, not the steps, and ends with the
**Check** that will grade it. Some need [The Way of a Packet](#the-way-of-a-packet). They all start from this setup;
run it again to start over:

```bash
mkdir -p ~/exam
cd ~/exam
sudo podman rm -f -t 0 pc1 pc2 web dhcp client lost remote exam-a exam-b exam-c exam-web exam-dhcp exam-nonet \
    exam-nodns exam-local exam-ssh &> /dev/null
ssh-keygen -R '[10.88.0.28]:2200' &> /dev/null
{ sudo podman image exists lab09 && sudo podman run --rm lab09 test -x /usr/bin/nc; } ||
    { sudo podman pull ghcr.io/upb-cs-iso/lab09:latest &&
    sudo podman tag ghcr.io/upb-cs-iso/lab09:latest lab09 &&
    sudo podman untag localhost/lab09:latest ghcr.io/upb-cs-iso/lab09:latest; }
run() { sudo podman run -d --name "$1" --hostname "$1" "${@:2}" > /dev/null; }
run exam-a --ip 10.88.0.21 lab09 sleep infinity
run exam-b --ip 10.88.0.22 lab09 sleep infinity
run exam-c --ip 10.88.0.23 --cap-add NET_ADMIN,NET_RAW lab09 sleep infinity
run exam-web --ip 10.88.0.24 lab09 python3 -m http.server --bind 0.0.0.0 $((RANDOM % 1000 + 5000))
run exam-dhcp --ip 10.88.0.25 --cap-add NET_ADMIN,NET_RAW lab09 dnsmasq -d --conf-file=/dev/null --user=root --no-ping \
    --dhcp-range=10.88.0.150,10.88.0.159,5m --dhcp-option=option:router,10.88.0.1
run exam-nonet --network none lab09 sleep infinity
run exam-nodns --ip 10.88.0.26 --dns 192.0.2.53 lab09 sleep infinity
run exam-local --ip 10.88.0.27 lab09 python3 -m http.server --bind 127.0.0.1 8080
run exam-ssh --ip 10.88.0.28 lab09 sh -c 'ssh-keygen -A && mkdir -p /run/sshd && date +%N > /home/bob/secret.txt &&
    exec /usr/sbin/sshd -D -e -p 2200'
sudo podman ps --format '{{.Names}}'
```

At the end, clean up:

```bash
sudo podman rm -f -t 0 exam-a exam-b exam-c exam-web exam-dhcp exam-nonet exam-nodns exam-local exam-ssh
ssh-keygen -R '[10.88.0.28]:2200'    # and remove the block exam from ~/.ssh/config
sudo podman rmi lab09    # only at home: on the lab computers, keep the image
rm -rf ~/exam
sudo rm -f /tmp/exam-ping.pcap
```

41. **A network report**: Write `~/exam/netinfo.sh`, which prints the four values that your computer needs, one per
    line:

    ```
    card: enp3s0
    address: 10.41.1.27/24
    gateway: 10.41.1.1
    dns: 10.41.1.1
    ```

    The card is the one of the default route; several DNS servers go on one line, separated by spaces. The script reads
    every value from commands (no address written in it), runs without `sudo`, and `shellcheck` finds nothing.

    <details className="reveal">
    <summary>Check</summary>

    `bash netinfo.sh` prints the same values as `ip route show default` (`dev` and `via`),
    `ip -br address show <CARD>` (the first IPv4 address) and `resolvectl dns <CARD>`;
    `grep -E '[0-9]+\.[0-9]+\.' netinfo.sh` and `shellcheck netinfo.sh` print nothing.

    </details>

42. **Predict the route**: On paper, write how `exam-a` sends a packet to each address: **directly**, **via** a
    gateway, **local** (to itself), or **to all** (a broadcast). Prove each answer with one command in `exam-a`.

    `10.88.0.22`, `10.88.0.1`, `10.89.0.5`, the address of your computer on its card, `8.8.8.8`, `127.0.0.1`,
    `10.88.255.255`.

    <details className="reveal">
    <summary>Check</summary>

    | Address         | Answer           | `sudo podman exec exam-a ip route get <ADDRESS>` starts with |
    | --------------- | ---------------- | ------------------------------------------------------------ |
    | `10.88.0.22`    | directly         | `10.88.0.22 dev eth0 src 10.88.0.21`                         |
    | `10.88.0.1`     | directly         | `10.88.0.1 dev eth0 src 10.88.0.21`                          |
    | `10.89.0.5`     | via `10.88.0.1`  | `10.89.0.5 via 10.88.0.1 dev eth0`                           |
    | your computer   | via `10.88.0.1`  | `10.41.1.27 via 10.88.0.1 dev eth0`                          |
    | `8.8.8.8`       | via `10.88.0.1`  | `8.8.8.8 via 10.88.0.1 dev eth0`                             |
    | `127.0.0.1`     | local            | `local 127.0.0.1 dev lo`                                     |
    | `10.88.255.255` | directly, to all | `broadcast 10.88.255.255 dev eth0 src 10.88.0.21`            |

    </details>

43. **Three broken containers**: `exam-nonet` and `exam-nodns` cannot open `https://upb.ro`, and `exam-a` cannot open
    port `8080` of `exam-local`. For each, find the **first** check of [No Internet?](#no-internet) that fails, its
    layer, and the cause, with the command that proves it. Do not repair them.

    <details className="reveal">
    <summary>Check</summary>

    | Container    | First check that fails                                    | Layer                                     | Cause, and the proof                                                           |
    | ------------ | --------------------------------------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------ |
    | `exam-nonet` | 1, the card                                               | physical, link                            | only `lo`, no network card (`--network none`): `ip -br link`                   |
    | `exam-nodns` | 5, the names                                              | application                               | the DNS server `192.0.2.53` does not answer: `/etc/resolv.conf`, `host upb.ro` |
    | `exam-local` | 6, the server: `ping 10.88.0.27` works, `curl` is refused | transport or application (both are right) | it listens only on `127.0.0.1:8080`: `sudo podman exec exam-local ss -tln`     |

    </details>

44. **Find the server**: `exam-web` runs a web server on a port between `5000` and `5999`. Find it **from `exam-a`**,
    without looking inside `exam-web` (no `podman ps`, `inspect`, `logs` or `exec exam-web`). Write it in
    `~/exam/port.txt`, and say why `ss` on your computer does not show it.

    <details className="reveal">
    <summary>Check</summary>

    - `cat ~/exam/port.txt` equals the port in `sudo podman exec exam-web ss -tlnH`, and
      `sudo podman exec exam-a curl -s "http://10.88.0.24:$(cat ~/exam/port.txt)/" | head -1` prints `<!DOCTYPE HTML>`.
    - It was found in `exam-a`, for example with `nc -zv 10.88.0.24 5000-5999 2>&1 | grep succeeded` (`-v` prints a
      line for each closed port too, on `stderr`), or with a loop over `5000` - `5999` that opens
      `/dev/tcp/10.88.0.24/<PORT>`.
    - Why: the port is in the network of the container, not of your computer.

    </details>

45. **The DHCP lease**: Give `exam-c` an address from `exam-dhcp`, and keep it. Write in `~/exam/lease.txt`, from its
    lease, the lines `server: <IP>`, `lease: <SECONDS>`, `router: <IP>` and `dns: <IP>`.

    <details className="reveal">
    <summary>Check</summary>

    - `sudo podman exec exam-c ip -br address show eth0` shows `10.88.0.23/16` and an address from `10.88.0.150` to
      `10.88.0.159`, which `sudo podman logs exam-dhcp | grep DHCPACK` shows too.
    - `~/exam/lease.txt`: `server: 10.88.0.25`, `lease: 300`, `router: 10.88.0.1`, `dns: 10.88.0.25`.

    </details>

46. **Exactly four packets**: Save in `/tmp/exam-ping.pcap` only the 4 ICMP packets of `ping -c 2 10.88.0.22` run in
    `exam-a`. The capture stops by itself.

    <details className="reveal">
    <summary>Check</summary>

    `tcpdump -r /tmp/exam-ping.pcap -n -t` prints `reading from file ...`, then exactly 4 lines: the request
    `IP 10.88.0.21 > 10.88.0.22` and the reply, twice, for example with
    `sudo tcpdump -i podman0 -n -c 4 -w /tmp/exam-ping.pcap 'icmp and host 10.88.0.21'`.

    </details>

47. **The four addresses of a ping**: `exam-a` pings `8.8.8.8` once. On paper, write the source and destination MAC
    and IP addresses of the _echo request_ as it crosses `podman0`, and as it crosses your card: the value of each,
    and whose card or computer it belongs to. Prove each line with `tcpdump`.

    <details className="reveal">
    <summary>Check</summary>

    | Where     | Source MAC                                             | Destination MAC                              | Source IP    | Destination IP |
    | --------- | ------------------------------------------------------ | -------------------------------------------- | ------------ | -------------- |
    | `podman0` | `eth0` of `exam-a` (its `/sys/class/net/eth0/address`) | `podman0` (`/sys/class/net/podman0/address`) | `10.88.0.21` | `8.8.8.8`      |
    | your card | your card                                              | the lab gateway (`ip neigh`)                 | your address | `8.8.8.8`      |

    The proof: `sudo tcpdump -i <IF> -n -t -e -c 1 icmp` on each card, while `exam-a` pings.

    </details>

48. **A greeting by name**: DNS does not know `exam-b`. Make `exam-a` reach it by its name, and make `exam-b` answer
    every client of its TCP port `7777` with the line `hello from exam-b`, also after you close all your terminals.

    <details className="reveal">
    <summary>Check</summary>

    - `sudo podman exec exam-a getent hosts exam-b` prints `10.88.0.22` and `exam-b`.
    - `sudo podman exec exam-a nc -w 2 exam-b 7777 < /dev/null`, run twice, prints `hello from exam-b` both times; for
      example, after `sudo podman exec -d exam-b sh -c 'while true; do echo hello from exam-b | nc -l -N 7777; done'`.
    - `sudo podman exec exam-b ss -tln` shows `0.0.0.0:7777`.

    </details>

49. **An alias for the exam**: `exam-ssh` runs an SSH server on port `2200`, for the user `bob` (password `uso2026`),
    who has a file `secret.txt`. Make an SSH alias `exam`, so that `ssh exam` logs in as `bob` **without** a password,
    and copy `secret.txt` to `~/exam/secret.txt`.

    <details className="reveal">
    <summary>Check</summary>

    - `ssh -G exam | grep -E '^(hostname|user|port) '` prints `hostname 10.88.0.28`, `user bob` and `port 2200`.
    - `ssh -o BatchMode=yes exam hostname` prints `exam-ssh` (`BatchMode` forbids every question, the password too).
    - `ssh exam cat secret.txt | cmp - ~/exam/secret.txt` prints nothing.

    </details>

## Wrap-up Questions

Use the **last 5 minutes** of the lab to answer these questions together with your colleagues and the teaching
assistant. There are no wrong answers for the last two.

1. Which **address** does each **layer** use? Where does a **MAC address** make sense, and where an **IP address**?
2. What does the **mask** `/24` say? Are `10.41.1.27/24` and `10.41.2.5/24` in the same network?
3. Why is no reply to `ping` not a proof that a computer is down?
4. How does the kernel choose where to send a packet? What is the **default gateway** for?
5. How is a **container** different from a virtual machine, and from an **image**? Who is its router?
6. What is a **port**? What is the difference between **TCP** and **UDP**? What does `ssh` add to a bare `nc`?
7. What does **DNS** do? Where does a computer look for a name **before** DNS, and why does `host` not see it?
8. Which four values does **DHCP** give, and with which four messages?
9. Which command of today will you use first, the next time the Internet does not work?
10. What surprised you most about the network of your computer?

## Extra

1. **`ethtool`**: `ethtool enp3s0` shows the speed and the duplex that the card agreed with the switch
   (`Speed: 1000Mb/s`, `Duplex: Full`). <small>→ `man ethtool`</small>
2. **`mtr`**: `traceroute` and `ping` together, refreshed every second (`sudo dnf install mtr`, then `mtr -n 8.8.8.8`).
   <small>→ `man mtr`</small>
3. **Containers without `sudo`**: build the image without `sudo` too, and run `podman run --rm lab09 ip -br address`:
   the container gets a copy of the address of your computer. <small>→ `man podman-run`, search for `pasta`</small>
