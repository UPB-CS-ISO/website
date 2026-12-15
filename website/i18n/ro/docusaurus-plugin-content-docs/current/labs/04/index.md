# 04. Linia de comandă

În al treilea laborator ați învățat să redirectați ce citește și ce scrie o comandă și să inspectați procesele din
sistem. Acum ne uităm mai atent la **shell** și la **terminalul** în care rulează. Porniți comenzi în
**background**, le opriți, le aduceți înapoi, le trimiteți **semnale** și le schimbați **prioritatea**. Definiți
**variabile** și vedeți care dintre ele ajung la comenzile pe care le porniți. La final aflați exact ce face shell-ul
cu o linie de text înainte să pornească o comandă: cum o împarte în **cuvinte**, ce fac **ghilimelele** și
**globurile** și cum găsește **programul** de rulat.

Ideea cea mai importantă a laboratorului este că o comandă nu vede niciodată ce tastați. Shell-ul citește linia,
înlocuiește variabilele și globurile, elimină ghilimelele, pregătește redirectările, găsește programul și abia apoi îl
pornește, cu o listă de cuvinte drept parametri.

## Obiective {/* #objectives */}

- Să înțelegeți ce sunt un **terminal**, un **pseudoterminal** și un **shell** și să folosiți **terminalele virtuale**
- Să trimiteți **semnale** proceselor cu comanda `kill` și de la tastatură și să **tratați** un semnal cu `trap`
- Să rulați comenzi în **background** și să le gestionați ca **job-uri** cu `&`, `jobs`, `fg`, `bg` și `kill %N`
- Să vedeți cum sunt grupate procesele unui terminal în **grupuri de procese** și **sesiuni** și să lăsați o comandă să
  ruleze și după ce se închide terminalul, cu `nohup`
- Să schimbați **prioritatea** unui proces cu `nice` și `renice` și s-o vedeți cu `ps` și `top`
- Să folosiți **variabile de shell** și **variabile de mediu**, cu `export`, `unset`, `printenv` și `env`, precum și
  parametrii speciali `$?`, `$$` și `$!`
- Să împărțiți o linie de comandă în **părțile** ei: atribuirile, comanda, parametrii și redirectările
- Să folosiți **ghilimelele** și `\` ca să controlați cum împarte shell-ul cuvintele și cum înlocuiește variabilele
- Să selectați fișiere cu **globuri**: `*`, `?`, `[...]`, `[!...]`, `**` și `{...}`
- Să deosebiți comenzile **interne** de cele **externe** cu `type` și să înțelegeți cum caută shell-ul în `PATH`

## Resurse {/* #resources */}

1. _[Razvan Deaconescu, Razvan Rughinis, Mihai Carabas, Alexandru Radovici, Utilizarea Sistemelor de
   Operare, Printech 2021](https://github.com/systems-cs-pub-ro/carte-uso/releases/download/uso-ed1-2021/uso.pdf)_
   - Capitolul 4 - _Procese_, secțiunile 4.3.3, 4.5.2 și 4.6.1
   - Capitolul 7 - _Interfața în linia de comandă_, secțiunile 7.1 și 7.2.3 - 7.2.5
   - Capitolul 9 - _Pornirea sistemului_, secțiunea 9.6.1
2. _Brian Ward, How LINUX Works, 3rd Edition, No Starch Press, 2021_
   - Capitolul 2 - _Basic Commands and Directory Hierarchy_, secțiunile 2.1, 2.2, 2.4.2, 2.8 - 2.10 și 2.16
   - Capitolul 3 - _Devices_, secțiunea 3.4
   - Capitolul 11 - _Introduction to Shell Scripts_, secțiunea 11.2
3. Slide-urile cursului: [04. Interfața în linia de comandă](/docs/lectures/04)
4. Paginile de manual: `man bash` (căutați `QUOTING`, `EXPANSION`, `Pathname Expansion`, `JOB CONTROL`, `SIGNALS` și
   `Shell Variables`), `man 7 signal`, `man kill`, `man nohup`, `man nice`, `man renice`, `man taskset`, `man top`,
   `man env`, `man printenv`, `man tty` și `man ps`

## Terminale {/* #terminals */}

Pe vremuri, un calculator era folosit în comun de mulți utilizatori. Fiecare avea un **terminal**: o tastatură și un
ecran (sau o imprimantă), fără procesor, legate printr-un cablu de calculator. Aceste terminale erau _TeleTypes_
(teleimprimatoare), de aceea Linux încă numește un terminal **TTY**.

![Un mainframe, multe terminale](./images/mainframe-terminals.svg)

Terminalele doar trimiteau tastele către calculator și afișau ce primeau înapoi: toate programele rulau pe mainframe.

Astăzi, nucleul îi dă fiecărui program care rulează într-un terminal un **dispozitiv de terminal**, un fișier special
din `/dev`. Programul citește tastele din el și scrie textul în el, prin descriptorii de fișier `0`, `1` și `2`.

| Dispozitiv                      | Ce este                                                                                                       | În `ps`                              |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------ |
| `/dev/tty1`, `/dev/tty2`, ...   | **terminalele virtuale** ale nucleului: fiecare folosește ecranul și tastatura calculatorului, pe rând        | `tty1`                               |
| `/dev/pts/0`, `/dev/pts/1`, ... | **pseudoterminalele**: câte unul pentru fiecare fereastră sau tab de terminal și pentru fiecare conexiune SSH | `pts/0`                              |
| `/dev/tty`                      | nu este un terminal separat: o **scurtătură** către terminalul procesului care îl deschide                    | niciodată: `ps` îl arată pe cel real |

### Terminale virtuale {/* #virtual-terminals */}

Un calculator de azi are un singur ecran și o singură tastatură, dar nucleul le face să arate ca mai multe terminale:
**terminalele virtuale** (*virtual terminals*). Fiecare funcționează ca unul dintre terminalele de odinioară, cu propria
autentificare și propriile programe, însă pe ecran apare doar unul la un moment dat.

![Terminale virtuale](./images/virtual-terminals.svg)

În imaginea de mai sus, pe `/dev/tty3`, `agetty` a afișat promptul de autentificare, iar după autentificare shell-ul
lui `student`, `bash`, folosește același terminal. Și interfața grafică rulează într-unul dintre terminalele virtuale,
de obicei în primul sau în al doilea. Înainte să plecați din ea, aflați în care, ca să știți cum vă întoarceți.
Rulați într-un terminal din Sway:

```shell-session
[student@fedora ~]$ loginctl show-session $XDG_SESSION_ID -p VTNr
VTNr=2
```

`loginctl` îi cere lui `systemd` informații despre sesiunea voastră: în cazul de față, Sway rulează în al doilea
terminal virtual, `/dev/tty2`. <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F&lt;n&gt;</kbd> comută pe terminalul virtual `n`:

| Combinație de taste                                            | Unde ajungeți                                                      |
| -------------------------------------------------------------- | ------------------------------------------------------------------ |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F3</kbd> ... <kbd>F6</kbd> | un terminal în mod text, `/dev/tty3` ... `/dev/tty6`               |
| <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F2</kbd>                   | înapoi în Sway, dacă `VTNr` este `2` (<kbd>F1</kbd> dacă este `1`) |

Într-un terminal în mod text, un program numit `agetty` așteaptă un utilizator. Autentificați-vă cu utilizatorul și
parola: `login` le verifică și pornește shell-ul, `bash`.

```shell-session
fedora login: student
Password:
[student@fedora ~]$ tty
/dev/tty3
[student@fedora ~]$ exit
```

- `tty` a afișat numele terminalului shell-ului: de data aceasta un terminal virtual, `/dev/tty3`.
- `exit` a închis shell-ul, iar `agetty` așteaptă o nouă autentificare.
- <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F2</kbd> vă duce înapoi în Sway, cu toate ferestrele exact cum le-ați lăsat: Sway
  a rulat în continuare cât ați lipsit.

:::caution

Într-o mașină virtuală **VirtualBox**, <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F3</kbd> este preluată de sistemul de
operare gazdă, nu de mașina virtuală. Folosiți în schimb <kbd>Host</kbd>+<kbd>F3</kbd> (tasta <kbd>Host</kbd> este de
obicei <kbd>Ctrl</kbd> din dreapta) și <kbd>Host</kbd>+<kbd>F2</kbd> ca să reveniți. Alte mașini virtuale au un meniu
din care trimiteți aceste taste.

:::

:::tip

Dacă nu știți unde este Sway, încercați <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F1</kbd> și <kbd>F2</kbd>. Una dintre ele
vă duce în Sway; cealaltă afișează un ecran de autentificare sau un terminal text.

:::

### Emulatoare de terminal {/* #terminal-emulators */}

Interfața grafică, Xorg sau Wayland (Sway este un compozitor Wayland), preia unul dintre terminalele virtuale și
desenează pe ecran prin _framebuffer_-ul nucleului. Aici, terminalul este o **aplicație grafică**, un **emulator de
terminal** (*terminal emulator*): `foot`, `kitty`, `ptyxis`, `alacritty`, `ghostty`, ... Fiecare fereastră a unui
emulator de terminal îi cere nucleului un **pseudoterminal** (*pseudo terminal*): deschide `/dev/ptmx`, iar nucleul
creează un nou `/dev/pts/<n>`.

![Interfața grafică și pseudoterminalele](./images/terminal-emulator.svg)

Un pseudoterminal are două capete. Emulatorul de terminal păstrează un capăt, **master**-ul, pe care îl citește și îl
scrie ca pe un fișier. Celălalt capăt, **slave**-ul, este fișierul `/dev/pts/<n>` și se comportă exact ca un terminal
adevărat. Când pornește shell-ul, emulatorul redirectează `/dev/pts/<n>` ca `0`, `1` și `2` ale shell-ului.

![Un pseudoterminal](./images/pseudo-terminal.svg)

Emulatorul scrie în master tastele pe care le apăsați, iar shell-ul le citește din slave. Ce scrie shell-ul în slave
iese prin master, iar emulatorul desenează în fereastra lui. Shell-ul nu știe că există o fereastră: el vede doar un
terminal.

```shell-session
[student@fedora ~]$ tty
/dev/pts/0
[student@fedora ~]$ ps
    PID TTY          TIME CMD
   2817 pts/0    00:00:00 bash
   3104 pts/0    00:00:00 ps
[student@fedora ~]$ ls /dev/pts
0  1  ptmx
[student@fedora ~]$ ls -l /proc/$$/fd/0
lrwx------. 1 student student 64 Oct 20 10:02 /proc/2817/fd/0 -> /dev/pts/0
```

- Shell-ul rulează în prima fereastră de terminal, `/dev/pts/0`, iar `ps` a afișat doar procesele acestui terminal.
- Sunt deschise două ferestre, deci există două pseudoterminale, `0` și `1`.
- Intrarea standard a shell-ului este pseudoterminalul, cum ați văzut în laboratorul 03.

:::tip

Un pseudoterminal este un fișier: ce scrieți în el apare în fereastra terminalului respectiv. Cu două terminale
deschise, `echo hello > /dev/pts/1` rulat în primul scrie `hello` în al doilea.

:::

## Semnale {/* #signals */}

Un **semnal** (*signal*) este un mesaj scurt pe care sistemul de operare i-l trimite unui proces: un **număr**, cu un
nume care începe cu `SIG`. Când sosește un semnal, procesul se oprește din ce făcea și execută **acțiunea implicită** a
semnalului sau, dacă are una, propria **rutină de tratare a semnalului** (*signal handler*), apoi își continuă
treaba.

| Acțiune implicită | Ce se întâmplă cu procesul                                                   |
| ----------------- | ---------------------------------------------------------------------------- |
| _Term_            | se încheie                                                                   |
| _Core_            | se încheie și lasă o copie a memoriei sale (un _core dump_), pentru depanare |
| _Stop_            | este pus pe pauză, până primește `SIGCONT`                                   |
| _Cont_            | își continuă execuția, dacă era oprit; altfel nu se întâmplă nimic           |
| _Ign_             | nimic, semnalul este ignorat                                                 |

:::info

Pe Fedora, fișierele core dump nu apar în directorul curent: le păstrează `systemd-coredump`. `coredumpctl list` le
afișează, cel mai nou la final.

:::

Semnalele pe care le veți folosi cel mai des:

| Număr | Semnal    | Acțiune implicită | Se trimite când                                                          | Poate fi tratat?                 |
| ----- | --------- | ----------------- | ------------------------------------------------------------------------ | -------------------------------- |
| `1`   | `SIGHUP`  | Term              | s-a închis terminalul (_hang up_)                                        | da                               |
| `2`   | `SIGINT`  | Term              | ați apăsat <kbd>Ctrl</kbd>+<kbd>C</kbd> (_interrupt_)                    | da                               |
| `3`   | `SIGQUIT` | Core              | ați apăsat <kbd>Ctrl</kbd>+<kbd>\\</kbd>                                 | da                               |
| `9`   | `SIGKILL` | Term              | cineva vrea ca procesul să se încheie **acum**                           | **nu**                           |
| `15`  | `SIGTERM` | Term              | cineva îi cere procesului să se încheie; semnalul implicit al lui `kill` | da                               |
| `18`  | `SIGCONT` | Cont              | `fg` sau `bg` continuă un job oprit                                      | da, dar procesul continuă oricum |
| `19`  | `SIGSTOP` | Stop              | cineva vrea ca procesul să se oprească **acum**                          | **nu**                           |
| `20`  | `SIGTSTP` | Stop              | ați apăsat <kbd>Ctrl</kbd>+<kbd>Z</kbd>                                  | da                               |
| `21`  | `SIGTTIN` | Stop              | un proces din background a încercat să citească din terminal             | da                               |

Numerele de la `18` la `21` sunt valabile pe calculatoarele x86 și ARM; alte procesoare folosesc alte numere. În
comenzi folosiți **numele**, `kill -CONT`, nu `kill -18`: ele merg peste tot. Lista completă se găsește în
`man 7 signal`.

### Trimiterea unui semnal: `kill` {/* #sending-a-signal-kill */}

În ciuda numelui, `kill` **trimite un semnal**. Doar `SIGTERM`, semnalul implicit, îi cere procesului să se încheie.

| Comandă                  | Ce face                                                                                         |
| ------------------------ | ----------------------------------------------------------------------------------------------- |
| `kill -l`                | Listează toate semnalele, cu numerele lor                                                       |
| `kill -l <NUMBER>`       | Afișează numele unui semnal: `kill -l 15` afișează `TERM`                                       |
| `kill <PID>`             | Îi trimite procesului `SIGTERM`, semnalul implicit                                              |
| `kill -KILL <PID>`       | Trimite `SIGKILL`; `kill -9 <PID>` și `kill -SIGKILL <PID>` fac același lucru                   |
| `kill -STOP <PID>`       | Oprește procesul                                                                                |
| `kill -CONT <PID>`       | Continuă procesul oprit                                                                         |
| `kill <PID1> <PID2> ...` | Trimite semnalul (`SIGTERM` sau cel pe care îl dați) mai multor procese                         |
| `kill %<N>`              | Trimite semnalul job-ului `N` al acestui shell (vedeți [job-urile](#foreground-and-background)) |

Pornim `sleep 1000` în al doilea terminal și îi trimitem semnale din primul:

```shell-session
[student@fedora ~]$ pgrep sleep
3150
[student@fedora ~]$ kill -STOP 3150
[student@fedora ~]$ ps -o pid,stat,cmd -p 3150
    PID STAT CMD
   3150 T    sleep 1000
[student@fedora ~]$ kill -CONT 3150
[student@fedora ~]$ ps -o pid,stat,cmd -p 3150
    PID STAT CMD
   3150 S    sleep 1000
[student@fedora ~]$ kill 3150
[student@fedora ~]$ ps -o pid,stat,cmd -p 3150
    PID STAT CMD
```

- `SIGSTOP` a pus `sleep` pe pauză: starea lui a devenit `T` (oprit). Al doilea shell a afișat
  `[1]+  Stopped (signal)` și a luat înapoi terminalul, așa că `sleep` a pierdut `+`-ul din foreground: acum este un
  job în background.
- `SIGCONT` l-a făcut să continue, tot în background: așteaptă din nou (`S`).
- `SIGTERM` l-a încheiat: `ps` nu mai găsește niciun proces cu acest PID, iar al doilea shell afișează
  `[1]+  Terminated` înainte de următorul prompt.

:::caution

Folosiți `kill -KILL` doar când `kill` simplu nu merge. `SIGTERM` îi lasă programului timp să facă ordine înainte să se
încheie (să-și salveze fișierele, să-și șteargă fișierele temporare), pe când `SIGKILL` nu-i dă nicio șansă.

:::

### Taste care trimit semnale {/* #keys-that-send-signals */}

Terminalul transformă unele taste în semnale pentru procesul care rulează în **foreground** (*în prim-plan*), adică
cel care citește tastatura:

| Combinație de taste           | Trimite       | Ce se întâmplă, implicit                                                                                        |
| ----------------------------- | ------------- | --------------------------------------------------------------------------------------------------------------- |
| <kbd>Ctrl</kbd>+<kbd>C</kbd>  | `SIGINT`      | job-ul din foreground se încheie                                                                                |
| <kbd>Ctrl</kbd>+<kbd>\\</kbd> | `SIGQUIT`     | job-ul din foreground se încheie, iar sistemul salvează un core dump                                            |
| <kbd>Ctrl</kbd>+<kbd>Z</kbd>  | `SIGTSTP`     | job-ul din foreground este oprit, iar shell-ul afișează promptul (vedeți [mai jos](#foreground-and-background)) |
| <kbd>Ctrl</kbd>+<kbd>D</kbd>  | niciun semnal | la începutul unei linii, _sfârșit de fișier_ (*end of file*): programul nu mai citește nimic                    |

```shell-session
[student@fedora ~]$ sleep 100
^C
[student@fedora ~]$ sleep 100
^\Quit (core dumped)
[student@fedora ~]$ sleep 100
^Z
[1]+  Stopped                 sleep 100
```

:::info

<kbd>Ctrl</kbd>+<kbd>D</kbd> la promptul shell-ului înseamnă sfârșitul intrării **lui**: shell-ul se încheie, iar
fereastra terminalului se închide.

:::

### Tratarea unui semnal: `trap` {/* #handling-a-signal-trap */}

Un program poate înlocui acțiunea implicită a unui semnal cu propria **rutină de tratare**: o bucată din codul lui care
rulează la sosirea semnalului, în locul acțiunii implicite. Un script `bash` definește o rutină de tratare cu `trap`,
care rulează o comandă sau o funcție. Creați fișierul `~/lab04/stubborn.sh` cu `nano`:

```bash
#!/bin/bash

# the signal handler
function no_interruptions_please () {
    echo "No interruptions please"
}

# register the signal handler
trap no_interruptions_please SIGINT

while true; do
    echo "working"
    sleep 1
done
```

```shell-session
[student@fedora lab04]$ bash stubborn.sh
working
working
^CNo interruptions please
working
^CNo interruptions please
working
^\Quit (core dumped)
```

- Scriptul a scris `working` în fiecare secundă, la nesfârșit.
- <kbd>Ctrl</kbd>+<kbd>C</kbd> a trimis `SIGINT`: scriptul și-a rulat rutina de tratare, a afișat mesajul și a
  continuat să lucreze.
- <kbd>Ctrl</kbd>+<kbd>\\</kbd> a trimis `SIGQUIT`, pentru care nu există o rutină de tratare: scriptul s-a încheiat.

| Comandă                     | Ce face                                                                              |
| --------------------------- | ------------------------------------------------------------------------------------ |
| `trap '<command>' <SIGNAL>` | Rulează `command` când sosește `SIGNAL`; ghilimelele fac din ea **un singur** cuvânt |
| `trap '' <SIGNAL>`          | **Ignoră** semnalul                                                                  |
| `trap - <SIGNAL>`           | Revine la acțiunea implicită                                                         |
| `trap -p`                   | Afișează rutinele de tratare                                                         |

:::info

`trap` păstrează rutina de tratare ca **text**, iar shell-ul rulează acest text la sosirea semnalului, ca și cum l-ați
tasta atunci. Ghilimelele decid **când** se înlocuiește o variabilă din el: între ghilimele simple, abia la sosirea
semnalului; între ghilimele duble, imediat, când rulați `trap`.

:::

:::info

`SIGKILL` și `SIGSTOP` nu pot fi tratate sau ignorate: `trap` nu le poate schimba. De aceea `kill -KILL` încheie
întotdeauna un proces.

:::

## Foreground și background {/* #foreground-and-background */}

Un terminal are **un singur** job în **foreground**: acesta citește tastatura și primește semnalele tastelor, iar
shell-ul așteaptă să se încheie înainte să afișeze din nou promptul. Toate comenzile rulate până acum au rulat în
foreground.

Shell-ul poate porni comenzi și în **background** (*în fundal*). Acestea se numesc **job-uri**: shell-ul nu le
așteaptă și afișează imediat promptul, așa că ele rulează în același timp cu comenzile pe care le tastați. Un job este
fie _în rulare_ (*running*), fie _oprit_ (*stopped*).

![Foreground și background](./images/fg-and-bg.svg)

O comandă pornește în foreground (`cmd`) sau în background (`cmd &`). <kbd>Ctrl</kbd>+<kbd>Z</kbd> oprește procesul
din foreground și îl mută în background, `bg` continuă în background un job oprit, iar `fg` aduce un job înapoi în
foreground. Restul secțiunii le arată pe rând.

### Pornirea unui job: `&` {/* #starting-a-job- */}

Puneți `&` la finalul unei comenzi ca s-o rulați în background:

```shell-session
[student@fedora ~]$ sleep 100 &
[1] 4242
[student@fedora ~]$ sleep 200 &
[2] 4250
[student@fedora ~]$ jobs
[1]-  Running                 sleep 100 &
[2]+  Running                 sleep 200 &
[student@fedora ~]$ echo $!
4250
[student@fedora ~]$ kill %1
[student@fedora ~]$
[1]-  Terminated              sleep 100
```

- `[1]` este **ID-ul job-ului** (*job ID*), care există doar în acest shell; `4242` este **PID-ul**, valabil în tot
  sistemul.
- `jobs` a listat job-urile acestui shell: `+` marchează job-ul curent (ultimul), iar `-` pe cel dinainte.
- `$!` este PID-ul ultimului job pornit cu `&`.
- `%1` înseamnă _job-ul 1_: `kill %1` i-a trimis `SIGTERM`, iar shell-ul a anunțat că s-a încheiat când a afișat
  următorul prompt.

| Comandă     | Ce face                                                              |
| ----------- | -------------------------------------------------------------------- |
| `command &` | Rulează `command` în background, ca job                              |
| `jobs`      | Listează job-urile acestui shell                                     |
| `jobs -l`   | Le listează împreună cu PID-urile lor                                |
| `fg %<N>`   | Aduce job-ul `N` în **foreground** (și îl continuă, dacă este oprit) |
| `bg %<N>`   | Continuă în **background** job-ul **oprit** `N`                      |
| `kill %<N>` | Trimite `SIGTERM` job-ului `N`                                       |
| `fg`, `bg`  | Fără `%<N>`, lucrează cu job-ul curent, cel marcat cu `+`            |

:::caution

Un job scrie tot în același terminal, așa că rezultatul lui se amestecă cu comenzile pe care le tastați. Redirectați-i
ieșirea, de exemplu `find / -name passwd > found.txt 2> /dev/null &`.

:::

### Oprire și continuare: `fg` și `bg` {/* #stopping-and-continuing-fg-and-bg */}

O comandă care rulează în foreground poate fi mutată ulterior în background:

1. apăsați <kbd>Ctrl</kbd>+<kbd>Z</kbd>: comanda se oprește (`SIGTSTP`), iar shell-ul îi afișează ID-ul de job, de
   exemplu `[1]+  Stopped`, și afișează promptul;
2. aflați ID-ul job-ului cu `jobs`;
3. rulați `bg %<N>`: job-ul își continuă execuția (`SIGCONT`) în background.

:::tip
`fg %<N>` îl aduce înapoi în foreground.
:::

```shell-session
[student@fedora ~]$ sleep 100 > /dev/null
^Z
[1]+  Stopped                 sleep 100 > /dev/null
[student@fedora ~]$ jobs
[1]+  Stopped                 sleep 100 > /dev/null
[student@fedora ~]$ bg %1
[1]+ sleep 100 > /dev/null &
[student@fedora ~]$ jobs
[1]+  Running                 sleep 100 > /dev/null &
[student@fedora ~]$ fg %1
sleep 100 > /dev/null
^C
```

- După <kbd>Ctrl</kbd>+<kbd>Z</kbd>, `sleep` s-a oprit, iar shell-ul a afișat promptul.
- `bg` l-a făcut să continue în background (shell-ul l-a afișat cu un `&` la final).
- `fg` l-a adus înapoi în foreground: shell-ul îl așteaptă din nou, iar <kbd>Ctrl</kbd>+<kbd>C</kbd> ajunge la el.

:::tip

<kbd>Ctrl</kbd>+<kbd>Z</kbd> vă ajută când ați uitat `&` sau când vreți să lăsați puțin deoparte un program, de exemplu
`nano` sau `less`, să rulați o comandă și apoi să vă întoarceți cu `fg`.

:::

### Job-uri care citesc tastatura {/* #jobs-that-read-the-keyboard */}

Doar procesul din foreground poate citi tastatura. Un job care încearcă s-o citească primește `SIGTTIN` și este
**oprit**:

```shell-session
[student@fedora ~]$ cat &
[1] 4321
[student@fedora ~]$
[1]+  Stopped                 cat
[student@fedora ~]$ fg
cat
hello
hello
^D
```

Fără parametri, `cat` citește tastatura, așa că s-a oprit imediat. `fg` l-a adus în foreground, unde poate citi: a
afișat înapoi fiecare linie, până la <kbd>Ctrl</kbd>+<kbd>D</kbd>.

:::info

Un shell care mai are job-uri oprite nu se închide din prima: `exit` afișează `There are stopped jobs.` și abia al
doilea `exit` îl închide (și încheie job-urile).

:::

## Sesiuni și grupuri de procese {/* #sessions-and-process-groups */}

Nucleul grupează procesele unui terminal pe două niveluri:

| Grup                                  | Ce este                                                                                            | ID-ul lui: PID-ul **liderului**            | Liderul                                       |
| ------------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------ | --------------------------------------------- |
| **grup de procese** (*process group*) | un **job**: toate procesele unei linii de comandă; `sleep 100 \| cat` este un grup de două procese | `PGID`: primul proces din linia de comandă | **liderul grupului**                          |
| **sesiune** (*session*)               | toate grupurile de procese ale **unui terminal**                                                   | `SID`, PID-ul shell-ului                   | **liderul sesiunii**: shell-ul, `s` în `STAT` |

Terminalul este **terminalul de control** (*controlling terminal*) al sesiunii. Intrarea lui și semnalele tastelor
(<kbd>Ctrl</kbd>+<kbd>C</kbd>, <kbd>Ctrl</kbd>+<kbd>Z</kbd>, ...) merg la **grupul de procese din foreground**, deci
ajung la **fiecare** proces al job-ului din foreground. În coloana `STAT` a lui `ps`, `+` marchează procesele din
grupul din foreground.

```shell-session
[student@fedora ~]$ echo $$
3000
[student@fedora ~]$ sleep 100 | cat &
[1] 4243
[student@fedora ~]$ ps -o pid,ppid,pgid,sid,tty,stat,comm
    PID    PPID    PGID     SID TT       STAT COMMAND
   3000    2990    3000    3000 pts/0    Ss   bash
   4242    3000    4242    3000 pts/0    S    sleep
   4243    3000    4242    3000 pts/0    S    cat
   4250    3000    4250    3000 pts/0    R+   ps
```

- `bash` este liderul sesiunii: PID-ul lui este `SID`-ul tuturor proceselor din terminal și are un `s` în `STAT`.
- `sleep` și `cat` formează un singur job, deci un singur grup: `4242`, PID-ul lui `sleep`, primul proces al job-ului.
- `ps` rulează în foreground (`+`), într-un grup separat.

### Închiderea terminalului: `SIGHUP` și `nohup` {/* #closing-the-terminal-sighup-and-nohup */}

Când se închide terminalul, nucleul îi trimite `SIGHUP` (_hang up_) liderului sesiunii, adică shell-ului. Shell-ul
trimite `SIGHUP` tuturor job-urilor sale, iar acestea se încheie. O comandă pornită cu **`nohup`** ignoră `SIGHUP`,
așa că rulează în continuare:

```shell-session
[student@fedora ~]$ sleep 1000 &
[1] 4300
[student@fedora ~]$ nohup sleep 2000 > /dev/null &
[2] 4301
nohup: ignoring input
```

Închidem fereastra acestui terminal și căutăm cele două job-uri dintr-un alt terminal:

```shell-session
[student@fedora ~]$ pgrep -a sleep
4301 sleep 2000
[student@fedora ~]$ ps -o pid,ppid,sid,tty,comm -p 4301
    PID    PPID     SID TT       COMMAND
   4301       1    3000 ?        sleep
```

- `sleep 1000` a primit `SIGHUP` și s-a încheiat.
- `sleep 2000` l-a ignorat și rulează în continuare, fără terminal (`?`). Părintele lui s-a încheiat, așa că a fost
  adoptat: noul părinte este procesul cu PID-ul `1` sau un proces care adoptă orfanii, cum este `systemd --user`.

:::info

Dacă nu-i redirectați ieșirea, `nohup` o scrie în fișierul `nohup.out`, pentru că terminalul nu va mai exista:
`nohup: ignoring input and appending output to 'nohup.out'`.

:::

:::caution

Dacă shell-ul este omorât cu `SIGKILL`, nu mai apucă să trimită `SIGHUP` job-urilor sale: acestea rulează în
continuare, fără terminal, chiar și fără `nohup`.

:::

## Prioritatea proceselor: `nice` și `renice` {/* #process-priority-nice-and-renice */}

Când vor să ruleze mai multe procese decât există procesoare, **planificatorul** (_scheduler_, partea din kernel care
alege ce proces rulează în continuare) împarte timpul procesoarelor între ele. **Niceness**-ul unui proces îi spune
cum: un număr de la `-20` la `19`, implicit `0`, pe care un copil îl moștenește de la părinte. Un proces mai **nice**
(cu un număr mai mare) are o **prioritate mai mică**: primește mai puțin timp de procesor când îl vor și alte procese.

Gândiți-vă la coada de la automatul de cafea: o persoană politicoasă îi lasă pe ceilalți să treacă înainte, dar tot
primește o cafea când nu mai așteaptă nimeni.

| Comandă                  | Ce face                                                                             |
| ------------------------ | ----------------------------------------------------------------------------------- |
| `nice`                   | Afișează niceness-ul shell-ului                                                     |
| `nice -n <N> <COMMAND>`  | Rulează comanda cu un niceness mai mare cu `N`; `nice <COMMAND>` adaugă `10`        |
| `renice -n <N> -p <PID>` | Setează la `N` niceness-ul unui proces care rulează                                 |
| `ps -o pid,ni,pcpu,comm` | Arată niceness-ul (`NI`) și partea din procesor (`%CPU`) de la pornirea procesului  |
| `top -p <PID1>,<PID2>`   | Arată niceness-ul (`NI`) și partea din procesor (`%CPU`) acum, la fiecare 3 secunde |

`yes` afișează `y` la nesfârșit, așa că vrea mereu procesorul. `taskset -c 0` rulează ambele copii doar pe primul
procesor, ca să concureze. După câteva secunde:

```shell-session
[student@fedora ~]$ nice
0
[student@fedora ~]$ taskset -c 0 yes > /dev/null &
[1] 5100
[student@fedora ~]$ taskset -c 0 nice -n 10 yes > /dev/null &
[2] 5101
[student@fedora ~]$ ps -o pid,ni,pcpu,stat,comm -p 5100,5101
    PID  NI %CPU STAT COMMAND
   5100   0 90.2 R    yes
   5101  10  9.6 RN   yes
[student@fedora ~]$ renice -n 15 -p 5101
5101 (process ID) old priority 10, new priority 15
[student@fedora ~]$ renice -n 10 -p 5101
renice: failed to set priority for 5101 (process ID): Permission denied
[student@fedora ~]$ kill %1 %2
```

- `nice -n 10` a pornit al doilea `yes` cu niceness-ul `10`: a primit cam o zecime din procesor, iar `N` din `STAT` îl
  marchează ca mai nice.
- `renice` i-a mărit niceness-ul la `15`, dar nu l-a putut coborî înapoi la `10`.

:::caution

Un utilizator poate doar să **mărească** niceness-ul proceselor sale. Ca să-l micșorați, chiar și înapoi la valoarea
veche, aveți nevoie de `root` (`sudo renice`).

:::

:::note

Porniți procesele pe care le comparați din **același** terminal: kernelul împarte întâi procesorul între sesiuni (vedeți
[Sesiuni și grupuri de procese](#sessions-and-process-groups)) și abia apoi între procesele fiecărei sesiuni, după
niceness.

:::

## Variabile de mediu {/* #environment-variables */}

Fiecare proces are un **mediu** (*environment*): o listă de variabile, fiecare scrisă ca `NAME=value`. Programele îl
citesc ca să se configureze: `HOME` le spune care este directorul utilizatorului, `LANG` care este limba, iar `PATH`
unde să caute programe. Numele țin cont de majuscule și minuscule (`HOME` și `home` sunt variabile diferite) și, prin
convenție, se scriu cu **MAJUSCULE**.

Un proces își **primește** mediul de la părinte când pornește: de obicei o **copie** a mediului părintelui. De acolo
înainte, cele două sunt separate: o schimbare într-unul nu ajunge în celălalt.

| Comandă           | Ce face                                                                 |
| ----------------- | ----------------------------------------------------------------------- |
| `printenv`        | Afișează toate variabilele de mediu                                     |
| `printenv <NAME>` | Afișează valoarea unei variabile                                        |
| `env`             | Afișează toate variabilele de mediu, ca `printenv`                      |
| `echo $NAME`      | **Shell-ul** înlocuiește `$NAME` cu valoarea ei, apoi `echo` o afișează |

```shell-session
[student@fedora ~]$ printenv HOME
/home/student
[student@fedora ~]$ echo "I am $USER, my shell is $SHELL"
I am student, my shell is /bin/bash
[student@fedora ~]$ env | wc -l
35
```

### Variabile de shell și `export` {/* #shell-variables-and-export */}

Shell-ul are două feluri de variabile:

- **variabile de shell**: există doar în interiorul acestui shell;
- **variabile de mediu**: fac parte din mediu, deci fiecare comandă pornită din acest shell primește o copie a lor.

| Sintaxă              | Ce face                                                                                                              |
| -------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `NAME=value`         | Creează o **variabilă de shell** sau schimbă valoarea unei variabile existente                                       |
| `export NAME`        | Face din variabilă o **variabilă de mediu**: o primește fiecare comandă pornită **de acum înainte**                  |
| `export NAME=value`  | Ambele deodată                                                                                                       |
| `NAME=value command` | O variabilă de mediu **doar pentru** `command`; shell-ul n-o păstrează                                               |
| `unset NAME`         | Șterge variabila, din shell și din mediu                                                                             |
| `$NAME`              | Shell-ul îl înlocuiește cu valoarea variabilei sau cu nimic, dacă variabila nu există                                |
| `${NAME}`            | La fel, dar cu limite clare: `"${NAME}_old"` este valoarea urmată de `_old`; `"$NAME_old"` este variabila `NAME_old` |

```shell-session
[student@fedora ~]$ GREETING=hello
[student@fedora ~]$ echo $GREETING
hello
[student@fedora ~]$ bash -c 'echo "child: $GREETING"'
child:
[student@fedora ~]$ export GREETING
[student@fedora ~]$ bash -c 'echo "child: $GREETING"'
child: hello
[student@fedora ~]$ unset GREETING
[student@fedora ~]$ echo "[$GREETING]"
[]
```

- `GREETING=hello` a creat o variabilă de shell, iar shell-ul a înlocuit `$GREETING` cu `hello`.
- `bash -c '...'` pornește un shell **nou**, un copil, care rulează textul dintre ghilimele. Copilul nu a primit
  `GREETING`, pentru că variabila nu făcea parte din mediu.
- După `export`, copilul a primit o copie a variabilei.
- După `unset`, variabila nu mai există, iar `$GREETING` a fost înlocuit cu nimic.

:::danger

**Fără spații** în jurul lui `=`. `GREETING = hello` rulează comanda `GREETING`, cu parametrii `=` și `hello`:
`bash: GREETING: command not found`. Puneți valoarea între ghilimele când conține spații: `GREETING="good morning"`.

:::

:::info

Un proces își poate schimba doar **propriul** mediu și mediul copiilor pe care îi pornește **după** aceea. Un copil nu
poate schimba niciodată o variabilă a părintelui: de aceea `export` și `unset` sunt comenzi ale shell-ului, nu
programe.

:::

### O variabilă pentru o singură comandă {/* #a-variable-for-one-command */}

Scris **înaintea** unei comenzi, `NAME=value` pune variabila doar în mediul acelei comenzi:

```shell-session
[student@fedora ~]$ date +%H:%M
11:47
[student@fedora ~]$ TZ=Asia/Tokyo date +%H:%M
18:47
[student@fedora ~]$ echo "[$TZ]"
[]
[student@fedora ~]$ ls /nope
ls: cannot access '/nope': No such file or directory
[student@fedora ~]$ LANG=ro_RO.UTF-8 ls /nope
ls: nu se poate accesa '/nope': Fișier sau director inexistent
```

- `TZ` (_time zone_, fusul orar) a schimbat fusul orar doar pentru acel `date`; shell-ul nu l-a păstrat.
- `LANG` a schimbat limba mesajelor lui `ls` (dacă limba română este instalată).

### Variabile definite de sistem {/* #variables-defined-by-the-system */}

Când apare promptul, shell-ul are deja multe variabile, definite la autentificare sau de fișierele lui de pornire:

| Variabilă       | Valoare                                                                                     |
| --------------- | ------------------------------------------------------------------------------------------- |
| `HOME`          | directorul utilizatorului, `~`                                                              |
| `USER`          | numele de utilizator                                                                        |
| `SHELL`         | shell-ul utilizatorului, din `/etc/passwd`                                                  |
| `PWD`, `OLDPWD` | directorul curent și cel anterior (`cd -` merge în `OLDPWD`)                                |
| `PATH`          | directoarele cu programe, separate prin `:` (vedeți [Căutarea în `PATH`](#the-path-search)) |
| `LANG`          | limba și codificarea caracterelor                                                           |
| `PS1`           | promptul; o **variabilă de shell**, neexportată                                             |

:::tip

`PS1` este textul promptului, cu câteva secvențe speciale: `\u` este utilizatorul, `\h` calculatorul, `\w` directorul
curent, iar `\$` este `$` (sau `#` pentru `root`). Încercați `PS1='\u in \w \$ '`. Schimbarea ține până închideți
terminalul.

:::

### Parametri speciali: `$?`, `$$` și `$!` {/* #special-parameters---and- */}

Shell-ul mai definește câteva valori, pe care le puteți doar citi:

| Parametru | Valoare                                                                               |
| --------- | ------------------------------------------------------------------------------------- |
| `$?`      | **codul de ieșire** al ultimei comenzi: `0` înseamnă _succes_, orice altceva o eroare |
| `$$`      | PID-ul shell-ului                                                                     |
| `$!`      | PID-ul job-ului trimis cel mai recent în background, cu `&` sau `bg`                  |

```shell-session
[student@fedora ~]$ ls /nope
ls: cannot access '/nope': No such file or directory
[student@fedora ~]$ echo $?
2
[student@fedora ~]$ echo $?
0
```

`ls` a eșuat, cu codul de ieșire `2`. Al doilea `echo $?` a afișat codul de ieșire al primului `echo`, care a reușit:
`$?` se schimbă după **fiecare** comandă.

## Linia de comandă {/* #the-command-line */}

Înainte să pornească o comandă, shell-ul citește toată linia și o împarte în părți:

```shell-session
[student@fedora lab04]$ LANG=C sort -r "$HOME/my notes.txt" my\ list.txt *.csv > sorted.txt 2> errors.txt
```

| Parte       | În exemplu                                            | Ce este                                                                                               |
| ----------- | ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| atribuiri   | `LANG=C`                                              | cuvinte `NAME=value` **de la început**: variabile doar pentru această comandă                         |
| comanda     | `sort`                                                | primul cuvânt care nu este o atribuire sau o redirectare                                              |
| parametrii  | `-r`, `"$HOME/my notes.txt"`, `my\ list.txt`, `*.csv` | tot restul: opțiuni, nume de fișiere, texte                                                           |
| redirectări | `> sorted.txt`, `2> errors.txt`                       | o redirectare și cuvântul de după ea; sunt pentru shell, nu pentru comandă, și pot apărea **oriunde** |

Apoi, pas cu pas, shell-ul:

1. **împarte** linia în cuvinte la spații, cu excepția celor dintre ghilimele și a celor de după un `\`;
2. **pune deoparte** atribuirile și redirectările;
3. **înlocuiește** `$NAME` și `~` cu valorile lor;
4. **împarte** din nou valorile variabilelor care nu erau între ghilimele;
5. **expandează globurile** (`*.csv`) în numele fișierelor care se potrivesc;
6. **elimină** ghilimelele și `\`;
7. pregătește redirectările și **rulează** comanda, cu cuvintele rămase drept parametri.

`sort` primește 5 parametri: `-r`, `/home/student/my notes.txt`, `my list.txt`, `a.csv` și `b.csv`. Nu vede niciodată
ghilimelele, `$`, `*` sau redirectările.

:::tip

Ca să vedeți cuvintele pe care le primește o comandă, folosiți `printf '[%s]\n'` în locul comenzii: afișează fiecare
parametru între paranteze drepte, pe câte o linie.

```shell-session
[student@fedora lab04]$ printf '[%s]\n' -r "$HOME/my notes.txt" my\ list.txt *.csv
[-r]
[/home/student/my notes.txt]
[my list.txt]
[a.csv]
[b.csv]
```

:::

### Ordinea redirectărilor {/* #the-order-of-redirects */}

Redirectările pot fi scrise oriunde în linie, chiar și înaintea comenzii, iar shell-ul le aplică **de la stânga la
dreapta**:

```shell-session
[student@fedora lab04]$ 2> errors.txt ls > list.txt /nope .
[student@fedora lab04]$ ls /nope > all.txt 2>&1
[student@fedora lab04]$ ls /nope 2>&1 > all.txt
ls: cannot access '/nope': No such file or directory
```

- Prima linie este echivalentă cu `ls /nope . > list.txt 2> errors.txt`.
- `> all.txt 2>&1`: întâi `1` merge în `all.txt`, apoi `2` merge unde merge `1` **acum**, deci tot în `all.txt`.
- `2>&1 > all.txt`: întâi `2` merge unde merge `1` în acel moment, adică pe **ecran**, apoi doar `1` se schimbă în
  `all.txt`. Eroarea a rămas pe ecran.

## Ghilimele și caracterul `\` {/* #quoting-and-escaping */}

Unele caractere au o semnificație specială pentru shell: spațiul, `$`, `*`, `?`, `[`, `{`, `~`, `>`, `<`, `|`, `&`,
`;`, `#`, `'`, `"` și `\`. **Ghilimelele** și `\` le anulează semnificația specială:

| Scris ca | Ce face                                                                                                                           |
| -------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `'...'`  | **ghilimele simple**: tot ce e înăuntru este text simplu, nu se înlocuiește nimic                                                 |
| `"..."`  | **ghilimele duble**: `$NAME` se înlocuiește în continuare, dar rezultatul rămâne **un singur** cuvânt; globurile nu se expandează |
| `\`      | următorul caracter este text simplu: `\ ` este un spațiu care nu desparte cuvinte, iar `\$` este un `$`                           |

Cu `NAME="Alice   Smith"` (trei spații), iată ce primește `echo`:

| Tastați                  | `echo` primește          | De ce                                                                  |
| ------------------------ | ------------------------ | ---------------------------------------------------------------------- |
| `echo $NAME`             | `Alice`, `Smith`         | fără ghilimele: înlocuit, apoi împărțit la spații                      |
| `echo "$NAME"`           | `Alice   Smith`          | ghilimele duble: înlocuit, **un singur** cuvânt, spațiile se păstrează |
| `echo '$NAME'`           | `$NAME`                  | ghilimele simple: nu se înlocuiește **nimic**                          |
| `echo \$NAME`            | `$NAME`                  | `\$`: `$` este doar un caracter                                        |
| `echo my\ file.txt`      | `my file.txt`            | `\ `: spațiul nu desparte cuvintele                                    |
| `echo "\$NAME is $NAME"` | `$NAME is Alice   Smith` | în `"..."`, `\$` este un `$`, iar `$NAME` se înlocuiește               |
| `echo "it's" 'say "hi"'` | `it's`, `say "hi"`       | fiecare fel de ghilimele îl protejează pe celălalt                     |
| `echo 'a\b'`             | `a\b`                    | în `'...'`, `\` este doar un caracter                                  |

```shell-session
[student@fedora ~]$ NAME="Alice   Smith"
[student@fedora ~]$ echo $NAME
Alice Smith
[student@fedora ~]$ echo "$NAME"
Alice   Smith
[student@fedora ~]$ printf '[%s]\n' $NAME
[Alice]
[Smith]
```

Observăm că `echo $NAME` a primit două cuvinte și le-a afișat cu un singur spațiu între ele: cele trei spații s-au
pierdut.

:::tip

Puneți **fiecare** variabilă între ghilimele duble, `"$NAME"`, dacă nu vreți neapărat s-o împărțiți în cuvinte. Un nume
de fișier cu spațiu, ținut într-o variabilă, strică o comandă scrisă fără ghilimele: `rm $FILE` cu
`FILE="my notes.txt"` încearcă să șteargă `my` și `notes.txt`.

:::

## Globbing {/* #globbing */}

Un **glob** este un tipar pentru nume de fișiere. Shell-ul îl înlocuiește cu numele fișierelor care se potrivesc, în
ordine alfabetică, înainte să pornească comanda. Pentru exemple folosim acest director:

```shell-session
[student@fedora glob]$ ls
docs  notes.txt  photo1.png  photo2.png  photo3.png  photoA.png  report.md  todo.txt
```

| Glob              | Se potrivește cu                                                           | `echo` primește                                        |
| ----------------- | -------------------------------------------------------------------------- | ------------------------------------------------------ |
| `*.txt`           | `*`: oricâte caractere, sau niciunul (dar nu `/`)                          | `notes.txt`, `todo.txt`                                |
| `photo?.png`      | `?`: exact un caracter                                                     | `photo1.png`, `photo2.png`, `photo3.png`, `photoA.png` |
| `photo[12].png`   | `[12]`: un caracter, `1` sau `2`                                           | `photo1.png`, `photo2.png`                             |
| `photo[0-9].png`  | `[0-9]`: un caracter din interval                                          | `photo1.png`, `photo2.png`, `photo3.png`               |
| `photo[!0-9].png` | `[!0-9]`: un caracter care **nu** este în interval (merge și `[^0-9]`)     | `photoA.png`                                           |
| `docs/**/*.txt`   | `**`: oricâte directoare, la orice adâncime (necesită `shopt -s globstar`) | `docs/2026/exam.txt`, `docs/plan.txt`                  |
| `{a,b,c}.pdf`     | `{...}`: câte un cuvânt pentru fiecare, **chiar dacă fișierul nu există**  | `a.pdf`, `b.pdf`, `c.pdf`                              |
| `*.pdf`           | niciun fișier nu se potrivește                                             | `*.pdf`, globul ca atare                               |

:::caution

Când niciun fișier nu se potrivește, `bash` îi dă comenzii globul **ca atare**: `ls *.pdf` afișează
`ls: cannot access '*.pdf': No such file or directory`. Alte shell-uri, cum este `zsh`, afișează o eroare și nu mai
rulează deloc comanda.

:::

:::info

- `*` și `?` nu se potrivesc cu `.` de la începutul unui fișier ascuns: `*` nu include `.bashrc`, dar `.*` îl include.
- `{...}` nu este un glob: generează cuvintele chiar dacă fișierele nu există, ceea ce e util ca să le creați, de
  exemplu `mkdir -p 2026/{jan,feb,mar}` sau `touch photo{4..6}.png` (`{4..6}` înseamnă `4 5 6`).
- `**` funcționează doar după `shopt -s globstar`; fără această opțiune este același lucru cu `*`.
- Între ghilimele, un glob este text simplu: `echo "*.txt"` afișează `*.txt`. Așa îi dați un tipar unei comenzi care
  știe singură să-l interpreteze, cum este `find . -name "*.txt"`.

:::

## Rularea unei comenzi {/* #running-a-command */}

### Comenzi interne și externe {/* #built-in-and-external-commands */}

Nu orice comandă este un program:

| Tip                              | Ce este                                                                                    | Exemple                                                             | Ajutor        |
| -------------------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------- | ------------- |
| comandă **internă** (*built-in*) | parte din shell: rulează **în interiorul** lui, fără un proces nou                         | `cd`, `export`, `unset`, `exit`, `jobs`, `fg`, `bg`, `trap`, `type` | `help <name>` |
|                                  | unele sunt interne doar ca să fie mai rapide și există și ca programe                      | `echo`, `printf`, `kill`, `pwd`                                     |               |
| comandă **externă**              | un fișier executabil de pe disc, găsit în `PATH`; shell-ul îl pornește ca **proces copil** | `ls`, `sort`, `grep`, `sleep`, `bash`                               | `man <name>`  |

`type` vă spune ce fel de comandă este:

```shell-session
[student@fedora ~]$ type cd
cd is a shell builtin
[student@fedora ~]$ type sort
sort is /usr/bin/sort
[student@fedora ~]$ type ls
ls is aliased to `ls --color=auto'
[student@fedora ~]$ type -a echo
echo is a shell builtin
echo is /usr/bin/echo
```

- `cd` este o comandă internă, iar `sort` este fișierul `/usr/bin/sort`.
- `ls` este un **alias**: un nume scurt pentru o altă linie de comandă, aici `ls --color=auto`.
- `-a` a afișat **toate** semnificațiile numelui: `echo` este o comandă internă și există și un program cu același
  nume. Shell-ul o folosește pe prima.

:::info

`cd`, `export`, `unset` și `exit` **trebuie** să fie interne: schimbă shell-ul însuși (directorul lui curent,
variabilele lui) sau îl opresc. Un program pornit de shell este un proces copil, iar un copil nu își poate schimba
părintele.

:::

### Căutarea în `PATH` {/* #the-path-search */}

Nucleul poate porni un program doar pornind de la **calea** lui. Când primul cuvânt este un nume, shell-ul trebuie să
găsească fișierul:

1. dacă cuvântul conține un `/`, este o cale: **absolută** (`/usr/bin/sort`) sau **relativă** la directorul curent
   (`./hello`, `bin/hello`, `../tools/hello`), folosită ca atare;
2. altfel, dacă este un alias sau o comandă internă, shell-ul o rulează singur;
3. altfel, shell-ul caută prin directoarele din variabila `PATH`, **de la stânga la dreapta**, și rulează **primul**
   fișier cu acel nume;
4. dacă niciun director nu îl conține: `command not found`.

```shell-session
[student@fedora ~]$ echo $PATH
/home/student/.local/bin:/home/student/bin:/usr/local/bin:/usr/bin
[student@fedora ~]$ cd ~/lab04
[student@fedora lab04]$ ls bin
hello
[student@fedora lab04]$ hello
bash: hello: command not found
[student@fedora lab04]$ bin/hello
Hello!
[student@fedora lab04]$ PATH="$PATH:$HOME/lab04/bin"
[student@fedora lab04]$ hello
Hello!
[student@fedora lab04]$ type hello
hello is /home/student/lab04/bin/hello
```

- Shell-ul **nu** caută în directorul curent, așa că `hello` simplu nu a fost găsit.
- `bin/hello` conține un `/`, deci este o cale, iar shell-ul l-a rulat.
- După ce am adăugat `~/lab04/bin` la finalul lui `PATH`, shell-ul a găsit `hello` acolo.

:::caution

Adăugați directoare în `PATH`, nu-l înlocuiți niciodată: `PATH=~/lab04/bin` singur lasă shell-ul fără `/usr/bin`, iar
`ls`, `cat` și aproape toate celelalte comenzi devin `command not found`. Închideți terminalul și deschideți altul ca
să recăpătați vechiul `PATH`.

:::

:::tip

Pe Fedora, `~/.local/bin` și `~/bin` sunt deja în `PATH`: copiați acolo un program de-al vostru și va merge din orice
director, în orice terminal nou.

:::

## Depanare {/* #troubleshooting */}

| Problemă                                                                   | Soluție                                                                                                                                                                                      |
| -------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> nu oprește un program                         | Programul tratează sau ignoră `SIGINT`: încercați <kbd>Ctrl</kbd>+<kbd>\\</kbd> sau <kbd>Ctrl</kbd>+<kbd>Z</kbd> urmat de `kill %1`; în ultimă instanță, `kill -KILL <PID>` din alt terminal |
| `kill` nu încheie un proces                                                | Procesul tratează `SIGTERM`: folosiți `kill -KILL <PID>`                                                                                                                                     |
| Un proces oprit nu reacționează la `kill`                                  | Primește semnalul abia când își continuă execuția: `kill -CONT <PID>` sau folosiți `kill -KILL <PID>`                                                                                        |
| `bash: kill: (4242) - Operation not permitted`                             | Procesul aparține altui utilizator                                                                                                                                                           |
| `bash: kill: %1: no such job` sau `fg: current: no such job`               | Job-ul aparține altui terminal (fiecare shell are job-urile lui) sau s-a încheiat deja; folosiți PID-ul                                                                                      |
| `[1]+  Stopped` imediat după `command &`                                   | Job-ul încearcă să citească tastatura: aduceți-l în foreground cu `fg` sau redirectați-i intrarea                                                                                            |
| `There are stopped jobs.` când închid shell-ul                             | Continuați-le sau încheiați-le (`fg`, `kill %N`); un al doilea `exit` le încheie                                                                                                             |
| Un job scrie peste comenzile pe care le tastez                             | Redirectați-i ieșirea într-un fișier sau în `/dev/null`                                                                                                                                      |
| `renice: failed to set priority for <PID> (process ID): Permission denied` | Doar `root` poate micșora niceness-ul sau schimba procesele altor utilizatori                                                                                                                |
| `nice` pare să nu schimbe nimic                                            | Procesele nu concurează: sunt procesoare libere sau rulează în terminale diferite. Porniți-le din același terminal, cu `taskset -c 0`                                                        |
| `bash: NAME: command not found` după `NAME = value`                        | Fără spații în jurul lui `=`                                                                                                                                                                 |
| Un proces copil nu vede o variabilă                                        | Este o variabilă de shell: exportați-o cu `export`                                                                                                                                           |
| `bash: <command>: command not found`                                       | Verificați numele, apoi `echo $PATH`: directorul programului nu este în `PATH` sau `PATH` a fost înlocuit; deschideți un terminal nou                                                        |
| Un fișier din directorul curent dă `command not found`                     | Shell-ul nu caută în directorul curent: rulați-l ca `./name`                                                                                                                                 |
| `cannot access '*.pdf'`                                                    | Niciun fișier nu se potrivește cu globul, așa că comanda l-a primit ca atare                                                                                                                 |
| Un nume cu spațiu devine două fișiere                                      | Puneți-l între ghilimele duble, sau variabila care îl conține                                                                                                                                |
| Shell-ul afișează `>` și așteaptă                                          | Ați lăsat ghilimelele deschise: închideți-le sau apăsați <kbd>Ctrl</kbd>+<kbd>C</kbd> și tastați din nou linia                                                                               |

## Exerciții {/* #exercises */}

- 🧪 [Primii pași](#first-steps) (exercițiile 1 - 15): câte o idee, în ordinea laboratorului, de făcut în laborator;
- 🏠 [Mai departe](#going-further) (exercițiile 16 - 41): exerciții mai lungi, de făcut acasă;
- 📝 [Provocări](#challenges) (exercițiile 42 - 49): cele mai grele, ca cele de la examen.

:::danger

Nu folosiți `sudo` ca să trimiteți semnale: `sudo kill` poate încheia procesele sistemului. Trimiteți semnale doar
proceselor voastre și verificați de două ori PID-ul înainte de `kill -KILL`.

:::

### 🧪 Primii pași {/* #first-steps */}

Faceți aceste exerciții în ordine, în timpul laboratorului. Fiecare începe cu ce vrea să obțineți și încearcă **o
singură** idee din laborator: citiți secțiunea legată sub obiectivul lui dacă vă blocați. Rulați comenzile în
`~/lab04`, dacă exercițiul nu spune altfel, și țineți **două terminale** unul lângă altul în Sway: multe exerciții
urmăresc dintr-un terminal un proces din celălalt. PID-urile de pe calculatorul vostru sunt altele: folosiți-le pe cele
afișate de `pgrep`, `ps` sau `$!`.

1. **Arborele de exerciții**: Creați fișierele pe care le folosesc celelalte exerciții, în `~/lab04`.
    <small>→ [Navigare](/docs/labs/02#navigation)</small>

    1. rulați comenzile de mai jos (copiați-le din browser cu <kbd>Ctrl</kbd>+<kbd>C</kbd> și lipiți-le în terminal cu
       <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>V</kbd>):

       ```bash
       mkdir -p ~/lab04/bin ~/lab04/glob/docs/2026
       cd ~/lab04
       printf 'pear\nfig\n' > 'my notes.txt'
       printf 'cherry\nBanana\napple\n' > 'my list.txt'
       printf 'banana,3\napple,5\n' > a.csv
       printf 'cherry,1\nkiwi,7\n' > b.csv
       printf '#!/bin/bash\necho Hello!\n' > bin/hello
       chmod +x bin/hello
       cat > stubborn.sh << 'EOF'
       #!/bin/bash

       # the signal handler
       function no_interruptions_please () {
           echo "No interruptions please"
       }

       # register the signal handler
       trap no_interruptions_please SIGINT

       while true; do
           echo "working"
           sleep 1
       done
       EOF
       cd ~/lab04/glob
       touch notes.txt todo.txt report.md photo1.png photo2.png photo3.png photoA.png docs/plan.txt docs/2026/exam.txt
       cd ~/lab04
       ```

    2. afișați arborele lui `~/lab04`.

    <details className="reveal">
    <summary>Verificare</summary>

    2. `bin/hello`, `a.csv`, `b.csv`, `my list.txt`, `my notes.txt`, `stubborn.sh` și `glob` cu 9 fișiere (7 în
       `glob`, `docs/plan.txt` și `docs/2026/exam.txt`).

    **De ce:** `stubborn.sh` este scriptul din [Tratarea unui semnal](#handling-a-signal-trap); `chmod +x` face din
    `hello` un program care poate fi rulat (laboratorul despre permisiuni explică asta).

    </details>

**Terminale**

2. **Ce terminal**: Găsiți pseudoterminalul fiecărui shell și folosiți-l ca să scrieți într-o altă fereastră.
    <small>→ [Emulatoare de terminal](#terminal-emulators)</small>

    1. afișați terminalul shell-ului, în ambele terminale;
    2. listați pseudoterminalele; deschideți un al treilea terminal, listați-le din nou, apoi închideți-l;
    3. din primul terminal, scrieți `hello from the first terminal` în al doilea.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man tty`; sfatul de la finalul secțiunii [Emulatoare de terminal](#terminal-emulators).

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. Fiecare shell are propriul `/dev/pts/<N>`, de exemplu `/dev/pts/0` și `/dev/pts/1`.
    2. `ls /dev/pts` arată încă un număr cât timp al treilea terminal este deschis.
    3. `echo hello from the first terminal > /dev/pts/1`: textul apare în al doilea terminal, fără să fi tastat nimic
       acolo.

    </details>

3. **Un terminal virtual**: Autentificați-vă într-un terminal în mod text și reveniți în Sway cu ferestrele cum le-ați
    lăsat.
    <small>→ [Terminale virtuale](#virtual-terminals)</small>

    1. într-un terminal din Sway, aflați în ce terminal virtual rulează Sway;
    2. comutați pe al treilea terminal virtual, autentificați-vă ca `student`, afișați numele terminalului și listați-i
       procesele;
    3. ieșiți din sesiune și reveniți în Sway.

    <details className="reveal">
    <summary>Indiciu</summary>

    Tabelul cu taste din [Terminale virtuale](#virtual-terminals); în VirtualBox, <kbd>Host</kbd>+<kbd>F3</kbd>.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `VTNr=1` sau `VTNr=2`.
    2. `tty` afișează `/dev/tty3`, iar `ps` arată un `bash` pe `tty3`.
    3. După `exit`, terminalul cere din nou autentificarea; în Sway, ferestrele sunt exact cum le-ați lăsat.

    </details>

**Semnale**

4. **Stop și continuare**: Puneți pe pauză un `sleep` dintr-un alt terminal, apoi lăsați-l să continue.
    <small>→ [Semnale](#signals) · [Trimiterea unui semnal](#sending-a-signal-kill)</small>

    1. afișați numele semnalului `9` și numărul lui `SIGCONT`;
    2. rulați `sleep 1000` în al doilea terminal; în primul terminal, aflați-i PID-ul și opriți-l cu un semnal;
    3. afișați-i starea cu `ps -o pid,stat,cmd -p <PID>` și uitați-vă la al doilea terminal;
    4. faceți-l să continue, afișați-i din nou starea și rulați `jobs` în al doilea terminal;
    5. încheiați-l cu `kill %1`, în al doilea terminal.

    <details className="reveal">
    <summary>Indiciu</summary>

    Tabelul din [Trimiterea unui semnal](#sending-a-signal-kill); `man pgrep`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `kill -l 9` afișează `KILL`, `kill -l CONT` afișează `18`.
    2. `kill -STOP <PID>`: al doilea shell afișează `[1]+  Stopped (signal)` și își arată promptul.
    3. `T`, fără `+`.
    4. `S`, fără `+`; `jobs` arată `sleep 1000` ca `Running`.
    5. Al doilea shell afișează `[1]+  Terminated`.

    **De ce:** imediat ce `sleep` s-a oprit, shell-ul lui a luat înapoi terminalul, așa că `sleep` a devenit un job în
    background.

    </details>

5. **Taste și un script încăpățânat**: Folosiți tastele care trimit semnale și vedeți un script care tratează unul
    dintre ele.
    <small>→ [Taste care trimit semnale](#keys-that-send-signals) · [Tratarea unui semnal](#handling-a-signal-trap)</small>

    1. rulați `sleep 100` și încheiați-l cu <kbd>Ctrl</kbd>+<kbd>C</kbd>; rulați-l din nou și încheiați-l cu
       <kbd>Ctrl</kbd>+<kbd>\\</kbd>;
    2. rulați-l din nou, opriți-l cu <kbd>Ctrl</kbd>+<kbd>Z</kbd>, listați job-urile și încheiați-l cu `kill %1`;
    3. rulați `bash stubborn.sh`, apăsați de câteva ori <kbd>Ctrl</kbd>+<kbd>C</kbd>, apoi încheiați-l cu
       <kbd>Ctrl</kbd>+<kbd>\\</kbd>.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `^C`, apoi `Quit (core dumped)` (doar `Quit` dacă fișierele core dump sunt dezactivate).
    2. `[1]+  Stopped`; `jobs` arată încă `sleep 100`.
    3. Fiecare <kbd>Ctrl</kbd>+<kbd>C</kbd> afișează `No interruptions please`, iar scriptul lucrează mai departe;
       <kbd>Ctrl</kbd>+<kbd>\\</kbd> îl încheie.

    **De ce:** scriptul are o rutină de tratare doar pentru `SIGINT`; `SIGQUIT` are în continuare acțiunea implicită.

    </details>

**Foreground și background**

6. **Job-uri**: Rulați trei comenzi în același timp și aflați pe care o aduce înapoi `fg`.
    <small>→ [Pornirea unui job](#starting-a-job-)</small>

    1. porniți `sleep 300`, `sleep 400` și `sleep 500` în background;
    2. listați job-urile, cu și fără PID-urile lor, și afișați PID-ul ultimului job;
    3. rulați `fg` **fără** ID de job și încheiați job-ul cu <kbd>Ctrl</kbd>+<kbd>C</kbd>;
    4. încheiați cele două job-uri rămase, cu ID-urile lor de job, și listați din nou job-urile.

    <details className="reveal">
    <summary>Indiciu</summary>

    Tabelul din [Pornirea unui job](#starting-a-job-); [Parametri speciali](#special-parameters---and-).

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    2. `[1]`, `[2]` și `[3]`, cu `+` la `[3]`; `jobs -l` adaugă PID-urile; `$!` este PID-ul lui `sleep 500`.
    3. `fg` a adus în foreground `sleep 500`, job-ul curent; după ce s-a încheiat, `sleep 400` a primit `+`.
    4. `kill %1` și `kill %2`; la final, `jobs` nu afișează nimic.

    </details>

7. **În background și înapoi**: Mutați în background o comandă pornită în foreground și apoi înapoi.
    <small>→ [Oprire și continuare](#stopping-and-continuing-fg-and-bg)</small>

    1. rulați `sleep 200 > /dev/null` și opriți-l de la tastatură;
    2. faceți-l să continue în background și verificați cu `jobs` că rulează;
    3. aduceți-l înapoi în foreground și încheiați-l de la tastatură.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `[1]+  Stopped`.
    2. `bg` afișează `[1]+ sleep 200 > /dev/null &`, iar `jobs` arată `Running`.
    3. După `fg`, promptul nu apare până nu apăsați <kbd>Ctrl</kbd>+<kbd>C</kbd>.

    </details>

**Sesiuni**

8. **Sesiune și grupuri**: Vedeți cum grupează kernelul procesele terminalului vostru.
    <small>→ [Sesiuni și grupuri de procese](#sessions-and-process-groups)</small>

    1. afișați PID-ul shell-ului;
    2. porniți `sleep 100 | cat` în background;
    3. listați procesele terminalului cu coloanele `pid`, `ppid`, `pgid`, `sid`, `tty`, `stat` și `comm`.

    <details className="reveal">
    <summary>Verificare</summary>

    3. Toate procesele au ca `SID` PID-ul shell-ului; `sleep` și `cat` au același `PGID`, PID-ul lui `sleep`; `bash`
       are `s`, iar `ps` are `+` în `STAT`.

    </details>

9. **Închideți terminalul**: Lăsați să ruleze unul dintre două job-uri după ce i se închide terminalul.
    <small>→ [Închiderea terminalului](#closing-the-terminal-sighup-and-nohup)</small>

    1. deschideți un terminal nou și porniți în el `sleep 1000 &` și `nohup sleep 2000 > /dev/null &`;
    2. închideți fereastra acestui terminal;
    3. într-un alt terminal, căutați cele două procese `sleep`, cu părintele și terminalul lor;
    4. încheiați `sleep 2000`.

    <details className="reveal">
    <summary>Verificare</summary>

    3. Doar `sleep 2000` mai rulează, fără terminal (`?`); părintele lui este procesul cu PID-ul `1` sau un proces care
       adoptă orfanii, cum este `systemd --user` (vedeți care cu `ps -o pid,comm -p <PPID>`).

    **De ce:** terminalul închis i-a trimis `SIGHUP` shell-ului, iar shell-ul job-urilor lui; `nohup` l-a făcut pe
    `sleep 2000` să-l ignore.

    </details>

**Prioritate**

10. **Fiți nice**: Rulați două programe care își dispută un procesor și dați-i unuia dintre ele o prioritate mai mică.
    <small>→ [Prioritatea proceselor](#process-priority-nice-and-renice)</small>

    1. afișați niceness-ul shell-ului;
    2. porniți de două ori `yes > /dev/null` în background, ambele pe primul procesor (`taskset -c 0`), al doilea cu
       niceness-ul `10`;
    3. după câteva secunde, afișați PID-ul, niceness-ul, partea din procesor, starea și numele ambelor procese;
    4. dați-i celui de-al doilea niceness-ul `15`, apoi încercați să-l readuceți la `10`;
    5. încheiați ambele job-uri.

    <details className="reveal">
    <summary>Indiciu</summary>

    Tabelul din [Prioritatea proceselor](#process-priority-nice-and-renice); `man nice`, `man renice`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `0`.
    3. Primul `yes` are cam `90` `%CPU`; cel nice cam `10` și un `N` în `STAT`.
    4. `old priority 10, new priority 15`, apoi `Permission denied`.
    5. `kill %1 %2`.

    **De ce:** un utilizator își poate doar face procesele mai nice; doar `root` poate micșora niceness-ul.

    </details>

**Variabile**

11. **Shell sau mediu**: Aflați ce variabile ajung la un proces copil.
    <small>→ [Variabile de shell și `export`](#shell-variables-and-export) · [O variabilă pentru o singură comandă](#a-variable-for-one-command)</small>

    1. dați variabilei de shell `COLOR` valoarea `blue` și afișați-o;
    2. verificați cu `printenv COLOR` și cu `bash -c 'echo "$COLOR"'` dacă este în mediu;
    3. exportați-o și verificați din nou; apoi ștergeți-o și afișați-o din nou;
    4. afișați ora din Tokyo, definind `TZ` doar pentru `date +%H:%M`, apoi afișați `TZ`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `blue`.
    2. `printenv` nu afișează nimic, iar copilul afișează o linie goală.
    3. După `export`, ambele afișează `blue`; după `unset`, `echo "$COLOR"` afișează o linie goală.
    4. `TZ=Asia/Tokyo date +%H:%M` afișează o oră cu 7 ore după ora Bucureștiului, iarna; `echo "[$TZ]"` afișează
       `[]`.

    </details>

12. **Coduri de ieșire**: Aflați cum îi spune o comandă shell-ului dacă a reușit.
    <small>→ [Parametri speciali](#special-parameters---and-)</small>

    1. rulați `ls ~/lab04`, apoi `ls /nope` și afișați codul de ieșire după fiecare;
    2. rulați `grep apple a.csv` și `grep pear a.csv` și afișați codul de ieșire după fiecare;
    3. rulați de două ori la rând `echo $?`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `0`, apoi `2`.
    2. `0` când `grep` găsește textul, `1` când nu îl găsește.
    3. Al doilea `echo $?` afișează întotdeauna `0`.

    </details>

**Linia de comandă**

13. **Cuvinte și ghilimele**: Vedeți ce cuvinte îi dă shell-ul unei comenzi și protejați un `$` de shell.
    <small>→ [Linia de comandă](#the-command-line) · [Ghilimele și caracterul `\`](#quoting-and-escaping)</small>

    1. rulați `printf '[%s]\n' one two   three`, apoi la fel, cu cele trei cuvinte între ghilimele duble;
    2. rulați `printf '[%s]\n' ~ "~" '$HOME' "$HOME"`;
    3. definiți `NAME="Alice   Smith"` și afișați textul `$NAME is Alice   Smith` cu un singur `echo` și **o singură**
       pereche de ghilimele duble;
    4. afișați `The price is $5`, întâi doar cu ghilimele duble, apoi într-un fel care merge.

    <details className="reveal">
    <summary>Indiciu</summary>

    Tabelul din [Ghilimele și caracterul `\`](#quoting-and-escaping).

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. 3 cuvinte, apoi un singur cuvânt, cu spațiile păstrate.
    2. `[/home/student]`, `[~]`, `[$HOME]`, `[/home/student]`.
    3. `echo "\$NAME is $NAME"`.
    4. `The price is`, apoi `The price is $5` cu `'...'`, cu `\$` sau cu `"... \$5"`.

    **De ce:** `$5` este al cincilea **parametru pozițional**, un parametru primit de un script; este gol în shell-ul
    vostru.

    </details>

14. **Globuri**: Selectați fișiere după nume, în `~/lab04/glob`.
    <small>→ [Globbing](#globbing)</small>

    1. afișați toate fișierele `.png`, apoi pozele cu o cifră după `photo`, apoi pe cele **fără** cifră;
    2. afișați toate fișierele al căror nume are exact 8 caractere (numărați și extensia);
    3. afișați toate fișierele `.pdf`;
    4. afișați numele `photo7.png` și `photo8.png`, cu `{...}`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `photoA.png` apare în prima și în a treia listă, nu și în a doua.
    2. `todo.txt`.
    3. `*.pdf`: niciun fișier nu se potrivește, așa că `echo` a primit globul ca atare.
    4. Ambele nume, chiar dacă fișierele nu există.

    </details>

15. **Internă, externă sau inexistentă**: Aflați ce este fiecare comandă și ce face shell-ul când nu găsește nimic.
    <small>→ [Comenzi interne și externe](#built-in-and-external-commands) · [Căutarea în `PATH`](#the-path-search)</small>

    1. aflați ce sunt `cd`, `ls`, `sort`, `type` și `sleep` și toate semnificațiile lui `kill` și ale lui `echo`;
    2. găsiți în care dintre directoarele din `PATH` se află programul `sort`;
    3. rulați `sl` (o greșeală de tastare pentru `ls`) și `/usr/bin/nope` și afișați codul de ieșire după fiecare.

    <details className="reveal">
    <summary>Indiciu</summary>

    `help type`: opțiunea `-a`. Dacă shell-ul se oferă să instaleze un pachet pentru `sl`, răspundeți `N`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `cd` și `type` sunt interne, `ls` este un alias, `sort` și `sleep` sunt în `/usr/bin`; `kill` și `echo` sunt
       interne și există și în `/usr/bin`.
    2. `/usr/bin`; `type sort` poate spune `sort is hashed (/usr/bin/sort)`: shell-ul ține minte unde l-a găsit.
    3. `127` de ambele dăți: `sl` nu este în niciun director din `PATH`, iar `/usr/bin/nope` este o cale care nu există.

    </details>

### 🏠 Mai departe {/* #going-further */}

Fiecare exercițiu începe cu **obiectivul** lui: rezultatul de atins sau ce trebuie aflat. La final, verificați
obiectivul însuși, nu doar că fiecare comandă a mers. Exercițiile folosesc fișierele din `~/lab04` de la Primii pași;
dacă ați modificat sau ați șters vreunul, rulați din nou comenzile din exercițiul 1.

**Terminale și semnale**

16. **Terminalul în ps**: Găsiți pseudoterminalul shell-ului în trei locuri.
    <small>→ [Emulatoare de terminal](#terminal-emulators) · [Sistemul de fișiere `/proc`](/docs/labs/03#the-proc-file-system)</small>

    1. listați procesele terminalului;
    2. afișați din `/proc/$$/fd` unde indică descriptorii de fișier `0`, `1` și `2` ai shell-ului.

    <details className="reveal">
    <summary>Verificare</summary>

    1. Coloana `TTY` arată același pseudoterminal ca `tty`, de exemplu `pts/0`.
    2. Toți trei indică spre `/dev/pts/0`.

    </details>

17. **Nume și numere**: Trimiteți același semnal în trei feluri, apoi unul care nu poate fi tratat.
    <small>→ [Trimiterea unui semnal](#sending-a-signal-kill)</small>

    1. rulați `sleep 1000` în al doilea terminal și încheiați-l din primul, dând `SIGTERM` prin **numărul** lui;
    2. faceți din nou la fel, dând `SIGTERM` prin **numele** lui, cu `SIG` în față;
    3. faceți din nou la fel cu `SIGKILL`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `kill -15 <PID>`: al doilea terminal afișează `Terminated`.
    2. `kill -SIGTERM <PID>`: din nou `Terminated`.
    3. `kill -KILL <PID>`: `Killed`.

    </details>

18. **SIGINT trimis cu kill**: Trimiteți semnalul lui <kbd>Ctrl</kbd>+<kbd>C</kbd> fără tastatură.
    <small>→ [Trimiterea unui semnal](#sending-a-signal-kill) · [Tratarea unui semnal](#handling-a-signal-trap)</small>

    1. rulați `bash stubborn.sh` în al doilea terminal;
    2. în primul terminal, aflați PID-ul scriptului și trimiteți-i `SIGINT`;
    3. încheiați-l cu `SIGTERM`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man pgrep`: opțiunea `-f` potrivește toată linia de comandă, așa că îl găsește pe `stubborn`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    2. `No interruptions please` apare în al doilea terminal, ca după <kbd>Ctrl</kbd>+<kbd>C</kbd>.
    3. Scriptul se încheie: nu are o rutină de tratare pentru `SIGTERM`.

    </details>

**Job-uri**

19. **O pauză de la editor**: Editați un fișier și trebuie să rulați o comandă: ieșiți din editor fără să-l închideți.
    <small>→ [Oprire și continuare](#stopping-and-continuing-fg-and-bg)</small>

    1. deschideți `stubborn.sh` cu `nano`, opriți-l de la tastatură și rulați `ls`;
    2. întoarceți-vă în `nano` și ieșiți din el;
    3. faceți la fel cu `less stubborn.sh`.

    <details className="reveal">
    <summary>Indiciu</summary>

    Dacă <kbd>Ctrl</kbd>+<kbd>Z</kbd> nu oprește `nano`, apăsați <kbd>Ctrl</kbd>+<kbd>T</kbd>, apoi
    <kbd>Ctrl</kbd>+<kbd>Z</kbd>.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    2. `fg`: `nano` revine exact cum l-ați lăsat.
    3. La fel pentru `less`.

    </details>

20. **Job-uri și terminalul**: Aflați ce se întâmplă cu un job care citește tastatura și țineți ieșirea unui job departe
    de comenzile voastre.
    <small>→ [Job-uri care citesc tastatura](#jobs-that-read-the-keyboard) · [Pornirea unui job](#starting-a-job-)</small>

    1. porniți `cat` în background și listați job-urile;
    2. aduceți-l în foreground, tastați două linii și încheiați-i intrarea;
    3. căutați în tot sistemul de fișiere fișierele numite `passwd`, în background, cu rezultatul în `found.txt` și
       erorile aruncate;
    4. rulați `jobs` până când job-ul este `Done`, apoi afișați `found.txt`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `cat` este `Stopped` imediat.
    2. `cat` afișează înapoi fiecare linie, iar <kbd>Ctrl</kbd>+<kbd>D</kbd> îl încheie.
    3. `find / -name passwd > found.txt 2> /dev/null &`: nu apare nimic în terminal.
    4. `found.txt` conține `/etc/passwd`.

    </details>

21. **Job-urile aparțin unui shell**: Încheiați un job dintr-un alt terminal.
    <small>→ [Pornirea unui job](#starting-a-job-)</small>

    1. în al doilea terminal, porniți `sleep 600` în background;
    2. în primul terminal, listați job-urile;
    3. în primul terminal, încheiați `sleep 600`.

    <details className="reveal">
    <summary>Verificare</summary>

    2. `jobs` nu afișează nimic: fiecare shell are doar job-urile lui.
    3. `kill %1` nu merge acolo, dar `kill <PID>` merge (găsiți-l cu `pgrep -f 'sleep 600'`); al doilea terminal
       afișează `Terminated` după următoarea lui comandă.

    </details>

**Sesiuni și prioritate**

22. **O tastă, tot grupul**: Aflați cine primește semnalul lui <kbd>Ctrl</kbd>+<kbd>C</kbd> într-un pipe.
    <small>→ [Sesiuni și grupuri de procese](#sessions-and-process-groups)</small>

    1. rulați `sleep 100 | sleep 200` în al doilea terminal;
    2. în primul terminal, listați cele două procese;
    3. apăsați <kbd>Ctrl</kbd>+<kbd>C</kbd> în al doilea terminal și listați-le din nou.

    <details className="reveal">
    <summary>Verificare</summary>

    3. `pgrep -a sleep` nu afișează nimic: ambele procese s-au încheiat în același timp.

    **De ce:** tastele trimit semnalul întregului grup de procese din foreground.

    </details>

23. **O sesiune în mod text**: Aflați cine conduce sesiunea unui terminal virtual și cine a pornit-o.
    <small>→ [Terminale virtuale](#virtual-terminals) · [Sesiuni și grupuri de procese](#sessions-and-process-groups)</small>

    1. autentificați-vă pe `/dev/tty3` și porniți `sleep 1000 &`;
    2. reveniți în Sway și listați procesele acelui terminal cu `ps -t tty3 -o pid,ppid,sid,stat,comm`;
    3. găsiți liderul sesiunii de pe `tty3` și părintele lui;
    4. întoarceți-vă pe `tty3`, încheiați `sleep` și ieșiți din sesiune.

    <details className="reveal">
    <summary>Verificare</summary>

    3. `bash` este liderul sesiunii: are `s` în `STAT`, iar PID-ul lui este `SID`-ul lui `sleep`; părintele lui este
       `login`, care v-a verificat parola și l-a pornit.

    </details>

24. **Ați uitat de nice**: Ați pornit un calcul lung fără `nice`, iar acum încetinește tot restul.
    <small>→ [Prioritatea proceselor](#process-priority-nice-and-renice)</small>

    1. porniți de două ori `taskset -c 0 yes > /dev/null` în background;
    2. urmăriți-le pe amândouă cu `top` câteva secunde, apoi ieșiți din el;
    3. faceți-l pe primul cât mai nice posibil, **fără** să-l opriți, și urmăriți-le din nou cu `top`;
    4. încheiați ambele job-uri cu **un singur** `kill`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `top -p <PID1>,<PID2>`; <kbd>q</kbd> închide `top`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    2. Ambele au `NI` `0` și cam `50` `%CPU`.
    3. `renice -n 19 -p <PID1>`: primul are `NI` `19` și doar cam `2` `%CPU`, celălalt cam `98`; `PR` a crescut de la
       `20` la `39`.
    4. `kill %1 %2`.

    **De ce:** `PR` este prioritatea pe care o calculează kernelul din niceness: `20` + niceness-ul.

    </details>

**Variabile**

25. **Citiți și definiți variabile**: Folosiți variabile într-o comandă și definiți una corect.
    <small>→ [Variabile de mediu](#environment-variables) · [Variabile de shell și `export`](#shell-variables-and-export)</small>

    1. afișați `HOME`, `USER` și `SHELL` și numărați variabilele de mediu;
    2. afișați propoziția `I am student and I live in /home/student` cu `echo` și variabilele `USER` și `HOME`;
    3. rulați `GREETING = hello`, apoi `GREETING=good morning`;
    4. dați corect variabilei `GREETING` valoarea `good morning` și afișați-o.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `printenv HOME USER SHELL`; `printenv | wc -l` afișează câteva zeci.
    2. `echo "I am $USER and I live in $HOME"`.
    3. `bash: GREETING: command not found`, apoi `bash: morning: command not found`.
    4. `GREETING="good morning"`.

    **De ce:** la pasul 3, a doua comandă a rulat `morning`, cu `GREETING=good` doar în mediul lui.

    </details>

26. **Variabilele sistemului**: Vedeți două variabile pe care shell-ul le ține la zi și schimbați-vă promptul.
    <small>→ [Variabile definite de sistem](#variables-defined-by-the-system)</small>

    1. mergeți în `/etc`, apoi în `~/lab04`; afișați `PWD` și `OLDPWD`;
    2. rulați `cd -` și afișați-le din nou;
    3. setați `PS1` astfel încât promptul să arate utilizatorul, calea directorului curent (cu `~` pentru directorul
       utilizatorului) și `$`;
    4. verificați dacă `PS1` este o variabilă de mediu, apoi închideți terminalul.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `/home/student/lab04` și `/etc`.
    2. `cd -` vă duce înapoi în `/etc`, iar cele două valori se schimbă între ele.
    3. `PS1='\u \w \$ '`: promptul se schimbă imediat.
    4. `printenv PS1` nu afișează nimic: este o variabilă de shell. Terminalul nou are vechiul prompt.

    </details>

27. **Un shell copil**: Aflați ce primește un shell copil de la părinte și ce poate schimba.
    <small>→ [Variabile de shell și `export`](#shell-variables-and-export) · [Parametri speciali](#special-parameters---and-)</small>

    1. exportați variabila `LEVEL` cu valoarea `1` și afișați `$$`;
    2. porniți un `bash` nou (tastați doar `bash`); afișați `LEVEL` și `$$`, dați-i lui `LEVEL` valoarea `2` și rulați
       `ps`;
    3. ieșiți din copil cu `exit` și afișați din nou `LEVEL` și `$$`.

    <details className="reveal">
    <summary>Verificare</summary>

    2. Copilul afișează `1` și un alt PID; `ps` arată două procese `bash`.
    3. Din nou `1` și primul PID: copilul și-a schimbat doar propria copie.

    </details>

28. **Mediul din /proc**: Citiți mediul unui alt proces.
    <small>→ [O variabilă pentru o singură comandă](#a-variable-for-one-command) · [Sistemul de fișiere `/proc`](/docs/labs/03#the-proc-file-system)</small>

    1. în al doilea terminal, rulați `MESSAGE=secret sleep 1000`;
    2. în primul terminal, afișați linia cu `MESSAGE` din `/proc/<PID>/environ` al lui `sleep`;
    3. căutați la fel `MESSAGE` în mediul celui de-al doilea shell.

    <details className="reveal">
    <summary>Indiciu</summary>

    Variabilele din `environ` sunt separate de octeți `\0`: `man tr`, căutați cum se înlocuiește un caracter.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    2. `tr '\0' '\n' < /proc/<PID>/environ | grep MESSAGE` afișează `MESSAGE=secret`.
    3. Nimic: shell-ul nu o are.

    **De ce:** `environ` arată mediul pe care l-a primit un proces când a **pornit**.

    </details>

29. **Limba mesajelor**: Schimbați limba unei singure comenzi.
    <small>→ [O variabilă pentru o singură comandă](#a-variable-for-one-command)</small>

    1. rulați `ls /nope` cu `LANG` setat la `ro_RO.UTF-8` doar pentru `ls`;
    2. afișați `LANG`, apoi sortați `my list.txt` (numele conține un spațiu);
    3. sortați-l din nou, cu `LANG=C` doar pentru `sort`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `ls: nu se poate accesa '/nope': ...`, dacă limba română este instalată.
    2. Cu o limbă precum `en_US.UTF-8`: `apple`, `Banana`, `cherry` (cu `C.UTF-8`, ca la pasul 3).
    3. `Banana`, `apple`, `cherry`.

    **De ce:** `LANG=C` compară octeții, iar toate majusculele vin înaintea minusculelor.

    </details>

**Linia de comandă**

30. **Desfaceți o linie de comandă**: Fără s-o rulați, scrieți ce cuvinte primește `sort` și unde merg rezultatul și
    erorile lui, pentru:

    ```bash
    LANG=C sort -r "$HOME/my notes.txt" my\ list.txt *.csv > sorted.txt 2> errors.txt
    ```

    Apoi înlocuiți `sort` cu `printf '[%s]\n'` și eliminați redirectarea `> sorted.txt`, ca să vă verificați
    răspunsul.
    <small>→ [Linia de comandă](#the-command-line)</small>

    <details className="reveal">
    <summary>Verificare</summary>

    5 cuvinte: `-r`, `/home/student/my notes.txt`, `my list.txt`, `a.csv` și `b.csv`. Ieșirea merge în `sorted.txt`,
    iar erorile în `errors.txt`; `LANG=C` există doar în mediul lui `sort`.

    </details>

31. **Redirectări oriunde, în ordine**: Puneți redirectările în alte locuri și aflați când contează ordinea lor.
    <small>→ [Ordinea redirectărilor](#the-order-of-redirects)</small>

    1. rulați `2> errors.txt ls > list.txt /nope .` și afișați cele două fișiere;
    2. scrieți aceeași comandă cu redirectările la final;
    3. rulați `ls /nope . > all.txt 2>&1` și afișați `all.txt`; apoi la fel cu `2>&1 > all.txt`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `list.txt` conține fișierele din `~/lab04`, `errors.txt` eroarea pentru `/nope`.
    2. `ls /nope . > list.txt 2> errors.txt`: aceleași fișiere.
    3. Prima dată, atât lista, cât și eroarea sunt în fișier; a doua oară, eroarea apare pe ecran.

    **De ce:** `2>&1` copiază locul în care merge `1` **în acel moment**.

    </details>

32. **Variabile cu spații**: Aflați de ce o variabilă are nevoie de ghilimele duble.
    <small>→ [Ghilimele și caracterul `\`](#quoting-and-escaping)</small>

    1. definiți `FILE="my notes.txt"` și rulați `cat $FILE`, apoi `cat "$FILE"`;
    2. definiți `OPTS="-t, -k2 -n"` și sortați `a.csv` și `b.csv` cu `sort $OPTS`, apoi cu `sort "$OPTS"`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `cat $FILE` caută `my` și `notes.txt`; `cat "$FILE"` merge.
    2. `sort $OPTS` primește trei opțiuni și afișează `cherry,1`, `banana,3`, `apple,5`, `kiwi,7`; `sort "$OPTS"`
       primește un singur cuvânt, așa că `-t` ia `, -k2 -n` drept separator: `sort: multi-character tab`.

    </details>

33. **Nume speciale**: Creați și ștergeți fișiere ale căror nume au caractere speciale.
    <small>→ [Ghilimele și caracterul `\`](#quoting-and-escaping)</small>

    1. creați fișierele `rock & roll.txt`, `it's mine.txt` și `$HOME.txt` cu **o singură** comandă `touch`;
    2. listați-le cu `ls`, apoi cu `ls -N`;
    3. ștergeți-le cu **o singură** comandă `rm`, de data aceasta folosind `\` în loc de ghilimele.

    <details className="reveal">
    <summary>Verificare</summary>

    2. `ls` arată numele între ghilimele, doar la afișare; `ls -N` arată exact cele trei nume, iar `$HOME.txt` nu este
       `/home/student.txt`.
    3. `rm rock\ \&\ roll.txt it\'s\ mine.txt \$HOME.txt` le șterge pe toate trei.

    </details>

34. **Nume din acolade**: Creați un arbore de directoare și fișiere cu două comenzi.
    <small>→ [Globbing](#globbing)</small>

    1. în `~/lab04`, creați `trips/2025` și `trips/2026` cu o singură comandă `mkdir -p` și `{...}`;
    2. creați `jan.txt`, `feb.txt` și `mar.txt` în ambele directoare, cu o singură comandă `touch`;
    3. afișați rezultatul cu `tree trips`.

    <details className="reveal">
    <summary>Verificare</summary>

    3. Două directoare cu câte trei fișiere; `echo trips/{2025,2026}/{jan,feb,mar}.txt` arată cele 6 cuvinte generate de
       shell.

    </details>

35. **Mai multe globuri**: Folosiți globurile care merg mai adânc, în `~/lab04/glob`.
    <small>→ [Globbing](#globbing)</small>

    1. afișați toate fișierele `.txt`, la orice adâncime;
    2. afișați doar `photo1.png` și `photo2.png`, cu un singur glob;
    3. creați `photo4.png`, `photo5.png` și `photo6.png` cu un singur `touch` și un interval `{...}`;
    4. afișați fișierele ascunse din directorul utilizatorului cu `echo ~/.*` și verificați dacă lista conține `.` și
       `..`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man bash`: căutați `globstar` și `globskipdots`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. După `shopt -s globstar`, `echo **/*.txt` afișează `docs/2026/exam.txt`, `docs/plan.txt`, `notes.txt` și
       `todo.txt`.
    2. `photo[12].png`.
    3. `touch photo{4..6}.png`: `photo?.png` se potrivește acum cu 7 fișiere.
    4. `.bashrc` și celelalte fișiere ascunse, dar nu și `.` și `..`: `globskipdots` este activată implicit începând cu
       `bash` 5.2.

    </details>

36. **Glob sau text**: Aflați de ce eșuează un `find` fără ghilimele, în `~/lab04/glob`.
    <small>→ [Globbing](#globbing)</small>

    1. rulați `find . -name *.txt`, apoi `find . -name "*.txt"`;
    2. înlocuiți `find` cu `printf '[%s]\n'` în prima comandă, ca să vedeți ce a primit.

    <details className="reveal">
    <summary>Verificare</summary>

    1. Prima afișează `find: paths must precede expression`; a doua găsește 4 fișiere.
    2. `[.]`, `[-name]`, `[notes.txt]`, `[todo.txt]`: shell-ul a înlocuit globul înainte să pornească `find`.

    </details>

**Rularea unei comenzi**

37. **Căi și PATH**: Rulați un program care nu este în `PATH`, apoi stricați intenționat `PATH`.
    <small>→ [Căutarea în `PATH`](#the-path-search)</small>

    1. în `~/lab04`, rulați `hello`, apoi rulați-l cu o cale relativă și cu o cale absolută;
    2. mergeți în `~/lab04/bin` și rulați-l de acolo;
    3. adăugați `~/lab04/bin` la **finalul** lui `PATH`, mergeți în directorul utilizatorului, rulați `hello` și aflați
       de unde a rulat;
    4. deschideți un terminal nou, setați `PATH` la `/tmp` și rulați `ls`, `/usr/bin/ls`, `cd ~` și `echo $HOME`;
       închideți-l.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `command not found`, apoi `bin/hello` și `/home/student/lab04/bin/hello` afișează `Hello!`.
    2. `./hello`.
    3. `PATH="$PATH:$HOME/lab04/bin"`; `type hello` afișează `hello is hashed (/home/student/lab04/bin/hello)`.
    4. `ls` dă `command not found`, dar `/usr/bin/ls` merge; merg și `cd` și `echo`, pentru că sunt interne.

    </details>

38. **Propriul bin**: Faceți ca `hello` să meargă din orice director, în orice terminal nou.
    <small>→ [Căutarea în `PATH`](#the-path-search)</small>

    1. creați `~/.local/bin`, dacă nu există, și copiați acolo `bin/hello`;
    2. deschideți un terminal **nou**, rulați `hello` din directorul utilizatorului și aflați de unde a rulat.

    <details className="reveal">
    <summary>Verificare</summary>

    2. `type hello` afișează `hello is hashed (/home/student/.local/bin/hello)`: pe Fedora, acest director este deja
       în `PATH`.

    </details>

39. **Cine câștigă**: Puneți propriile `ls` și `echo` înaintea celor reale și aflați pe care îl rulează shell-ul.
    <small>→ [Căutarea în `PATH`](#the-path-search)</small>

    1. creați directorul `~/lab04/first` cu două programe, `ls` și `echo`, care afișează `Not the real ls!` și
       `Not the real echo!`;
    2. adăugați `~/lab04/first` la **începutul** lui `PATH`;
    3. rulați `ls`, `\ls`, `/usr/bin/ls` și `echo hi`, apoi `type -a ls` și `type -a echo`;
    4. închideți terminalul.

    <details className="reveal">
    <summary>Indiciu</summary>

    Procedați ca pentru `bin/hello` din exercițiul 1: `printf` cu ghilimele **simple**, apoi `chmod +x`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    3. `ls` și `\ls` (care ocolește aliasul) afișează `Not the real ls!`; `/usr/bin/ls` listează fișierele; `echo hi`
       afișează `hi`. `type -a` listează semnificațiile în ordinea în care le încearcă shell-ul.

    **De ce:** aliasul doar înlocuiește `ls` cu `ls --color=auto`, iar acest `ls` este căutat tot în `PATH`; o comandă
    internă are prioritate față de căutarea în `PATH`.

    </details>

40. **Propriul alias**: Faceți ca `lt` să listeze fișierele unui director, cele mai noi primele, în orice terminal nou.
    <small>→ [Comenzi interne și externe](#built-in-and-external-commands)</small>

    1. adăugați cu `nano` linia `alias lt='ls -lt'` la finalul fișierului `~/.bashrc`;
    2. rulați `lt` în același terminal, apoi într-un terminal **nou**;
    3. în terminalul vechi, rulați `source ~/.bashrc` și încercați din nou `lt`; aflați cu `type` ce este `lt`.

    <details className="reveal">
    <summary>Verificare</summary>

    2. `command not found` în terminalul vechi; terminalul nou listează fișierele, cele mai noi primele.
    3. `lt` merge; `type lt` afișează ``lt is aliased to `ls -lt'``.

    **De ce:** `bash` citește `~/.bashrc` doar când pornește sau când îi cereți asta cu `source`.

    </details>

**Curățenie**

41. **Curățenie**: Eliminați tot ce au creat exercițiile în afară de fișierele din exercițiul 1.
    <small>→ [Gestionarea fișierelor](/docs/labs/02#managing-files)</small>

    1. încheiați toate procesele `sleep` și `yes` cu **o singură** comandă;
    2. ștergeți `~/.local/bin/hello`, `~/lab04/first`, `~/lab04/trips`, `glob/photo4.png`, `glob/photo5.png`,
       `glob/photo6.png`, `found.txt`, `list.txt`, `errors.txt`, `all.txt` și `sorted.txt` cu o singură comandă `rm`,
       fără erori pentru cele care nu există (folosiți `{...}` pentru poze);
    3. eliminați cu `nano` aliasul `lt` de la finalul fișierului `~/.bashrc`.

    <details className="reveal">
    <summary>Indiciu</summary>

    `man pkill`: căutați cum potriviți numele exact; `man rm`: opțiunile `-r` și `-f`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `pkill -x 'sleep|yes'`: `pgrep -x 'sleep|yes'` nu afișează nimic.
    2. `ls ~/lab04` arată doar fișierele din exercițiul 1, iar `ls ~/lab04/glob` arată 8 nume: `docs` și 7 fișiere.

    </details>

### 📝 Provocări {/* #challenges */}

Aceste exerciții seamănă cu cele de la examen. Fiecare vă dă un **rezultat** de atins, dar nu și pașii: voi alegeți
comenzile. Fiecare se termină cu **Verificarea** după care va fi notat.

Toate provocările pornesc de la aceeași pregătire, cea pe care o veți găsi la examen: directorul `~/exam`, cu un script
care tratează `SIGINT` și un director cu fișiere pentru globuri. Copiați și rulați aceste comenzi înainte de prima
provocare; rulați-le din nou ca să recăpătați fișierele originale:

```bash
mkdir -p ~/exam/glob/docs/2026
cd ~/exam
cat > stubborn.sh << 'EOF'
#!/bin/bash
trap 'echo "No interruptions please"' SIGINT
while true; do
    echo "working"
    sleep 1
done
EOF
cd ~/exam/glob
touch notes.txt todo.txt report.md photo1.png photo2.png photo3.png photoA.png docs/plan.txt docs/2026/exam.txt
cd ~/exam
```

La final, eliminați totul cu:

```bash
pkill -x sleep
rm -rf ~/exam
```

42. **Ignorați și restaurați**: Modificați `~/exam/stubborn.sh` astfel încât `kill` cu semnalul lui implicit să nu-i
    facă nimic, dar `SIGKILL` să-l încheie în continuare. Apoi, în shell-ul vostru, faceți ca
    <kbd>Ctrl</kbd>+<kbd>C</kbd> la prompt să afișeze `Not now` și reveniți la acțiunea implicită.
    <small>→ [Tratarea unui semnal](#handling-a-signal-trap)</small>

    <details className="reveal">
    <summary>Verificare</summary>

    1. După `bash stubborn.sh &` (redirectați-i ieșirea dacă vă deranjează), `kill %1` nu face nimic: `jobs` îl arată
       tot `Running`; `kill -KILL %1` îl încheie (`Killed`).
    2. Cât timp rutina de tratare este setată, `trap -p SIGINT` afișează o linie cu comanda care afișează `Not now`, de
       exemplu `trap -- 'echo "Not now"' SIGINT`; după restaurare, nu afișează nimic.

    </details>

43. **Omorâți shell-ul**: Arătați că job-urile unui shell rulează în continuare, fără terminal, când shell-ul este
    omorât cu `SIGKILL`, folosind **un singur** `ps` care selectează sesiunea shell-ului omorât. Apoi încheiați
    job-urile.
    <small>→ [Închiderea terminalului](#closing-the-terminal-sighup-and-nohup)</small>

    <details className="reveal">
    <summary>Verificare</summary>

    1. Într-un terminal nou, `echo $$`, `sleep 1000 &` și `sleep 2000 &`; dintr-un alt terminal, `kill -KILL <PID>`:
       fereastra se închide.
    2. `ps -s <PID> -o pid,ppid,sid,tty,comm` listează cele două procese `sleep`, cu `TT` `?` și un părinte nou (PID-ul
       `1` sau `systemd --user`).
    3. `kill` cu cele două PID-uri sau `pkill -x sleep`: `pgrep -x sleep` nu afișează nimic.

    </details>

44. **De ce cd este intern**: Fedora are și un program numit `cd`, în `/usr/bin`. Arătați, cu comenzi, că nu poate
    schimba directorul curent al shell-ului vostru și explicați de ce.
    <small>→ [Comenzi interne și externe](#built-in-and-external-commands)</small>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `type -a cd` afișează `cd is a shell builtin` și `cd is /usr/bin/cd`.
    2. Din `~`, `/usr/bin/cd /tmp` urmat de `pwd` afișează `/home/student`.
    3. Explicația: `/usr/bin/cd` a rulat ca proces copil, și-a schimbat doar propriul director curent, apoi s-a
       încheiat.

    </details>

45. **Un mediu gol**: Rulați comenzi cu un mediu **gol** și aflați ce mai au.
    <small>→ [Variabile de mediu](#environment-variables)</small>

    1. afișați `HOME` și `PATH` dintr-un `bash` pornit cu un mediu gol;
    2. rulați `ls` într-un `bash` pornit cu un mediu gol;
    3. afișați ora din Tokyo cu `/usr/bin/date`, pornit cu un mediu care conține **doar** `TZ`.

    <details className="reveal">
    <summary>Verificare</summary>

    1. `env -i bash -c 'echo "[$HOME] [$PATH]"'`: `HOME` este gol, iar `PATH` are o valoare implicită pe care `bash`
       o setează singur.
    2. `env -i bash -c 'ls'` listează fișierele: `bash` a găsit `ls` în `PATH`-ul lui implicit.
    3. `env -i TZ=Asia/Tokyo /usr/bin/date` afișează ora din Tokyo.

    </details>

46. **PID-uri în background**: Porniți pipe-ul `sleep 300 | sleep 400` în background, aflați PID-ul fiecăruia dintre
    procesele lui și încheiați-le pe amândouă cu **un singur** `kill` care folosește ID-ul de job.
    <small>→ [Pornirea unui job](#starting-a-job-) · [Sesiuni și grupuri de procese](#sessions-and-process-groups)</small>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `$!` este PID-ul lui `sleep 400`, ultimul proces din pipe; `jobs -l` arată ambele PID-uri.
    2. `kill %1`: `pgrep -a sleep` nu-l mai arată pe niciunul.

    **De ce:** `kill %1` trimite semnalul întregului grup de procese al job-ului.

    </details>

47. **Numărați cu globuri**: În `/usr/bin`, fără `ls` sau `find`, folosind doar un glob, afișați câte unul pe linie și
    numărați: programele al căror nume începe cu `g` și are exact 4 caractere, apoi programele al căror nume se termină
    cu o cifră.
    <small>→ [Globbing](#globbing) · [Pipe-uri](/docs/labs/03#pipes-)</small>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `printf '%s\n' g??? | wc -l` afișează același număr ca `find /usr/bin -maxdepth 1 -name 'g???' | wc -l`; lista
       conține `gzip` și `grep`.
    2. `printf '%s\n' *[0-9]` listează, printre altele, `python3`, iar numărul lor este același ca
       `find /usr/bin -maxdepth 1 -name '*[0-9]' | wc -l`.

    </details>

48. **Un alt shell**: Instalați `zsh` și aflați cum diferă de `bash` la globuri și variabile, în `~/exam/glob`:
    `echo *.pdf`, `echo docs/**/*.txt` și `printf '[%s]\n' $NAME` cu `NAME="Alice   Smith"`.
    <small>→ [Globbing](#globbing) · [Ghilimele și caracterul `\`](#quoting-and-escaping)</small>

    <details className="reveal">
    <summary>Indiciu</summary>

    `sudo dnf install zsh`, apoi `zsh` (dacă afișează un meniu de configurare, apăsați <kbd>q</kbd>); comparați cu un
    `bash` **nou**, în care `globstar` este dezactivat.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    | Comandă                 | `zsh`                              | `bash`                            |
    | ----------------------- | ---------------------------------- | --------------------------------- |
    | `echo *.pdf`            | `zsh: no matches found: *.pdf`     | `*.pdf`                           |
    | `echo docs/**/*.txt`    | `docs/2026/exam.txt docs/plan.txt` | `docs/2026/exam.txt`              |
    | `printf '[%s]\n' $NAME` | un cuvânt, `[Alice   Smith]`       | două cuvinte, `[Alice]` `[Smith]` |

    </details>

49. **Codul de ieșire al unui semnal**: Aflați codul de ieșire al unui proces încheiat de <kbd>Ctrl</kbd>+<kbd>C</kbd>,
    de <kbd>Ctrl</kbd>+<kbd>\\</kbd> și de `SIGKILL` și regula care le leagă.
    <small>→ [Parametri speciali](#special-parameters---and-) · [Semnale](#signals)</small>

    <details className="reveal">
    <summary>Indiciu</summary>

    `bash -c 'kill -KILL $$'` este un shell care își trimite singur `SIGKILL`.

    </details>

    <details className="reveal">
    <summary>Verificare</summary>

    1. `sleep 100` și <kbd>Ctrl</kbd>+<kbd>C</kbd>: `echo $?` afișează `130`.
    2. Cu <kbd>Ctrl</kbd>+<kbd>\\</kbd>: `131`.
    3. `bash -c 'kill -KILL $$'`: `137`.

    **De ce:** un proces încheiat de un semnal are codul de ieșire `128` + numărul semnalului (`2`, `3` și `9`).

    </details>

## Întrebări de recapitulare {/* #wrap-up-questions */}

Folosiți **ultimele 5 minute** ale laboratorului ca să răspundeți la aceste întrebări împreună cu colegii și cu
asistentul. La ultimele două nu există răspunsuri greșite.

1. Care este diferența dintre un **terminal**, un **emulator de terminal** și un **shell**?
2. Care este diferența dintre `SIGTERM` și `SIGKILL`? Ce fac <kbd>Ctrl</kbd>+<kbd>C</kbd>,
   <kbd>Ctrl</kbd>+<kbd>Z</kbd> și <kbd>Ctrl</kbd>+<kbd>D</kbd>?
3. Care este diferența dintre un **ID de job** și un **PID**?
4. De ce se încheie job-urile unui terminal când îl închideți? Cum puteți lăsa unul să ruleze în continuare?
5. Ce schimbă **niceness**-ul unui proces și când contează?
6. Care este diferența dintre o **variabilă de shell** și o **variabilă de mediu**? De ce nu poate un proces copil să
   schimbe o variabilă a părintelui?
7. Care este diferența dintre `"$NAME"` și `'$NAME'`?
8. De ce nu rulează shell-ul un program din directorul curent fără `./`?
9. Care a fost partea cea mai grea a laboratorului?
10. Care dintre tastele, globurile sau scurtăturile din acest laborator credeți că le veți folosi cel mai des?
