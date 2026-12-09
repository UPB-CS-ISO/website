# 10. Servicii

În laboratorul 9 v-ați uitat la rețeaua calculatorului și ați întâlnit programe care îi așteaptă pe alții: un server web,
un server DHCP, NetworkManager. În acest laborator vedeți cine pornește aceste programe și cine le ține în funcțiune.
Faceți cunoștință cu **`init`**, primul proces, și cu **serviciile** pe care le pornește; cu **systemd**, procesul `init`
din Fedora și Ubuntu, cu **unitățile** (*units*) și cu **fișierele de unitate** (*unit files*) ale acestuia; cu `systemctl`, care
pornește, oprește și **activează la boot** (*enable*) un serviciu; și cu **D-Bus**, magistrala pe care programele
vorbesc cu serviciile. Citiți jurnalele serviciilor în **jurnal** (*journal*), cu `journalctl`, scrieți **propriul
serviciu**. La final, configurați rețeaua: **temporar**, cu `ip`, și **permanent**, prin serviciul NetworkManager, cu
`nmcli`.

Ideea cea mai importantă a laboratorului: un **serviciu** este un program pe care **systemd** (PID 1) îl pornește, îl
supraveghează și îl repornește, așa cum scrie în **fișierul lui de unitate**. Nu porniți voi serviciul: îi **cereți**
lui systemd, cu `systemctl`, iar ce s-a întâmplat citiți în **jurnal**, cu `journalctl`. O setare permanentă, cum ar fi
adresa unei plăci de rețea, ține de configurația unui serviciu: un fișier pe care serviciul îl citește la fiecare boot.

## Obiective {/* #objectives */}

- Să găsiți primul proces, PID 1, și programul din spatele lui `/sbin/init`
- Să înțelegeți ce este un **serviciu** și să găsiți serviciile printre procese cu `ps`
- Să înțelegeți ce face **systemd**, ce este o **unitate** și unde se află **fișierele de unitate**
- Să citiți starea unui serviciu cu `systemctl status`, `is-active` și `is-enabled`, iar fișierul lui de unitate cu
  `systemctl cat`
- Să listați serviciile care rulează și pe cele care pornesc la boot cu `systemctl list-units` și `list-unit-files`
- Să găsiți numele unui serviciu pe magistrala sistemului cu `busctl list` și unealta care vorbește cu el
- Să porniți, să opriți și să reporniți un serviciu și să-l faceți să pornească la fiecare boot cu `systemctl enable` și
  `disable`
- Să citiți jurnalul unui serviciu și al întregului sistem cu `journalctl`, filtrat după unitate, boot, prioritate și
  timp
- Să scrieți fișierul de unitate pentru propriul serviciu, să-l porniți și să aflați de ce a căzut sau a eșuat
- Să configurați temporar o placă de rețea cu `ip address`, `ip route` și `/etc/resolv.conf`
- Să configurați permanent o placă de rețea cu NetworkManager: `nmcli connection add`, `modify` și `up`

## Resurse {/* #resources */}

1. _[Razvan Deaconescu, Razvan Rughinis, Mihai Carabas, Alexandru Radovici, Utilizarea Sistemelor de
   Operare, Printech 2021](https://github.com/systems-cs-pub-ro/carte-uso/releases/download/uso-ed1-2021/uso.pdf)_
   - Capitolul 9 - _Pornirea sistemului_, secțiunea 9.6
   - Capitolul 11 - _Rețelistică și Internet_, secțiunea 11.6
2. _Brian Ward, How LINUX Works, 3rd Edition, No Starch Press, 2021_
   - Capitolul 6 - _How User Space Starts_, secțiunile 6.1 - 6.3
   - Capitolul 7 - _System Configuration: Logging, System Time, Batch Jobs, and Users_, secțiunea 7.1
   - Capitolul 9 - _Understanding Your Network and Its Configuration_, secțiunile 9.10, 9.11 și 9.13
3. _[systemd](https://systemd.io/)_; _[NetworkManager](https://networkmanager.dev/docs/)_;
   _[Netplan](https://netplan.readthedocs.io/)_ (Ubuntu)
4. Slide-urile cursului: [10. Servicii](/docs/lectures/10)
5. Paginile de manual: `man systemctl`, `man journalctl`, `man systemd.unit`, `man systemd.service`, `man systemd.exec`
   (căutați `User=` și `Environment=`), `man systemd.timer`, `man systemd-analyze`, `man busctl`, `man logger`,
   `man ps`, `man ip-address`, `man ip-route`, `man resolv.conf`, `man nmcli`, `man nm-settings-nmcli`,
   `man nm-settings-keyfile`, `man podman-run` și `man podman-exec`

## Fedora și Ubuntu {/* #fedora-and-ubuntu */}

Exemplele provin de pe calculatoarele cu Fedora din laborator. Pe Ubuntu, comenzile sunt aceleași, cu câteva diferențe:

|                                                                          | Fedora                                                                    | Ubuntu                                                    |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------- | --------------------------------------------------------- |
| serverul SSH, serviciul lui `cron`                                       | `sshd.service`, `crond.service`                                           | `ssh.service`, `cron.service`                             |
| un fișier de unitate nou, în `systemctl status`                          | `disabled; preset: disabled`                                              | `disabled; preset: enabled`                               |
| un drop-in pentru toate serviciile (vezi [Drop-in-uri](#changing-a-unit-drop-ins)) | `/usr/lib/systemd/system/service.d/10-timeout-abort.conf`       | niciunul                                                  |
| cine poate citi tot jurnalul fără `sudo`                                 | grupurile `wheel`, `adm` și `systemd-journal`                             | grupurile `adm` și `systemd-journal`                      |
| jurnale ca fișiere text                                                  | doar câteva (`/var/log/audit/`): jurnalul sistemului este jurnalul systemd  | și `/var/log/syslog`                                      |
| serviciul care se ocupă de rețea                                         | NetworkManager                                                            | NetworkManager (Desktop); `systemd-networkd` (Server)     |
| unde salvează `nmcli` o conexiune                                        | `/etc/NetworkManager/system-connections/<NAME>.nmconnection`              | `/etc/netplan/90-NM-<UUID>.yaml` (Ubuntu 23.10 și mai nou) |
| un script copiat în `/usr/local/bin`                                     | cu `cp`, nu cu `mv` (vezi [Programul](#the-program-and-the-unit-file))    | `cp` sau `mv`                                             |

Fedora 43 are systemd 258, iar Ubuntu 24.04 are systemd 255 (`systemctl --version`): pe Ubuntu, `systemctl status`
afișează câteva linii mai puțin (`Invocation`, `CPU`). Containerele din acest laborator folosesc imaginea `lab09` din
[laboratorul 09](/docs/labs/09#running-containers-podman).

## Primul proces: `init` {/* #the-first-process-init */}

Când pornește calculatorul, nucleul se încarcă în memorie, apoi rulează **un singur** program: `/sbin/init`. Acesta
devine primul proces, cu PID-ul `1`, și pornește toate celelalte procese. Pe Fedora și Ubuntu, `/sbin/init` este o
legătură către **systemd**. Gândiți-vă la PID 1 ca la administratorul unui hotel: deschide clădirea dimineața, pornește
recepția și bucătăria și cheamă pe cineva când una dintre ele nu mai funcționează.

```shell-session
[student@fedora ~]$ ps -p 1 -o pid,comm
    PID COMMAND
      1 systemd
[student@fedora ~]$ readlink -f /sbin/init
/usr/lib/systemd/systemd
```

- `ps -p 1` a afișat doar procesul cu PID-ul `1`, iar `-o` a ales coloanele. `readlink -f` a urmat legătura până la
  fișierul real.

PID 1 nu se oprește niciodată: dacă se termină, nucleul oprește tot sistemul (un _kernel panic_). Tot el adoptă
procesele orfane (vezi [Închiderea terminalului](/docs/labs/04#closing-the-terminal-sighup-and-nohup) în laboratorul
04). Și alte programe pot juca rolul de `init` (SysV init, OpenRC, runit), dar în acest laborator folosim systemd.

## Servicii {/* #services */}

Un **serviciu**, numit și **daemon**, este un program care rulează în background, **fără terminal**, și așteaptă să se
întâmple ceva: o cerere din rețea, o anumită oră, un dispozitiv nou, un mesaj de la alt program. Mai tot timpul doarme
și nu folosește deloc procesorul. PID 1 îl pornește, la boot sau când este nevoie de el, iar serviciul rulează până se
oprește calculatorul. Numele multor servicii se termină în `d`: `sshd`, `crond`, `systemd-journald`.

|              | Un program: `nano notes.txt` | Un serviciu: `NetworkManager`                             |
| ------------ | ---------------------------- | --------------------------------------------------------- |
| pornit de    | voi, din shell               | PID 1, la boot sau când este nevoie de el                 |
| părintele    | `bash`                       | PID 1                                                     |
| terminal     | da: `pts/0`                  | niciunul: `ps` afișează `?`                               |
| se oprește   | când ieșiți din el           | când se oprește calculatorul                              |
| așteaptă     | tastele voastre              | cereri: rețeaua, ceasul, dispozitivele, alte programe     |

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

- `--ppid 1` a păstrat doar copiii lui PID 1: niciunul nu are terminal (`?` în coloana `TT`). `comm` păstrează doar 15
  caractere: `systemd-journal` este de fapt `systemd-journald`.

| Serviciu           | Ce face                                                                  |
| ------------------ | ------------------------------------------------------------------------ |
| `systemd-journald` | păstrează mesajele sistemului: jurnalul                                  |
| `systemd-udevd`    | găsește dispozitivele noi și le creează fișierele în `/dev`              |
| `systemd-resolved` | transformă nume în adrese IP (DNS, laboratorul 09)                       |
| `systemd-logind`   | se ocupă de autentificările și de sesiunile utilizatorilor               |
| `dbus-broker`      | transportă mesaje între programe                                         |
| `chronyd`          | ține ceasul la ora exactă, cu ajutorul unor servere din Internet         |
| `NetworkManager`   | configurează plăcile de rețea                                            |
| `sshd`             | le permite altor calculatoare să se autentifice prin rețea (dacă e pornit) |

## systemd și unitățile {/* #systemd-and-units */}

**systemd** este procesul `init` al majorității distribuțiilor Linux. Pornește serviciile **în paralel**, știe de ce
serviciu are nevoie fiecare, le repornește pe cele care cad, ține la un loc procesele fiecărui serviciu și trimite tot
ce afișează ele în **jurnal**. De fapt, systemd este o familie de programe: `systemd` (PID 1), `systemd-journald`,
`systemd-logind`, `systemctl`, `journalctl` și altele.

### Unități {/* #units */}

systemd are grijă de **unități** (*units*): orice lucru pe care îl poate porni și opri. Numele unei unități se termină
cu **tipul** ei:

| Tip        | Ce este                                                  | Exemplu                                 |
| ---------- | -------------------------------------------------------- | --------------------------------------- |
| `.service` | un program, de obicei un serviciu                        | `NetworkManager.service`                |
| `.socket`  | un socket care își pornește serviciul la prima conexiune | `cups.socket` (tipărire)                |
| `.timer`   | pornește un serviciu la anumite ore, ca un ceas deșteptător | `fstrim.timer`                       |
| `.target`  | un grup de unități și o etapă a boot-ului                | `multi-user.target`, `graphical.target` |
| `.mount`   | un sistem de fișiere montat într-un director             | `tmp.mount`                             |
| `.device`  | un dispozitiv găsit de nucleu                            | `dev-nvme0n1.device`, `dev-sda.device`  |

O unitate este **activă** (rulează sau își face efectul), **inactivă** sau **eșuată** (*failed*: s-a oprit din cauza unei
erori). Ceva o **activează**: boot-ul, voi (`systemctl start`) sau o altă unitate (un socket, un timer). În comenzi
puteți omite `.service`: `systemctl status NetworkManager` înseamnă `systemctl status NetworkManager.service`.

### Fișiere de unitate {/* #unit-files */}

Un **fișier de unitate** (*unit file*) este un fișier text care descrie o unitate și poartă numele ei. `systemctl cat`
îl afișează:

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

- Prima linie este calea fișierului pe care îl folosește efectiv systemd.

| Secțiune    | Ce spune                                   | Câteva chei                                     |
| ----------- | ------------------------------------------ | ----------------------------------------------- |
| `[Unit]`    | **ce** este unitatea și de ce are nevoie   | `Description=`, `Wants=`, `After=`              |
| `[Service]` | **cum** se rulează programul               | `ExecStart=` (comanda), `User=`, `Restart=`     |
| `[Install]` | **când** pornește, dacă îi dați `enable`   | `WantedBy=`                                     |

`Wants=` și `After=` sunt **dependențele** unității: NetworkManager vrea `network.target` și pornește după
`dbus.service`. Primii pași nu au nevoie de ele; exercițiile pentru acasă și provocările, da, iar explicația lor se
află în [D-Bus, drop-in-uri și dependențe](#d-bus-drop-ins-and-dependencies).

Fișierele de unitate se află în trei directoare. Când același nume apare în două dintre ele, câștigă fișierul din
directorul aflat mai sus:

| Director                   | Cine scrie acolo                                                                    |
| -------------------------- | ----------------------------------------------------------------------------------- |
| `/etc/systemd/system/`     | **voi**, administratorul: unitățile proprii și modificările                         |
| `/run/systemd/system/`     | programele, cât timp rulează sistemul; fișierele se pierd la repornire              |
| `/usr/lib/systemd/system/` | **pachetele**: nu modificați niciodată aceste fișiere, următoarea actualizare le înlocuiește |

## Gestionarea serviciilor: `systemctl` {/* #managing-services-systemctl */}

`systemctl` nu pornește singur un program: îi trimite un **mesaj** lui PID 1 („te rog, pornește `hello.service`”, vezi
[Comunicarea cu serviciile](#talking-to-services-d-bus)), iar systemd pornește programul cu `fork` și `exec` (vezi
[Autentificarea](/docs/labs/05#logging-in) în laboratorul 05), la fel ca la boot. Așadar programul este copilul lui
PID 1, nu al shell-ului vostru, și nu are terminal. Comenzile care schimbă ceva au nevoie de `sudo`; cele care doar se
uită, nu.

![Ce se întâmplă când porniți un serviciu](./images/service-start.svg)

Când rezultatul nu încape pe ecran, `systemctl` și `journalctl` îl afișează în `less`, ca `man`: <kbd>q</kbd> iese, iar
`--no-pager` afișează totul dintr-odată.

### Starea unui serviciu: `systemctl status` {/* #the-state-of-a-service-systemctl-status */}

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

| Linia          | Ce spune                                                                                            |
| -------------- | --------------------------------------------------------------------------------------------------- |
| `●`            | `●` (verde): rulează; `○`: nu rulează; `×` (roșu): a eșuat                                          |
| `Loaded`       | fișierul de unitate; `enabled`: pornește la fiecare boot; `preset`: ce a ales distribuția pentru el |
| `Drop-In`      | fișiere care modifică unitatea ([Drop-in-uri](#changing-a-unit-drop-ins)); pe acesta, Fedora îl adaugă peste tot |
| `Active`       | starea și de când: `active (running)`, `inactive (dead)`, `failed`                          |
| `Main PID`     | PID-ul programului din `ExecStart=` și numele lui                                                   |
| `CGroup`       | **toate** procesele serviciului, inclusiv copiii lor: `stop` le oprește pe toate                    |
| ultimele linii | ultimele linii din jurnalul serviciului ([Jurnale](#logs-journalctl))                               |

Celelalte linii arată ce consumă serviciul: procese (`Tasks`), memorie și timp de procesor. Pentru un
singur răspuns:

| Comandă                          | Ce afișează                                                                 |
| -------------------------------- | --------------------------------------------------------------------------- |
| `systemctl is-active <UNIT>`     | `active`, `inactive` sau `failed`                                           |
| `systemctl is-enabled <UNIT>`    | `enabled`, `disabled`, `static`, `masked` ([Listarea unităților](#listing-units)) |
| `systemctl cat <UNIT>`           | fișierul de unitate și drop-in-urile lui, așa cum le citește systemd        |
| `systemctl show -p <KEY> <UNIT>` | o singură setare, așa cum o folosește systemd: `systemctl show -p MainPID hello` |

### Pornire, oprire, repornire, reîncărcare {/* #start-stop-restart-reload */}

| Comandă                               | Ce face                                                                                  |
| ------------------------------------- | ---------------------------------------------------------------------------------------- |
| `sudo systemctl start <UNIT>`         | îl pornește acum                                                                         |
| `sudo systemctl stop <UNIT>`          | îl oprește acum: `SIGTERM` tuturor proceselor lui, apoi `SIGKILL` dacă nu se opresc la timp |
| `sudo systemctl restart <UNIT>`       | `stop`, apoi `start`: un proces **nou**, cu un PID nou                                   |
| `sudo systemctl reload <UNIT>`        | îi cere să-și recitească configurația: **același** proces; doar unele servicii pot face asta |
| `sudo systemctl kill -s <SIG> <UNIT>` | trimite un semnal proceselor serviciului (laboratorul 04)                                |
| `sudo systemctl reset-failed <UNIT>`  | uită că serviciul a eșuat                                                                |

### Acum sau la fiecare boot: `enable` {/* #now-or-at-every-boot-enable */}

`start` și `stop` acționează **acum**; `enable` și `disable` acționează la **fiecare boot**, începând cu următorul. Cele
două sunt independente. Gândiți-vă la un ceas deșteptător: `start` înseamnă să vă treziți acum, `enable` înseamnă să
puneți alarma pentru fiecare dimineață.

|        | acum                          | la fiecare boot                 |
| ------ | ----------------------------- | ------------------------------- |
| pornit | `sudo systemctl start <UNIT>` | `sudo systemctl enable <UNIT>`  |
| oprit  | `sudo systemctl stop <UNIT>`  | `sudo systemctl disable <UNIT>` |

`--now` le face pe amândouă: `sudo systemctl enable --now <UNIT>` activează unitatea la boot și o pornește, iar
`disable --now` o dezactivează și o oprește.

`enable` citește linia `WantedBy=` din `[Install]` și creează o legătură care spune „target-ul `multi-user.target` vrea
această unitate”. La fiecare boot, systemd pornește acest target și tot ce vrea el. Detaliile sunt în
[Ce face `enable`](#what-enable-does).

### Listarea unităților {/* #listing-units */}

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

- `list-units` a listat ce are systemd în memorie acum, iar `--state=running` a păstrat serviciile care rulează.
  `ACTIVE` este starea, `SUB` detaliul ei: `running`, `exited` (o sarcină care s-a încheiat cu bine), `waiting` (un
  timer).
- `list-unit-files` a listat toate fișierele de unitate, cu starea lor la boot (`STATE`); `PRESET` arată ce a vrut
  distribuția.

| `STATE`    | Ce înseamnă                                                                          |
| ---------- | ------------------------------------------------------------------------------------ |
| `enabled`  | pornește la fiecare boot (`systemctl enable`)                                        |
| `disabled` | nu pornește singur la boot                                                           |
| `static`   | nu are `[Install]`, nu o puteți activa la boot: o pornește altă unitate când are nevoie de ea |
| `alias`    | un alt nume al unei unități: `dbus.service` este `dbus-broker.service`               |
| `masked`   | interzis: nimeni nu îl poate porni (`systemctl mask`; `unmask` îl permite din nou)   |

## Comunicarea cu serviciile: D-Bus {/* #talking-to-services-d-bus */}

Un serviciu nu are nici terminal, nici fereastră, așa că celelalte programe vorbesc cu el prin **mesaje**, pe o
**magistrală** (*bus*): fiecare program se conectează o singură dată la magistrală, iar ea duce fiecare mesaj la
programul potrivit. **D-Bus** este setul de reguli al acestor mesaje, iar **magistrala sistemului** (*system bus*) este
magistrala serviciilor (pe Fedora, serviciul `dbus-broker`). Gândiți-vă la centrala telefonică a unei firme: cereți un
departament după nume, iar centrala vă face legătura.

Fiecare serviciu își ia un **nume** pe magistrală: `org.freedesktop.NetworkManager` sau, pentru systemd însuși,
`org.freedesktop.systemd1`. Așa funcționează uneltele unui serviciu: `nmcli` și fereastra _Settings_ îi trimit mesaje
lui NetworkManager, iar `systemctl` îi trimite mesaje lui systemd. Multe servicii systemd vin cu o unealtă numită
`...ctl`:

| Serviciu            | Unealta lui   |
| ------------------- | ------------- |
| `systemd` (PID 1)   | `systemctl`   |
| `systemd-logind`    | `loginctl`    |
| `systemd-hostnamed` | `hostnamectl` |
| `systemd-timedated` | `timedatectl` |
| `systemd-resolved`  | `resolvectl`  |
| `NetworkManager`    | `nmcli`       |

`busctl list` afișează numele de pe magistrala sistemului, cu procesul care deține fiecare nume:

```shell-session
[student@fedora ~]$ busctl list | grep -E '^NAME|^org\.freedesktop\.(NetworkManager|systemd1) '
NAME                             PID PROCESS         USER CONNECTION    UNIT                   SESSION DESCRIPTION
org.freedesktop.NetworkManager  1032 NetworkManager  root :1.9          NetworkManager.service -       -
org.freedesktop.systemd1           1 systemd         root :1.2          init.scope             -       -
```

- Numele `org.freedesktop.NetworkManager` aparține procesului `NetworkManager`, cu PID-ul `1032`, din unitatea
  `NetworkManager.service`; `systemctl` își trimite mesajele către `org.freedesktop.systemd1`, adică lui PID 1.

Mesajele propriu-zise, serviciile care pornesc la primul mesaj și urmărirea magistralei sunt pentru exercițiile de
acasă și pentru provocări: le găsiți în [Magistrala în detaliu](#the-bus-in-depth).

## Jurnale: `journalctl` {/* #logs-journalctl */}

Un serviciu nu are terminal, așa că ce scrie la ieșirea standard și la ieșirea de eroare standard (vezi
[laboratorul 03](/docs/labs/03#standard-input-output-and-error)) ajunge în **jurnal**: systemd adună aceste mesaje,
împreună cu cele ale lui systemd însuși și ale nucleului. Serviciul `systemd-journald` salvează fiecare linie cu **cine**
a scris-o, **momentul** și o **prioritate**, în fișiere binare din `/var/log/journal/`, iar `journalctl` le citește.
Gândiți-vă la jurnalul de bord al unei nave: fiecare eveniment, cu ora și numele celui care l-a notat.

```shell-session
[student@fedora ~]$ journalctl -u NetworkManager -n 3
Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1803] policy: set 'Wired connection 1' (enp3s0) as default for IPv4 routing and DNS
Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1842] device (enp3s0): Activation: successful, device activated.
Dec 08 08:02:13 fedora NetworkManager[1032]: <info>  [1796709733.1851] manager: startup complete
```

- Fiecare linie conține momentul, numele calculatorului, programul și PID-ul lui (`NetworkManager[1032]`), apoi
  mesajul. NetworkManager își scrie în mesaj și propria prioritate (`<info>`) și propriul moment.

| Opțiune                                 | Ce afișează                                                                    |
| --------------------------------------- | ------------------------------------------------------------------------------ |
| `-u <UNIT>`                             | doar mesajele unității date; puteți da mai multe `-u`                          |
| `-n 20`                                 | doar ultimele 20 de linii                                                      |
| `-e`                                    | sare la final, în `less`                                                       |
| `-f`                                    | urmărește: afișează liniile noi pe măsură ce apar, până la <kbd>Ctrl</kbd>+<kbd>C</kbd> |
| `-b`                                    | mesajele de la un anumit boot; `-b -1`: boot-ul anterior                  |
| `-p err`                                | doar erorile și ce e mai grav; `-p warning`: și avertismentele                 |
| `--since "1 hour ago"`, `--since 10:00` | doar mesajele de la acel moment încoace                                        |
| `--until 10:30`                         | doar mesajele de până la acel moment                                           |
| `-t <NAME>`                             | doar liniile cu un anumit nume de program, cuvântul dinaintea `[PID]`          |
| `-g <TEXT>`                             | doar liniile care conțin textul, ca `grep`                                     |

Filtrele se pot combina: `journalctl -u hello -b -f`. Prioritățile, de la cea mai gravă, sunt `emerg`, `alert`, `crit`,
`err`, `warning`, `notice`, `info` și `debug`; `journalctl` afișează erorile cu roșu. Puteți scrie și voi în jurnal, cu
`logger <TEXT>`: numele liniei este numele vostru de utilizator, `-t <NAME>` alege alt nume, iar `-p err` prioritatea.

Pe Fedora, `student` vede tot jurnalul, pentru că face parte din grupul `wheel`; un utilizator din afara acestor
grupuri își vede doar propriile linii și are nevoie de `sudo` pentru restul. Înainte de journal, jurnalele
erau fișiere text în `/var/log/`; Ubuntu încă scrie și `/var/log/syslog`.

## Propriul serviciu {/* #your-own-service */}

### Programul și fișierul de unitate {/* #the-program-and-the-unit-file */}

Un serviciu este un program obișnuit, care rulează la nesfârșit și scrie la ieșirea standard. Scriptul de mai jos
salută la fiecare 5 secunde:

```bash title="~/lab10/hello.sh"
#!/bin/bash
while true; do
    echo "${GREETING:-hello} from $(hostname)"
    sleep 5
done
```

- `${GREETING:-hello}` este valoarea variabilei `GREETING` sau `hello`, dacă variabila este goală.

Fișierul de unitate al oricărui serviciu are aceeași formă. Porniți de la șablonul de mai jos și înlocuiți fiecare
`<...>` cu o valoare; liniile care încep cu `#` sunt comentarii, pe care systemd le ignoră:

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

| Cheie                        | Ce înseamnă                                                                                                 |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `Description=`               | o descriere scurtă, afișată lângă numele unității în `systemctl status` și în jurnal;                       |
| `ExecStart=`                 | comanda; scrieți **calea completă** a programului                                                           |
| `User=`                      | utilizatorul care rulează programul; fără această cheie, `root`                                             |
| `Restart=on-failure`         | când programul cade sau eșuează, systemd îl pornește din nou (`no`: niciodată; `always`: și după o ieșire curată) |
| `WantedBy=multi-user.target` | `enable` îl va lega de `multi-user.target`, care pornește la fiecare boot                                   |

Fișierul de unitate al unui serviciu propriu se pune în directorul administratorului, `/etc/systemd/system/`, cu numele
serviciului: pentru `hello.sh` scrieți `/etc/systemd/system/hello.service`, în [exercițiul 7](#first-steps). Verificați
un fișier de unitate nou cu `systemd-analyze verify <FILE>` înainte să-l porniți: systemd **sare peste** o linie pe care
nu o poate citi (un `Restart=<WHEN>` uitat) și pornește serviciul fără ea.

Un serviciu care nu are nevoie de `root` nu ar trebui să ruleze ca `root`: altfel, un bug din el ar putea modifica tot
sistemul. Programele administratorului se pun în `/usr/local/bin/`.

:::caution

Pe Fedora, puneți un program în `/usr/local/bin/` cu `sudo cp`, nu cu `sudo mv`. **SELinux**, un paznic al sistemului
Fedora, dă fiecărui fișier o etichetă: un fișier mutat din directorul utilizatorului păstrează eticheta de acolo, iar
systemd s-ar putea să nu-l poată rula (`status=203/EXEC`, `Permission denied`). `cp` creează un fișier nou, cu eticheta
lui `/usr/local/bin/`.

:::

### Pornirea serviciului {/* #starting-it */}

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

- `cp` și `nano` au creat fișierul de unitate din șablon, cu valorile pentru `hello.sh`.
- `daemon-reload` l-a făcut pe systemd să recitească toate fișierele de unitate. Rulați această comandă de fiecare dată
  când scrieți sau modificați un fișier de unitate: systemd ține în memorie versiunea pe care a citit-o prima dată.
- `start` a pornit scriptul: procesul lui (PID `2817`) și copilul lui, `sleep 5`, apar în `CGroup`. Ce a afișat
  scriptul a ajuns în jurnal, cu numele și PID-ul lui.
- `disabled`: serviciul rulează acum, dar nu ar porni după o repornire. `enable` a creat legătura care îl pornește la
  fiecare boot.

### Când cade sau eșuează {/* #when-it-crashes-or-fails */}

systemd este părintele serviciului, așa că află **imediat** când serviciul moare și cum a murit:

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

- `kill -9` a omorât procesul principal, ca și cum programul ar fi căzut (*crash*). `Restart=on-failure` l-a pornit
  din nou, ca proces nou (PID `2950`). Un `systemctl stop` nu este un eșec: după el, systemd nu mai repornește
  serviciul.

O greșeală în fișierul de unitate face serviciul să **eșueze**. Aici `ExecStart=` indică `helo.sh`, un fișier care nu
există:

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

- Primul `restart` a folosit fișierul de unitate **vechi**, aflat încă în memorie: systemd doar a avertizat că fișierul
  s-a schimbat.
- După `daemon-reload`, al doilea `restart` nu a afișat nimic, iar codul lui de ieșire (`echo $?`) a fost `0`: systemd
  a pornit programul, care a eșuat o clipă mai târziu. Un `restart` care nu afișează nimic nu înseamnă că serviciul
  funcționează: verificați-l întotdeauna cu `systemctl status`.
- `203/EXEC` înseamnă că systemd nu a putut rula programul din `ExecStart=`. Motivul apare în jurnal, câteva linii mai
  sus: `No such file or directory`.
- `Restart=on-failure` a încercat din nou de 5 ori la rând, apoi a renunțat: `Start request repeated too quickly`. După
  ce reparați fișierul, `sudo systemctl reset-failed hello` îl face pe systemd să uite eșecurile, iar `start` merge din
  nou.

| Starea de ieșire | Cine a setat-o | Ce înseamnă                                                                                                     |
| ---------------- | -------------- | --------------------------------------------------------------------------------------------------------------- |
| `203/EXEC`       | systemd        | programul nu a rulat deloc: cale greșită, lipsește permisiunea `x` sau lipsește linia `#!`                      |
| `217/USER`       | systemd        | programul nu a rulat deloc: utilizatorul din `User=` nu există                                                  |
| `1/FAILURE`      | programul      | programul a rulat și a ieșit cu codul `1`; alt cod apare ca număr (`3`): citiți în jurnal mesajele programului  |
| `9/KILL`         | un semnal      | programul a fost omorât de un semnal (`code=killed`): `9/KILL` înseamnă `SIGKILL`                               |

## Rețeaua este un serviciu {/* #the-network-is-a-service */}

În laboratorul 09 ați văzut că plăcile calculatoarelor din laborator sunt configurate de **NetworkManager**. Acesta este
un serviciu, activat la fiecare boot, iar configurația lui stă în fișiere: `/etc/NetworkManager/NetworkManager.conf`
spune cum funcționează serviciul, iar fiecare **conexiune** (setările unei plăci, sub un nume) este un fișier. `nmcli`
și fereastra _Settings_ nu modifică ele însele plăcile: trimit mesaje serviciului, care salvează conexiunea și
configurează placa. Jurnalul lui spune ce a făcut.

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

- Un fișier de conexiune se află în `/etc/NetworkManager/system-connections/` când l-a salvat cineva, sau în
  `/run/NetworkManager/system-connections/` când NetworkManager l-a creat singur, în memorie, ca aici.
- `ipv4.method auto`: placa îi cere unui server DHCP adresa, gateway-ul și serverul DNS (laboratorul 09), așa că în
  conexiune nu apare niciunul dintre ele (`--`).

Există patru moduri de a da unei plăci setările:

|                                 | temporar: se pierde la repornire sau când serviciul schimbă setarea înapoi | permanent: salvat, folosit la fiecare boot |
| ------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------- |
| **static**: scris de mână       | `ip address add`, `ip route add`, `/etc/resolv.conf`                | `nmcli connection add` sau `modify`, cu `ipv4.method manual`  |
| **dinamic**: de la un server DHCP | `dhclient` ([laboratorul 09](/docs/labs/09#asking-for-an-address-dhclient)) | `ipv4.method auto`, valoarea implicită                |

![Cine configurează rețeaua](./images/network-config.svg)

:::danger

Nu modificați niciodată conexiunea plăcii calculatorului din laborator: niciun `nmcli connection modify`, `up` sau
`down` pe ea și nicio comandă `ip` care o schimbă. Voi și colegii voștri aveți nevoie de rețea. În acest laborator
modificați doar containerele și conexiunile `lab10` și `lab10b`, care au plăcile lor, inventate.

:::

## Configurare temporară: `ip` {/* #temporary-configuration-ip */}

`ip` modifică direct setările nucleului: nu se salvează nimic, iar un serviciu (NetworkManager sau, într-un container,
podman) le poate seta înapoi oricând. De aceea încercați comanda într-un container, care are propria rețea (vezi
[Lucrul într-un container](/docs/labs/09#working-in-a-container) în laboratorul 09). `--cap-add NET_ADMIN` îi permite
containerului să-și modifice rețeaua, iar `--dns 192.0.2.53` îi dă un server DNS care nu există:

```bash
sudo podman run -d --name pc1 --hostname pc1 --ip 10.88.0.11 --dns 192.0.2.53 --cap-add NET_ADMIN lab09 sleep infinity
```

| Comandă                                 | Ce face                                                                 |
| --------------------------------------- | ----------------------------------------------------------------------- |
| `ip -4 address flush dev <IF>`          | șterge toate adresele IPv4 ale plăcii și rutele care trec prin ele      |
| `ip address add <IP>/<MASK> dev <IF>`   | adaugă o adresă și masca ei; `ip address del` șterge una                |
| `ip link set <IF> up`                   | pornește placa; `down` o oprește                                        |
| `ip route add default via <GATEWAY>`    | setează default gateway-ul; `ip route del default` îl șterge            |
| `nameserver <IP>` în `/etc/resolv.conf` | serverul DNS pe care îl întreabă programele                             |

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

- `flush` a șters adresa lui `eth0` și, odată cu ea, toate rutele: `pc1` nu mai putea ajunge la nimeni.
- `address add` i-a dat lui `eth0` o adresă și o mască, iar nucleul a adăugat singur ruta către rețeaua locală
  (`proto kernel`). `route add default` a adăugat gateway-ul pentru toate celelalte rețele, adică pe calculatorul
  vostru.
- Serverul DNS `192.0.2.53` nu a răspuns; `10.41.1.1`, serverul DNS al calculatorului din laborator (`resolvectl dns`),
  a răspuns.
- `sudo podman restart -t 0 pc1` i-ar da înapoi lui `pc1` adresa de la podman și serverul DNS greșit: nimic din această
  configurație nu s-a salvat.

Sistemele vechi, ca și macOS, au `ifconfig` și `route` în loc de `ip`: `ifconfig eth0 10.88.0.50 netmask 255.255.0.0`,
`route add default gw 10.88.0.1`.

## Configurare permanentă: `nmcli` {/* #permanent-configuration-nmcli */}

### O conexiune proprie {/* #a-connection-of-your-own */}

O configurație permanentă este o conexiune NetworkManager. Ca s-o încercați fără să atingeți placa calculatorului din
laborator, creați o placă **dummy**: o placă virtuală, creată de nucleu și conectată la nimic. NetworkManager o
creează când activează conexiunea:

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

- `connection add` a salvat conexiunea `lab10` într-un fișier, apoi a activat-o: NetworkManager a creat placa `lab10` și
  i-a dat adresa. Adresa `fe80::` este adresa IPv6 automată (laboratorul 09).
- Fișierul poate fi citit doar de `root`: o conexiune poate conține o parolă de Wi-Fi.

| Setare           | Ce este                                     | Exemplu                       |
| ---------------- | ------------------------------------------- | ----------------------------- |
| `ipv4.method`    | `manual` (static) sau `auto` (DHCP)         | `manual`                      |
| `ipv4.addresses` | adresele și măștile lor                     | `192.168.10.50/24`            |
| `ipv4.gateway`   | default gateway-ul                          | `192.168.10.1`                |
| `ipv4.dns`       | serverele DNS                               | `1.1.1.1`                     |
| `ipv4.routes`    | rute către alte rețele, printr-un gateway   | `"10.10.0.0/16 192.168.10.1"` |

### Modificarea unei conexiuni {/* #changing-a-connection */}

| Comandă                                                 | Ce face                                                        |
| ------------------------------------------------------- | -------------------------------------------------------------- |
| `nmcli connection show`                                 | listează conexiunile; `show <NAME>` afișează toate setările unei conexiuni |
| `sudo nmcli connection modify <NAME> <SETTING> <VALUE>` | schimbă o setare **în fișier**; `+<SETTING>` adaugă la o listă |
| `sudo nmcli connection up <NAME>`                       | **aplică** acum conexiunea pe placa ei                         |
| `sudo nmcli connection down <NAME>`                     | oprește conexiunea                                             |
| `sudo nmcli connection delete <NAME>`                   | șterge conexiunea și fișierul ei                               |
| `sudo nmcli connection reload`                          | recitește fișierele, după ce le-ați modificat de mână          |

`modify` doar salvează: placa primește setările noi la următorul `up` (sau la următorul boot). `up` configurează placa
exact cum spune conexiunea, așa că șterge și adresele adăugate cu `ip`. Pe o placă reală, configurația statică de la
curs arată așa (**nu** o rulați în laborator):

```bash
sudo nmcli connection modify "Wired connection 1" ipv4.method manual ipv4.addresses 192.168.1.50/24 \
    ipv4.gateway 192.168.1.1 ipv4.dns 1.1.1.1
sudo nmcli connection up "Wired connection 1"
```

### Un fișier de conexiune {/* #a-connection-file */}

Fișierul se poate scrie și de mână, în `/etc/NetworkManager/system-connections/`, cu un nume care se termină în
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

Apoi rulați `sudo chmod 600` pe fișier, `sudo nmcli connection reload` și `sudo nmcli connection up lab10b`.
NetworkManager ignoră un fișier de conexiune pe care îl pot citi și alți utilizatori; motivul apare în jurnalul lui.
`man nm-settings-keyfile` listează cheile (`gateway=`, `dns=`, `route1=`).

### Ubuntu Server: netplan {/* #ubuntu-server-netplan */}

Ubuntu Server nu are NetworkManager: plăcile sunt configurate de serviciul `systemd-networkd`, pe baza unui fișier YAML
pe care îl scrieți în `/etc/netplan/`. `sudo netplan apply` îl transformă în fișierele lui `systemd-networkd` și îi cere
serviciului să le citească. Și Ubuntu Desktop folosește netplan, iar `nmcli` își salvează conexiunile acolo.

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

- Pentru DHCP, placa are nevoie doar de `dhcp4: true`. `sudo netplan try` aplică fișierul și revine la setările vechi
  după 120 de secunde, dacă nu confirmați: util când configurați un calculator de la distanță.

## D-Bus, drop-in-uri și dependențe {/* #d-bus-drop-ins-and-dependencies */}

:::note

**Mai în profunzime**

Nu aveți nevoie de această secțiune pentru exercițiile din laborator, 🧪 Primii pași. Citiți-o acasă: o folosesc
exercițiile 🏠 Mai departe și 📝 Provocările.

:::

### Magistrala în detaliu {/* #the-bus-in-depth */}

Un mesaj pe magistrală este un **apel** (*call*) sau un **semnal** (*signal*):

| Mesaj     | Ce face                                                                              | Exemplu                                           |
| --------- | ------------------------------------------------------------------------------------ | ------------------------------------------------- |
| un apel   | îi cere unui **singur** serviciu să facă ceva și primește întotdeauna un răspuns: un rezultat sau o eroare | `nmcli` îi cere lui NetworkManager lista dispozitivelor |
| un semnal | anunță o noutate **tuturor** programelor care ascultă; nu răspunde nimeni            | NetworkManager anunță că s-a conectat o placă     |

Un apel indică serviciul (`org.freedesktop.NetworkManager`), un **obiect** al lui (serviciul însuși, o placă, o
conexiune: `/org/freedesktop/NetworkManager`), o **interfață** (un grup de metode) și o **metodă** (acțiunea, ca o
funcție a altui program), cu valorile ei. Fiecare valoare are un tip: `u` un număr, `s` un text, `b` adevărat sau fals.
`ExecReload=` al lui NetworkManager este un astfel de apel, trimis cu `busctl`, iar `systemctl reload NetworkManager`
îl rulează:

```ini
ExecReload=/usr/bin/busctl call org.freedesktop.NetworkManager /org/freedesktop/NetworkManager org.freedesktop.NetworkManager Reload u 0
```

Există două feluri de magistrale: **magistrala sistemului**, a serviciilor, și câte o **magistrală de sesiune**
(*session bus*) pentru fiecare utilizator autentificat, pentru programele din sesiunea lui (`busctl --user`). Un nume
poate fi `(activatable)`: nu are încă un proces, iar primul apel către el îl face pe systemd să pornească serviciul,
care se oprește din nou când nu mai are nevoie nimeni de el:

```shell-session
[student@fedora ~]$ busctl list | grep -E '^org\.freedesktop\.hostname1 '
org.freedesktop.hostname1          - -               -    (activatable) -                      -       -
[student@fedora ~]$ hostnamectl > /dev/null
[student@fedora ~]$ busctl list | grep -E '^org\.freedesktop\.hostname1 '
org.freedesktop.hostname1       4517 systemd-hostnam root :1.412        systemd-hostnamed.service -       -
```

Tot de aceea fișierul de unitate al lui NetworkManager are `Type=dbus` și `BusName=org.freedesktop.NetworkManager`:
systemd consideră serviciul pornit când numele lui apare pe magistrală. `Type=` îi spune lui systemd când este gata un
serviciu: implicit, cu `simple`, imediat ce a pornit programul; cu `oneshot`, când programul s-a încheiat; cu `dbus`,
când apare numele lui; cu `notify`, când o spune programul.

`sudo busctl monitor <NAME>` afișează, pe măsură ce trec, toate mesajele care pleacă de la un nume sau ajung la el,
până la <kbd>Ctrl</kbd>+<kbd>C</kbd>. Aici, `nmcli device status` rulează în alt terminal:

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

- `nmcli` (`:1.415`) a apelat metoda `GetManagedObjects` a lui NetworkManager (`:1.9`, conexiunea din `busctl list`);
  mesajul `method_return` cu `ReplyCookie=10` este răspunsul la apelul cu `Cookie=10`. Un semnal apare ca
  `Type=signal`.

| Comandă                                                             | Ce face                                                              |
| ------------------------------------------------------------------- | -------------------------------------------------------------------- |
| `busctl list`, `busctl --user list`                                 | numele de pe magistrala sistemului, respectiv de pe magistrala sesiunii voastre |
| `sudo busctl monitor <NAME>`                                        | toate mesajele către și de la un nume, până la <kbd>Ctrl</kbd>+<kbd>C</kbd> |
| `busctl tree <NAME>`                                                | obiectele unui serviciu                                              |
| `busctl call <NAME> <OBJECT> <INTERFACE> <METHOD> <TYPES> <VALUES>` | trimite un apel și afișează răspunsul                                |

### Configurarea unui serviciu {/* #configuring-a-service */}

Un serviciu are două feluri de setări:

| Ce                                                       | Unde                                                                            | După o modificare                                  |
| -------------------------------------------------------- | ------------------------------------------------------------------------------- | -------------------------------------------------- |
| **cum** îl rulează systemd: comanda, utilizatorul, repornirile | fișierul lui de unitate, modificat cu un drop-in                          | `sudo systemctl daemon-reload`, apoi `restart`     |
| **ce** face programul: porturi, directoare, conexiuni    | fișierele programului, în `/etc`: `/etc/ssh/sshd_config`, `/etc/chrony.conf`    | `sudo systemctl reload` sau, dacă nu se poate, `restart` |

Setările fiecărui program sunt diferite: le descrie manualul lui (`man sshd_config`, `man chrony.conf`).

### Modificarea unei unități: drop-in-uri {/* #changing-a-unit-drop-ins */}

Nu modificați niciodată un fișier de unitate din `/usr/lib/systemd/system/`: următoarea actualizare a pachetului îl
înlocuiește. Scrieți doar modificările, într-un **drop-in**: un fișier `.conf` dintr-un director care poartă numele
unității urmat de `.d`, în `/etc/systemd/system/`. systemd citește fișierul de unitate, apoi drop-in-urile lui.
Gândiți-vă la un post-it lipit pe o pagină dintr-o carte tipărită: pagina rămâne cum era, iar bilețelul spune ce s-a
schimbat.

![Un fișier de unitate și drop-in-urile lui](./images/drop-in.svg)

`sudo systemctl edit <UNIT>` creează directorul și fișierul `override.conf`, deschide un editor (`nano`) și rulează
`daemon-reload` când salvați. Scrieți liniile voastre între cele două comentarii din capul fișierului:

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

- `Environment=` a setat variabila `GREETING` pentru program, așa că scriptul a spus `salut`.
- `systemctl cat` a afișat toate fișierele unității, în ordinea în care le citește systemd. Drop-in-ul
  `10-timeout-abort.conf` vine de la Fedora, pentru toate serviciile: ignorați-l.
- `sudo systemctl revert hello` vă șterge drop-in-urile: unitatea redevine cum scrie în fișierul ei.

:::tip

`systemctl edit` folosește editorul din variabila `SYSTEMD_EDITOR`: `sudo SYSTEMD_EDITOR=nvim systemctl edit hello`
(vezi [Editorul implicit](/docs/labs/06#the-default-editor-editor) în laboratorul 06).

:::

### Înlocuire sau adăugare {/* #replace-or-add */}

Unele chei au o **singură** valoare, altele o **listă**. Un drop-in le înlocuiește pe primele și adaugă la celelalte:

| Tipul cheii       | Exemple                                          | O linie într-un drop-in                                                      |
| ----------------- | ------------------------------------------------ | ---------------------------------------------------------------------------- |
| o singură valoare | `User=`, `Restart=`, `Type=`                     | **înlocuiește** valoarea veche                                               |
| o listă           | `ExecStart=`, `Environment=`, `Wants=`, `After=` | se **adaugă** la listă; o linie fără valoare, ca `ExecStart=`, **golește** lista |

Un serviciu are o singură comandă, așa că un drop-in care o schimbă întâi golește lista, apoi scrie comanda nouă:

```ini title="/etc/systemd/system/NetworkManager.service.d/override.conf"
[Service]
ExecStart=
ExecStart=/usr/sbin/NetworkManager --no-daemon --log-level=DEBUG
```

Fără linia goală, unitatea are două comenzi, iar systemd o refuză: `systemctl restart` afișează
`Unit NetworkManager.service has a bad unit file setting`, iar jurnalul explică:
`Service has more than one ExecStart= setting`. Procesul vechi continuă să ruleze.

### Ciclul de editare {/* #the-edit-cycle */}

Orice modificare a unui serviciu urmează aceiași pași:

1. **editare**: un drop-in cu `sudo systemctl edit <UNIT>` sau fișierul programului din `/etc`;
2. **reîncărcare**: `systemctl edit` a rulat deja `daemon-reload`; pentru un fișier al programului, `sudo systemctl reload <UNIT>`;
3. **repornire**: `sudo systemctl restart <UNIT>`, dacă modificarea privește felul în care rulează serviciul sau dacă serviciul nu știe să facă `reload`;
4. **verificare**: `systemctl status <UNIT>` pentru stare, `journalctl -u <UNIT> -e` pentru motiv. Nu e bine? Editați din nou.

### Target-uri {/* #targets */}

Un **target** este o unitate fără program: un grup de unități și o etapă a boot-ului. La boot, systemd se îndreaptă
**către** un singur target, `default.target`, și pornește tot ce vrea acesta, apoi tot ce vor la rândul lor acele
unități, ca un arbore:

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

| Target              | Ce este gata când se ajunge la el                     |
| ------------------- | ----------------------------------------------------- |
| `sysinit.target`    | elementele de bază: jurnalul, dispozitivele, discurile locale |
| `basic.target`      | socket-urile și timerele: serviciile pot porni        |
| `multi-user.target` | toate serviciile și autentificarea într-o consolă text |
| `graphical.target`  | autentificarea grafică, peste `multi-user.target`     |

`systemctl list-dependencies --reverse <UNIT>` merge în sens invers: arată unitățile care o vor pe cea dată.

### Ce și când: `Wants=` și `After=` {/* #what-and-when-wants-and-after */}

O dependență spune **ce** trebuie să mai pornească sau **când** pornește o unitate. Cele două sunt independente:
`Wants=` singur pornește ambele unități în același timp, iar `After=` singur nu schimbă nimic dacă cealaltă unitate nu
este pornită. De aceea o unitate le are de obicei pe amândouă: `Wants=db.service` și `After=db.service`.

| Cheie         | În unitatea A, înseamnă                                                                    |
| ------------- | ------------------------------------------------------------------------------------------ |
| `Wants=B`     | pornirea lui A îl pornește și pe B; dacă B eșuează, A pornește oricum                      |
| `Requires=B`  | pornirea lui A îl pornește și pe B; dacă B eșuează, A nu pornește (cu `After=B`); oprirea lui B îl oprește pe A |
| `BindsTo=B`   | ca `Requires=`, iar A se oprește oricând se oprește B, din orice motiv (un stick USB scos) |
| `Conflicts=B` | pornirea lui A îl oprește pe B, și invers                                                  |
| `After=B`     | dacă pornesc amândouă, A așteaptă până când B este gata                                    |
| `Before=B`    | dacă pornesc amândouă, B așteaptă până când A este gata                                    |

Când aveți dubii, folosiți `Wants=`: orice i s-ar întâmpla lui B, A nu se oprește. Un serviciu `Type=oneshot` (o
sarcină care se termină, cum ar fi un backup) este gata când programul lui se încheie; un serviciu obișnuit, imediat ce
a pornit. În plus, orice serviciu așteaptă `basic.target`, fără să o scrie: o arată
`systemctl show -p After <UNIT>`.

### Ce face `enable` {/* #what-enable-does */}

`WantedBy=multi-user.target`, din `[Install]`, nu este o dependență a unității, ci o sugestie pentru `enable`. `enable`
o transformă într-o legătură în directorul `multi-user.target.wants/`, iar fiecare legătură de acolo înseamnă încă un
`Wants=` al target-ului:

```shell-session
[student@fedora ~]$ ls -l /etc/systemd/system/multi-user.target.wants/
...
lrwxrwxrwx. 1 root root 39 Oct 20 14:02 chronyd.service -> /usr/lib/systemd/system/chronyd.service
lrwxrwxrwx. 1 root root 33 Dec  8 10:15 hello.service -> /etc/systemd/system/hello.service
lrwxrwxrwx. 1 root root 46 Oct 20 14:02 NetworkManager.service -> /usr/lib/systemd/system/NetworkManager.service
...
```

- `disable` șterge legătura; fișierul de unitate nu se schimbă niciodată. O unitate fără `[Install]` este `static`:
  `enable` nu poate crea o legătură pentru ea și afișează `The unit files have no installation config`.
- `Also=` din `[Install]` activează la boot încă o unitate, în același timp: `enable NetworkManager` activează și
  `NetworkManager-wait-online.service`.

### Durata boot-ului: `systemd-analyze` {/* #the-time-of-the-boot-systemd-analyze */}

Pentru că știe cine pe cine așteaptă, systemd pornește în paralel tot ce se poate porni și cronometrează fiecare unitate:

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

- `blame` sortează unitățile după cât le-a luat să pornească; `critical-chain` arată lanțul de unități pe care l-a
  așteptat target-ul implicit (`@` este momentul în care unitatea a fost gata, `+` cât a durat). Timpii voștri vor fi
  diferiți.

## Depanare {/* #troubleshooting */}

| Problemă                                                                                   | Soluție                                                                                                                                                   |
| ------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `systemctl` sau `journalctl` așteaptă, cu `:` sau `lines 1-20` jos pe ecran                | Rezultatul este în `less`: <kbd>q</kbd> iese; `--no-pager` afișează tot                                                                                   |
| `Interactive authentication required` sau `AUTHENTICATING FOR org.freedesktop.systemd1...` | O comandă care schimbă sistemul are nevoie de `sudo`: `sudo systemctl start <UNIT>`                                                                       |
| `systemctl start` nu a afișat nimic, dar serviciul nu funcționează                         | `start` și `restart` doar pornesc programul: `systemctl status <UNIT>` și `journalctl -u <UNIT> -e` spun ce s-a întâmplat după aceea                      |
| O setare din fișierul de unitate nu are niciun efect                                       | systemd a sărit peste o linie pe care nu a putut-o citi: `systemd-analyze verify <FILE>` vă spune care                                                    |
| `Unit hello.service could not be found.`                                                   | Numele este greșit, fișierul nu se află în `/etc/systemd/system/` sau numele lui nu se termină în `.service`                                               |
| `journalctl` afișează `You are currently not seeing messages from other users and the system` | Utilizatorul vostru nu face parte din `wheel`, `adm` sau `systemd-journal`: folosiți `sudo journalctl`                                                 |
| `Warning: The unit file ... changed on disk`                                               | systemd folosește încă versiunea veche: `sudo systemctl daemon-reload`, apoi `restart`                                                                    |
| `status=203/EXEC`                                                                          | Programul din `ExecStart=` nu poate rula: verificați calea, permisiunea `x`, linia `#!`; pe Fedora, pentru un fișier mutat cu `mv`: `sudo restorecon -v <FILE>` |
| `status=217/USER`                                                                          | Utilizatorul din `User=` nu există: `getent passwd <USER>`                                                                                                |
| `Start request repeated too quickly`                                                       | Serviciul a eșuat de 5 ori în 10 secunde: reparați-l, apoi rulați `sudo systemctl reset-failed <UNIT>` și porniți-l din nou                                |
| `Unit ... has a bad unit file setting`                                                     | `journalctl -u <UNIT> -e` spune care linie: `Unknown key name` sau `more than one ExecStart=` (lipsește linia `ExecStart=` goală)                         |
| `The unit files have no installation config`                                               | Unitatea nu are secțiunea `[Install]`: adăugați `WantedBy=multi-user.target` sau porniți-o din altă unitate                                               |
| `Failed to start ...: Unit ... is masked.`                                                 | Cineva a interzis unitatea: `sudo systemctl unmask <UNIT>`                                                                                                |
| Scriptul nu scrie nimic în jurnal sau liniile lui apar cu întârziere                       | Programul își ține ieșirea într-un buffer când aceasta nu este un terminal (Python): `Environment=PYTHONUNBUFFERED=1`                                     |
| `RTNETLINK answers: Operation not permitted`, într-un container                            | Containerul nu are voie să-și modifice rețeaua: porniți-l din nou cu `--cap-add NET_ADMIN`                                                                |
| `RTNETLINK answers: File exists`                                                           | Adresa sau ruta există deja: `ip address`, `ip route`; `ip route replace` modifică o rută                                                                 |
| `ping: connect: Network is unreachable`                                                    | Placa nu are adresă sau nu există o rută către acea rețea (lipsește `default via`)                                                                        |
| `nmcli connection reload` nu vă listează fișierul de conexiune                             | Fișierul trebuie să fie al lui `root`, cu permisiunile `600`, și să se termine în `.nmconnection`; `journalctl -u NetworkManager -e` spune de ce          |
| `Error: Connection activation failed`                                                      | `journalctl -u NetworkManager -e` dă motivul; `nmcli connection show <NAME>` arată setările                                                               |

## Exerciții {/* #exercises */}

- 🧪 [Primii pași](#first-steps) (exercițiile 1 - 12): câte o idee pe rând, în ordinea laboratorului, de făcut în
  laborator;
- 🏠 [Mai departe](#going-further) (exercițiile 13 - 35): exerciții mai lungi, de făcut acasă; multe dintre ele folosesc
  **magistrala**, **drop-in-urile** și **dependențele** unităților, explicate în
  [D-Bus, drop-in-uri și dependențe](#d-bus-drop-ins-and-dependencies);
- 📝 [Provocări](#challenges) (exercițiile 36 - 44): cele mai grele, asemănătoare cu cele de la examen.

:::danger

Folosiți `sudo systemctl` doar pe serviciile create de voi: nu opriți, nu dezactivați și nu mascați niciodată serviciile
sistemului (singurele excepții sunt `restart NetworkManager`, în exercițiul 12 și în provocarea 43, și
`reload NetworkManager`, în exercițiul 15). Modificați rețeaua doar în containere și în conexiunile `lab10`, `lab10b` și
`exam`, niciodată pe placa calculatorului vostru.

:::

### 🧪 Primii pași {/* #first-steps */}

Faceți aceste exerciții în ordine, în timpul laboratorului. Fiecare începe cu ce trebuie să obțineți și încearcă **o
singură** idee din laborator: dacă vă blocați, citiți secțiunea indicată sub obiectiv. Rulați comenzile în `~/lab10`,
dacă exercițiul nu spune altfel.

1. **Terenul de exersare**: Creați fișierele pe care le folosesc celelalte exerciții, în `~/lab10`, și verificați că
    imaginea containerelor este pregătită. <small>→ [Fedora și Ubuntu](#fedora-and-ubuntu)</small>

    1. rulați aceste comenzi (copiați-le din browser cu <kbd>Ctrl</kbd>+<kbd>C</kbd> și lipiți-le în terminal cu
       <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>):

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

    2. listați fișierele din `~/lab10`, cu permisiunile lor, și imaginile din `sudo podman`.

    <details className="reveal">
    <summary>Verificare</summary>

    2. `ls -l`: `hello.sh` (`-rwxr-xr-x`) și `unit.template` (`-rw-r--r--`); `sudo podman images`: `localhost/lab09`
       (`latest`).

    </details>

**Servicii**

2. **Primul proces**: Găsiți programul care rulează ca PID 1 și arătați că serviciile sunt copiii lui, fără terminal.
    <small>→ [Primul proces](#the-first-process-init) · [Servicii](#services)</small>

    1. afișați numele procesului cu PID-ul `1` și fișierul real din spatele lui `/sbin/init`;
    2. listați copiii lui PID 1, cu terminalul lor;
    3. afișați părintele și terminalul lui `NetworkManager`, apoi pe cele ale shell-ului vostru.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man ps`: căutați `--ppid`, `-C` și `-o`; `man readlink`: căutați `-f`; `$$` este PID-ul shell-ului vostru
    (laboratorul 04).

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `ps -p 1 -o comm=`: `systemd`; `readlink -f /sbin/init`: `/usr/lib/systemd/systemd`.
    2. `ps --ppid 1 -o pid,tty,comm`: câteva zeci de procese, aproape toate cu `?` în coloana `TT`; `login` sau
       `agetty` au o consolă (`tty2`), pentru că acolo așteaptă să se autentifice un utilizator.
    3. `ps -C NetworkManager -o ppid,tty`: `1 ?`; `ps -p $$ -o ppid,tty`: PID-ul emulatorului de terminal și
       `pts/0` (sau alt număr).

    **De ce:** un program pornit de voi este copilul shell-ului și rulează în terminalul vostru; un serviciu este
    copilul lui PID 1 și nu are terminal.

    </details>

3. **Un serviciu de aproape**: Aflați totul despre NetworkManager: dacă rulează, de când, dacă pornește la boot, ce
    fișier îl descrie și ce comandă rulează. <small>→ [Fișiere de unitate](#unit-files) ·
    [Starea unui serviciu](#the-state-of-a-service-systemctl-status)</small>

    1. afișați starea lui NetworkManager; notați fișierul de unitate, dacă pornește la boot, de când rulează și PID-ul
       principal;
    2. afișați fișierul de unitate pe care îl folosește systemd și găsiți comanda pe care o rulează;
    3. cu câte o singură comandă, întrebați doar dacă NetworkManager rulează și dacă `sshd` pornește la boot.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `systemctl status NetworkManager`: `/usr/lib/systemd/system/NetworkManager.service`, `enabled`,
       `active (running) since` momentul în care a pornit calculatorul și același `Main PID` ca procesul
       `NetworkManager` din exercițiul 2.
    2. `systemctl cat NetworkManager`: `ExecStart=/usr/sbin/NetworkManager --no-daemon`.
    3. `systemctl is-active NetworkManager`: `active`; `systemctl is-enabled sshd`: `disabled` pe un Fedora proaspăt
       instalat sau `enabled` dacă administratorii l-au activat (Ubuntu: serviciul se numește `ssh` și adesea nu este
       instalat: `Failed to get unit file state for ssh.service: No such file or directory`).

    </details>

4. **Ce rulează aici**: Aflați ce servicii rulează acum pe calculatorul vostru și care pornesc la boot.
    <small>→ [Listarea unităților](#listing-units)</small>

    1. listați serviciile care rulează acum și numărați-le;
    2. în lista fișierelor de unitate ale serviciilor, găsiți unul `enabled`, unul `disabled` și unul `static`;
    3. aflați, din fișierul lui de unitate, de ce `systemd-journald` este `static`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man systemctl`: căutați `list-units`, `--state` și `--no-legend`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `systemctl list-units --type=service --state=running`: numărul apare pe ultima linie (`25 loaded units listed.`
       sau alt număr); `--no-legend ... | wc -l` afișează doar numărul.
    2. `systemctl list-unit-files --type=service`: de exemplu `chronyd.service enabled`, `sshd.service disabled`,
       `systemd-journald.service static`.
    3. `systemctl cat systemd-journald`: fișierul are `[Unit]` și `[Service]`, dar nu are secțiunea `[Install]`.

    **De ce:** o unitate `static` nu are `[Install]`: systemd o pornește când are nevoie de ea o altă unitate, niciodată
    prin `enable`.

    </details>

5. **Cine e pe magistrală**: Găsiți numele lui NetworkManager și al lui systemd pe magistrala sistemului și procesele
    care le dețin. <small>→ [Comunicarea cu serviciile](#talking-to-services-d-bus)</small>

    1. listați numele de pe magistrala sistemului și păstrați doar liniile lui `org.freedesktop.NetworkManager` și
       `org.freedesktop.systemd1`;
    2. ce proces deține fiecare nume? Comparați PID-ul lui NetworkManager cu `Main PID` din exercițiul 3.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man busctl`: căutați `list`; `grep` păstrează liniile (laboratorul 03).

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `busctl list | grep -E '^org\.freedesktop\.(NetworkManager|systemd1) '`: două linii.
    2. `NetworkManager`, cu același PID ca `Main PID`, și `systemd`, cu PID-ul `1`.

    **De ce:** `nmcli` și `systemctl` își trimit mesajele către aceste nume, iar magistrala găsește procesul.

    </details>

**Jurnale**

6. **Citirea jurnalului**: Găsiți ultimele mesaje ale lui NetworkManager și erorile din boot-ul curent, apoi urmăriți
    cum apar linii noi. <small>→ [Jurnale](#logs-journalctl)</small>

    1. afișați ultimele 5 linii din jurnalul lui NetworkManager, fără `less`;
    2. afișați erorile (și ce e mai grav) din tot sistemul, din boot-ul curent; câte linii sunt?
    3. într-un al doilea terminal, urmăriți tot jurnalul; în primul, scrieți un mesaj în jurnal, apoi rulați
       `sudo true`; ce linii apar?
    4. afișați doar liniile lui `sudo` din ultimele 10 minute.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man journalctl`: căutați `--no-pager`, `--priority`, `--follow`, `--identifier` și `--since`; `man logger`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `journalctl -u NetworkManager -n 5 --no-pager`: 5 linii `NetworkManager[<PID>]`, cu PID-ul principal din
       exercițiul 3.
    2. `journalctl -b -p err --no-pager | wc -l`: orice număr este corect, adesea câteva zeci de linii de la nucleu (un
       firmware, un driver); `-- No entries --` dacă nu există niciuna.
    3. `journalctl -f`; `logger "hi from the lab"` adaugă `fedora student[<PID>]: hi from the lab`; `sudo true` adaugă 3
       linii `sudo[<PID>]`: comanda (`student : TTY=pts/1 ; ... ; COMMAND=/usr/bin/true`),
       `session opened for user root` și `session closed for user root`.
    4. `journalctl -t sudo --since "10 min ago"`: aceleași 3 linii și cele ale comenzilor `sudo` rulate înainte.

    </details>

**Propriul serviciu**

7. **Primul vostru serviciu**: Scrieți fișierul de unitate pentru `hello.sh` și rulați-l ca serviciu, în background, ca
    `student`. <small>→ [Programul și fișierul de unitate](#the-program-and-the-unit-file) ·
    [Pornirea serviciului](#starting-it)</small>

    1. copiați `hello.sh` în directorul programelor administratorului;
    2. pornind de la `unit.template`, scrieți fișierul de unitate al serviciului `hello`, în directorul fișierelor
       voastre de unitate: descrierea este `Say hello every 5 seconds`, rulează `hello.sh` ca `student`, systemd îl
       pornește din nou când eșuează, iar `enable` îl poate face să pornească la fiecare boot; apoi lăsați-l pe systemd
       să verifice fișierul;
    3. faceți-l pe systemd să citească fișierele de unitate, apoi porniți `hello`;
    4. verificați că rulează, apoi afișați utilizatorul, părintele și terminalul procesului lui principal;
    5. urmăriți-i jurnalul timp de 15 secunde.

    <details className="reveal">
    <summary>Indiciu</summary>

    Copiați șablonul la locul lui cu `sudo cp`, apoi editați-l cu `sudo nano` (laboratorul 06); tabelul din
    [Programul și fișierul de unitate](#the-program-and-the-unit-file) are câte o valoare pentru fiecare `<...>`;
    `man systemd-analyze`: căutați `verify`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo cp hello.sh /usr/local/bin/` (pe Fedora, `cp`, nu `mv`).
    2. `systemd-analyze verify /etc/systemd/system/hello.service` nu afișează nicio linie despre `hello.service`, iar
       `grep '<' /etc/systemd/system/hello.service` nu afișează nimic (nu a rămas niciun loc necompletat);
       `systemctl cat hello` afișează aceste linii (comentariile din șablon pot rămâne):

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

    3. `sudo systemctl daemon-reload`, apoi `sudo systemctl start hello`: nu afișează nimic. O greșeală în fișier se vede
       la pasul următor: `systemctl status hello` și `journalctl -u hello -e` spun care linie este greșită.
    4. `systemctl status hello`: `active (running)`, `disabled; preset: disabled` (Ubuntu: `preset: enabled`);
       `ps -o user,ppid,tty -p <MAIN PID>`: `student 1 ?`.
    5. `journalctl -u hello -f`: câte o linie `hello from fedora` la fiecare 5 secunde; <kbd>Ctrl</kbd>+<kbd>C</kbd>
       oprește `journalctl`, nu serviciul.

    </details>

8. **La fiecare boot**: Faceți ca `hello` să pornească la fiecare boot, apoi observați că „rulează acum” și „pornește la
    boot” sunt două lucruri diferite. <small>→ [Acum sau la fiecare boot](#now-or-at-every-boot-enable)</small>

    1. faceți ca `hello` să pornească la fiecare boot, fără să-l opriți; ce fișier a creat `systemctl`?
    2. opriți `hello`; va porni la următorul boot?
    3. porniți-l din nou și verificați ambele stări, cu câte o comandă.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo systemctl enable hello`: `Created symlink`, în
       `/etc/systemd/system/multi-user.target.wants/hello.service`, către `/etc/systemd/system/hello.service`.
    2. `sudo systemctl stop hello`: `systemctl is-active hello` afișează `inactive`, iar `systemctl is-enabled hello`
       afișează `enabled`: da, va porni.
    3. `sudo systemctl start hello`: `active` și `enabled`.

    </details>

9. **Cădere și eșec**: Vedeți ce face systemd când `hello` cade, când îl opriți voi și când fișierul lui de unitate este
    greșit. <small>→ [Când cade sau eșuează](#when-it-crashes-or-fails)</small>

    1. omorâți procesul principal al lui `hello` cu `SIGKILL`; ce a făcut systemd? Comparați PID-ul principal de
       dinainte cu cel de după;
    2. opriți `hello`; l-a pornit systemd din nou?
    3. în `/etc/systemd/system/hello.service`, scrieți `helo.sh` în loc de `hello.sh`; reporniți `hello` **fără**
       `daemon-reload`, apoi cu el; afișați codul de ieșire al ultimului `restart`, apoi starea serviciului și starea
       lui de ieșire;
    4. reparați fișierul de unitate, faceți-l pe systemd să uite eșecurile și porniți din nou `hello`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `systemctl show -p MainPID hello`; `sudo nano` editează fișierul de unitate (laboratorul 06).

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo kill -9 <MAIN PID>`; `journalctl -u hello -n 6`: `code=killed, status=9/KILL`,
       `Scheduled restart job, restart counter is at 1`, apoi `hello from fedora` cu un PID **nou**.
    2. `sudo systemctl stop hello`: `inactive (dead)`; în jurnal apare `Stopped hello.service` și nicio repornire.
    3. Fără `daemon-reload`: `Warning: The unit file ... changed on disk`, iar `hello` rulează cu fișierul vechi
       (`active`). Cu el: `echo $?` afișează `0`, dar serviciul este `failed (Result: exit-code)`, cu
       `status=203/EXEC` și `Start request repeated too quickly`.
    4. `sudo nano /etc/systemd/system/hello.service`, `sudo systemctl daemon-reload`,
       `sudo systemctl reset-failed hello`, `sudo systemctl start hello`: `active (running)`.

    **De ce:** systemd repornește un serviciu care a murit singur, niciodată unul pe care l-ați oprit voi; un `restart`
    care nu afișează nimic spune doar că programul a fost pornit, nu că funcționează.

    </details>

**Rețeaua**

10. **Rețeaua este un serviciu**: Găsiți serviciul care vă configurează placa, conexiunile lui și fișierele lor, apoi
    aflați ce a făcut serviciul la boot. <small>→ [Rețeaua este un serviciu](#the-network-is-a-service)</small>

    1. listați conexiunile lui NetworkManager, cu placa și fișierul fiecăreia;
    2. aflați cum își primește adresa conexiunea plăcii voastre;
    3. afișați liniile din jurnalul lui NetworkManager care vă pomenesc placa, din boot-ul curent.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man nmcli`: căutați `connection show` și `--fields`; `man journalctl`: căutați `--grep`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `nmcli -f NAME,DEVICE,FILENAME connection show`: `Wired connection 1` (sau numele plăcii, `enp3s0`), cu un fișier
       în `/run/NetworkManager/system-connections/` sau în `/etc/NetworkManager/system-connections/`, și `lo`.
    2. `nmcli -f ipv4.method connection show "Wired connection 1"`: `auto`, de la DHCP.
    3. `journalctl -u NetworkManager -b -g enp3s0`: pașii activării, o linie
       `dhcp4 (enp3s0): state changed new lease, address=10.41.1.27` și `Activation: successful`.

    </details>

11. **De mână, deocamdată**: În containerul `pc1`, ștergeți configurația rețelei și refaceți-o de mână: adresa
    `10.88.0.50/16`, gateway-ul și un server DNS care funcționează. <small>→
    [Configurare temporară](#temporary-configuration-ip) ·
    [Lucrul într-un container](/docs/labs/09#working-in-a-container)</small>

    ```bash
    sudo podman rm -f -t 0 pc1 &> /dev/null
    sudo podman run -d --name pc1 --hostname pc1 --ip 10.88.0.11 --dns 192.0.2.53 --cap-add NET_ADMIN lab09 sleep infinity
    ```

    1. deschideți un shell în `pc1` și ștergeți adresa IPv4 a lui `eth0`; ce spun `ip route` și un ping către
       `10.88.0.1`?
    2. dați-i lui `eth0` adresa `10.88.0.50/16`; dați ping către `10.88.0.1`, apoi către `8.8.8.8`;
    3. setați default gateway-ul, `10.88.0.1`; dați din nou ping către `8.8.8.8`, apoi întrebați DNS-ul de `upb.ro`;
    4. faceți DNS-ul să funcționeze, cu serverul DNS al calculatorului vostru;
    5. de pe calculatorul vostru, reporniți `pc1` (`sudo podman restart -t 0 pc1`); care dintre setările voastre au rămas?

    <details className="reveal">
    <summary>Indiciu</summary>

    `man ip-address`: căutați `flush`; `man ip-route`; `resolvectl dns` pe calculatorul vostru (laboratorul 09);
    `man resolv.conf`: căutați `nameserver`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `ip -4 address flush dev eth0`: `ip route` nu afișează nimic; `ping: connect: Network is unreachable`.
    2. `ip address add 10.88.0.50/16 dev eth0`: `10.88.0.1` răspunde; `8.8.8.8`: `Network is unreachable`.
    3. `ip route add default via 10.88.0.1`: `8.8.8.8` răspunde; `host upb.ro`: `no servers could be reached`.
    4. `echo 'nameserver 10.41.1.1' > /etc/resolv.conf` (serverul vostru DNS): `upb.ro has address 141.85.220.33`.
    5. `ip -br address`: din nou `10.88.0.11/16`, iar `/etc/resolv.conf` are din nou `192.0.2.53`: nu a rămas nimic.

    **De ce:** `ip` modifică doar nucleul, și doar acum; nu se salvează nimic, iar podman reface rețeaua lui `pc1` la
    fiecare pornire.

    </details>

12. **O conexiune permanentă**: Dați plăcii dummy `lab10` o adresă statică pe care NetworkManager o salvează și vedeți
    când primește placa modificările. <small>→ [O conexiune proprie](#a-connection-of-your-own) ·
    [Modificarea unei conexiuni](#changing-a-connection)</small>

    1. adăugați conexiunea `lab10`, pe o placă dummy nouă `lab10`, cu adresa statică `192.168.10.50/24`; verificați
       placa și găsiți fișierul conexiunii;
    2. adăugați cu `ip` adresa `192.168.10.99/24` pe placa `lab10`, apoi activați din nou conexiunea `lab10`; ce adrese
       au rămas?
    3. schimbați adresa conexiunii în `192.168.10.60/24`; verificați placa înainte și după ce activați conexiunea;
    4. reporniți NetworkManager; verificați placa și găsiți liniile care pomenesc `lab10` în jurnalul lui
       NetworkManager.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo nmcli connection add type dummy ifname lab10 con-name lab10` cu `ipv4.method manual` și
       `ipv4.addresses 192.168.10.50/24`; `ip -br address show lab10`: `192.168.10.50/24`; fișierul este
       `/etc/NetworkManager/system-connections/lab10.nmconnection` (Ubuntu: `/etc/netplan/90-NM-<UUID>.yaml`).
    2. `sudo ip address add 192.168.10.99/24 dev lab10`, apoi `sudo nmcli connection up lab10`: doar
       `192.168.10.50/24`.
    3. `sudo nmcli connection modify lab10 ipv4.addresses 192.168.10.60/24`: placa are încă `.50`; după
       `sudo nmcli connection up lab10`, `.60`.
    4. `sudo systemctl restart NetworkManager`: `lab10` are în continuare `192.168.10.60/24`;
       `journalctl -u NetworkManager -b -g lab10`: liniile lui `connection add`, ale fiecărui `up` și ale repornirii.

    **De ce:** `modify` schimbă doar fișierul; `up` aplică toată conexiunea și nimic altceva; NetworkManager recitește
    fișierul la fiecare pornire, deci setarea este permanentă.

    </details>

### 🏠 Mai departe {/* #going-further */}

Fiecare exercițiu începe cu **obiectivul**; comenzile le alegeți voi. La final, verificați obiectivul însuși, nu doar
că fiecare comandă a mers. Exercițiile folosesc serviciul `hello`, conexiunea `lab10` și fișierele din `~/lab10` de la
Primii pași.

**Magistrala**

13. **Pornit de un mesaj**: Unele servicii nu rulează până nu le cere un program. Găsiți-le pe magistrala sistemului,
    porniți unul cu unealta lui și găsiți magistrala sesiunii voastre. <small>→ [Magistrala în detaliu](#the-bus-in-depth)</small>

    1. listați numele de pe magistrala sistemului care nu au proces; câte sunt?
    2. rulați `hostnamectl`, apoi căutați `org.freedesktop.hostname1` în listă, imediat și după un minut;
    3. aflați dacă `systemd-hostnamed.service` pornește la boot și ce l-a pornit acum;
    4. listați numele de pe magistrala sesiunii voastre și găsiți procesul care deține acolo `org.freedesktop.systemd1`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man busctl`: căutați `activatable` și `--user`; `systemctl list-unit-files`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `busctl list | grep -c activatable`: câteva zeci, cum ar fi `org.freedesktop.hostname1`,
       `org.freedesktop.timedate1` și `org.freedesktop.locale1`.
    2. Imediat: un PID, procesul `systemd-hostnam` (15 caractere din `systemd-hostnamed`), unitatea
       `systemd-hostnamed.service`; după un minut: din nou `(activatable)`.
    3. `systemctl is-enabled systemd-hostnamed`: `static`, deci nu pornește niciodată singur la boot; magistrala i-a
       cerut lui systemd să-l pornească, pentru apelul lui `hostnamectl`.
    4. `busctl --user list`: numele programelor din sesiunea voastră; `org.freedesktop.systemd1` este propriul vostru
       `systemd --user` (`ps -o pid,user,args -p <PID>`), nu PID 1.

    </details>

14. **`nmcli` la lucru**: `nmcli` nu face singur nicio treabă. Urmăriți mesajele pe care i le trimite lui NetworkManager
    și noutățile pe care le anunță NetworkManager. <small>→ [Magistrala în detaliu](#the-bus-in-depth)</small>

    1. într-un al doilea terminal, urmăriți mesajele lui NetworkManager; în primul, rulați `nmcli device status`;
    2. găsiți apelul lui `nmcli`, metoda apelată și răspunsul la apel;
    3. acum rulați `sudo nmcli connection up lab10`; găsiți un semnal al lui NetworkManager.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo busctl monitor org.freedesktop.NetworkManager`.
    2. `Type=method_call`, cu `Sender=` conexiunea lui `nmcli`, `Destination=` conexiunea lui NetworkManager
       și `Member=GetManagedObjects`; apoi un `Type=method_return` cu `ReplyCookie=` egal cu `Cookie=` din
       apel.
    3. Blocuri `Type=signal` cu `Sender=` NetworkManager și fără `Destination=`, cum ar fi `Member=StateChanged` sau
       `Member=PropertiesChanged`, în timp ce se activează `lab10`.

    **De ce:** un apel are un singur expeditor, un singur destinatar și un răspuns; un semnal ajunge la toți cei care
    ascultă.

    </details>

15. **Un reload de mână**: `systemctl reload NetworkManager` rulează `ExecReload=` al lui NetworkManager. Aflați ce
    trimite, apoi trimiteți voi același apel. <small>→ [Magistrala în detaliu](#the-bus-in-depth)</small>

    1. afișați linia `ExecReload=` a lui NetworkManager; numiți fiecare parte a ei: serviciul, obiectul, interfața,
       metoda, tipul și valoarea;
    2. urmăriți mesajele lui NetworkManager în timp ce rulați `sudo systemctl reload NetworkManager`; cine a trimis
       apelul?
    3. trimiteți voi același apel, cu `sudo busctl call`, și găsiți-l în jurnalul lui NetworkManager.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `systemctl cat NetworkManager | grep ExecReload`: `org.freedesktop.NetworkManager` (serviciul),
       `/org/freedesktop/NetworkManager` (obiectul), `org.freedesktop.NetworkManager` (interfața), `Reload` (metoda),
       `u` și `0` (un număr, zero).
    2. Un `Type=method_call` cu `Member=Reload`, trimis de `busctl`, pe care l-a rulat systemd; apoi `method_return`-ul
       lui.
    3. `sudo busctl call`, urmat de cele 6 părți de la pasul 1, nu afișează nimic: răspunsul este gol;
       `journalctl -u NetworkManager -n 5` conține liniile unui reload.

    **De ce:** o unealtă, fie ea `systemctl` sau a voastră, doar trimite un apel; treaba o face serviciul.

    </details>

**Jurnalul**

16. **Mesajele voastre**: Scriptul vostru de backup ar trebui să-și scrie progresul și erorile în jurnal, ca un
    serviciu, ca să le puteți filtra mai târziu. <small>→ [Jurnale](#logs-journalctl)</small>

    1. scrieți `backup started` în jurnal, cu numele `backup`, apoi `disk full`, cu numele `backup` și prioritatea unei
       erori;
    2. afișați doar liniile lui `backup`; care dintre ele este roșie?
    3. afișați doar erorile lui `backup` din ultimele 15 minute;
    4. afișați liniile lui `backup` fără moment și fără nume: doar mesajele.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man logger`: căutați `--tag` și `--priority`; `man journalctl`: căutați `--output` și `cat`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `logger -t backup "backup started"`, `logger -t backup -p user.err "disk full"`.
    2. `journalctl -t backup`: cele două linii; `disk full` este roșie.
    3. `journalctl -t backup -p err --since "15 min ago"`: doar `disk full`.
    4. `journalctl -t backup -o cat`: `backup started` și `disk full`.

    </details>

17. **Cine a scris-o**: Fiecare linie din jurnal are câmpuri ascunse. Găsiți-le pentru o linie a lui `hello` și
    folosiți-le ca să găsiți liniile tuturor proceselor lui `student`. <small>→ [Jurnale](#logs-journalctl)</small>

    1. afișați ultima linie a lui `hello` cu toate câmpurile ei;
    2. găsiți câmpurile care conțin PID-ul, UID-ul, unitatea și prioritatea;
    3. afișați ultimele 5 linii scrise de procese cu UID-ul `1000`, din boot-ul curent;
    4. listați boot-urile pe care și le amintește jurnalul și afișați primele 3 linii din boot-ul dinaintea celui
       curent.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man journalctl`: căutați `verbose`, `--list-boots` și `MATCHES`; `man systemd.journal-fields`: căutați
    `_UID=`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `journalctl -u hello -n 1 -o verbose`: momentul, apoi multe linii `FIELD=value`.
    2. `_PID=`, `_UID=1000`, `_SYSTEMD_UNIT=hello.service`, `PRIORITY=6` (`info`) și `MESSAGE=hello from fedora`.
    3. `journalctl _UID=1000 -b -n 5`: linii ale lui `hello.sh` și ale programelor din sesiunea voastră.
    4. `journalctl --list-boots`: câte o linie pentru fiecare boot, iar cel curent are indexul `0`;
       `journalctl -b -1 | head -n 3`: primele linii ale nucleului. Un calculator care nu a repornit niciodată are un
       singur boot: `Data from the specified boot (-1) is not available`.

    </details>

**Servicii proprii**

18. **Un server web pentru notițe**: Vreți ca notițele voastre să fie servite pe portul `8080`, tot timpul, de un
    serviciu care rulează ca `student`.
    <small>→ [Propriul serviciu](#your-own-service) · [Programe care ascultă](/docs/labs/09#listening-programs-ss)</small>

    1. creați `/srv/lab10/www/`, cu proprietarul `student`, și în el un `index.html` care conține `<h1>My notes</h1>`;
    2. scrieți `notes.service`, care rulează `/usr/bin/python3 -m http.server 8080 --directory /srv/lab10/www` ca
       `student`, îl pornește din nou când eșuează și poate porni la boot;
    3. porniți-l și faceți-l să pornească la fiecare boot, cu **o singură** comandă;
    4. cereți cu `curl` pagina, apoi o pagină care nu există; găsiți cele două cereri în jurnal;
    5. găsiți programul care ascultă pe portul `8080`; este procesul principal al lui `notes`?

    <details className="reveal">
    <summary>Verificare</summary>
    1. `sudo mkdir -p /srv/lab10/www`, `sudo chown student /srv/lab10/www`,
       `echo '<h1>My notes</h1>' > /srv/lab10/www/index.html`.
    2. `systemctl cat notes` (orice descriere este corectă):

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
       `code 404, message File not found` și `"GET /missing.html HTTP/1.1" 404 -`.
    5. `sudo ss -tlnp | grep 8080`: `users:(("python3",pid=<PID>,...))`, același PID ca
       `systemctl show -p MainPID notes`.

    </details>

19. **Un drop-in**: Un coleg român vrea ca `hello` să salute în română. Faceți-l să spună `salut`, fără să modificați
    `hello.service`, apoi anulați modificarea. <small>→ [Modificarea unei unități](#changing-a-unit-drop-ins)</small>

    1. setați variabila `GREETING` la `salut` pentru `hello`, cu un drop-in, și reporniți serviciul;
    2. verificați modificarea în `systemctl status` și în jurnal;
    3. afișați, în ordine, toate fișierele pe care le citește systemd pentru `hello`;
    4. ștergeți drop-in-ul, reporniți `hello` și verificați că spune din nou `hello`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man systemd.exec`: căutați `Environment=`; `man systemctl`: căutați `edit` și `revert`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo systemctl edit hello`, cu `[Service]` și `Environment=GREETING=salut`; `sudo systemctl restart hello`.
    2. `Drop-In: ... /etc/systemd/system/hello.service.d └─override.conf`; `salut from fedora`.
    3. `systemctl cat hello`: `/etc/systemd/system/hello.service`,
       `/usr/lib/systemd/system/service.d/10-timeout-abort.conf` (doar pe Fedora) și
       `/etc/systemd/system/hello.service.d/override.conf`.
    4. `sudo systemctl revert hello`: `Removed '/etc/systemd/system/hello.service.d/override.conf'.` și directorul; după `sudo systemctl restart hello`: `hello from fedora`.

    </details>

20. **Linia care lipsește**: Într-un terminal, `python3 -m http.server` afișează mai întâi `Serving HTTP on ...`; în
    jurnalul lui `notes` această linie nu apare. Aflați de ce și rezolvați problema fără să modificați `notes.service`.
    <small>→ [Modificarea unei unități](#changing-a-unit-drop-ins) · [Depanare](#troubleshooting)</small>

        1. rulați comanda lui `notes` în terminal, pe portul `8081`, apoi opriți-o cu <kbd>Ctrl</kbd>+<kbd>C</kbd>;
    2. căutați linia `Serving HTTP` în jurnalul lui `notes`;
    3. setați variabila `PYTHONUNBUFFERED` la `1` pentru `notes`, reporniți serviciul și căutați din nou.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man python3`: căutați `PYTHONUNBUFFERED`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `Serving HTTP on 0.0.0.0 port 8081 (http://0.0.0.0:8081/) ...`.
    2. `journalctl -u notes -g Serving` afișează `-- No entries --`.
    3. `sudo systemctl edit notes`, cu liniile de mai jos; după `sudo systemctl restart notes`, jurnalul conține
       `Serving HTTP on 0.0.0.0 port 8080 ...`:

       ```ini
       [Service]
       Environment=PYTHONUNBUFFERED=1
       ```

    **De ce:** când ieșirea nu este un terminal, Python ține ieșirea standard într-un buffer și o scrie doar când
    bufferul se umple sau când programul se termină; cererile merg la ieșirea de eroare standard, pe care o scrie
    imediat.

    </details>

21. **Alt port**: Un alt program are nevoie de portul `8080`: mutați `notes` pe portul `8081`, cu un drop-in.
    <small>→ [Înlocuire sau adăugare](#replace-or-add)</small>

    1. adăugați în drop-in-ul lui `notes` doar noua linie `ExecStart=`, cu `8081`, și reporniți `notes`; ce spune
       `systemctl` și de ce?
    2. reparați drop-in-ul și reporniți `notes`;
    3. verificați ce port este deschis acum și cereți pagina.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `Failed to restart notes.service: Unit notes.service has a bad unit file setting.`; `journalctl -u notes -e`:
       `Service has more than one ExecStart= setting, ...`; `ss -tln` arată că procesul vechi ascultă încă pe
       `8080`.
        2. O linie `ExecStart=` goală înaintea celei noi; `PYTHONUNBUFFERED=1` rămâne:

       ```ini
       [Service]
       Environment=PYTHONUNBUFFERED=1
       ExecStart=
       ExecStart=/usr/bin/python3 -m http.server 8081 --directory /srv/lab10/www
       ```
    3. `ss -tln`: `8081` și niciun `8080`; `curl -s http://localhost:8081/`: `<h1>My notes</h1>`.

    </details>

22. **O oprire politicoasă**: `systemctl stop` trimite mai întâi `SIGTERM`, ca un serviciu să poată face curățenie.
    Scrieți un serviciu care folosește acest semnal și unul care îl ignoră. <small>→
    [Pornire, oprire, repornire, reîncărcare](#start-stop-restart-reload) ·
    [Curățenia](/docs/labs/08#cleaning-up-trap)</small>

    1. scrieți `/usr/local/bin/polite.sh`, care afișează `started`, apoi doarme într-o buclă, iar când primește
       `SIGTERM` afișează `bye` și iese; scrieți `polite.service` pentru el; porniți-l și opriți-l, apoi citiți-i
       jurnalul;
    2. scrieți `/usr/local/bin/stubborn.sh` și `stubborn.service`: la fel, dar scriptul doar afișează `no` când primește
       `SIGTERM`; faceți-l pe systemd să-l aștepte doar 5 secunde; măsurați cât durează `systemctl stop` și citiți
       jurnalul;
    3. aflați cât ar aștepta systemd fără setarea voastră.

    <details className="reveal">
    <summary>Indiciu</summary>

    `trap` (laboratorul 08); `man systemd.service`: căutați `TimeoutStopSec=`; `time` măsoară o comandă;
    `systemctl show -p TimeoutStopUSec <UNIT>`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `started`, apoi, la oprire: `Terminated` (comanda `sleep`, care a primit și ea `SIGTERM`), `bye`,
       `Deactivated successfully`.
    2. `TimeoutStopSec=5`: `stop` durează aproximativ 5 secunde; `State 'stop-sigterm' timed out`, apoi systemd îl
       oprește forțat: `Killing` și `status=9/KILL` pe Ubuntu, `Aborting` și `status=6/ABRT` pe Fedora (drop-in-ul
       `10-timeout-abort.conf` trimite `SIGABRT`, care salvează și un core dump).
    3. `systemctl show -p TimeoutStopUSec polite`: `45s` pe Fedora, `1min 30s` pe Ubuntu.

    </details>

23. **O buclă de căderi**: Un serviciu care cade imediat, cu `Restart=always`: cât de des încearcă systemd din nou și
    când renunță? <small>→ [Când cade sau eșuează](#when-it-crashes-or-fails)</small>

    1. scrieți `loop.service`, care rulează `/bin/false`, cu `Restart=always`; porniți-l; ce spune jurnalul și în ce
       stare este serviciul după câteva secunde?
    2. găsiți limita în manual: câte porniri, în câte secunde;
    3. adăugați `RestartSec=5` cu un drop-in, porniți-l din nou și urmăriți jurnalul timp de 30 de secunde;
    4. opriți-l și faceți-l pe systemd să-i uite eșecul.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man systemd.unit`: căutați `StartLimitIntervalSec=`; `man systemd.service`: căutați `RestartSec=`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. 5 porniri, apoi `Start request repeated too quickly` și `failed`.
    2. `StartLimitBurst=` porniri în `StartLimitIntervalSec=`: implicit, 5 în 10 secunde.
    3. O pornire la fiecare 5 secunde (`restart counter is at 1, 2, 3, ...`: o pornire de mână reîncepe numărătoarea):
       nu ajunge niciodată la limită, așa că încearcă la nesfârșit.
    4. `sudo systemctl stop loop`, `sudo systemctl reset-failed loop`: `systemctl is-failed loop` afișează `inactive`.

    </details>

24. **La o anumită oră**: Scrieți data în `/srv/lab10/stamps.txt` în fiecare minut, cu un timer.
    <small>→ [Unități](#units)</small>

    1. scrieți `stamp.service`, de `Type=oneshot`, care adaugă rezultatul lui `date` în `/srv/lab10/stamps.txt`;
    2. scrieți `stamp.timer`, care îl pornește în fiecare minut, cât de exact poate, și pe care îl vrea
       `timers.target`; activați la boot și porniți **timerul**;
    3. listați timerele; după 2 minute, citiți fișierul și stările timerului și ale serviciului;
    4. dezactivați și opriți timerul.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man systemd.timer`: căutați `OnCalendar=` și `AccuracySec=`; `man systemd.time`: căutați `minutely`;
    `ExecStart=/bin/bash -c '...'` rulează o redirectare.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    2. `OnCalendar=minutely`, `AccuracySec=1s`, `WantedBy=timers.target`; `sudo systemctl enable --now stamp.timer`.
    3. `systemctl list-timers stamp.timer`: `NEXT` este minutul următor, `ACTIVATES stamp.service`; 2 linii noi în
       fișier, la `:00`; timerul este `active (waiting)`, serviciul `inactive (dead)`, cu `status=0/SUCCESS` și
       `TriggeredBy: ● stamp.timer`.
    4. `sudo systemctl disable --now stamp.timer`.

    **De ce:** o sarcină care se încheie este un serviciu `oneshot`; timerul, nu serviciul, este cel activat la boot și
    cel care așteaptă.

    </details>

**Dependențele și boot-ul**

25. **Cine îl vrea**: Aflați, din unități, de ce pornește NetworkManager la fiecare boot.
    <small>→ [Target-uri](#targets) · [Ce face `enable`](#what-enable-does)</small>

    1. afișați target-ul implicit;
    2. listați unitățile care îl vor pe NetworkManager, până la target-ul implicit;
    3. găsiți legătura care face ca un target să-l vrea pe NetworkManager;
    4. afișați `Wants=` și `After=` ale lui NetworkManager, așa cum le folosește systemd.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `systemctl get-default`: `graphical.target`.
    2. `systemctl list-dependencies --reverse NetworkManager`: `multi-user.target`, apoi `graphical.target`.
    3. `ls -l /etc/systemd/system/multi-user.target.wants/`:
       `NetworkManager.service -> /usr/lib/systemd/system/NetworkManager.service`.
    4. `systemctl show -p Wants -p After NetworkManager`: `network.target` este dorit; `dbus.service`,
       `network-pre.target` și `basic.target` sunt în `After=`.

    </details>

26. **Ce face `enable`**: Faceți de mână ce face `systemctl enable` pentru `hello` și vedeți de ce unele unități nu pot
    fi activate la boot. <small>→ [Ce face `enable`](#what-enable-does)</small>

    1. dezactivați `hello`; verificați că legătura a dispărut;
    2. creați voi legătura, apoi întrebați-l pe systemd dacă `hello` este activat la boot;
    3. scrieți `quiet.service`, care rulează `/bin/sleep infinity` și nu are `[Install]`; încercați să-l activați la
       boot și găsiți-i starea în lista fișierelor de unitate.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo systemctl disable hello`: `Removed '/etc/systemd/system/multi-user.target.wants/hello.service'.`
    2. `sudo ln -s /etc/systemd/system/hello.service /etc/systemd/system/multi-user.target.wants/`, apoi
       `sudo systemctl daemon-reload`: `systemctl is-enabled hello` afișează `enabled`.
    3. `The unit files have no installation config ...`; `systemctl list-unit-files quiet.service`: `static`.

    </details>

27. **Întâi unul, apoi celălalt**: O aplicație web trebuie să pornească doar după ce baza ei de date este gata.
    Încercați asta cu două sarcini mici. <small>→ [Ce și când](#what-and-when-wants-and-after)</small>

    1. scrieți `first.service` (`Type=oneshot`), care afișează `first: start`, doarme 3 secunde și afișează
       `first: done`; și `second.service` (`Type=oneshot`), care afișează `second: start`, îl vrea pe `first.service` și
       pornește după el;
    2. porniți **doar** `second`; citiți jurnalul amândurora, cu timpii în microsecunde;
    3. ștergeți linia `After=`, porniți din nou `second` și comparați.

    <details className="reveal">
    <summary>Indiciu</summary>

    `ExecStart=/bin/bash -c 'echo first: start; sleep 3; echo first: done'`; `man journalctl`: căutați
    `short-precise`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    2. `journalctl -u first -u second -o short-precise`: `first: start`, după 3 secunde `first: done`, apoi
       `second: start`.
    3. După `sudo systemctl daemon-reload`, `second: start` apare în același timp cu `first: start`.

    **De ce:** `Wants=` spune **ce** pornește, `After=` spune **când**.

    </details>

28. **Obligatoriu**: Baza de date este stricată: cu `Wants=`, aplicația pornește oricum. Faceți-o să refuze să
    pornească. <small>→ [Ce și când](#what-and-when-wants-and-after)</small>

    1. puneți înapoi `After=first.service` în `second.service`; faceți `first` să eșueze (comanda lui devine
       `/bin/false`) și porniți `second`;
    2. schimbați `Wants=` în `Requires=` și porniți din nou `second`;
    3. reparați `first` și porniți încă o dată `second`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. După `sudo systemctl daemon-reload`: `first` este `failed`, iar `second` a afișat oricum `second: start`.
    2. După `sudo systemctl daemon-reload`: `A dependency job for second.service failed. See 'journalctl -xe' for
       details.`; jurnalul conține
    3. `first: start`, `first: done`, `second: start`.

    </details>

29. **Împreună sau deloc**: O aplicație web trebuie să se oprească atunci când îi cade baza de date, iar două programe
    care folosesc același port nu trebuie să ruleze niciodată împreună. Încercați ambele situații cu servicii mici.
    <small>→ [Ce și când](#what-and-when-wants-and-after)</small>

    1. scrieți `back.service` și `app.service`, ambele rulând `/bin/sleep infinity`; `app` îl cere pe `back` și
       pornește după el; porniți `app`, apoi faceți-l pe `back` să cadă cu `SIGKILL`; în ce stare este `app`?
    2. schimbați `Requires=` în `BindsTo=` în `app`, porniți din nou `app` și faceți-l iar pe `back` să cadă;
    3. scrieți `day.service` și `night.service`, ambele rulând `/bin/sleep infinity`, unde `night` intră în conflict cu
       `day`; porniți `day`, apoi `night`, apoi din nou `day`: care dintre ele rulează de fiecare dată?

    <details className="reveal">
    <summary>Indiciu</summary>

    `man systemd.unit`: căutați `BindsTo=` și `Conflicts=`; `sudo systemctl kill -s KILL <UNIT>` face un serviciu
    să cadă.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `back` este `failed`, iar `app` este încă `active`: `Requires=` îl oprește pe `app` doar când `back` este oprit
       intenționat (`sudo systemctl stop back` îl oprește și pe `app`).
    2. După `daemon-reload` și `start app`: căderea lui `back` îl oprește pe `app` (`inactive`); în jurnalul lui apare
       `Stopped app.service`.
    3. `start night` îl oprește pe `day`; `start day` îl oprește pe `night`: rulează doar unul dintre ele, ultimul
       pornit.

    **De ce:** `BindsTo=` urmează cealaltă unitate oricare ar fi motivul, `Requires=` doar la o oprire intenționată; un
    conflict funcționează în ambele sensuri.

    </details>

30. **Cei mai lenți la boot**: Aflați cât i-a luat calculatorului să pornească și ce unități l-au făcut să aștepte.
    <small>→ [Durata boot-ului](#the-time-of-the-boot-systemd-analyze)</small>

    1. afișați durata ultimului boot, pe etape;
    2. afișați cele mai lente 5 unități;
    3. afișați lanțul de unități pe care l-a așteptat target-ul implicit; se află cea mai lentă unitate în el?

    <details className="reveal">
    <summary>Verificare</summary>

    1. `systemd-analyze`: `Startup finished in ...`; timpii voștri diferă.
    2. `systemd-analyze blame | head -n 5`: adesea `NetworkManager-wait-online.service` pe primul loc.
    3. `systemd-analyze critical-chain`: nu întotdeauna: o unitate pe care nu o așteaptă nimeni poate fi lentă fără să
       întârzie boot-ul.

    </details>

**Rețeaua**

31. **Un fișier de conexiune**: Scrieți de mână conexiunea `lab10b`, pe placa dummy `lab10b`, cu adresa statică
    `192.168.20.50/24`, fără `nmcli connection add`.
    <small>→ [Un fișier de conexiune](#a-connection-file)</small>

    1. scrieți fișierul cu `sudo nano` și faceți-l pe NetworkManager să citească fișierele; apare `lab10b` în lista
       conexiunilor?
    2. dacă nu apare, găsiți motivul în jurnalul lui NetworkManager și rezolvați problema;
    3. activați `lab10b` și verificați placa.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo nmcli connection reload`: `lab10b` lipsește (`nano` a creat fișierul cu `-rw-r--r--`).
    2. `journalctl -u NetworkManager -e`: permisiunile fișierului sunt `insecure`; rulați `sudo chmod 600` pe fișier,
       apoi din nou `reload`.
    3. `sudo nmcli connection up lab10b`: `Connection successfully activated`; `ip -br address show lab10b`:
       `192.168.20.50/24`.

    </details>

32. **O rută printr-un gateway**: Rețeaua `10.10.0.0/16` se află în spatele unui router, `192.168.10.1`, la care
    ajungeți prin `lab10`. Adăugați ruta în conexiunea `lab10`, permanent.
    <small>→ [O conexiune proprie](#a-connection-of-your-own) · [Tabela de rutare](/docs/labs/09#the-routing-table-ip-route)</small>

    1. **întâi** notați ce credeți: ce placă folosește acum nucleul pentru `10.10.1.1`? Verificați;
    2. adăugați ruta în `lab10` și aplicați-o;
    3. verificați tabela de rutare și placa folosită pentru `10.10.1.1`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man nm-settings-nmcli`: căutați `ipv4.routes`; un `+` înaintea setării adaugă la listă.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `ip route get 10.10.1.1`: `via 10.41.1.1 dev enp3s0`, default gateway-ul.
    2. `sudo nmcli connection modify lab10 +ipv4.routes "10.10.0.0/16 192.168.10.1"`, `sudo nmcli connection up lab10`.
    3. `ip route`: `10.10.0.0/16 via 192.168.10.1 dev lab10 proto static`; `ip route get 10.10.1.1`:
       `via 192.168.10.1 dev lab10`. Un ping nu primește răspuns: o placă dummy nu este conectată la nimic.

    </details>

33. **Ce a făcut NetworkManager la boot**: Din jurnalul boot-ului curent, aflați când și-a primit placa adresa de la
    DHCP, ce adresă a primit și pentru cât timp. <small>→ [Rețeaua este un serviciu](#the-network-is-a-service) ·
    [Ce a primit calculatorul vostru](/docs/labs/09#what-your-computer-received)</small>

    1. afișați liniile DHCP ale plăcii voastre, din boot-ul curent;
    2. comparați adresa și durata închirierii (*lease*) cu ce arată acum NetworkManager pentru placă.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `journalctl -u NetworkManager -b -g 'dhcp4 \(enp3s0\)'`: `state changed new lease, address=10.41.1.27`, la
       momentul boot-ului și din nou la fiecare reînnoire.
    2. `nmcli -f DHCP4 device show enp3s0`: același `ip_address` și `dhcp_lease_time` (`86400`, 24 de ore).

    </details>

34. **DHCP, în ambele feluri**: Obțineți de mână o adresă de la un server DHCP, într-un container; apoi faceți-l pe
    NetworkManager clientul DHCP al lui `lab10` și vedeți ce face când nu răspunde niciun server.
    <small>→ [Rețeaua este un serviciu](#the-network-is-a-service) ·
[Cererea unei adrese](/docs/labs/09#asking-for-an-address-dhclient)</small>

    ```bash
    sudo podman rm -f -t 0 dhcp client &> /dev/null
    sudo podman run -d --name dhcp --hostname dhcp --ip 10.88.0.10 --cap-add NET_ADMIN,NET_RAW lab09 \
        dnsmasq -d --conf-file=/dev/null --user=root --no-ping --dhcp-range=10.88.0.200,10.88.0.209,10m \
        --dhcp-option=option:router,10.88.0.1
    sudo podman run -d --name client --hostname client --ip 10.88.0.12 --cap-add NET_ADMIN,NET_RAW lab09 sleep infinity
    ```

    1. în `client`, cereți o adresă cu `dhclient`, verificați-o, apoi eliberați-o;
    2. faceți conexiunea `lab10` să-și ceară adresa IPv4 de la DHCP, fără adresă statică și fără IPv6; aplicați-o și
       urmăriți jurnalul lui NetworkManager într-un al doilea terminal; ce se întâmplă?
    3. aduceți `lab10` înapoi cum era: adresa statică `192.168.10.60/24` și IPv6 `auto`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sudo podman exec client dhclient -v eth0`: `DHCPOFFER of 10.88.0.20x`, `bound to 10.88.0.20x`;
       `ip -br address` din `client` arată această a doua adresă; `dhclient -r -v eth0` o eliberează.
    2. `sudo nmcli connection modify lab10 ipv4.method auto ipv4.addresses "" ipv6.method disabled`, apoi
       `sudo nmcli connection up lab10`: așteaptă, apoi `Error: Connection activation failed`; în
       jurnal apare `dhcp4 (lab10): activation: beginning transaction (timeout in 45 seconds)`, iar după 45 de secunde
       activarea eșuează: nu răspunde nimeni pe o placă care nu este conectată la nimic.
    3. `sudo nmcli connection modify lab10 ipv4.method manual ipv4.addresses 192.168.10.60/24 ipv6.method auto`,
       `sudo nmcli connection up lab10`.

    **De ce:** `dhclient` este un client DHCP pe care îl rulați o dată, de mână; `ipv4.method auto` îl face pe
    NetworkManager clientul DHCP al plăcii, la fiecare activare și la fiecare boot.

    </details>

35. **Curățenie**: Ștergeți tot ce a creat laboratorul: serviciile și fișierele lor, conexiunile, containerul și
    fișierele. <small>→ [Exerciții](#exercises)</small>

    1. opriți și dezactivați serviciile, ștergeți-le fișierele de unitate, drop-in-urile și scripturile, apoi faceți-l
       pe systemd să le uite:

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

    2. ștergeți conexiunile `lab10` și `lab10b` și containerele `pc1`, `dhcp` și `client`;
    3. ștergeți `/srv/lab10` și `~/lab10`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `systemctl list-unit-files 'hello*' 'notes*' 'stamp*'`: `0 unit files listed.`
    2. `sudo nmcli connection delete lab10 lab10b`; `ip link show lab10`: `Device "lab10" does not exist.`;
       `sudo podman rm -f -t 0 pc1 dhcp client`.
    3. `sudo rm -rf /srv/lab10`, `rm -rf ~/lab10`.

    </details>

### 📝 Provocări {/* #challenges */}

Aceste exerciții seamănă cu cele de la examen: fiecare cere un **rezultat**, nu pașii până la el, și se încheie cu
**Verificarea** după care va fi notat. Mai multe dintre ele au nevoie de
[D-Bus, drop-in-uri și dependențe](#d-bus-drop-ins-and-dependencies). Toate pornesc de la pregătirea de mai jos; apoi
fiecare provocare își creează propriile fișiere, cu comenzi pe care le puteți rula din nou ca s-o luați de la capăt:

```bash
for u in bob carol; do id "$u" &> /dev/null || sudo useradd -m -s /bin/bash "$u"; done
sudo mkdir -p /srv/exam
sudo podman image exists lab09 || { sudo podman pull ghcr.io/upb-cs-iso/lab09:latest &&
    sudo podman tag ghcr.io/upb-cs-iso/lab09:latest lab09 &&
    sudo podman untag localhost/lab09:latest ghcr.io/upb-cs-iso/lab09:latest; }
```

La final, faceți curățenie:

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

36. **Ghiciți starea**: Pe hârtie, scrieți ce afișează `systemctl is-active exam-tick` și
    `systemctl is-enabled exam-tick` după fiecare comandă, apoi demonstrați fiecare linie. Unitatea vine dintr-un
    „pachet”:

    ```bash
    printf '[Service]\nExecStart=/bin/sleep infinity\n\n[Install]\nWantedBy=multi-user.target\n' |
        sudo tee /usr/lib/systemd/system/exam-tick.service > /dev/null
    sudo systemctl daemon-reload
    sudo systemctl unmask exam-tick &> /dev/null; sudo systemctl disable --now exam-tick &> /dev/null
    ```

    `start`, `enable`, `stop`, `disable --now`, `enable --now`, `disable`, `mask`, `stop`, `start` (fiecare înseamnă
    `sudo systemctl <COMMAND> exam-tick`).

    <details className="reveal">
    <summary>Verificare</summary>

    | Comandă         | `is-active` | `is-enabled` |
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

    Ultimul `start` eșuează: `Failed to start exam-tick.service: Unit exam-tick.service is masked.` Masca nu oprește o
    unitate care rulează.

    </details>

37. **Serverul web stricat**: Faceți ca `exam-web` să servească pagina din `/srv/exam/site/` pe portul `8090`, ca
    `bob`, acum și la fiecare boot. Modificați doar `/etc/systemd/system/exam-web.service`.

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
    <summary>Verificare</summary>

    `systemctl is-active exam-web`: `active`; `systemctl is-enabled exam-web`: `enabled`;
    `curl -s http://localhost:8090/`: `<h1>exam</h1>`;
    `ps -o user= -p $(systemctl show -p MainPID --value exam-web)`: `bob`.

    </details>

38. **Fără să atingeți pachetul**: `exam-pkg` vine dintr-un pachet. Fără să-i modificați fișierele, faceți-l să ruleze
    ca `carol`, să spună `tock` în loc de `tick`, să pornească din nou după **orice** ieșire și să pornească la fiecare
    boot.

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
    <summary>Verificare</summary>

    `sha256sum -c /srv/exam/pkg.sha256`: două `OK`; `systemctl cat exam-pkg` arată un drop-in în
    `/etc/systemd/system/exam-pkg.service.d/`; `journalctl -u exam-pkg -n 1 -o cat`: `tock as carol`;
    `systemctl show -p Restart --value exam-pkg`: `always`; `systemctl is-enabled exam-pkg`: `enabled`.

    </details>

39. **Un contor propriu**: Scrieți serviciul `exam-counter`, care adaugă în `/srv/exam/counter.txt` câte un număr în
    fiecare secundă (`1`, `2`, `3`, ...), ca `carol`. Serviciul pornește la fiecare boot; după o cădere, systemd îl
    pornește din nou, iar el continuă de la ultimul număr din fișier, nu de la `1`. Puteți schimba proprietarul sau
    permisiunile lui `/srv/exam`, ca `carol` să poată scrie acolo.

    <details className="reveal">
    <summary>Verificare</summary>

    `stat -c %U /srv/exam/counter.txt`: `carol`; `tail -n 1 /srv/exam/counter.txt`, de două ori, la 3 secunde
    distanță: numărul a crescut cu aproximativ 3; `sudo kill -9 $(systemctl show -p MainPID --value exam-counter)`,
    apoi, după 2 secunde, `systemctl is-active exam-counter`: `active`, iar numerele continuă fără să o ia de la `1`;
    `systemctl is-enabled exam-counter`: `enabled`.

    </details>

40. **Întâi baza de date**: Scrieți două servicii `oneshot`. `exam-db` doarme 3 secunde, apoi adaugă `db ready` în
    `/srv/exam/order.log`; `exam-app` adaugă `app started`. `sudo systemctl start exam-app` trebuie să pornească
        `exam-db`, să-l aștepte, apoi să pornească `exam-app`, de fiecare dată; dacă `exam-db` eșuează, `exam-app` nu
    trebuie să pornească.

    <details className="reveal">
    <summary>Verificare</summary>

    `sudo truncate -s 0 /srv/exam/order.log; sudo systemctl start exam-app; cat /srv/exam/order.log`: `db ready`, apoi
    `app started`. Un drop-in pentru `exam-db` cu `ExecStart=` și `ExecStart=/bin/false`, apoi aceleași comenzi:
    `A dependency job for exam-app.service failed.`, iar fișierul rămâne gol. La final, `sudo systemctl revert exam-db`.

    </details>

41. **Găsiți vinovatul**: Pornesc trei servicii: unul eșuează, unul spune o dată un cuvânt secret, iar unul tace.
    Folosind doar `systemctl` și `journalctl`, scrieți în `/srv/exam/answers.txt`, câte unul pe linie: unitatea
    eșuată, starea ei de ieșire (un număr), cuvântul secret și PID-ul procesului care l-a spus.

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
    <summary>Verificare</summary>

    `systemctl --failed`: unitatea eșuată; `systemctl show -p ExecMainStatus --value <UNIT>`: starea ei;
    **ultima** linie din `journalctl -u exam-a -u exam-b -u exam-c -g 'the word'`: cuvântul și PID-ul din
    `exam-job.sh[<PID>]` (liniile de deasupra ei sunt din rulări anterioare). Cele 4 linii din `answers.txt` se
    potrivesc.

    </details>

42. **Înapoi în rețea**: Containerul `exam-pc` și-a pierdut configurația. Lucrând doar **în interiorul** lui, dați-i
    adresa `10.88.0.177/16`, și nicio altă adresă IPv4, astfel încât să ajungă la `8.8.8.8` și să găsească `upb.ro`.

    ```bash
    sudo podman rm -f -t 0 exam-pc &> /dev/null
    sudo podman run -d --name exam-pc --hostname exam-pc --ip 10.88.0.77 --dns 192.0.2.53 --cap-add NET_ADMIN lab09 \
        sleep infinity
    sudo podman exec exam-pc ip -4 address flush dev eth0
    ```

    <details className="reveal">
    <summary>Verificare</summary>

    `sudo podman exec exam-pc ip -br -4 address show eth0`: doar `10.88.0.177/16`;
    `sudo podman exec exam-pc ping -c 1 8.8.8.8`: `1 received`; `sudo podman exec exam-pc host upb.ro`:
    `upb.ro has address ...`.

    </details>

43. **O conexiune permanentă, de mână**: Scrieți de mână conexiunea NetworkManager `exam`, pe placa dummy `exam0`, cu
    adresele `192.168.77.1/24` și `192.168.78.1/24` și o rută către `10.77.0.0/16` prin `192.168.77.254`. Nu folosiți
    `nmcli connection add` sau `modify`. Conexiunea trebuie să funcționeze și după `sudo systemctl restart NetworkManager`.

    <details className="reveal">
    <summary>Verificare</summary>

    `ip -br address show exam0`: `192.168.77.1/24 192.168.78.1/24`; `ip route show 10.77.0.0/16`:
    `10.77.0.0/16 via 192.168.77.254 dev exam0 proto static ...`; `sudo stat -c '%a %U' <FILE>`: `600 root`; la fel
    după `sudo systemctl restart NetworkManager`.

    </details>

44. **Cine răspunde**: Pe hârtie, scrieți pentru fiecare comandă numele de pe magistrala sistemului pe care îl apelează
    și procesul care deține acel nume. Demonstrați fiecare răspuns cu `busctl` (rulați comenzile **fără** `sudo`).

    `hostnamectl`, `timedatectl`, `loginctl`, `nmcli general`, `systemctl status NetworkManager`, `resolvectl`.

    <details className="reveal">
    <summary>Verificare</summary>

    | Comandă                           | Numele pe magistrală             | Procesul            |
    | --------------------------------- | -------------------------------- | ------------------- |
    | `hostnamectl`                     | `org.freedesktop.hostname1`      | `systemd-hostnamed` |
    | `timedatectl`                     | `org.freedesktop.timedate1`      | `systemd-timedated` |
    | `loginctl`                        | `org.freedesktop.login1`         | `systemd-logind`    |
    | `nmcli general`                   | `org.freedesktop.NetworkManager` | `NetworkManager`    |
    | `systemctl status NetworkManager` | `org.freedesktop.systemd1`       | `systemd` (PID 1)   |
    | `resolvectl`                      | `org.freedesktop.resolve1`       | `systemd-resolved`  |

    Demonstrația: `sudo busctl monitor <NAME>`, cât timp rulează comanda, arată `method_call`-ul ei (este suficient ca
    dovadă: pentru un nume care își pornește serviciul la primul apel, monitorul poate rata răspunsul); `busctl list`,
    imediat după comandă, arată procesul care deține numele.

    </details>

## Întrebări de recapitulare {/* #wrap-up-questions */}

Folosiți **ultimele 5 minute** ale laboratorului ca să răspundeți la aceste întrebări împreună cu colegii și cu
asistentul. La ultimele două nu există răspunsuri greșite.

1. Cine este **PID 1** și ce face? Ce se întâmplă dacă se oprește?
2. Prin ce diferă un **serviciu** de un program pe care îl porniți din terminal? Cum vorbește `nmcli` cu el?
3. Ce este un **fișier de unitate**? De ce le scrieți pe ale voastre în `/etc/systemd/system/` și niciodată în
   `/usr/lib/systemd/system/`?
4. Care este diferența dintre `start` și `enable`? Dar dintre `stop` și `disable`?
5. Unde ajung mesajele unui serviciu? Cum vedeți doar erorile unui singur serviciu, din boot-ul curent?
6. De ce a pornit systemd din nou `hello` după `kill -9`, dar nu și după `systemctl stop`? Când aveți nevoie de
   `daemon-reload`?
7. Ce face systemd cu o linie dintr-un fișier de unitate pe care nu o poate citi? Cum găsiți o astfel de linie?
8. Care este diferența dintre `ip address add` și `nmcli connection modify`? Care dintre ele rezistă la o repornire și de
   ce?
9. Ce serviciu de pe calculatorul vostru v-a surprins și ce face?
10. Ce comandă de azi veți folosi prima, data viitoare când ceva de pe calculatorul vostru nu pornește?

## Extra {/* #extra */}

1. **Serviciile utilizatorului**: `systemctl --user` gestionează serviciile sesiunii voastre, fără `sudo`, din
   `~/.config/systemd/user/`. <small>→ `man systemd.unit`, căutați `--user`</small>
2. **Activarea prin socket** (*socket activation*): `systemctl list-sockets` arată socket-urile pe care systemd le ține
   deschise pentru servicii care încă nu rulează. <small>→ `man systemd.socket`</small>
3. **Unități șablon** (*template units*): `getty@tty2.service` este o copie a unității `getty@.service`, cu `tty2` ca
   parametru. <small>→ `man systemd.unit`, căutați `template`</small>
4. **Cât de sigur este un serviciu**: `systemd-analyze security hello` notează zidurile din jurul unui serviciu și
   numește cheile care le construiesc (`ProtectSystem=`, `PrivateTmp=`). <small>→ `man systemd.exec`, căutați
   `SANDBOXING`</small>
5. **`nmtui`**: un meniu în terminal pentru conexiunile NetworkManager. <small>→ `man nmtui`</small>
