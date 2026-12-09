#import "/src/slides.typ": *
#import "common.typ": *

#slide[
  = Your Own Service #text(size: 10pt, weight: "regular")[\ _a script, a unit file, and what can go wrong_]
]

#slide[
  == Bibliography
  for this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 6 - _How User Space Starts_
      - Section 6.3.3 - _systemd Configuration_
      - Section 6.3.4 - _systemd Operation_
  + #uso-book
    - Chapter 9 - _Pornirea sistemului_
      - Section 9.6 - _Pornirea init și a serviciilor de startup în Linux_
]

// ---------------------------------------------------------------------------
// Your own service
// ---------------------------------------------------------------------------

#let hello-unit = ```ini
[Unit]
Description=Say hello every 5 seconds

[Service]
ExecStart=/usr/local/bin/hello.sh
User=alice
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

#slide[
  == Write Your Own Service
  a script, and a unit file that runs it

  #toolbox.side-by-side(columns: (1fr, 1fr), gutter: 1em)[
    #set text(size: 0.75em)
    #code-file("/usr/local/bin/hello.sh")[```bash
    #!/bin/bash
    while true; do
        echo "${GREETING:-hello} from $(hostname)"
        sleep 5
    done
    ```]
    #v(0.4em)
    #set text(size: 1.15em)
    - it runs forever, like a service
    - it writes to `stdout`, not to a file
    - `sudo cp hello.sh /usr/local/bin/`, then `sudo chmod +x` it
  ][
    #set text(size: 0.75em)
    #uncover("2-")[
      #debug-code(name: "/etc/systemd/system/hello.service", start: 2, (
        (2,),
        (5,),
        (6,),
        (7,),
        (10,),
      ))[#hello-unit]
    ]
  ]

  #place(bottom + left, block(width: 100%, text(size: 0.85em)[
    #only(1)[💡 `${GREETING:-hello}`: the variable `GREETING`, or `hello` if it is not set (08 - Shell Scripting)]
    #only(2)[💡 `Description`: the name in `systemctl status` and in the journal]
    #only(3)[💡 `ExecStart`: the *full path* of the program; systemd does not use your `PATH`]
    #only(4)[💡 `User=alice`: it does not need `root`, so it does not run as `root`]
    #only(5)[💡 `Restart=on-failure`: if it crashes, systemd starts it again]
    #only(6)[💡 `WantedBy`: `enable` will link it to `multi-user.target`]
  ]))
]

#let start-lines = (
  "$ sudo systemctl daemon-reload",
  "$ sudo systemctl start hello",
  "$ systemctl status hello",
  ((none, "● hello.service - Say hello every 5 seconds"),),
  ((none, "     Loaded: loaded (/etc/systemd/system/hello.service; "), ("dis", "disabled"), (none, "; preset: disabled)")),
  ((none, "        ..."),),
  ((none, "     Active: "), ("act", "active (running)"), (none, " since Tue 2026-12-08 23:21:06 EET; 1s ago")),
  ((none, "        ..."),),
  ((none, "     CGroup: /system.slice/hello.service"),),
  ((none, "             ├─1779 /bin/bash /usr/local/bin/hello.sh"),),
  ((none, "             └─"), ("cg", "1782 sleep 5")),
  ((none, ""),),
  ((none, "Dec 08 23:21:06 localhost.localdomain systemd[1]: Started hello.service - Say hello every 5 seconds."),),
  ((none, "Dec 08 23:21:06 localhost.localdomain "), ("out", "hello.sh[1779]: hello from localhost.localdomain")),
  "$ sudo systemctl enable hello",
  ((none, "Created symlink '/etc/systemd/system/multi-user.target.wants/hello.service' → '/etc/systemd/system/hello.service'."),),
)

#slide[
  == Start Your Own Service
  tell systemd about the new file, then start it

  #term-steps(start-lines, (
    (1, (), explain[`daemon-reload`: systemd reads *all* the unit files again, it sees the new one]),
    (2, (), explain[`start`: systemd forks and execs `hello.sh`, as user `alice`]),
    (14, ("act", "cg"), explain[it runs; the `CGroup` has the script *and* its child, `sleep 5`]),
    (14, ("out",), explain[what the script prints goes to the journal, with its name and PID]),
    (14, ("dis",), explain[`disabled`: it runs now, but would not start after a reboot; `preset: disabled`: Fedora does not enable new units by itself]),
    (16, (), explain[`enable`: the link, and it starts at every boot]),
  ), size: 0.64em)
]

#let crash-lines = (
  "$ sudo kill -9 1779",
  "$ journalctl -u hello -n 6",
  ((none, "Dec 08 23:21:16 localhost.localdomain hello.sh[1779]: hello from localhost.localdomain"),),
  ((none, "Dec 08 23:21:19 localhost.localdomain systemd[1]: hello.service: "), ("kill", "Main process exited, code=killed, status=9/KILL")),
  ((none, "Dec 08 23:21:19 localhost.localdomain systemd[1]: hello.service: Failed with result 'signal'."),),
  ((none, "Dec 08 23:21:19 localhost.localdomain systemd[1]: hello.service: "), ("restart", "Scheduled restart job"), (none, ", restart counter is at 1.")),
  ((none, "Dec 08 23:21:19 localhost.localdomain systemd[1]: Started hello.service - Say hello every 5 seconds."),),
  ((none, "Dec 08 23:21:19 localhost.localdomain "), ("pid", "hello.sh[1850]"), (none, ": hello from localhost.localdomain")),
)

#slide[
  == When the Service Crashes
  `Restart=on-failure` at work

  #term-steps(crash-lines, (
    (1, (), explain[`kill -9`: we kill the main process (PID `1779`), as if it crashed]),
    (8, ("kill",), explain[systemd is its parent: it knows *at once* that it died, and how (`SIGKILL`)]),
    (8, ("restart", "pid"), explain[`Restart=on-failure`: started again, a new process, PID `1850`]),
  ), size: 0.72em)

  #place(bottom + left, text(size: 0.9em)[
    #only(3)[💡 a stop with `systemctl stop` is not a failure: it is not restarted]
  ])
]

// ---------------------------------------------------------------------------
// The unit file changed: daemon-reload
// (real output: the Fedora 44 lab VM)
// ---------------------------------------------------------------------------

// a copy of the ExecStart= line: in the file on disk, or in the memory of systemd
#let exec-copy(x, title, sub, path, c, mark: false) = at(x, 0pt, box(width: 200pt, height: 62pt, radius: 5pt, fill: c.fill.lighten(40%), stroke: 1pt + c.stroke, inset: 7pt, stack(
  spacing: 5pt,
  text(size: 8.5pt, weight: "bold", title),
  text(size: 7pt, fill: luma(70), sub),
  text(size: 7.5pt, font: "DejaVu Sans Mono")[ExecStart=/usr/local/bin/#if mark { tok("target", path) } else { path }],
)))

#slide[
  == Changed the Unit File? `daemon-reload`
  systemd reads the unit files once, and keeps them in its memory

  #drawing(width: 480pt, height: 62pt)[
    #only("-1", exec-copy(0pt, [📄 the file on disk], [`/etc/systemd/system/hello.service`], "hello.sh", file-c))
    #only("2-", exec-copy(0pt, [📄 the file on disk], [`/etc/systemd/system/hello.service`], "helo.sh", file-c, mark: true))
    #only("1-3", exec-copy(280pt, [🧠 the copy in systemd (PID 1)], [read at boot, or at the last `daemon-reload`], "hello.sh", sd-c))
    #only("4-", exec-copy(280pt, [🧠 the copy in systemd (PID 1)], [read again: now the same as the file], "helo.sh", sd-c, mark: true))
    #only("2-3", at(212pt, 18pt, text(size: 9pt, weight: "bold", fill: bad-color)[≠ #h(2pt) old!]))
    #only("4-", draw-arrow((202pt, 31pt), (278pt, 31pt), color: hl, thickness: 1.4pt))
    #only("4-", at(212pt, 14pt, text(size: 7.5pt, fill: hl, weight: "bold")[daemon-reload]))
  ]

  #v(0.5em)
  #block({
    set text(size: 0.66em)
    set text(size: 1.05em)
    reveal-terminal(start: 2, before: none, lines: (1, 3, 4, 5), full: false)[```terminal
    $ sudo nano /etc/systemd/system/hello.service    # hello.sh becomes helo.sh
    $ sudo systemctl restart hello
    Warning: The unit file, source configuration file or drop-ins of hello.service changed on disk. Run 'systemctl daemon-reload' to reload units.
    $ sudo systemctl daemon-reload
    $ sudo systemctl restart hello
    ```]
  })

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 at boot, systemd reads every unit file and keeps a copy in its memory]
    #only(2)[💡 we edit the file (here with a typo, `helo.sh`): the copy in memory does not change]
    #only(3)[💡 `restart` uses the *old* copy; systemd sees the file changed and warns us]
    #only(4)[💡 `daemon-reload`: systemd reads all the unit files again; `systemctl edit` does it for you]
    #only(5)[💡 now `restart` uses the new file, with the typo: next slide]
  ])
]

// ---------------------------------------------------------------------------
// When the service fails
// ---------------------------------------------------------------------------

#let typo-unit = ```ini
[Service]
ExecStart=/usr/local/bin/helo.sh
User=alice
Restart=on-failure
```
#let fail-status = (
  "$ systemctl status hello",
  (("failed", "×"), (none, " hello.service - Say hello every 5 seconds")),
  ((none, "     Loaded: loaded (/etc/systemd/system/hello.service; enabled; preset: disabled)"),),
  ((none, "        ..."),),
  ((none, "     Active: "), ("failed", "failed (Result: exit-code)"), (none, " since Tue 2026-12-08 23:21:21 EET; 2s ago")),
  ((none, "   Duration: 28ms"),),
  ((none, "        ..."),),
  ((none, "    Process: 1924 ExecStart=/usr/local/bin/helo.sh (code=exited, "), ("exec", "status=203/EXEC"), (none, ")")),
  ((none, "   Main PID: 1924 (code=exited, "), ("exec", "status=203/EXEC"), (none, ")")),
)
#let fail-journal = (
  "$ journalctl -u hello -n 12",
  ((none, "..."),),
  ((none, "Dec 08 23:21:20 localhost.localdomain (helo.sh)[1924]: hello.service: "), ("why", "Unable to locate executable '/usr/local/bin/helo.sh'"), (none, ": No such file or directory")),
  ((none, "Dec 08 23:21:20 localhost.localdomain (helo.sh)[1924]: hello.service: Failed at step EXEC spawning /usr/local/bin/helo.sh: No such file or directory"),),
  ((none, "Dec 08 23:21:20 localhost.localdomain systemd[1]: hello.service: Main process exited, code=exited, status=203/EXEC"),),
  ((none, "Dec 08 23:21:20 localhost.localdomain systemd[1]: hello.service: Failed with result 'exit-code'."),),
  ((none, "Dec 08 23:21:21 localhost.localdomain systemd[1]: hello.service: "), ("again", "Scheduled restart job, restart counter is at 3.")),
  ((none, "Dec 08 23:21:21 localhost.localdomain systemd[1]: hello.service: "), ("stop", "Start request repeated too quickly.")),
  ((none, "Dec 08 23:21:21 localhost.localdomain systemd[1]: hello.service: Failed with result 'exit-code'."),),
  ((none, "Dec 08 23:21:21 localhost.localdomain systemd[1]: "), ("stop", "Failed to start hello.service"), (none, " - Say hello every 5 seconds.")),
)

#slide[
  == When the Service Fails
  the typo is now in use: the program of `ExecStart=` does not exist

  #toolbox.side-by-side(columns: (2fr, 3fr), gutter: 1em)[
    #set text(size: 0.66em)
    #debug-code(name: "/etc/systemd/system/hello.service (part)", ((2,), (2,), (2,), (4,), (2,)))[#typo-unit]
  ][
    // a fixed height: the cards differ, the terminal below must not move
    #block(height: 76pt)[
      #set text(size: 0.8em)
      #only(1)[#explain([`sudo systemctl restart hello`], ([output], [nothing, exit code `0`]), ([why], [systemd only *started* it; the program fails a moment later]))]
      #only(2)[#explain([`×` and `failed`], ([state], [`failed`: the unit ended badly]), ([result], [`exit-code`: its process exited with an error code]))]
      #only(3)[#explain([`status=203/EXEC`], ([203], [a code of systemd, not of the program: the *exec* step failed]), ([why], [no `/usr/local/bin/helo.sh`; the same code if it is not executable, or, on Fedora, moved with `mv`]))]
      #only(4)[#explain([`Restart=on-failure` tries again], ([restart], [after each failure, up to 5 times in 10 seconds]), ([then], [systemd gives up: "repeated too quickly"]))]
      #only(5)[#explain([how to fix it], ([1], [correct the file: `hello.sh`]), ([2], [`sudo systemctl daemon-reload`]), ([3], [`sudo systemctl restart hello`]))]
    ]
  ]

  #v(0.3em)
  #block(height: 82pt, {
    set text(size: 0.6em)
    only(1, parts-terminal(("$ sudo systemctl restart hello", "$ echo $?", ((none, "0"),)), size: 1em))
    only(2, parts-terminal(fail-status, hl: ((("failed",), ip-peach),), size: 1em))
    only(3, parts-terminal(fail-status, hl: ((("exec",), ip-peach),), size: 1em))
    only(4, parts-terminal(fail-journal, hl: ((("again", "stop"), ip-peach),), size: 1em))
    only(5, parts-terminal(fail-journal, hl: ((("why",), ip-peach),), size: 1em))
  })

  #place(bottom + left, block(width: 100%)[
    #only(1)[💡 a successful `restart` does not mean the service works: always check]
    #only(2)[💡 `systemctl status` shows the failure: `×`, in red in the terminal]
    #only(3)[💡 the `Process:` line shows the command systemd tried to run, with the typo]
    #only(4)[💡 the journal tells the story: started, failed, started again... then systemd stops trying]
    #only(5)[💡 the journal also has the reason, from the process itself: `Unable to locate executable`]
  ])
]

