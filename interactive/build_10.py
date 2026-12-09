#!/usr/bin/env python3
"""Build the interactive page of lecture 10 (Services).

    python3 interactive/build_10.py
writes website/static/courses/10-services/index.html

The step-by-step pictures (the boot, a web server, the unit files, the D-Bus, the units, the start order, the
drop-ins ...) are drawn here, one SVG per step, and shown by the generic `scene` widget of widgets10.js; the life of a
service (`svc`) and the dependency keys (`deps`) are small simulators in widgets10.js; the demo terminal is the Fedora
lab VM, with a small systemd that reads the unit files of its file system (widgets10.js, profile '10').
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import *  # noqa
from page import Course, flash as flash_cards, render, REPO

OUT = os.path.join(REPO, "website/static/courses/10-services/index.html")
COURSE = Course()
chapter = COURSE.chapter
J = lambda *parts: "\n".join(parts)

# ---------------------------------------------------------------- colors (the slides of lecture 10)
NAVY, TEAL, MUTED, INK = "#004d65", "#00838f", "#5b6b71", "#1f2d33"
HL, HLBG, OKC, BADC = "#e65100", "#fff3e0", "#2e7d46", "#c62828"
HW = ("#ffe6cc", "#d79b00")        # the kernel, the hardware
USER = ("#bac8d3", "#23445d")      # a program in user space
SVC = ("#d5e8d4", "#82b366")       # a service
FILE = ("#fff3bf", "#f08c00")      # a file
SD = (HLBG, HL)                    # systemd, or what the step talks about
OFF = ("#f5f5f5", "#aaaaaa")       # not there, not used
BUS = ("#e1d5e7", "#9673a6")       # the bus
BLUE, RED, AMBER, GREY = ("#dae8fc", "#6c8ebf"), ("#f8cecc", "#b85450"), ("#fff2cc", "#d6b656"), ("#eef1f3", "#9aa9ae")
FAIL = ("#ffebee", BADC)
UNITC = {"service": SVC, "socket": BLUE, "target": USER, "timer": RED, "mount": BUS, "device": HW}
_ARROWS = {"navy": NAVY, "teal": TEAL, "orange": "#d79b00", "hl": HL, "green": OKC, "red": "#b85450", "grey": "#7d8d93", "blue": "#6c8ebf", "purple": "#9673a6", "lgrey": "#b9c2c6"}


# ---------------------------------------------------------------- SVG helpers (as in build_09)
def _t(x, y, s, size=15, w=400, fill=INK, a="middle", mono=False, it=False):
    fam = "'SF Mono',Menlo,Consolas,monospace" if mono else "system-ui,sans-serif"
    st = "italic " if it else ""
    return f'<text x="{x}" y="{y}" text-anchor="{a}" style="font:{st}{w} {size}px {fam}" fill="{fill}">{E(s)}</text>'


def _r(x, y, w, h, c, rx=10, sw=2, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c[0]}" stroke="{c[1]}" stroke-width="{sw}"{d}/>'


def _a(pts, color="navy", w=2.2, dash=False, head=True):
    d = " ".join(f"{x},{y}" for x, y in pts)
    m = f' marker-end="url(#f3-{color})"' if head else ""
    da = ' stroke-dasharray="6 5"' if dash else ""
    return f'<polyline points="{d}" fill="none" stroke="{_ARROWS.get(color, color)}" stroke-width="{w}" stroke-linejoin="round"{da}{m}/>'


def _p(d, color="navy", w=2.2, dash=False, head=True):
    m = f' marker-end="url(#f3-{color})"' if head else ""
    da = ' stroke-dasharray="6 5"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{_ARROWS.get(color, color)}" stroke-width="{w}"{da}{m}/>'


def _l(x1, y1, x2, y2, c="#7d8d93", w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}/>'


MARKERS = "<defs>" + "".join(f'<marker id="f3-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for k, c in _ARROWS.items()) + "</defs>"


def svgfig(w, h, body, label, cls=""):
    return f'<svg class="f3 {cls}" viewBox="0 0 {w} {h}" style="max-width:{w}px" role="img" aria-label="{E(label)}">{body}</svg>'


def tw(s, size=15, mono=False):
    return len(s) * size * (0.61 if mono else 0.56)


def box(x, y, w, h, c, title, sub=None, size=15, subsize=13, mono=False, submono=False, dash=False, sw=2, rx=8, tc=INK, sub2=None):
    """a rounded box, a bold title and up to two small lines, centered"""
    lines = 1 + (sub is not None) + (sub2 is not None)
    b = _r(x, y, w, h, c, rx, sw, dash)
    y0 = y + h / 2 - (lines - 1) * (subsize + 4) / 2 + size * 0.35
    b += _t(x + w / 2, round(y0, 1), title, size, 700, tc, mono=mono)
    if sub is not None:
        b += _t(x + w / 2, round(y0 + subsize + 6, 1), sub, subsize, 400, MUTED, mono=submono)
    if sub2 is not None:
        b += _t(x + w / 2, round(y0 + 2 * subsize + 10, 1), sub2, subsize, 400, MUTED, mono=submono)
    return b


def ubox(x, y, w, h, name, state=None, on=True, c=None, size=14, hl=False):
    """a unit: its name, its state below; the color of its type; inactive: grey and dashed"""
    c = c or UNITC.get(name.rsplit(".", 1)[-1], SVC)
    fill = c if on else ("#f6f6f6", "#a0a0a0")
    b = _r(x, y, w, h, fill, 6, 3 if hl else 1.8, not on)
    if hl:
        b = _r(x, y, w, h, (fill[0], HL), 6, 3, not on)
    ty = y + h / 2 + (size * 0.35 if state is None else -2)
    b += _t(x + w / 2, round(ty, 1), name, size, 700, INK if on else "#7a7a7a", mono=True)
    if state:
        b += _t(x + w / 2, round(ty + size + 2, 1), state, size - 2.5, 400, MUTED if on else "#9a9a9a", mono=True)
    return b


def mark(x, y, ok=True, r=11):
    """a round ✓ / ✗ badge"""
    c = OKC if ok else BADC
    p_ = f"M{x-4.5},{y} l3,3.5 l6,-7" if ok else f"M{x-4},{y-4} l8,8 M{x+4},{y-4} l-8,8"
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/><path d="{p_}" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'


def pill(x, y, s, c=HL, size=13, mono=True, bg="#fff"):
    w = tw(s, size, mono) + 14
    return f'<rect x="{x - w / 2:.1f}" y="{y - size + 1}" width="{w:.1f}" height="{size + 8}" rx="5" fill="{bg}" stroke="{c}" stroke-width="1.4"/>' + _t(x, y + 3, s, size, 700, c, mono=mono)


def lbl(x, y, s, size=13, c=MUTED, a="middle", bg=True, it=True, w=400):
    """a label on free space, on a white band so that lines never cross it"""
    ww = tw(s, size) + 8
    x0 = x - ww / 2 if a == "middle" else x - 4 if a == "start" else x - ww + 4
    band = f'<rect x="{x0:.1f}" y="{y - size}" width="{ww:.1f}" height="{size + 6}" fill="#fff"/>' if bg else ""
    return band + _t(x, y, s, size, w, c, a, it=it)


# ---------------------------------------------------------------- code files and terminals
def _hl_line(l, lang):
    if lang == "ini":
        if re.match(r"^\s*[#;]", l):
            return f'<span class="hl-c">{E(l)}</span>'
        m = re.match(r"^(\s*)(\[[^\]]+\])(.*)$", l)
        if m:
            return E(m.group(1)) + f'<span class="hl-t">{E(m.group(2))}</span>' + E(m.group(3))
        m = re.match(r"^(\s*)([A-Za-z][\w.-]*)(\s*=)(.*)$", l)
        if m:
            return E(m.group(1)) + f'<span class="hl-v">{E(m.group(2))}</span>' + E(m.group(3)) + E(m.group(4))
        return E(l)
    if lang == "yaml":
        m = re.match(r"^(\s*-?\s*)([\w-]+)(:)(.*)$", l)
        if m:
            v = m.group(4)
            vv = re.sub(r"(\btrue\b|\bfalse\b|\b\d[\d./]*\b)", r'<span class="hl-n">\1</span>', E(v))
            return E(m.group(1)) + f'<span class="hl-v">{E(m.group(2))}</span>' + m.group(3) + vv
        return E(l)
    if lang == "bash":
        out = E(l)
        if l.lstrip().startswith("#"):
            return f'<span class="hl-c">{out}</span>'
        out = re.sub(r"(&quot;.*?&quot;)", r'<span class="hl-s">\1</span>', out)
        out = re.sub(r"\b(while|true|do|done|if|then|fi)\b", r'<span class="hl-k">\1</span>', out)
        return out
    return E(l)


def hl_code(text, lang):
    return "\n".join(_hl_line(l, lang) for l in text.strip("\n").split("\n"))


def codef(title, text, lang="ini", cur=(), dim=(), cls=""):
    """a file of the slides: a title bar with its name, the lines highlighted; cur: the lines of this step (from 1)"""
    out = []
    for i, l in enumerate(text.strip("\n").split("\n"), 1):
        h = _hl_line(l, lang) or " "
        if i in cur:
            h = f'<span class="cur">{h}</span>'
        elif dim and i in dim:
            h = f'<span class="dimc">{h}</span>'
        out.append(h)
    return f'<figure class="cf {cls}"><div class="cf-h">📄 {E(title)}</div><pre class="cf-b">' + "\n".join(out) + "</pre></figure>"


def term_out(lines, marks=None, caption=None, cls=""):
    """a static terminal, like sh(), with parts of the output marked: marks {line: [substring, ...]}"""
    marks = marks or {}
    out = []
    for i, l in enumerate(lines.strip("\n").split("\n"), 1):
        if l.startswith("$ "):
            cmd, _, com = l[2:].partition("  #")
            out.append(f'<span class="p">$</span> <span class="c">{color_cmd(cmd)}</span>' + (f'<span class="k">  #{E(com)}</span>' if com else ""))
            continue
        s = E(l)
        for sub_ in marks.get(i, []):
            s = s.replace(E(sub_), f'<mark class="nm">{E(sub_)}</mark>', 1)
        out.append(f'<span class="o">{s}</span>')
    pre = f'<pre class="sh {cls}">' + "\n".join(out) + "</pre>"
    return f'<figure class="f" style="padding:0;border:0">{pre}<figcaption>{md(caption)}</figcaption></figure>' if caption else pre


def xtable(rows, head=None):
    h = f"<tr><th>{md(head[0])}</th><th>{md(head[1])}</th></tr>" if head else ""
    return '<table class="t sc-xt">' + h + "".join(f"<tr><td>{md(a)}</td><td>{md(b)}</td></tr>" for a, b in rows) + "</table>"


def scene(title, sub, scs, layout="side", cap=None):
    """scs: [(label, [(explanation md, picture html, state html or None), ...]), ...]"""
    labels = "|".join(l for l, _ in scs)
    tpl = []
    for i, (_, steps_) in enumerate(scs):
        for x, pic, st in steps_:
            body = f'<div class="sc-pic">{pic}</div>' + (f'<div class="sc-st">{st}</div>' if st else "")
            tpl.append(f'<template data-s="{i}" data-x="{E(md(x))}" data-c="{"two" if st else "one"}">{body}</template>')
    a = f' data-title="{E(title.replace("`", ""))}" data-sub="{E(md(sub))}" data-labels="{E(labels)}" data-layout="{layout}"'
    if cap:
        a += f' style="--cap:{cap}px"'
    return f'<div data-w="scene"{a}>' + "".join(tpl) + "</div>"


def w(name, **attrs):
    a = "".join(f' data-{k}="{E(str(v))}"' for k, v in attrs.items())
    return f'<div data-w="{name}"{a}></div>'


def term(missions, title, sub=None, cmds=(), variant=None):
    """the demo terminal of the lecture: the Fedora lab VM, with a small systemd"""
    a = f' data-profile="10" data-side="sd" data-title="{E(title)}"' + (f' data-missions="{missions}"' if missions else "")
    a += f' data-sub="{E(md(sub or "The Fedora lab VM, simulated: `systemctl`, `journalctl`, `sudo`, `kill`, `ps` and the files work; `reset` starts it again."))}"'
    if cmds:
        a += f' data-cmds="{E("|".join(cmds))}"'
    if variant:
        a += f' data-variant="{variant}"'
    return f'<div data-w="shell"{a}></div>'


def cheat(rows):
    return table(["Command", "Does"], rows, "k")


# ================================================================ 01 how Linux starts
BOOT_SHORT = """[kernel]
├── [PID 1]  systemd
│     ├── systemd-udevd
│     ├── NetworkManager
│     ├── gdm
│     └── user@1000.service
│           ├── bash
│           └── gnome-shell
└── kernel threads"""

BOOT_FULL = """[kernel]
├── [PID 1]  systemd
│     ├── systemd-journald
│     ├── systemd-udevd
│     ├── dbus-broker
│     ├── NetworkManager
│     ├── gdm
│     └── user@1000.service
│           └── systemd --user
│                 ├── gnome-shell
│                 └── gnome-terminal
│                       └── bash
└── [PID 2]  kthreadd
      └── kernel threads"""


def pid1_svg(step):
    b = box(0, 30, 136, 74, HW, "🐧 kernel", "at the end of boot", 16, 12)
    b += _a([(138, 67), (184, 67)], "grey") + lbl(161, 52, "runs", 13)
    b += box(188, 30, 136, 74, FILE, "/sbin/init", "🔗 only a link", 16, 13, mono=True, sw=3 if step == 0 else 2)
    if step >= 1:
        b += _a([(326, 67), (402, 67)], "grey", dash=True) + lbl(364, 52, "points to", 13)
        b += box(406, 30, 196, 74, FILE, "/usr/lib/systemd/", "systemd: the program", 15, 13, mono=True, sw=3 if step == 1 else 2)
    if step >= 2:
        b += _a([(604, 67), (642, 67)], "grey")
        b += f'<circle cx="696" cy="67" r="50" fill="{SD[0]}" stroke="{SD[1]}" stroke-width="{3 if step == 2 else 2}"/>' + _t(696, 66, "PID 1", 19, 800, INK) + _t(696, 88, "systemd", 14, 400, MUTED, mono=True)
    if step >= 3:
        b += _t(0, 150, "programs that can be init", 14, 700, NAVY, "start")
        for i, (n, wh, on) in enumerate((("systemd", "Fedora, Ubuntu, Arch", 1), ("SysV init", "the old Unix one, 1983", 0), ("Upstart", "old Ubuntu, until 2015", 0), ("OpenRC", "Alpine, Gentoo", 0), ("runit", "Void Linux", 0))):
            b += box(i * 150, 162, 144, 62, SD if on else ("#f6f6f6", "#b9b9b9"), n, wh, 15, 11.5, sw=2 if on else 1.4)
    return svgfig(750, 230 if step >= 3 else 140, b, "the kernel runs /sbin/init, a link to systemd, which becomes PID 1")


PID1_STEPS = [
    ("The kernel does not know systemd: it only runs the file `/sbin/init`.", pid1_svg(0), None),
    ("`/sbin/init` is a soft link (03 - Processes) to the real program.", pid1_svg(1), None),
    ("The program becomes the **first process**, PID 1. Check it: `ps -p 1 -o comm=` prints `systemd`.", pid1_svg(2), None),
    ("Any program can be `init`, if it starts the system and **never stops**. This course uses systemd.", pid1_svg(3), None),
]

page = chapter("boot", "How Linux starts", "The first process, PID 1", 8)
page("first", "The kernel starts one program: `init`", "The first process", J(
    why("A service is a program that the **first process** starts and watches. Knowing who starts what tells you who restarts a crashed web server, where its output goes, and why closing your terminal does not stop it."),
    duo(tree(BOOT_SHORT, here=(1, 2), notes={1: "the kernel", 2: "init"}, caption="The process tree after the login (03 - Processes)"),
        ul("the **kernel** starts **one** program, at the end of the boot",
           "it is **PID 1**, called `init`",
           "`init` starts everything else: the services, the login, your shell")),
    note("⚠️ init cannot stop", "If PID 1 ends, the kernel *panics*: the whole system stops. Even root cannot kill it (`kill 1` is ignored).", "warn"),
))
page("pid1", "Who is PID 1?", "`init` is a role", J(
    p("`init` is not one program, it is a **role**: the kernel runs whatever program is at `/sbin/init`."),
    scene("Who is PID 1?", "From the kernel to the first process, one step at a time.", [("PID 1", PID1_STEPS)], layout="stack"),
))
page("children", "The children of PID 1: services", "Services", J(
    p("Most of the processes started by PID 1 are **services**: they run in the background, **without a terminal**."),
    tree(BOOT_FULL, here=(3, 4, 5, 6, 7), changed=(8,), notes={3: "service: the logs", 4: "service: the devices", 5: "service: the messages", 6: "service: the network", 7: "service: the login screen", 8: "your services"}),
    p("`user@1000.service`: systemd starts a small systemd **for you** (user 1000), and it runs your session: your desktop, your terminal, your `bash`."),
    quiz("Who is the parent of `NetworkManager`?", ["`bash`", "the kernel", "PID 1, `systemd`", "`gdm`"], 2,
         "Services are started by PID 1: systemd itself forks and execs them, at boot or when they are needed."),
))
page("practice", "Try it: PID 1", "The first process", J(
    cheat([("`ps -p 1 -o comm=`", "the name of PID 1"), ("`ls -l /sbin/init`, `readlink -f /sbin/init`", "what the kernel runs: a link to systemd"), ("`pstree`", "the tree of the processes, from PID 1")]),
    term("sd-pid1", "The lab VM: who is PID 1?", cmds=("pstree",)),
))


# ================================================================ 02 services
def wait_svg():
    b = box(285, 105, 190, 64, SVC, "⚙️ a service", "sleeps, then answers", 16, 13)
    src = [(0, 0, "🌐 the network", "httpd: a browser asks", "for a web page", (285, 115)),
           (510, 0, "⏰ the clock", "cron: it is 08:00,", "run the backup", (475, 115)),
           (0, 200, "🔌 the kernel", "systemd-udevd: a USB", "stick was plugged in", (285, 160)),
           (510, 200, "💬 another program", "NetworkManager: nmcli", "asks it to connect", (475, 160))]
    for x, y, t, s1, s2, to in src:
        b += _r(x, y, 250, 74, ("#f8f8f8", "#bfbfbf"), 8, 1.4) + _t(x + 14, y + 26, t, 15, 700, INK, "start") + _t(x + 14, y + 47, s1, 13, 400, MUTED, "start") + _t(x + 14, y + 65, s2, 13, 400, MUTED, "start")
        fx = x + 250 if x == 0 else x
        fy = y + 37
        b += _a([(fx, fy), to], "hl", 2.4)
    return svgfig(760, 276, b, "a service waits for the network, the clock, the kernel or another program")


def httpd_svg(step):
    b = _r(300, 0, 460, 270, ("#fff", "#aaaaaa"), 10, 1.4, True) + _t(316, 22, "💻 the server (Fedora)", 14, 700, NAVY, "start")
    b += box(320, 34, 170, 52, SD, "systemd", "PID 1", 15, 12.5, mono=True)
    b += _a([(405, 88), (405, 122)], "grey") + lbl(412, 110, "starts it at boot", 12.5, a="start")
    b += box(320, 126, 170, 64, SVC, "⚙️ httpd", "port 80 · parent: PID 1", 16, 12.5, sw=3 if step in (1, 2) else 2)
    state = ["😴 sleeps: waits for a connection", "⏰ woken up by the kernel", "🔍 finds the file", "😴 sleeps again", "😴 sleeps again"][step]
    b += _t(405, 212, state, 13, 600, HL if step in (1, 2) else MUTED)
    if step >= 1:
        b += box(0, 120, 200, 76, USER, "🌐 a browser", "http://server/", 16, 13, submono=True)
        b += _a([(202, 142), (316, 142)], "hl", 2.6) + lbl(258, 134, "GET /index.html", 12.5, HL, it=False)
    if step >= 2:
        b += box(540, 126, 206, 64, FILE, "📄 /var/www/html/", "index.html: the pages", 14, 12.5, mono=True)
        b += _a([(492, 158), (536, 158)], "grey") + lbl(514, 150, "reads", 12)
    if step >= 3:
        b += _a([(316, 176), (204, 176)], "green", 2.6) + lbl(258, 192, "the page", 12.5, OKC)
    if step >= 4:
        b += box(540, 34, 206, 52, FILE, "⚙️ /etc/httpd/conf/", "httpd.conf: its settings", 14, 12.5, mono=True)
        b += _a([(560, 88), (480, 124)], "grey", dash=True)
        b += box(320, 226, 426, 36, SD, "📜 httpd.service: its unit file, how systemd starts it", None, 13.5, dash=True)
    return svgfig(760, 270, b, "a browser asks httpd for a page")


HTTPD_STEPS = [
    ("`httpd` (the Apache web server) starts at boot and waits for connections on **port 80**.", httpd_svg(0), None),
    ("A browser connects to port 80 and asks for a page: the kernel **wakes** `httpd` up.", httpd_svg(1), None),
    ("The pages are files in `/var/www/html/`.", httpd_svg(2), None),
    ("It sends the page back, then waits for the next browser: it **never ends**.", httpd_svg(3), None),
    ("Its settings are in `/etc/httpd/conf/`; its **unit file** tells systemd how to start it. Install and start it: `sudo dnf install httpd`, then `sudo systemctl enable --now httpd`.", httpd_svg(4), None),
]


def sysv_svg():
    X0, U = 150, 44
    def bar(t0, ln, y, name, c=FILE):
        return _r(X0 + t0 * U, y, ln * U - 3, 26, c, 4, 1.4) + _t(X0 + t0 * U + (ln * U - 3) / 2, y + 18, name, 13, 700)
    b = _t(0, 26, "SysV init", 15, 700, INK, "start") + _t(0, 46, "one script after", 13, 400, MUTED, "start") + _t(0, 62, "another", 13, 400, MUTED, "start")
    for t0, ln, n in ((0, 2, "udev"), (2, 2, "dbus"), (4, 3, "network"), (7, 1, "cron"), (8, 2, "ssh"), (10, 3, "gdm")):
        b += bar(t0, ln, 14, n)
    b += _t(X0 + 13 * U + 6, 32, "🔑 login", 14, 700, NAVY, "start")
    b += _t(0, 116, "systemd", 15, 700, INK, "start") + _t(0, 136, "all at once", 13, 400, MUTED, "start")
    for t0, ln, n, y, c in ((0, 2, "udev", 96, FILE), (0, 2, "dbus", 128, BLUE), (0, 1, "cron", 160, FILE), (0, 2, "ssh", 192, FILE), (2, 3, "network", 96, FILE), (2, 3, "gdm", 128, FILE)):
        b += bar(t0, ln, y, n, c)
    b += _t(X0 + 5 * U + 6, 114, "🔑 login", 14, 700, NAVY, "start")
    b += _t(X0 + 3 * U + 8, 182, "network and gdm need dbus (blue):", 13.5, 600, "#4a6d9e", "start") + _t(X0 + 3 * U + 8, 201, "they wait only for it, the others start at once", 13.5, 400, MUTED, "start")
    b += _a([(X0, 236), (X0 + 14 * U, 236)], "grey") + _t(X0 + 14 * U - 4, 230, "time", 13, 400, MUTED, "end")
    return svgfig(X0 + 14 * U + 10, 244, b, "SysV init starts one script after another; systemd starts the services in parallel")


page = chapter("services", "Services", "Programs that wait in the background", 14)
page("what", "A program and a service", "What is a service?", J(
    p("Both are processes; the difference is **who** starts them and **how long** they live."),
    table(["", "🧑 a program: `nano notes.txt`", "⚙️ a service: `NetworkManager`"], [
        ("started by", "you, from the shell", "PID 1, at boot (or when needed)"),
        ("parent", "`bash`", "PID 1 (`systemd`)"),
        ("terminal", "yes: `pts/0`", "**none**: `ps` shows `?`"),
        ("stops", "when you quit it", "at shutdown, or when it is not needed"),
        ("waits for", "your keys", "**requests**: network, clock, devices, programs")]),
    note("Another name: *daemon*", "Many service names end in `d`: `sshd`, `crond`, `httpd`, `systemd-journald`. Nobody types into a daemon: it has no terminal.", "blue"),
))
PS_OUT = """$ ps -e -o pid,ppid,tty,comm
    PID    PPID TT       COMMAND
      1       0 ?        systemd
      2       0 ?        kthreadd
    631       1 ?        systemd-journal
    667       1 ?        systemd-resolve
    763       1 ?        dbus-broker-lau
    800       1 ?        systemd-logind
    910       1 ?        NetworkManager
    952       1 ?        crond
   4100    1288 pts/0    bash"""
page("ps", "Services on the lab VM", "`ps -e`", J(
    p("The Fedora lab VM, just started: `ps -e` lists every process, `-o` chooses the columns (cut here)."),
    duo(term_out(PS_OUT, {5: ["1 ?"], 6: ["1 ?"], 7: ["1 ?"], 8: ["1 ?"], 9: ["1 ?"], 10: ["1 ?"], 11: ["pts/0"]}),
        table(["Service", "Its job"], [("`systemd-journald`", "keeps the logs"), ("`systemd-resolved`", "asks DNS for names"), ("`dbus-broker`", "messages between programs"),
                                       ("`systemd-logind`", "the logins and the sessions"), ("`NetworkManager`", "connects to the network"), ("`crond`", "runs commands at given times")], "k")),
    p("`PPID 1`: all started by `systemd`; `TT ?`: none has a terminal; only your `bash` has `pts/0`. `comm` keeps 15 characters: `systemd-journal` is `systemd-journald`."),
))
page("wait", "What does a service wait for?", "Sleeping until something happens", J(
    p("Most of the time a service **sleeps**: a sleeping process uses no processor time (03 - Processes). It wakes up when something happens:"),
    fig(wait_svg(), "Four kinds of requests; programs talk to services with messages, on the system bus (the D-Bus chapter)"),
    p("A **server** is a computer that runs services for the network: web, mail, SSH."),
))
page("httpd", "Example: a web server", "`httpd`", J(
    scene("A web server", "`httpd` sleeps until a browser asks for a page.", [("httpd", HTTPD_STEPS)], layout="stack"),
))
page("sysv", "Starting services: then and now", "SysV init and systemd", J(
    fig(sysv_svg(), "SysV init (1983): the scripts of /etc/init.d/, in a fixed order. systemd (2010; Fedora 2011, Debian and Ubuntu 2015): in parallel"),
    p("systemd knows the **dependencies**: a service starts as soon as what it needs is ready, so the boot is shorter."),
    quiz("Why does systemd boot faster than SysV init?", ["it is written in C", "it starts the services in parallel, each one waits only for what it needs", "it starts fewer services", "it skips the kernel"], 1,
         "SysV init ran one script after another; systemd knows the dependencies and starts everything else at the same time."),
))
page("practice", "Try it: a web server", "Services", J(
    p("Install `httpd`, start it, ask it for a page, and see that it is a child of PID 1, without a terminal."),
    cheat([("`ps -e -o pid,ppid,tty,comm`", "every process: its parent and its terminal"), ("`sudo dnf install httpd`", "the package: the program, its unit file, its settings"),
           ("`sudo systemctl enable --now httpd`", "start it now and at every boot"), ("`curl localhost`", "ask it for a page")]),
    term("sd-svc", "The lab VM: a web server", "The Fedora lab VM, simulated: `dnf install httpd`, `curl`, `systemctl`, `ps` work; `reset` starts again.", cmds=("ps -e -o pid,ppid,tty,comm",)),
))


# ================================================================ 03 systemd
JOBS = [("🚀", "starts the services", "in parallel, at boot or when asked", "systemctl start crond", SVC),
        ("🔗", "knows what needs what", "the dependencies between units", "After=dbus.service", BLUE),
        ("🔁", "restarts what crashed", "it is the parent: it sees it die", "Restart=on-failure", AMBER),
        ("🧺", "tracks every process", "a control group per service", "/system.slice/crond.service", BUS),
        ("📒", "keeps the logs", "all the output, in the journal", "journalctl -u crond", HW),
        ("⏰", "mounts and timers", "disks, and jobs at given times", ".mount  .timer", RED)]


def jobs_svg():
    cx, cy, r = 380, 150, 64
    b = ""
    for i, (e, t, s, ex, c) in enumerate(JOBS):
        x = 0 if i < 3 else 500
        y = (i % 3) * 102
        ax = x + 260 if i < 3 else x
        ay = y + 44
        dx, dy = ax - cx, ay - cy
        L = (dx * dx + dy * dy) ** .5
        b += _l(ax, ay, round(cx + r * dx / L, 1), round(cy + r * dy / L, 1), c[1], 2, "6 5")
        b += _r(x, y, 260, 88, (c[0], c[1]), 10, 1.8)
        b += _t(x + 14, y + 30, e + " " + t, 15.5, 700, NAVY, "start") + _t(x + 14, y + 52, s, 13, 400, MUTED, "start") + _t(x + 14, y + 74, ex, 13, 600, INK, "start", mono=True)
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{HLBG}" stroke="{HL}" stroke-width="3"/>' + _t(cx, cy + 2, "systemd", 18, 800, NAVY, mono=True) + _t(cx, cy + 24, "PID 1", 13, 400, MUTED)
    return svgfig(760, 296, b, "the six jobs of systemd")


NM_UNIT = """[Unit]
Description=Network Manager
Documentation=man:NetworkManager(8)
Wants=network.target
After=network-pre.target dbus.service
Before=network.target
BindsTo=dbus.service

[Service]
Type=dbus
BusName=org.freedesktop.NetworkManager
ExecStart=/usr/bin/NetworkManager --no-daemon
Restart=on-failure
ProtectHome=read-only
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target"""
NM_SECTIONS = [
    ("📇 `[Unit]`: **what** it is.", range(1, 8), [("`Description`", "its name in `systemctl status` and in the journal"), ("`Wants`, `After`, …", "what it needs, and the order: the dependencies (later)")]),
    ("⚙️ `[Service]`: **how** to run it.", range(9, 16), [("`ExecStart`", "the command systemd runs"), ("`Type`, `Restart`, …", "when it is ready, restarts, limits (Units chapter)")]),
    ("🎯 `[Install]`: **when** to start it.", range(17, 19), [("`WantedBy`", "not used when it runs: only `systemctl enable` reads it, to hook it to a target")]),
]


def where_svg(step):
    b = ""
    rows = [(0, "/etc/systemd/system/", "✍️ yours: you write here", SD), (88, "/run/systemd/system/", "⏳ made while running, gone at reboot", OFF), (176, "/usr/lib/systemd/system/", "📦 from the packages", FILE)]
    show = {0: [2], 1: [1, 2], 2: [0, 1, 2], 3: [0, 1, 2], 4: [0, 1, 2]}[step]
    for k, (y, path, sub, c) in enumerate(rows):
        if k not in show:
            b += _r(34, y, 486, 76, ("#fbfbfb", "#d6d6d6"), 8, 1.2, True)
            continue
        b += _r(34, y, 486, 76, (c[0], c[1]), 8, 1.8) + _t(48, y + 30, path, 14.5, 700, INK, "start", mono=True) + _t(48, y + 54, sub, 13, 400, MUTED, "start")
        if step >= 2:
            b += f'<circle cx="16" cy="{y + 38}" r="13" fill="{NAVY}"/>' + _t(16, y + 43, str(k + 1), 14, 800, "#fff")
    def chip(x, y, s, st=""):
        ww = tw(s, 13, True) + 14
        c = {"": ("#fff", "#8a8a8a"), "new": ("#fff", HL), "gone": ("#fff", "#c8c8c8")}[st]
        out = _r(x, y, ww, 24, c, 4, 2 if st == "new" else 1.2) + _t(x + 7, y + 17, s, 13, 600 if st == "new" else 400, "#a0a0a0" if st == "gone" else INK, "start", mono=True)
        if st == "gone":
            out += _l(x + 5, y + 12, x + ww - 5, y + 12, "#a0a0a0", 1.4) + _t(x + ww + 6, y + 17, "ignored", 12.5, 700, BADC, "start", it=True)
        return out
    if 0 in show:
        b += chip(300, 8, "hello.service")
        if step == 3:
            b += chip(300, 40, "NetworkManager.service", "new")
    if 1 in show:
        b += _t(300, 126, "(made by programs)", 13, 400, MUTED, "start", it=True)
    b += chip(300, 184, "NetworkManager.service", "gone" if step == 3 else "")
    b += chip(300, 216, "sshd.service")
    return svgfig(520 if step != 3 else 560, 254, b, "the three folders of the unit files")


WHERE_STEPS = [
    ("`dnf install NetworkManager` puts `NetworkManager.service` here; the next update **overwrites** it.", where_svg(0), None),
    ("Programs may create units while the system runs, in `/run`; they are gone at the next boot.", where_svg(1), None),
    ("Your own units go in `/etc`: systemd looks there **first**, then in `/run`, then in `/usr/lib`, and takes the **first** file with that name.", where_svg(2), None),
    ("The same name in two folders: systemd uses the copy from `/etc` and **ignores** the package's file.", where_svg(3),
     term_out("$ cd /usr/lib/systemd/system/\n$ sudo cp NetworkManager.service /etc/systemd/system/\n$ sudo systemctl daemon-reload\n$ systemctl cat NetworkManager\n# /etc/systemd/system/NetworkManager.service\n[Unit]\nDescription=Network Manager\n...", {5: ["/etc/systemd/system/"]}, cls="sc-sh")),
    ("`systemctl revert`: delete your copy, back to the package's file. To change only a few lines, use a **drop-in** (Configuring Services).", where_svg(4),
     term_out("$ sudo systemctl revert NetworkManager\nRemoved '/etc/systemd/system/NetworkManager.service'.\n$ systemctl cat NetworkManager\n# /usr/lib/systemd/system/NetworkManager.service\n...", {4: ["/usr/lib/systemd/system/"]}, cls="sc-sh")),
]

page = chapter("systemd", "systemd", "The system and service manager", 12)
page("jobs", "What systemd does", "Much more than starting programs", J(
    p("systemd is the `init` of most distributions: the *system and service manager*."),
    fig(jobs_svg()),
    p("Not one program but a **family**, each one does a job: `systemd-journald`, `systemd-logind`, `systemd-resolved`, `systemd-udevd`, `systemd-networkd`; and the commands that talk to them, `systemctl` and `journalctl`."),
))
page("unitfile", "A unit file", "Three sections", J(
    p("Everything systemd knows about a service is in a text file, the **unit file**: what it is, how to run it, when to start it."),
    scene("The unit file of NetworkManager", "Fedora 44, shortened: one section at a time.", [("NetworkManager.service", [(x, codef("NetworkManager.service (shortened)", NM_UNIT, cur=set(cur)), xtable(rows)) for x, cur, rows in NM_SECTIONS])]),
))
page("where", "Where are the unit files?", "Three folders", J(
    scene("Three folders, in order", "systemd looks in them in order and takes the first file with that name.", [("unit files", WHERE_STEPS)]),
    bad("Editing the file in `/usr/lib`", "It belongs to the package: `dnf upgrade` replaces it, and your changes are lost.", "copy it to `/etc/systemd/system/`, or better, add a drop-in with `systemctl edit` (Configuring Services)."),
))
page("practice", "Cheat sheet and practice", "The unit files", J(
    cheat([("`ls /usr/lib/systemd/system`", "the unit files of the packages"), ("`ls /etc/systemd/system`", "yours: your units, and the links of `enable`"),
           ("`systemctl cat UNIT`", "the unit file systemd uses, and its drop-ins"), ("`sudo systemctl daemon-reload`", "read all the unit files again"),
           ("`sudo systemctl revert UNIT`", "delete your copies in `/etc`")]),
    term("sd-files", "The lab VM: the unit files", cmds=("systemctl cat sshd",)),
))


# ================================================================ 04 D-Bus
def bus_svg(step):
    cl = ["nmcli", "Settings", "systemctl", "hostnamectl"]
    sv = ["NetworkManager", "systemd", "systemd-logind", "systemd-hostnamed"]
    ys = [10, 70, 130, 190]
    b = ""
    if step == 0:
        for a in ys:
            for c in ys:
                b += _l(182, a + 22, 578, c + 22, "#b5b5b5", 1.4)
        b += lbl(380, 128, "16 ways to talk?", 16, BADC, it=False, w=700)
    else:
        b += _r(352, 0, 56, 236, BUS, 8, 2) + f'<text x="380" y="118" transform="rotate(-90 380 118)" text-anchor="middle" style="font:800 16px system-ui,sans-serif" fill="{INK}">a bus</text>'
        for y in ys:
            b += _l(182, y + 22, 350, y + 22, BUS[1], 2.4) + _l(410, y + 22, 578, y + 22, BUS[1], 2.4)
    for y, n in zip(ys, cl):
        b += box(0, y, 180, 44, USER, n, mono=n != "Settings", size=14.5)
    for y, n in zip(ys, sv):
        b += box(580, y, 180, 44, SVC, n, size=14.5, mono=n.startswith("systemd-"))
    return svgfig(760, 240, b, "without a bus every program talks to every service; with a bus each one connects once")


BUS_STEPS = [("Without help, every program needs its own way to talk to every service.", bus_svg(0), None),
             ("With a **bus**, everyone connects once; the bus finds a service by its **name**, starts it if needed, checks who may ask.", bus_svg(1), None)]


def buses_svg():
    b = box(200, 0, 360, 70, ("#f3f3f3", "#969696"), "📜 D-Bus: the rules", "how a message looks, how programs are named,", 17, 13, sub2="calls and signals")
    b += _a([(300, 72), (190, 106)], "purple", 2) + lbl(232, 92, "follows", 13)
    b += _a([(460, 72), (570, 106)], "purple", 2) + lbl(528, 92, "follows", 13)
    for x, t, n, s, m1, m2 in ((0, "🖥️ the system bus", "one for the whole computer", "/run/dbus/system_bus_socket", "the services: NetworkManager,", "systemd, systemd-logind"),
                                (400, "🧑 a session bus", "one for every user that logged in", "/run/user/1000/bus", "the programs of that user:", "the desktop, Files, the browser")):
        b += _r(x, 110, 360, 136, ("#f6f1f8", BUS[1]), 10, 2)
        b += _t(x + 16, 138, t, 16, 800, INK, "start") + _t(x + 16, 162, n, 13.5, 600, MUTED, "start") + _t(x + 16, 186, "🔌 " + s, 13, 400, INK, "start", mono=True)
        b += _t(x + 16, 212, m1, 13.5, 400, INK, "start") + _t(x + 16, 232, m2, 13.5, 400, INK, "start")
    return svgfig(760, 250, b, "D-Bus is the rules; the system bus and the session buses follow them")


def tools_svg():
    b = box(470, 50, 290, 96, SVC, "⚙️ NetworkManager", "the service: runs as root, all the time,", 16, 13, sub2="no window, no terminal")
    b += box(470, 186, 290, 52, HW, "🐧 the kernel", "the network cards, the addresses", 15, 13)
    b += _a([(615, 148), (615, 182)], "grey") + lbl(622, 172, "configures", 12.5, a="start")
    b += _r(330, 0, 44, 244, BUS, 8, 2) + f'<text x="352" y="122" transform="rotate(-90 352 122)" text-anchor="middle" style="font:800 14px system-ui,sans-serif" fill="{INK}">system bus</text>'
    b += _l(376, 98, 468, 98, BUS[1], 2.6) + pill(422, 88, "connect!", HL, 12)
    b += box(0, 20, 250, 70, USER, "🖥️ nmcli", "a CLI: a command for the terminal", 16, 13)
    b += _l(252, 55, 328, 55, BUS[1], 2.6) + pill(290, 45, "connect!", HL, 12)
    b += box(0, 160, 250, 70, USER, "🪟 Settings › Network", "a UI: windows and buttons", 16, 13)
    b += _l(252, 195, 328, 195, BUS[1], 2.6) + pill(290, 185, "connect!", HL, 12)
    return svgfig(760, 246, b, "nmcli and Settings send the same message to NetworkManager, on the system bus")


def calls_svg():
    b = _t(0, 20, "📞 a call", 16, 800, NAVY, "start")
    b += box(0, 40, 130, 52, USER, "nmcli", mono=True) + box(230, 40, 170, 52, SVC, "NetworkManager", size=14)
    b += _a([(132, 56), (226, 56)], "hl", 2.6) + _a([(226, 78), (136, 78)], "green", 2.6)
    b += _t(0, 128, "call: connect (nmcli connection up)", 14, 700, HL, "start") + _t(0, 150, "reply: done, or the error", 14, 700, OKC, "start")
    b += _l(425, 0, 425, 190, "#c0c0c0", 1.4, "3 4")
    b += _t(445, 20, "📢 a signal", 16, 800, NAVY, "start")
    b += box(445, 62, 160, 52, SVC, "NetworkManager", size=14)
    for i, n in enumerate(("the network icon", "Settings", "nmcli monitor")):
        y = 10 + i * 62
        b += box(640, y, 120, 46, USER, n, size=13, mono=n.startswith("nmcli"))
        b += _a([(607, 88), (636, y + 23)], "hl", 2)
    b += _t(445, 150, "signal: \"connected!\"", 14, 700, HL, "start") + _t(445, 172, "nobody answers", 14, 400, MUTED, "start")
    return svgfig(760, 196, b, "a call has a reply; a signal goes to every program that listens")


def dbsd_svg():
    cols = [("1. systemctl asks systemd", ["$ systemctl start crond", "a call to systemd:|StartUnit(\"crond.service\")", "systemd starts crond"]),
            ("2. is the service ready?", ["systemd starts|NetworkManager", "it takes its name|on the bus", "systemd sees the name:|ready, active (running)"]),
            ("3. started by a message", ["hostnamectl calls a|service that does not run", "the bus asks systemd|to start it", "systemd starts|systemd-hostnamed"])]
    b = ""
    for i, (t, steps_) in enumerate(cols):
        x = i * 256
        b += _t(x, 18, t, 14.5, 800, NAVY, "start")
        for k, s in enumerate(steps_):
            y = 32 + k * 78
            c = [("#f8f8f8", "#bdbdbd"), SD, SVC][k]
            l = s.split("|")
            b += _r(x, y, 244, 58, c, 8, 1.6)
            if len(l) == 1:
                b += _t(x + 122, y + 34, l[0], 13.5, 600, INK, mono=l[0].startswith("$"))
            else:
                b += _t(x + 122, y + 25, l[0], 13.5, 500, INK, mono="(" in l[0]) + _t(x + 122, y + 45, l[1], 13.5, 500, INK, mono="(" in l[1])
            if k < 2:
                b += _a([(x + 122, y + 60), (x + 122, y + 76)], "grey")
    return svgfig(760, 268, b, "systemctl, the readiness of a service and the activation by a message all go through the bus")


page = chapter("dbus", "D-Bus", "How programs talk to services", 14)
page("bus", "One bus instead of many wires", "Programs talk to services", J(
    scene("Why a bus?", "Four programs, four services.", [("bus", BUS_STEPS)], layout="stack"),
))
page("buses", "D-Bus and its buses", "The rules and the programs", J(
    p("**D-Bus** is not a program: it is a set of rules (a *protocol*), like the rules of the post. A **bus** is a program that carries the messages."),
    fig(buses_svg(), "The same rules, two kinds of buses: two programs, two sockets, and they never mix"),
    p("The system bus is a service too: `dbus.service` (on Fedora the program is *dbus-broker*)."),
))
page("tools", "A service and its tools", "CLI and UI", J(
    p("A service has no window and no terminal: nobody can click or type into it. So it comes with **tools** that send it messages on the bus: a **CLI** (a command) and often a **UI** (windows)."),
    fig(tools_svg(), "The service does the work for both: the same connections in nmcli and in Settings"),
    table(["The service", "Its CLI", "Its UI"], [("NetworkManager", "`nmcli`", "*Settings › Network*"), ("systemd", "`systemctl`", "–"), ("`systemd-logind`", "`loginctl`", "–"),
                                               ("`systemd-hostnamed`", "`hostnamectl`", "*Settings › About*"), ("`systemd-timedated`", "`timedatectl`", "*Settings › Date & Time*"), ("`firewalld`", "`firewall-cmd`", "*firewall-config*")]),
    p("The services of systemd come with a `…ctl` command (from *control*). To learn a service, find its CLI: `man nmcli`, `man firewall-cmd`."),
))
page("calls", "Calls and signals", "Two kinds of messages", J(
    fig(calls_svg()),
    ul("a **call**: one program asks one service, and waits for the reply",
       "a **signal**: a service announces news, every program that listens gets it"),
))
page("travel", "Inside the bus: a message, step by step", "How messages are passed", J(
    p("Every program on the bus has a **socket** to the bus program (`dbus-broker`); a message goes to the bus, the bus finds the receiver and passes it on. A message is a header (who sends it, to whom, which object and method) and a body (the arguments)."),
    w("dbus"),
    table(["Message type", "Has", "Answered by"], [("`method_call`", "a destination, a path, an interface and a method", "a `method_return`, or an `error`"),
                                                   ("`method_return`, `error`", "`reply_serial`: the number of the call it answers", "–"),
                                                   ("`signal`", "no destination: every program with a matching rule gets a copy", "nobody")]),
    p("On the lab VM, `busctl list` shows the names and `sudo busctl monitor` every message, as they pass (the practice page of this chapter)."),
))
page("sd", "The system bus and systemd", "D-Bus and systemd", J(
    fig(dbsd_svg()),
    ul("`systemctl` only sends a D-Bus call: on the system bus, or as root on systemd's own socket `/run/systemd/private`",
       "`Type=dbus` and `BusName=` in a unit file: systemd waits for the name; this is why NetworkManager has `After=dbus.service`",
       "a service can start when the first message for it comes: no message, no process"),
    quiz("`hostnamectl` asks `systemd-hostnamed` for the name of the computer, but `systemd-hostnamed` does not run. What happens?", ["`hostnamectl` fails", "the bus asks systemd to start it, then the call goes through", "`hostnamectl` starts it with `fork`", "the kernel starts it"], 1,
         "`systemd-hostnamed` is started by a message: the bus sees the call for a name that nobody has, and asks systemd to start the service that owns it."),
))
page("practice", "Try it: the system bus", "D-Bus", J(
    cheat([("`busctl list`", "the names on the system bus; `(activatable)`: the first message starts its service"), ("`hostnamectl`", "the CLI of `systemd-hostnamed`"),
           ("`systemctl cat NetworkManager | grep Bus`", "`Type=dbus`, `BusName=`: systemd waits for the name"), ("`ls -l /run/dbus`", "the socket of the system bus"), ("`sudo busctl monitor`", "every message, as it passes")]),
    term("sd-dbus", "The lab VM: the system bus", "The Fedora lab VM, simulated: `busctl list`, `hostnamectl`, `systemctl` work; `reset` starts again.", cmds=("busctl list",)),
))


# ================================================================ 05 units
UTYPES = [("service", "⚙️", "a program"), ("socket", "🔌", "a port or a socket file"), ("target", "🎯", "a group, a goal"), ("timer", "⏰", "a time"), ("mount", "📁", "a folder with a disk"), ("device", "💾", "a device of the kernel")]


def types_svg():
    b = _r(170, 4, 220, 44, ("#f0f0f0", "#a8a8a8"), 5, 1.6) + _t(280, 34, "NetworkManager", 20, 800, INK, mono=True) + _t(280, 70, "the name", 13, 400, MUTED)
    b += _r(392, 4, 150, 44, SVC, 5, 1.6) + _t(467, 34, ".service", 20, 800, INK, mono=True) + _t(467, 70, "the type", 13, 400, MUTED)
    for i, (t, e, wh) in enumerate(UTYPES):
        c = UNITC[t]
        x = i * 128
        b += _r(x, 90, 120, 96, c, 8, 1.6) + _t(x + 60, 120, e, 20) + _t(x + 60, 148, "." + t, 15, 800, INK, mono=True)
        words = wh.split(" ")
        l1, l2 = (wh, None) if len(wh) <= 15 else (" ".join(words[:len(words) // 2 + 1]), " ".join(words[len(words) // 2 + 1:]))
        b += _t(x + 60, 168, l1, 12.5, 400, MUTED) + (_t(x + 60, 182, l2, 12.5, 400, MUTED) if l2 else "")
    b += ubox(0, 212, 190, 52, "crond.service", "inactive (dead)", on=False)
    b += _a([(194, 238), (564, 238)], "hl", 2.6) + lbl(379, 230, "activated: at boot, by you, by an event", 13.5, HL, it=False, w=600)
    b += ubox(570, 212, 190, 52, "crond.service", "active (running)")
    return svgfig(760, 270, b, "a unit name ends with its type; a unit is inactive or active")


def service_svg():
    tr = [("🎯 at boot: a target wants it", "WantedBy=multi-user.target"), ("🧑 you ask for it", "systemctl start crond"), ("🔗 another unit needs it", "a socket, a timer, Wants=")]
    b = ""
    for i, (t, s) in enumerate(tr):
        y = i * 70
        b += _r(0, y, 270, 56, ("#f8f8f8", "#bcbcbc"), 6, 1.3) + _t(12, y + 24, t, 14.5, 700, INK, "start") + _t(12, y + 45, s, 12.5, 400, MUTED, "start", mono=True)
        b += _a([(272, y + 28), (318, 104)], "grey", 1.8)
    b += ubox(322, 76, 200, 58, "crond.service", "active (running)")
    b += _a([(524, 105), (566, 105)], "navy") + lbl(545, 66, "fork + exec", 12.5)
    b += box(570, 76, 190, 58, USER, "⚙️ crond", "the process", 16, 13)
    b += _t(322, 170, "🛑 the process ends: inactive (dead), or failed if it crashed", 13.5, 400, INK, "start")
    b += _t(322, 194, "⏱️ but when has it started? Type=, next page", 13.5, 400, INK, "start")
    return svgfig(760, 206, b, "a service is activated at boot, by you or by another unit; then systemd forks and execs its program")


def type_svg():
    X0, U = 236, 92
    def bar(t0, t1, r, s, c):
        return _r(X0 + t0 * U, r * 60 + 14, (t1 - t0) * U - 2, 26, c, 4, 1.3) + _t(X0 + (t0 + t1) / 2 * U, r * 60 + 32, s, 12.5, 600, INK, mono=True)
    rows = [("simple", "the default", [(0, 5.5, "active (running)", SVC)], 0, "started at once"),
            ("oneshot", "a job to do once", [(0, 2.2, "activating (start)", FILE)], 2.2, "started when it exits"),
            ("dbus", "NetworkManager", [(0, 1.6, "activating", FILE), (1.6, 5.5, "active (running)", SVC)], 1.6, "when it takes its bus name"),
            ("notify", "systemd-journald", [(0, 2.8, "activating (start)", FILE), (2.8, 5.5, "active (running)", SVC)], 2.8, "when it says \"ready\"")]
    b = _l(X0, 0, X0, 244, "#a0a0a0", 1.2, "3 4") + _a([(X0, 246), (X0 + 5.6 * U, 246)], "grey")
    b += _t(X0, 266, "fork + exec", 13, 400, MUTED) + _t(X0 + 5.5 * U, 266, "time", 13, 400, MUTED, "end")
    for r, (ty, ex, bars, ready, why_) in enumerate(rows):
        y = r * 60
        b += _r(0, y + 6, 220, 44, ("#f3f3f3", "#cfcfcf"), 6, 1) + _t(12, y + 25, "Type=" + ty, 14.5, 700, INK, "start", mono=True) + _t(12, y + 43, ex, 12.5, 400, MUTED, "start")
        for t0, t1, s, c in bars:
            b += bar(t0, t1, r, s, c)
        xr = X0 + ready * U
        b += _l(xr, y + 8, xr, y + 46, OKC, 3) + _t(xr + 6, y + 10, "✅ " + why_, 13, 700, OKC, "start" if ready < 3 else "start")
    return svgfig(760, 272, b, "the moment systemd considers a service started, for each Type=")


def socket_svg(step):
    b = _t(340, 62, "📮 /run/cups/cups.sock", 13.5, 400, MUTED, mono=True)
    b += ubox(240, 76, 200, 64, "cups.socket", "active (listening)")
    b += ubox(550, 76, 210, 64, "cups.service", "active (running)" if step >= 2 else "inactive (dead)", on=step >= 2, hl=step == 2)
    if step >= 1:
        b += box(0, 76, 170, 64, USER, "🧑 a program", "you press Print", 15, 13)
        b += _a([(172, 108), (236, 108)], "hl", 2.6) + lbl(204, 98, "connects", 12.5, HL)
    if step >= 2:
        b += _a([(442, 94), (546, 94)], "hl", 2.6) + lbl(494, 86, "starts", 12.5, HL)
    if step >= 3:
        b += _a([(442, 124), (546, 124)], "hl", 2.6) + lbl(494, 160, "hands over the socket", 12.5, HL)
        b += _a([(655, 142), (655, 196), (85, 196), (85, 144)], "green", 2.4) + lbl(370, 202, "the page is printed", 13, OKC)
    return svgfig(760, 214, b, "the first connection to cups.socket starts cups.service")


SOCKET_STEPS = [
    ("At boot, systemd opens the socket **itself**: the service does not have to run yet.", socket_svg(0), None),
    ("A program connects to the socket, the door of the printing service.", socket_svg(1), None),
    ("The first connection **activates** the service with the same name: `cups.socket` starts `cups.service`.", socket_svg(2), None),
    ("The service gets the socket from systemd, accepts the connection and answers; next time it already runs.", socket_svg(3), None),
]


def target_svg():
    b = _r(0, 0, 370, 36, ("#f8f8f8", "#bcbcbc"), 6, 1.3) + _t(12, 24, "🎯 at boot: graphical.target requires it", 14, 600, INK, "start")
    b += _a([(185, 38), (185, 54)], "grey")
    b += ubox(90, 56, 190, 40, "multi-user.target")
    b += _r(0, 110, 370, 140, ("#fafafa", "#9a9a9a"), 10, 1.4, True) + lbl(30, 128, "wants", 13, a="start")
    for n, x, y in (("crond.service", 10, 140), ("sshd.service", 188, 140), ("NetworkManager.service", 10, 196), ("chronyd.service", 188, 196)):
        b += ubox(x, y, 172, 42, n, size=12 if len(n) > 16 else 13.5)
    b += _a([(185, 98), (185, 108)], "grey")
    # a milestone
    b += _a([(400, 250), (760, 250)], "grey") + _t(756, 244, "time", 13, 400, MUTED, "end")
    b += _l(612, 44, 612, 248, USER[1], 2, "6 5")
    b += ubox(532, 0, 160, 40, "network.target")
    b += ubox(400, 80, 200, 40, "NetworkManager.service", size=12.5) + _t(500, 140, "Before=network.target", 12.5, 400, MUTED, mono=True)
    b += ubox(620, 160, 140, 40, "sshd.service") + _t(760, 222, "After=network.target", 12.5, 400, MUTED, "end", mono=True)
    return svgfig(760, 256, b, "a target is a group of units, and a milestone of the boot")


def timer_svg():
    b = ubox(0, 10, 220, 60, "fstrim.timer", "active (waiting)")
    b += _a([(222, 40), (316, 40)], "grey") + lbl(269, 30, "every week", 12.5)
    b += ubox(320, 10, 220, 60, "fstrim.service", "inactive (dead)", on=False)
    b += _r(560, 0, 200, 140, ("#f8f8f8", "#bcbcbc"), 6, 1.2) + _t(572, 22, "the keys of a timer", 13.5, 800, INK, "start")
    for i, (k, v) in enumerate((("OnCalendar=weekly", "a date and a time"), ("OnBootSec=15min", "some time after the boot"), ("Persistent=true", "missed? at the next boot"))):
        b += _t(572, 46 + i * 36, k, 12.5, 700, NAVY, "start", mono=True) + _t(572, 62 + i * 36, v, 12, 400, MUTED, "start")
    b += _t(0, 140, "fstrim.service runs at each green mark, then stops", 12.5, 400, MUTED, "start", it=True)
    b += _r(0, 152, 756, 22, RED, 4, 1.2) + _t(10, 168, "fstrim.timer: waiting", 12.5, 400, INK, "start", mono=True)
    for i in range(4):
        x = 60 + i * 210
        b += _r(x - 8, 182, 16, 40, SVC, 3, 1.2) + _t(x, 242, "Mon 00:00", 12.5, 400, MUTED)
    b += _a([(0, 256), (760, 256)], "grey")
    return svgfig(760, 260, b, "a timer waits, and at the time it starts the service with the same name")


def devmount_svg():
    b = _t(36, 52, "💾", 30) + _t(36, 82, "plugged in", 12.5, 400, MUTED)
    b += _a([(66, 46), (96, 46)], "grey")
    b += box(100, 10, 150, 70, HW, "🐧 kernel", "a new disk: sdb1", 15, 13)
    b += _a([(252, 46), (306, 46)], "grey") + lbl(279, 36, "udev", 12.5)
    b += ubox(310, 14, 230, 62, "dev-sdb1.device", "active (plugged)")
    b += _a([(425, 78), (425, 118)], "grey") + lbl(432, 104, "the desktop mounts it", 12.5, a="start")
    b += ubox(250, 122, 350, 62, "run-media-student-STICK.mount", "active (mounted)", size=13.5)
    b += f'<text xml:space="preserve" x="612" y="134" style="white-space:pre;font:400 13px \'SF Mono\',Menlo,monospace" fill="{INK}"><tspan x="612" dy="0">/</tspan><tspan x="612" dy="18">└── run/media/</tspan><tspan x="612" dy="18">    student/</tspan><tspan x="612" dy="18">    └── STICK/</tspan></text>'
    b += _t(612, 214, "the files of the stick", 12.5, 400, MUTED, "start", it=True)
    return svgfig(760, 222, b, "a USB stick: a device unit, then a mount unit")


page = chapter("units", "Units", "What systemd takes care of, and what activates it", 18)
page("types", "Everything is a unit", "Units", J(
    p("Everything systemd takes care of is a **unit**, described by a unit file. The name of a unit ends with its **type**."),
    fig(types_svg(), "Six types you will meet; something has to activate a unit"),
))
page("service", "`.service`: a program", "Active while its process runs", J(
    fig(service_svg()),
    p("`crond`, the service that runs commands at given times: the most common type of unit. The state of the unit follows its process."),
))
page("type", "When has a service started?", "`Type=`", J(
    p("`Type=` tells systemd when the service has **started**: the units that wait for it (`After=`) may go only then. Before, `systemctl status` says `activating (start)`."),
    fig(type_svg(), "The ✅: the moment systemd considers the service started"),
    w("types"),
    p("Which one? A new program: `simple` or `exec`; a program that can tell when it is ready: `notify` (or `dbus`, if it offers its work on the bus); a job that ends: `oneshot`; an old daemon that forks itself: `forking`. One more, `idle`, is `simple` that waits until the other jobs of the boot are done."),
))
page("socket", "`.socket`: start on demand", "Socket activation", J(
    scene("A socket starts its service", "Printing with `cups`: the service starts at the first connection.", [("cups", SOCKET_STEPS)], layout="stack"),
))
page("target", "`.target`: a group and a milestone", "Targets", J(
    fig(target_svg()),
    ul("a target has **no program**: its unit file only says what it wants and when",
       "activating a target activates **everything it wants**; it is active once they are started",
       "a target is also a **milestone**: units start before or after it, without naming each other"),
))
page("timer", "`.timer`: at given times", "Timers", J(
    fig(timer_svg()),
    p("The timer is activated at boot (by `timers.target`), then it **waits**. At the time, it activates the service with the same name; the service does its job and stops. Like `cron`, but with the logs and the dependencies of systemd. `systemctl list-timers` lists them."),
))
page("devmount", "`.device` and `.mount`", "Disks and folders", J(
    fig(devmount_svg()),
    table(["Path", "Unit"], [("`/dev/sdb1`", "`dev-sdb1.device`"), ("`/run/media/student/STICK`", "`run-media-student-STICK.mount`"), ("`/`", "`-.mount`")]),
    p("The name is the **path**, with `-` instead of `/`. At boot, every line of `/etc/fstab` becomes a mount unit. Unplug the stick: both become inactive."),
))
page("activate", "Activating units", "Who starts what", J(
    p("Something happens, a unit becomes active, and it activates the next one; most chains end with a `.service`."),
    table(["What happens", "The first unit", "It activates"], [
        ("🎯 the boot", "`multi-user.target`", "`crond.service` (wants)"), ("🧑 `systemctl start`", "`sshd.service`", "–"),
        ("🔌 a connection", "`cups.socket`", "`cups.service`"), ("⏰ a time", "`fstrim.timer`", "`fstrim.service`"),
        ("💾 a device", "`dev-sdb1.device`", "`run-media-student-STICK.mount` (the desktop)")]),
    quiz("`fstrim.timer` is `active (waiting)` and `fstrim.service` is `inactive (dead)`. Is something broken?", ["yes, the service should run all the time", "no: the timer waits, it starts the service once a week, and the service stops when its job is done", "yes, the timer is stuck", "no, but the service is masked"], 1,
         "A timer waits for its time; its service is a job that runs and ends. `systemctl list-timers` says when it runs next."),
))
page("practice", "Try it: the units of the VM", "Units", J(
    cheat([("`systemctl list-units --type=target | socket | mount | service`", "the active units of one type"), ("`systemctl list-timers`", "the timers, and when they run next"),
           ("`systemctl cat fstrim.timer`", "a timer's unit file"), ("`systemctl status UNIT`", "the state: `active (waiting)`, `active (mounted)`, `active (listening)`…")]),
    term("sd-units", "The lab VM: units", cmds=("systemctl list-units --type=target",)),
))


# ================================================================ 06 managing services
def ctl_svg():
    b = _t(0, 18, "from the shell", 14.5, 800, NAVY, "start")
    b += box(0, 30, 140, 56, USER, "bash", "student, on pts/0", 16, 12.5, mono=True)
    b += _a([(142, 58), (232, 58)], "grey") + lbl(187, 48, "fork + exec", 12.5)
    b += box(236, 30, 150, 56, USER, "./hello.sh &", "parent: bash", 15, 12.5, mono=True)
    for i, (e, s) in enumerate((("🖥️", "it has the terminal"), ("❌", "the terminal closes: it stops"), ("💀", "it crashes: nobody notices"))):
        b += _t(410, 36 + i * 22, e + " " + s, 13.5, 400, INK, "start")
    b += _t(0, 128, "as a service", 14.5, 800, NAVY, "start")
    b += box(0, 140, 140, 56, USER, "systemctl", "start hello", 16, 12.5, mono=True, submono=True)
    b += _a([(142, 168), (232, 168)], "hl", 2.6) + lbl(187, 158, "asks (D-Bus)", 12.5, HL)
    b += box(236, 140, 150, 56, SD, "systemd", "PID 1", 16, 12.5, mono=True)
    b += _a([(311, 198), (311, 228)], "navy") + lbl(319, 218, "fork + exec", 12.5, a="start")
    b += box(236, 232, 150, 56, SVC, "hello.sh", "parent: PID 1", 15, 12.5, mono=True)
    for i, (e, s) in enumerate((("🚫", "no terminal: closing yours changes nothing"), ("📒", "its output goes to the journal"), ("🔁", "it crashes: systemd starts it again"), ("🧑‍🔧", "the same, whoever asks and from where"))):
        b += _t(410, 180 + i * 24, e + " " + s, 13.5, 400, INK, "start")
    return svgfig(760, 292, b, "a program started from the shell is a child of the shell; a service is a child of PID 1")


STATUS = """$ systemctl status NetworkManager
● NetworkManager.service - Network Manager
     Loaded: loaded (/usr/lib/systemd/system/NetworkManager.service; enabled; preset: enabled)
    Drop-In: /usr/lib/systemd/system/service.d
             └─10-timeout-abort.conf
     Active: active (running) since Tue 2026-12-08 23:17:14 EET; 3min 52s ago
   Main PID: 910 (NetworkManager)
      Tasks: 4 (limit: 4596)
     Memory: 11.6M (peak: 12.3M)
     CGroup: /system.slice/NetworkManager.service
             └─910 /usr/bin/NetworkManager --no-daemon

Dec 08 23:17:14 iso systemd[1]: Started NetworkManager.service - Network Manager.
Dec 08 23:17:14 iso NetworkManager[910]: <info>  [1796764637.1853] manager: startup complete"""
STATUS_STEPS = [
    ("The unit and its description; `●` (green in the terminal): it runs, `○`: it does not, `×`: it failed.", {2: ["●", "NetworkManager.service"]}),
    ("`Loaded`: systemd has read the unit file: from the package (`/usr/lib/...`), `enabled`: it starts at every boot.", {3: ["/usr/lib/systemd/system/NetworkManager.service", "enabled"]}),
    ("`Drop-In`: files that change the unit; Fedora adds this one to every service (Configuring Services).", {4: ["Drop-In: /usr/lib/systemd/system/service.d"], 5: ["└─10-timeout-abort.conf"]}),
    ("`Active`: the **state**, and since when; `inactive (dead)` when it does not run.", {6: ["active (running) since Tue 2026-12-08 23:17:14 EET; 3min 52s ago"]}),
    ("`Main PID`: the process of `fork` and `exec`; its parent is PID 1.", {7: ["910"]}),
    ("`CGroup`: **all** the processes of the service, the children too; `stop` stops them all.", {10: ["/system.slice/NetworkManager.service"], 11: ["910 /usr/bin/NetworkManager --no-daemon"]}),
    ("The last lines of its **log**: what systemd and the service wrote (`journalctl` shows more).", {13: ["systemd[1]: Started NetworkManager.service - Network Manager."], 14: ["NetworkManager[910]"]}),
]

LIST_UNITS = """$ systemctl list-units --type=service --state=running
  UNIT                      LOAD   ACTIVE   SUB     DESCRIPTION
  chronyd.service           loaded active   running NTP client/server
  crond.service             loaded active   running Command Scheduler
  dbus-broker.service       loaded active   running D-Bus System Message Bus
  firewalld.service         loaded active   running firewalld - dynamic firewall daemon
  NetworkManager.service    loaded active   running Network Manager
  sshd.service              loaded active   running OpenSSH server daemon
  ...
9 loaded units listed. Pass --all to see loaded but inactive units, too."""
LIST_FILES = """$ systemctl list-unit-files --type=service
UNIT FILE                          STATE           PRESET
chronyd.service                    enabled         enabled
crond.service                      enabled         enabled
fstrim.service                     static          -
NetworkManager.service             enabled         enabled
nftables.service                   disabled        disabled
systemd-hostnamed.service          static          -
..."""

page = chapter("manage", "Managing services", "`systemctl`", 18)
page("how", "`systemctl` asks PID 1", "How `systemctl` works", J(
    p("`systemctl` does not start the service: it sends a **message** to PID 1, \"please start `hello.service`\", and systemd itself does `fork` and `exec`, as it does at boot."),
    fig(ctl_svg()),
    bad("`sudo ./hello.sh &` to start a service", "It is a child of your shell, with your terminal: it stops when you log out, nobody restarts it, its output is lost.", "`sudo systemctl start hello`: the same, whoever asks and from where."),
))
page("status", "`systemctl status`", "Everything about one service", J(
    scene("Reading `systemctl status`", "The output of the lab VM, one part at a time.", [("status", [(x, term_out(STATUS, m, cls="sc-sh"), None) for x, m in STATUS_STEPS])], layout="stack"),
))
page("states", "Start, stop, restart, reload", "The states of a service", J(
    syn("sudo systemctl {a:start|stop|restart|reload} {b:hello}"),
    w("svc", mode="states"),
    table(["Command", "Does"], [("`start`", "start it **now**; it needs `sudo`, it changes the system"), ("`stop`", "`SIGTERM` to its processes, then `SIGKILL` if they do not stop"),
                                ("`restart`", "`stop` + `start`: a **new** process, a new PID; after you change how it runs"), ("`reload`", "reads its config again, the **same** process (`ExecReload=`, usually `SIGHUP`), only if the service can"),
                                ("`reset-failed`", "a crashed service stays `failed`; this clears it (`start` tries again too)")], "k"),
))
page("boot", "Now or at every boot?", "`start` and `enable`", J(
    p("`start` and `enable` are different things: one is about **now**, the other about the **next boot**."),
    table(["", "⚡ now (until it stops, or the reboot)", "💾 at every boot (does not touch it now)"], [
        ("**on** ✅", "`sudo systemctl start hello`", "`sudo systemctl enable hello`"),
        ("**off** ⛔", "`sudo systemctl stop hello`", "`sudo systemctl disable hello`"),
        ("**both**", "`sudo systemctl enable --now hello`", "`sudo systemctl disable --now hello`")]),
    w("svc", mode="boot"),
))
page("list", "Listing the services", "What runs now, what starts at boot", J(
    term_out(LIST_UNITS, {2: ["ACTIVE   SUB"]}),
    p("`list-units`: what systemd has loaded **now** (`--state=running`: only those that run). `ACTIVE` and `SUB` are the state of `systemctl status`."),
    term_out(LIST_FILES, {2: ["STATE"], 3: ["enabled"], 5: ["static"], 7: ["disabled"]}),
    table(["`STATE`", "Means"], [("`enabled`", "there is a link: it starts at boot (`systemctl enable`)"), ("`disabled`", "no link: it waits (`systemctl disable`)"),
                                 ("`static`", "no `[Install]` section: it cannot be enabled, it starts when needed (`systemd-hostnamed`: when a program asks for it, D-Bus)"),
                                 ("`masked`", "forbidden: `systemctl mask` makes it a link to `/dev/null`, nobody can start it, not even by hand; `unmask` undoes it")], "k"),
))
page("practice", "Cheat sheet and practice", "Managing services", J(
    cheat([("`systemctl status UNIT`", "the state, the processes, the last log lines"), ("`sudo systemctl start | stop | restart | reload UNIT`", "now"),
           ("`sudo systemctl enable | disable [--now] UNIT`", "at every boot (a link)"), ("`systemctl is-active | is-enabled UNIT`", "one word, for scripts"),
           ("`systemctl list-units --type=service --state=running`", "what runs now"), ("`systemctl list-unit-files --type=service`", "every installed service, enabled or not")]),
    term("sd-manage", "The lab VM: managing services", cmds=("systemctl status sshd",)),
))


# ================================================================ 07 logs
def journal_svg():
    b = box(0, 0, 180, 56, SVC, "⚙️ the services", "what they print", 15, 12.5)
    b += box(0, 76, 180, 56, SD, "systemd (PID 1)", "started, stopped, failed", 15, 12.5)
    b += box(0, 152, 180, 56, HW, "🐧 the kernel", "devices, drivers", 15, 12.5)
    for y in (28, 104, 180):
        b += _a([(182, y), (236, 104)], "grey", 1.8)
    b += lbl(214, 40, "stdout, stderr", 12)
    b += box(240, 74, 190, 60, SVC, "📒 systemd-journald", "a service, too", 14.5, 12.5)
    b += _r(220, 150, 230, 116, ("#fff", "#a8a8a8"), 6, 1.2) + _t(232, 170, "one line of the journal", 13, 800, NAVY, "start")
    for i, (e, k, v) in enumerate((("🕒", "when", "Dec 08 23:21:06"), ("🏷️", "who", "NetworkManager[910]"), ("⚠️", "priority", "info"), ("💬", "text", "config: signal: SIGHUP"))):
        b += _t(232, 192 + i * 20, e + " " + k, 12.5, 700, MUTED, "start") + _t(318, 192 + i * 20, v, 12, 400, INK, "start", mono=True)
    b += _l(335, 136, 335, 148, "#a0a0a0", 1.2, "3 3")
    b += _a([(432, 104), (488, 104)], "grey") + lbl(460, 94, "saves", 12.5)
    b += box(492, 74, 268, 60, FILE, "📁 /var/log/journal/", "💾 binary files, kept after a reboot", 14, 12.5, mono=True)
    b += _a([(626, 136), (626, 168)], "grey") + lbl(634, 158, "reads", 12.5, a="start")
    b += box(560, 172, 160, 52, USER, "🔎 journalctl", "shows them as text", 14.5, 12.5)
    b += _t(744, 206, "🧑", 22)
    b += _r(492, 0, 268, 56, ("#fff", "#a0a0a0"), 6, 1.2, True) + _t(502, 22, "some systems also keep text logs:", 12.5, 400, MUTED, "start") + _t(502, 42, "/var/log/messages, /var/log/syslog", 12.5, 400, INK, "start", mono=True)
    return svgfig(760, 270, b, "the services, systemd and the kernel write to the journal; journalctl reads it")


JOURNAL_OUT = """$ journalctl -u NetworkManager -n 3
Dec 08 23:21:22 iso NetworkManager[910]: <info>  [1796764866.4960] config: signal: SIGHUP (no changes from disk)
Dec 08 23:21:22 iso NetworkManager[910]: <info>  [1796764866.4961] dns-mgr: init: dns=systemd-resolved rc-manager=unmanaged, plugin=systemd-resolved
Dec 08 23:21:22 iso systemd[1]: Reloaded NetworkManager.service - Network Manager."""

page = chapter("journal", "Logs", "The journal and `journalctl`", 8)
page("journal", "The journal", "One place for all the logs", J(
    p("A service writes to `stdout` or `stderr`: systemd sends it to the **journal**, not to a terminal. Every line is kept with **when**, **who** wrote it and its **priority** (info, warning, error)."),
    fig(journal_svg()),
    p("The files are not text: you read them with `journalctl`. `/var/log` is the folder for the logs from before the journal."),
))
page("read", "Reading the journal", "`journalctl` and its filters", J(
    term_out(JOURNAL_OUT, {2: ["NetworkManager[910]", "signal: SIGHUP"], 4: ["systemd[1]"]}, caption="`-u`: one unit; `-n 3`: the last 3 lines; after a `systemctl reload`: the `SIGHUP`"),
    table(["Option", "Shows", "Option", "Shows"], [("`-u NetworkManager`", "only one unit", "`-n 20`", "the last 20 lines"), ("`-f`", "follow: new lines as they come", "`-b`", "only since this boot"),
                                                   ("`-p err`", "only errors (and worse)", "`--since \"1 hour ago\"`", "only from that time")], "k"),
    p("The filters work together: `journalctl -u hello -b -f`. Without `sudo`, a user who is not in the `wheel` or `adm` group sees only their own lines."),
    quiz("A service does not start. Where do you look first?", ["`/var/log/journal/` with `cat`", "`systemctl status` for the state, `journalctl -u` for the reason", "`ps -e`", "the unit file only"], 1,
         "`status` shows the state and the last lines; `journalctl -u UNIT` the whole story. The journal files are binary: `cat` shows garbage."),
))
page("practice", "Cheat sheet and practice", "Logs", J(
    cheat([("`journalctl -u UNIT -n N`", "the last N lines of a unit"), ("`journalctl -u UNIT -f`", "follow, until Ctrl+C"), ("`journalctl -b -p err`", "the errors of this boot"), ("`journalctl -e`", "jump to the end")]),
    term("sd-journal", "The lab VM: the journal", cmds=("journalctl -u crond",)),
))


# ================================================================ 08 your own service
HELLO_SH = """#!/bin/bash
while true; do
    echo "${GREETING:-hello} from $(hostname)"
    sleep 5
done"""
HELLO_UNIT = """[Unit]
Description=Say hello every 5 seconds

[Service]
ExecStart=/usr/local/bin/hello.sh
User=student
Restart=on-failure

[Install]
WantedBy=multi-user.target"""

START_OUT = """$ sudo systemctl daemon-reload
$ sudo systemctl start hello
$ systemctl status hello
● hello.service - Say hello every 5 seconds
     Loaded: loaded (/etc/systemd/system/hello.service; disabled; preset: disabled)
     Active: active (running) since Tue 2026-12-08 23:21:10 EET; 3s ago
   Main PID: 1779 (hello.sh)
     CGroup: /system.slice/hello.service
             ├─1779 /bin/bash /usr/local/bin/hello.sh
             └─1782 sleep 5

Dec 08 23:21:10 iso systemd[1]: Started hello.service - Say hello every 5 seconds.
Dec 08 23:21:10 iso hello.sh[1779]: hello from iso
$ sudo systemctl enable hello
Created symlink '/etc/systemd/system/multi-user.target.wants/hello.service' → '/etc/systemd/system/hello.service'."""
_SL = START_OUT.split("\n")
START_STEPS = [
    ("`daemon-reload`: systemd reads **all** the unit files again, it sees the new one.", 1, {1: ["daemon-reload"]}),
    ("`start`: systemd forks and execs `hello.sh`, as user `student`.", 2, {2: ["start hello"]}),
    ("It runs; the `CGroup` has the script **and** its child, `sleep 5`.", 13, {6: ["active (running)"], 10: ["1782 sleep 5"]}),
    ("What the script prints goes to the journal, with its name and PID.", 13, {13: ["hello.sh[1779]: hello from iso"]}),
    ("`disabled`: it runs now, but would not start after a reboot. `preset: disabled`: Fedora does not enable new units by itself.", 13, {5: ["disabled"]}),
    ("`enable`: the link, and it starts at every boot.", 15, {14: ["enable hello"], 15: ["multi-user.target.wants/hello.service"]}),
]
CRASH_OUT = """$ kill -9 1779
$ journalctl -u hello -n 6
Dec 08 23:21:15 iso hello.sh[1779]: hello from iso
Dec 08 23:21:15 iso systemd[1]: hello.service: Main process exited, code=killed, status=9/KILL
Dec 08 23:21:15 iso systemd[1]: hello.service: Failed with result 'signal'.
Dec 08 23:21:15 iso systemd[1]: hello.service: Scheduled restart job, restart counter is at 1.
Dec 08 23:21:15 iso systemd[1]: Started hello.service - Say hello every 5 seconds.
Dec 08 23:21:15 iso hello.sh[1850]: hello from iso"""
_CL = CRASH_OUT.split("\n")
CRASH_STEPS = [
    ("`kill -9`: we kill the main process (PID `1779`), as if it crashed. It runs as `student`: no `sudo` needed.", 1, {}),
    ("systemd is its parent: it knows **at once** that it died, and how (`SIGKILL`).", 8, {4: ["Main process exited, code=killed, status=9/KILL"]}),
    ("`Restart=on-failure`: started again, a **new** process, PID `1850`. A `systemctl stop` is not a failure: it is not restarted.", 8, {6: ["Scheduled restart job"], 8: ["hello.sh[1850]"]}),
]


def reload_svg(step):
    def copy(x, title, sub, path, c, mark):
        out = _r(x, 0, 330, 96, (c[0], c[1]), 8, 1.8) + _t(x + 14, 26, title, 15, 800, INK, "start") + _t(x + 14, 48, sub, 12.5, 400, MUTED, "start")
        tsp = f'<tspan style="font-weight:800" fill="{HL}" text-decoration="underline">{path}</tspan>' if mark else path
        out += f'<text x="{x + 14}" y="78" style="font:400 13.5px \'SF Mono\',Menlo,Consolas,monospace" fill="{INK}">ExecStart=/usr/local/bin/{tsp}</text>'
        return out
    b = copy(0, "📄 the file on disk", "/etc/systemd/system/hello.service", "helo.sh" if step >= 1 else "hello.sh", FILE, step >= 1)
    b += copy(430, "🧠 the copy in systemd (PID 1)", "read again: now the same as the file" if step >= 3 else "read at boot, or at the last daemon-reload", "helo.sh" if step >= 3 else "hello.sh", SD, step >= 3)
    if step in (1, 2):
        b += _t(380, 56, "≠ old!", 17, 800, BADC)
    if step >= 3:
        b += _a([(334, 48), (426, 48)], "hl", 2.6) + _t(380, 36, "daemon-reload", 12.5, 700, HL)
    return svgfig(760, 100, b, "the unit file on disk and the copy systemd keeps in its memory")


RELOAD_SH = """$ sudo nano /etc/systemd/system/hello.service  # hello.sh becomes helo.sh
$ sudo systemctl restart hello
Warning: The unit file, source configuration file or drop-ins of hello.service changed on disk. Run 'systemctl daemon-reload' to reload units.
$ sudo systemctl daemon-reload
$ sudo systemctl restart hello"""
_RL = RELOAD_SH.split("\n")
RELOAD_STEPS = [
    ("At boot, systemd reads every unit file and keeps a **copy** in its memory.", 0),
    ("We edit the file (here with a typo, `helo.sh`): the copy in memory does **not** change.", 1),
    ("`restart` uses the **old** copy; systemd sees that the file changed and warns us.", 3),
    ("`daemon-reload`: systemd reads all the unit files again. (`systemctl edit` does it for you.)", 4),
    ("Now `restart` uses the new file, with the typo: next page.", 5),
]
TYPO_UNIT = """[Service]
ExecStart=/usr/local/bin/helo.sh
User=student
Restart=on-failure"""
FAIL_STATUS = """$ systemctl status hello
× hello.service - Say hello every 5 seconds
     Loaded: loaded (/etc/systemd/system/hello.service; enabled; preset: disabled)
     Active: failed (Result: exit-code) since Tue 2026-12-08 23:21:21 EET; 2s ago
   Duration: 28ms
    Process: 1924 ExecStart=/usr/local/bin/helo.sh (code=exited, status=203/EXEC)
   Main PID: 1924 (code=exited, status=203/EXEC)"""
FAIL_JOURNAL = """$ journalctl -u hello -n 12
...
Dec 08 23:21:20 iso (helo.sh)[1924]: hello.service: Unable to locate executable '/usr/local/bin/helo.sh': No such file or directory
Dec 08 23:21:20 iso (helo.sh)[1924]: hello.service: Failed at step EXEC spawning /usr/local/bin/helo.sh: No such file or directory
Dec 08 23:21:20 iso systemd[1]: hello.service: Main process exited, code=exited, status=203/EXEC
Dec 08 23:21:21 iso systemd[1]: hello.service: Scheduled restart job, restart counter is at 5.
Dec 08 23:21:21 iso systemd[1]: hello.service: Start request repeated too quickly.
Dec 08 23:21:21 iso systemd[1]: Failed to start hello.service - Say hello every 5 seconds."""
FAIL_STEPS = [
    ("A successful `restart` does **not** mean the service works: systemd only *started* it; the program fails a moment later.",
     term_out("$ sudo systemctl restart hello\n$ echo $?\n0", {3: ["0"]}, cls="sc-sh"), xtable([("output", "nothing, exit code `0`"), ("why", "the exec happens after the fork, a moment later")])),
    ("`systemctl status` shows the failure: `×`, in red in the terminal.", term_out(FAIL_STATUS, {2: ["×"], 4: ["failed (Result: exit-code)"]}, cls="sc-sh"),
     xtable([("`failed`", "the unit ended badly"), ("`exit-code`", "its process exited with an error code")])),
    ("The `Process:` line shows the command systemd tried to run, with the typo.", term_out(FAIL_STATUS, {6: ["status=203/EXEC"], 7: ["status=203/EXEC"]}, cls="sc-sh"),
     xtable([("`203`", "a code of systemd, not of the program: the **exec** step failed"), ("why", "no `/usr/local/bin/helo.sh`; the same if the file is not executable")])),
    ("The journal tells the story: started, failed, started again... then systemd **stops trying**.", term_out(FAIL_JOURNAL, {6: ["Scheduled restart job, restart counter is at 5."], 7: ["Start request repeated too quickly."]}, cls="sc-sh"),
     xtable([("restart", "after each failure, up to 5 starts in 10 seconds"), ("then", "systemd gives up: *repeated too quickly*")])),
    ("The journal also has the **reason**, from the process itself: `Unable to locate executable`.", term_out(FAIL_JOURNAL, {3: ["Unable to locate executable '/usr/local/bin/helo.sh'"]}, cls="sc-sh"),
     xtable([("1", "correct the file: `hello.sh`"), ("2", "`sudo systemctl daemon-reload`"), ("3", "`sudo systemctl restart hello`, then check")])),
]

page = chapter("own", "Your own service", "A script, a unit file, and what can go wrong", 16)
page("write", "Write your own service", "A script and a unit file", J(
    duo(codef("/usr/local/bin/hello.sh", HELLO_SH, "bash") + ul("it runs forever, like a service", "it writes to `stdout`, not to a file", "`${GREETING:-hello}`: the variable `GREETING`, or `hello` if it is not set (08 - Shell Scripting)"),
        codef("/etc/systemd/system/hello.service", HELLO_UNIT, cur={2, 5, 6, 7, 10})),
    table(["Line", "Why"], [("`Description`", "the name in `systemctl status` and in the journal"), ("`ExecStart`", "the **full path** of the program: systemd does not use your `PATH`"),
                            ("`User=student`", "it does not need `root`, so it does not run as `root`"), ("`Restart=on-failure`", "if it crashes, systemd starts it again"), ("`WantedBy`", "`enable` will link it to `multi-user.target`")], "k"),
))
page("start", "Start your own service", "`daemon-reload`, `start`, `enable`", J(
    scene("Starting `hello.service`", "Tell systemd about the new file, then start it.", [("hello", [(x, term_out("\n".join(_SL[:n]), m, cls="sc-sh"), None) for x, n, m in START_STEPS])], layout="stack"),
))
page("crash", "When the service crashes", "`Restart=on-failure` at work", J(
    scene("A crash", "We kill the main process ourselves.", [("crash", [(x, term_out("\n".join(_CL[:n]), m, cls="sc-sh"), None) for x, n, m in CRASH_STEPS])], layout="stack"),
))
page("reload", "Changed the unit file? `daemon-reload`", "The copy in systemd's memory", J(
    p("systemd reads the unit files once, and keeps them in its memory."),
    scene("The file and the copy", "We change `ExecStart=` and restart, before and after a `daemon-reload`.", [("daemon-reload", [(x, reload_svg(i) + (term_out("\n".join(_RL[:n]), {}, cls="sc-sh") if n else ""), None) for i, (x, n) in enumerate(RELOAD_STEPS)])], layout="stack"),
))
page("fail", "When the service fails", "`203/EXEC`", J(
    duo(p("The typo is now in use: the program of `ExecStart=` does not exist."), codef("/etc/systemd/system/hello.service (part)", TYPO_UNIT, cur={2})),
    scene("Finding out why", "The status and the journal of the broken service.", [("failure", FAIL_STEPS)]),
))
page("practice", "Cheat sheet and practice", "Your own service", J(
    cheat([("`sudo cp hello.service /etc/systemd/system/`", "install the unit file"), ("`sudo systemctl daemon-reload`", "systemd reads the unit files again"),
           ("`sudo systemctl start hello`, `systemctl status hello`", "start it, and **check**"), ("`journalctl -u hello`", "what it printed, and why it failed"),
           ("`sudo systemctl enable hello`", "at every boot")]),
    term("sd-own", "The lab VM: your own service", "The script `hello.sh` is installed; your unit file is `~/hello.service`. `sudo nano` edits the files of `/etc`.", cmds=("cat hello.service",)),
))


# ================================================================ 09 dependencies
def what_when_svg():
    b = _t(170, 20, "🔗 what must run too", 16, 800, NAVY)
    b += box(0, 40, 140, 48, SVC, "A.service", mono=True) + box(200, 40, 140, 48, SVC, "B.service", mono=True)
    b += _a([(142, 64), (196, 64)], "hl", 2.4) + pill(170, 112, "Wants=B", HL, 13)
    b += _t(170, 150, "starting A starts B too", 13.5, 400, MUTED)
    b += _l(380, 0, 380, 160, "#c8c8c8", 1.4, "3 4")
    b += _t(590, 20, "⏳ when: the order", 16, 800, NAVY)
    b += box(420, 40, 150, 48, FILE, "dbus.service", mono=True, size=14) + box(610, 40, 150, 48, SVC, "NetworkManager", size=14)
    b += _a([(572, 64), (606, 64)], "grey", 2.4) + _t(590, 112, "first dbus, then NM", 13, 400, MUTED)
    b += _t(590, 150, "After=dbus.service", 13.5, 700, INK, mono=True)
    return svgfig(760, 160, b, "Wants= says what starts; After= says in which order")


def wa_svg(step):
    X0, U = 150, 110
    def bar(t0, t1, y, s, c, dash=False):
        return _r(X0 + t0 * U, y, (t1 - t0) * U - 3, 26, c, 4, 1.3, dash) + _t(X0 + (t0 + t1) / 2 * U, y + 18, s, 12.5, 600, INK, mono=True)
    ready = 2.5
    b = _l(X0 + ready * U, 0, X0 + ready * U, 236, OKC, 1.6, "6 5") + _t(X0 + ready * U, 256, "db is ready", 13, 700, OKC)
    b += _a([(X0, 236), (X0 + 5.6 * U, 236)], "grey") + _t(X0, 256, "boot", 13, 400, MUTED) + _t(X0 + 5.6 * U, 256, "time", 13, 400, MUTED, "end")
    def keys(y, lines):
        out = _r(0, y, 138, 22 + 18 * len(lines), ("#f3f3f3", "#cfcfcf"), 6, 1) + _t(10, y + 18, "web.service", 12, 800, MUTED, "start")
        for i, l in enumerate(lines):
            out += _t(10, y + 36 + i * 18, l, 12.5, 600, INK, "start", mono=True)
        return out
    b += keys(4, ["Wants=db"]) + bar(0, ready, 4, "db: starting", FILE) + bar(ready, 5.5, 4, "db: running", SVC) + bar(0, 1, 40, "web: starting", FILE)
    if step >= 1:
        b += bar(1, 2.2, 40, "web: running", SVC)
        b += mark(X0 + 1.1 * U, 84, False, 9) + lbl(X0 + 1.1 * U + 16, 89, "web asks db: not ready, connection refused", 13, BADC, "start", it=False, w=700)
    if step >= 2:
        b += keys(110, ["Wants=db", "After=db"]) + bar(0, ready, 112, "db: starting", FILE) + bar(ready, 5.5, 112, "db: running", SVC)
        b += bar(0, ready, 148, "web: waiting", ("#f6f6f6", "#a0a0a0"), True) + bar(ready, 3.6, 148, "web: starting", FILE)
    if step >= 3:
        b += bar(3.6, 5.5, 148, "web: running", SVC) + mark(X0 + 3.75 * U, 192, True, 9) + lbl(X0 + 3.75 * U + 16, 197, "web asks db: connected", 13, OKC, "start", it=False, w=700)
    return svgfig(X0 + 5.7 * U, 262, b, "with only Wants= both start at once; with After= web waits until db is ready")


WA_STEPS = [
    ("web only **wants** db: systemd starts both **at the same time**.", wa_svg(0), None),
    ("web is up before db is ready: its first connection **fails**.", wa_svg(1), None),
    ("With `After=db.service`, web **waits** until db is ready, then starts.", wa_svg(2), None),
    ("`Wants=` says **what**, `After=` says **when**: this is why units usually have both.", wa_svg(3), None),
]

page = chapter("deps", "Dependencies", "`Wants=`, `Requires=`, `After=` and the others", 14)
page("what", "What and when", "Two kinds of keys", J(
    p("Two different questions: **what** must run too, and **when**, in which order. They are independent: usually a unit has both, `Wants=X` **and** `After=X`."),
    fig(what_when_svg()),
    table(["Key", "In the `[Unit]` of A"], [("`Wants=B`", "start B too; A runs even if B fails"), ("`Requires=B`", "A cannot run without B"), ("`BindsTo=B`", "like `Requires=`, and A stops whenever B stops, for any reason"),
                                            ("`Conflicts=B`", "never together: starting one stops the other"), ("`After=B` / `Before=B`", "only the order: wait until B has started / B waits for A")], "k"),
))
page("keys", "The keys, one by one", "What happens to the other unit", J(
    w("deps"),
    p("📄 Real ones: `NetworkManager.service` has `Wants=network.target` and `BindsTo=dbus.service`; `dbus.service` has `Requires=dbus.socket`; on Fedora `firewalld.service` has `Conflicts=iptables.service`."),
    note("When in doubt, use `Wants=`", "What happens to B never stops A. `Requires=` and `BindsTo=` are for an A that really cannot work without B; `BindsTo=` was made for devices: when the device is gone, everything bound to it stops.", "blue"),
))
page("after", "`Wants=` without `After=`", "The order matters", J(
    scene("web and its database", "`Wants=` starts both at once; `After=` makes web wait until db is ready.", [("Wants and After", WA_STEPS)], layout="stack"),
))
page("glance", "At a glance", "A has the key for B", J(
    table(["", "🚀 start A", "💥 B cannot start", "⏹️ B is stopped", "⏹️ A stops / 💥 A fails"], [
        ("`Wants=`", "✅ B starts too", "✅ A starts anyway", "✅ A keeps running", "➖ B keeps running"),
        ("`Requires=`", "✅ B starts too", "⛔ A does not start¹", "⛔ A is stopped (by hand only)", "➖ B keeps running"),
        ("`BindsTo=`", "✅ B starts too", "⛔ A does not start¹", "⛔ A stops, for any reason", "➖ B keeps running"),
        ("`Conflicts=`", "⛔ B is stopped", "—", "—", "— B stays stopped"),
        ("`After=`", "⏳ A waits for B; starts nothing", "— A starts after B gives up", "—", "—")]),
    p("¹ when A also has `After=` B. A stops or fails: B is not touched (only `Conflicts=` works both ways); to react when A fails: `OnFailure=`."),
    quiz("`web.service` has `Requires=db.service` but no `After=`. You start web. What happens?", ["web waits for db, then starts", "both start at the same time: web may try db before it is ready", "only web starts", "systemd refuses the unit"], 1,
         "`Requires=` says what, not when: without `After=`, systemd starts both in parallel."),
))
page("practice", "Try it: dependencies at work", "Dependencies", J(
    p("The real units of the VM: NetworkManager is bound to `dbus` (`BindsTo=`), `firewalld` conflicts with `nftables` (`Conflicts=`)."),
    cheat([("`systemctl cat UNIT | grep -E 'Wants|Requires|BindsTo|After'`", "the dependency lines of a unit"), ("`systemctl list-dependencies UNIT`", "what it wants, as a tree"),
           ("`systemctl is-active UNIT...`", "check the other units after a start or a stop")]),
    term("sd-deps", "The lab VM: dependencies", cmds=("systemctl list-dependencies NetworkManager",)),
))


# ================================================================ 10 starting at boot
MU_TARGET = """[Unit]
Description=Multi-User System
Documentation=man:systemd.special(7)
Requires=basic.target
Conflicts=rescue.service rescue.target
After=basic.target rescue.service rescue.target
AllowIsolate=yes"""
WANTS_TREE = """/etc/systemd/system/
└── multi-user.target.wants/
    ├── NetworkManager.service -> /usr/lib/...
    └── sshd.service -> /usr/lib/..."""
TREE_LIB = """/usr/lib/systemd/system/
├── multi-user.target
├── NetworkManager.service
├── sshd.service
├── systemd-logind.service
└── multi-user.target.wants/
    └── systemd-logind.service -> ../systemd-logind.service"""
TREE_ETC = """/etc/systemd/system/
├── hello.service
└── multi-user.target.wants/
    ├── NetworkManager.service -> /usr/lib/systemd/system/NetworkManager.service
    ├── sshd.service -> /usr/lib/systemd/system/sshd.service
    └── hello.service -> /etc/systemd/system/hello.service"""


def install_svg(step):
    b = ubox(285, 0, 190, 46, "multi-user.target")
    b += _t(486, 28, "from the systemd package", 12.5, 400, MUTED, "start")
    for i, (n, pk) in enumerate((("NetworkManager.service", "📦 NetworkManager"), ("sshd.service", "📦 openssh-server"), ("hello.service", "📦 you"))):
        x = i * 260
        b += _r(x, 130, 240, 56, SVC, 6, 1.8) + _t(x + 120, 154, n, 14, 700, INK, mono=True) + _t(x + 120, 174, pk, 12.5, 400, MUTED)
        if step == 0:
            b += _a([(x + 120, 128), (380, 50)], "red", 2)
        else:
            b += _r(x, 196, 240, 46, ("#fff", USER[1]), 4, 1.2) + _t(x + 120, 214, "[Install]", 12.5, 700, NAVY, mono=True) + _t(x + 120, 233, "WantedBy=multi-user.target", 12.5, 600, INK, mono=True)
    if step == 0:
        b += _t(0, 18, "❌ each package adds its line", 13.5, 700, BADC, "start") + _t(0, 38, "to the same file", 13.5, 700, BADC, "start")
    else:
        b += _t(0, 18, "✅ the target never changes:", 13.5, 700, OKC, "start") + _t(0, 38, "each service carries its own WantedBy=", 13.5, 700, OKC, "start")
    return svgfig(760, 246, b, "every service says which target should want it")


INSTALL_STEPS = [("Without `[Install]`, every package would edit the same file: updates would undo each other.", install_svg(0), None),
                 ("With `[Install]`: the service brings its file and **says** which target should want it; **you** decide if it does (`enable`).", install_svg(1), None)]
ENABLE_STEPS = [
    ("`enable` reads `WantedBy=` and makes a **link** in `multi-user.target.wants/`; the unit file does not change, and nothing starts.",
     term_out("$ sudo systemctl enable NetworkManager\nCreated symlink '/etc/systemd/system/multi-user.target.wants/NetworkManager.service' → '/usr/lib/systemd/system/NetworkManager.service'.\n...", {2: ["multi-user.target.wants/NetworkManager.service"]}, cls="sc-sh")
     + tree("/etc/systemd/system/\n└── multi-user.target.wants/\n    ├── NetworkManager.service -> ...\n    └── ...", new=(3,)), None),
    ("`disable` deletes the links to it; the other links stay. Starting and stopping are `start` and `stop`.",
     term_out("$ sudo systemctl disable NetworkManager\nRemoved '/etc/systemd/system/multi-user.target.wants/NetworkManager.service'.\n...", {2: ["multi-user.target.wants/NetworkManager.service"]}, cls="sc-sh")
     + tree("/etc/systemd/system/\n└── multi-user.target.wants/\n    ├── NetworkManager.service -> ...\n    └── ...", gone=(3,)), None),
]
NM_INSTALL = """WantedBy=multi-user.target
Also=NetworkManager-wait-online.service"""
WAIT_INSTALL = """WantedBy=network-online.target"""
ALSO_OUT = """$ sudo systemctl enable NetworkManager
Created symlink '/etc/systemd/system/multi-user.target.wants/NetworkManager.service' → '/usr/lib/systemd/system/NetworkManager.service'.
Created symlink '/etc/systemd/system/network-online.target.wants/NetworkManager-wait-online.service' → '/usr/lib/systemd/system/NetworkManager-wait-online.service'."""
ALSO_STEPS = [
    ("A helper: services that need the network at boot wait for it (`After=network-online.target`); `NetworkManager-wait-online` waits until the network is up, then ends (`nm-online`).",
     codef("NetworkManager.service: [Install] (part)", NM_INSTALL) + codef("NetworkManager-wait-online.service: [Install]", WAIT_INSTALL), None),
    ("`enable` reads `WantedBy=` of NetworkManager: the first link, as before.",
     codef("NetworkManager.service: [Install] (part)", NM_INSTALL, cur={1}) + codef("NetworkManager-wait-online.service: [Install]", WAIT_INSTALL), tree("multi-user.target.wants/\n└── NetworkManager.service", new=(2,))),
    ("`Also=`: \"enable this one too\": `enable` reads **its** `[Install]`, and its `WantedBy=` makes the second link.",
     codef("NetworkManager.service: [Install] (part)", NM_INSTALL, cur={2}) + codef("NetworkManager-wait-online.service: [Install]", WAIT_INSTALL, cur={1}),
     tree("multi-user.target.wants/\n└── NetworkManager.service\nnetwork-online.target.wants/\n└── NetworkManager-wait-online.service", new=(4,))),
    ("One command, two links, as if you enabled both units; `disable` removes both.", term_out(ALSO_OUT, {2: ["multi-user.target.wants"], 3: ["network-online.target.wants"]}, cls="sc-sh"), None),
]

page = chapter("install", "Starting at boot", "`[Install]`, `WantedBy=` and `systemctl enable`", 12)
page("who", "Who wants NetworkManager?", "The `.wants/` folders", J(
    p("`multi-user.target` starts NetworkManager at every boot, but its file never names it:"),
    duo(codef("/usr/lib/systemd/system/multi-user.target", MU_TARGET),
        p("❓ no `Wants=NetworkManager.service` in it. The answer is a folder in **your** `/etc`, with the **same name** as the target plus `.wants`:") + tree(WANTS_TREE, here=(2,))),
    note("Every link is one more `Wants=`", "systemd reads each link in `multi-user.target.wants/` as if the target had the line `Wants=NetworkManager.service sshd.service`; the file itself does not change.", "blue"),
))
page("where", "Where the files are", "Packages and links", J(
    p("The packages bring the unit files; your choices are **links** in `/etc`, to those files."),
    tree(TREE_LIB, here=(6,), notes={6: "a package's link: always wanted, you cannot disable it"}, caption="📦 from the packages (`dnf install`)"),
    tree(TREE_ETC, here=(4, 5, 6), notes={2: "your own unit"}, caption="✍️ yours: your units, and a link for each unit you want at boot"),
))
page("why", "Why `[Install]`?", "Each service says where it belongs", J(
    scene("Who changes the target?", "Three packages want to start at boot.", [("[Install]", INSTALL_STEPS)], layout="stack"),
    table(["Section", "Used"], [("`[Unit]` (`Wants=`, `After=`, …)", "**every time** the unit starts: what it needs, and the order"),
                                ("`[Install]` (`WantedBy=`, `Also=`)", "**only** by `systemctl enable` and `disable`: `WantedBy=` is not a dependency, it is a *suggestion* for `enable`")], "k"),
))
page("enable", "What `enable` does", "Links, not starts", J(
    scene("`enable` and `disable`", "They only change links.", [("enable", ENABLE_STEPS)], layout="stack"),
))
page("also", "`Also=`: enable a helper too", "One enable, two units", J(
    scene("NetworkManager and its helper", "Two units of the NetworkManager package.", [("Also=", ALSO_STEPS)]),
))
page("practice", "Try it: the links of enable", "Starting at boot", J(
    cheat([("`ls -l /etc/systemd/system/*.wants/`", "your links: what you enabled"), ("`ls -l /usr/lib/systemd/system/*.wants/`", "the links of the packages"),
           ("`sudo systemctl enable | disable UNIT`", "make or remove the links of `[Install]`"), ("`systemctl is-enabled UNIT`", "`enabled`, `disabled`, `static`, `masked`")]),
    term("sd-install", "The lab VM: starting at boot", cmds=("ls /etc/systemd/system",)),
))


# ================================================================ 11 the start order
def targets_svg():
    chain = [("graphical.target", ["gdm.service"]), ("multi-user.target", ["NetworkManager.service", "crond.service", "dbus.service"]),
             ("basic.target", ["sockets.target", "timers.target", "paths.target"]), ("sysinit.target", ["systemd-journald", "systemd-udevd", "local-fs.target"])]
    b = ""
    for i, (t, ws) in enumerate(chain):
        y = i * 66
        b += ubox(0, y, 170, 40, t, c=SD if i == 0 else USER, size=13.5)
        if i < 3:
            b += _a([(85, y + 42), (85, y + 64)], "grey") + _t(92, y + 57, "requires", 12, 400, MUTED, "start", it=True)
        b += _a([(172, y + 20), (206, y + 20)], "hl" if i == 1 else "grey")
        for k, n in enumerate(ws):
            b += ubox(210 + k * 184, y + 2, 176, 36, n, c=SVC if n.endswith(".service") or "." not in n else USER, size=12.5)
    return svgfig(760, 238, b, "the targets of the boot, each one requires the one below it, and what each one wants")


def which_svg():
    b = box(0, 0, 290, 64, HW, "🥾 1. the kernel command line", "has systemd.unit=...? (typed in GRUB)", 15, 12.5)
    b += _a([(292, 32), (376, 32)], "hl", 2.4) + lbl(334, 24, "yes", 13, HL)
    b += ubox(380, 8, 190, 48, "rescue.target", "to repair the system", c=USER, size=14)
    b += _t(584, 28, "or emergency.target,", 12.5, 400, MUTED, "start") + _t(584, 46, "or any other target", 12.5, 400, MUTED, "start")
    b += _a([(145, 66), (145, 102)], "grey") + lbl(152, 90, "no", 13, a="start")
    b += box(0, 106, 290, 64, SD, "🔗 2. default.target", "a link to a target: /etc first, then /usr/lib", 15, 12.5)
    b += _a([(292, 138), (376, 138)], "hl", 2.4) + lbl(334, 130, "points to", 13, HL)
    b += ubox(380, 114, 190, 48, "multi-user.target", "on the lab VM, a server", c=USER, size=14)
    return svgfig(760, 172, b, "systemd boots to the target of the kernel command line, or else to default.target")


# the units of the order drawings: (name, column, row)
ORD = [("basic.target", 0, 0), ("dbus.service", 0, 1), ("systemd-logind.service", 1, 1), ("NetworkManager.service", 0, 2), ("network.target", 0, 3),
       ("systemd-user-sessions.service", 0, 4), ("sshd.service", 1, 4), ("gdm.service", 0, 5), ("multi-user.target", 1, 5), ("graphical.target", 0, 6)]
OX, ORH, OBH, OBW = (40, 290), 54, 26, 236
OPOS = {n: (OX[c], r * ORH) for n, c, r in ORD}
OEDGES = [(2, "dbus.service", "NetworkManager.service"), (3, "NetworkManager.service", "network.target"), (4, "network.target", "systemd-user-sessions.service"),
          (4, "network.target", "sshd.service"), (5, "systemd-user-sessions.service", "gdm.service"), (6, "sshd.service", "multi-user.target"),
          (6, "multi-user.target", "graphical.target"), (6, "gdm.service", "graphical.target"), (7, "basic.target", "dbus.service"), (7, "basic.target", "systemd-logind.service")]


def oedge(a, b, color):
    (xa, ya), (xb, yb) = OPOS[a], OPOS[b]
    if xa == xb:
        return _a([(xa + OBW / 2, ya + OBH + 1), (xb + OBW / 2, yb - 3)], color, 1.8)
    if xa < xb:
        y = ya + OBH / 2
        return _a([(xa + OBW, y), (xb + OBW / 2, y), (xb + OBW / 2, yb - 3)], color, 1.8)
    y = yb + OBH / 2
    return _a([(xa + OBW / 2, ya + OBH), (xa + OBW / 2, y), (xb + OBW + 3, y)], color, 1.8)


def ounit(n, st):
    x, y = OPOS[n]
    if st == "wait":
        return ubox(x, y, OBW, OBH, n, on=False, size=12.5)
    return ubox(x, y, OBW, OBH, n, c=FILE if st == "start" else None, size=12.5)


def order_svg(step, edges_upto=None, states=None, hl_step=None):
    b = _a([(14, 0), (14, 6 * ORH + OBH)], "grey") + _t(14, 6 * ORH + OBH + 16, "time", 12, 400, MUTED)
    for s, a, z in OEDGES:
        if states is not None:
            b += oedge(a, z, "lgrey")
        elif s <= edges_upto:
            b += oedge(a, z, "hl" if s == hl_step else "navy")
    for n, c, r in ORD:
        b += ounit(n, (states or {}).get(n, "wait"))
    return svgfig(530, 6 * ORH + OBH + 22, b, "the units of the boot in rows: a unit waits for the units of the rows above it")


WHY = {1: ("how to read an arrow", ["A → B: **B waits for A**: B starts only after A is started.", "Each arrow comes from one line of a unit file: we follow them one by one."]),
       2: ("NetworkManager.service", ["`After=... dbus.service`", "NetworkManager waits for `dbus`."]),
       3: ("NetworkManager.service", ["`Before=network.target`", "`Before=`: the **other** unit waits; the line is in the file of the first one."]),
       4: ("sshd.service, systemd-user-sessions.service", ["`After=network.target`", "Both wait for the network."]),
       5: ("gdm.service", ["`After=... systemd-user-sessions.service`", "The login screen waits until users may log in."]),
       6: ("graphical.target", ["`After=multi-user.target display-manager.service`", "`display-manager.service` is another name of `gdm.service`. A target waits for the units it wants: systemd adds an `After=` for each one."]),
       7: ("almost every .service", ["`After=basic.target`", "Nobody writes this line: systemd adds it to almost every service, the *default dependencies* (not the early ones, like `systemd-journald`)."]),
       8: ("the rows", ["A unit is one row below the last unit it waits for.", "**The same row**, no arrow between them: they start **at the same time**."])}
WHO_X = ["The same units, without an order yet: arrows will say who waits for whom.", "`NetworkManager.service` has `After=dbus.service`: it waits for `dbus`.",
         "It also has `Before=network.target`: the target waits for it.", "`sshd` and `systemd-user-sessions` have `After=network.target`.",
         "The login screen waits until the users may log in.", "A target waits for the units it wants: it is reached when they are started.",
         "Almost every service waits for `basic.target`.", "Now every unit has its **row**: it starts when the units it waits for are started."]


def why_card(k):
    t, lines = WHY[k]
    return f'<div class="sc-h">📄 {md(t)}</div>' + "".join(f'<p class="sc-n">{md(l)}</p>' for l in lines)


WHO_STEPS = [(WHO_X[k - 1], order_svg(k, edges_upto=k, hl_step=k), why_card(k)) for k in range(1, 9)]
BOOT = [((), ()), (("basic.target",), ()), (("dbus.service", "systemd-logind.service"), ("basic.target",)),
        (("NetworkManager.service",), ("basic.target", "dbus.service", "systemd-logind.service")),
        (("network.target",), ("basic.target", "dbus.service", "systemd-logind.service", "NetworkManager.service")),
        (("systemd-user-sessions.service", "sshd.service"), ("basic.target", "dbus.service", "systemd-logind.service", "NetworkManager.service", "network.target")),
        (("gdm.service", "multi-user.target"), ("basic.target", "dbus.service", "systemd-logind.service", "NetworkManager.service", "network.target", "systemd-user-sessions.service", "sshd.service")),
        (("graphical.target",), tuple(n for n, _, _ in ORD if n != "graphical.target")), ((), tuple(n for n, _, _ in ORD))]
BOOT_X = ["Everything waits; the units before `basic.target` (disks, sockets, logs) are left out.", "`basic.target` is reached: the services may start.",
          "`dbus` and `systemd-logind` wait only for `basic.target`: they start **at the same time**.", "`dbus` is ready: `NetworkManager` starts.",
          "`NetworkManager` is ready: `network.target` is reached.", "Two services were waiting for `network.target`: they start together.",
          "The login screen starts, `multi-user.target` is reached.", "The default target is reached: the boot is done.",
          "🧮 Nobody wrote this order: systemd computed it from `Wants=`, `Requires=` (**what** to start) and `After=`, `Before=` (**when**)."]
LEGEND = '<p class="sc-n"><span class="lg lg-w"></span> waits <span class="lg lg-s"></span> starts <span class="lg lg-o"></span> started</p>'
START_STEPS2 = [(BOOT_X[i], order_svg(0, states={**{n: "start" for n in s}, **{n: "on" for n in d}}), LEGEND) for i, (s, d) in enumerate(BOOT)]


def what_svg(step):
    b = ubox(0, 96, 150, 40, "graphical.target", on=False, size=12.5)
    if step >= 1:
        b += ubox(176, 40, 160, 40, "gdm.service", on=False, size=12.5) + ubox(176, 150, 160, 40, "multi-user.target", on=False, size=12.5)
        b += _a([(152, 112), (172, 62)], "grey", 1.6) + _a([(152, 120), (172, 168)], "grey", 1.6) + _t(256, 30, "the display manager", 12, 400, MUTED, it=True)
    if step >= 2:
        for i, n in enumerate(("NetworkManager.service", "sshd.service", "systemd-logind.service", "systemd-user-sessions.service", "basic.target")):
            y = 30 + i * 46
            b += ubox(366, y, 224, 38, n, on=False, size=12)
            b += _a([(338, 170), (362, y + 19)], "grey", 1.4)
    if step >= 3:
        b += ubox(616, 4, 144, 34, "dbus.service", on=False, size=12) + ubox(616, 58, 144, 34, "network.target", on=False, size=12)
        b += _a([(592, 49), (612, 22)], "grey", 1.4) + _a([(592, 49), (612, 74)], "grey", 1.4)
    if step >= 4:
        b += _r(610, 120, 150, 90, (HLBG, HL), 8, 1.6) + _t(685, 146, "🤔 10 units,", 14, 700, HL) + _t(685, 166, "but in which", 14, 700, HL) + _t(685, 186, "order?", 14, 700, HL)
    return svgfig(760, 262, b, "systemd follows every Wants= and Requires= from the default target down")


WHAT_STEPS = [("The boot starts with **one** unit: the default target, here `graphical.target`.", what_svg(0), None),
              ("`graphical.target` wants the login screen and requires `multi-user.target`.", what_svg(1), None),
              ("`multi-user.target` wants the services: the ones you `enable`, and some from systemd.", what_svg(2), None),
              ("`NetworkManager` has `BindsTo=dbus.service` and `Wants=network.target`: they are added too.", what_svg(3), None),
              ("`Wants=` and `Requires=` give the **list**; nothing here says **when**: the order comes from `After=` and `Before=`.", what_svg(4), None)]
DEPS_OUT = """$ systemctl list-dependencies
default.target
● ├─basic.target
● │ ├─paths.target
● │ ├─sockets.target
● │ │ └─dbus.socket
● │ ├─sysinit.target
● │ │ ├─local-fs.target
● │ │ ├─systemd-journald.service
● │ │ └─systemd-resolved.service
● │ └─timers.target
● │   └─fstrim.timer
● ├─chronyd.service
● ├─crond.service
● ├─firewalld.service
● ├─NetworkManager.service
● ├─sshd.service
● ├─systemd-logind.service
● └─systemd-user-sessions.service"""

page = chapter("order", "The start order", "Targets: what starts, and when", 16)
page("targets", "Targets: the goals of the boot", "Targets", J(
    p("A target runs nothing: it is a name for a group of units, a goal of the boot. systemd boots **towards one target**; each target requires the one below it."),
    fig(targets_svg()),
    table(["Target", "Reached when"], [("`sysinit.target`", "the basics: the logs, the devices, the local disks"), ("`basic.target`", "the sockets, the timers: ready for the services"),
                                       ("`multi-user.target`", "all the services, a text login; the services you `enable` go here"), ("`graphical.target`", "the graphical login on top; SysV called these *runlevels* (3 and 5)")], "k"),
))
page("which", "Which target?", "Two questions, in this order", J(
    fig(which_svg()),
    term_out("$ systemctl get-default\nmulti-user.target", {2: ["multi-user.target"]}),
    ul("in GRUB, press [[e]] and add `systemd.unit=rescue.target` to the kernel line: a one-time boot, to repair",
       "otherwise systemd starts `default.target`: a **link**, found like any unit file, in `/etc` first",
       "`sudo systemctl set-default graphical.target`: a new link in `/etc`, from the next boot; to switch now: `isolate`"),
))
page("what", "What to start", "Follow `Wants=` and `Requires=`", J(
    scene("From the default target down", "systemd follows every `Wants=` and `Requires=`.", [("what", WHAT_STEPS)], layout="stack"),
))
page("tree", "The boot is a tree", "`systemctl list-dependencies`", J(
    duo(term_out(DEPS_OUT, {3: ["basic.target"], 7: ["sysinit.target"], 16: ["NetworkManager.service"]}),
        ul("`systemctl list-dependencies`: the units a unit wants, and what **they** want; without a unit: `default.target`",
           "`●` active (running or done), `○` inactive",
           "only the **targets** are opened, one inside the other",
           "`NetworkManager` is reached through `multi-user.target`; the lab VM has no desktop")),
))
page("who", "Who waits for whom", "`After=` and `Before=`", J(
    scene("Putting the units in order", "Each arrow comes from one line of a unit file.", [("order", WHO_STEPS)]),
))
page("start", "Start!", "The boot, row by row", J(
    scene("The boot", "Every unit starts as soon as the units it waits for are started.", [("boot", START_STEPS2)]),
))
page("practice", "Cheat sheet and practice", "The start order", J(
    cheat([("`systemctl get-default`, `sudo systemctl set-default TARGET`", "the target of the boot (a link)"), ("`systemctl list-dependencies [UNIT]`", "what a unit starts, as a tree"),
           ("`systemctl cat UNIT | grep -E 'After|Before'`", "who waits for whom")]),
    term("sd-order", "The lab VM: the start order", cmds=("systemctl get-default",)),
))


# ================================================================ 12 configuring services
def two_svg():
    b = _t(0, 18, "1. how to run it", 15, 800, NAVY, "start")
    b += box(0, 30, 250, 56, FILE, "📄 NetworkManager.service", "the unit file", 14, 12.5, mono=True)
    b += _a([(125, 88), (125, 116)], "grey") + lbl(132, 106, "reads", 12.5, a="start")
    b += box(0, 120, 250, 56, SD, "systemd", "PID 1", 15, 12.5, mono=True)
    b += _t(0, 200, "the command, the user, the dependencies,", 13, 400, INK, "start") + _t(0, 218, "restart or not, limits", 13, 400, INK, "start")
    b += _a([(252, 148), (476, 148)], "navy") + lbl(364, 138, "fork + exec", 12.5)
    b += _t(480, 18, "2. what it does", 15, 800, NAVY, "start")
    b += box(480, 30, 280, 56, FILE, "📄 NetworkManager.conf", "in /etc/NetworkManager/", 14, 12.5, mono=True)
    b += _a([(620, 88), (620, 116)], "grey") + lbl(627, 106, "reads", 12.5, a="start")
    b += box(480, 120, 280, 56, SVC, "NetworkManager", "the service", 15, 12.5)
    b += _t(480, 200, "its own settings: devices, plugins;", 13, 400, INK, "start") + _t(480, 218, "the saved connections are in other files", 13, 400, INK, "start")
    b += _r(0, 234, 250, 50, (HLBG, HL), 6, 1.4) + _t(10, 255, "changed? systemctl daemon-reload,", 12.5, 600, INK, "start") + _t(10, 274, "then systemctl restart", 12.5, 600, INK, "start")
    b += _r(480, 234, 280, 50, (HLBG, HL), 6, 1.4) + _t(490, 255, "changed? systemctl reload", 12.5, 600, INK, "start") + _t(490, 274, "(or restart, if it cannot reload)", 12.5, 600, INK, "start")
    return svgfig(760, 288, b, "the unit file tells systemd how to run the program; the program reads its own configuration")


NM_CONF = """# Configuration file for NetworkManager.
...
[main]
#plugins=keyfile,ifcfg-rh

[logging]
...
#level=TRACE
#domains=ALL"""
NM_PKG = """[Service]
Type=dbus
ExecStart=/usr/bin/NetworkManager --no-daemon
Restart=on-failure"""
NM_DROP = """[Service]
ExecStart=
ExecStart=/usr/bin/NetworkManager --no-daemon --log-level=DEBUG"""
NM_DROP_BAD = """[Service]
ExecStart=/usr/bin/NetworkManager --no-daemon --log-level=DEBUG"""
DROP_STEPS = [
    ("⚠️ This file belongs to the package: `dnf upgrade` replaces it, and your changes are lost.",
     codef("/usr/lib/systemd/system/NetworkManager.service (part)", NM_PKG, cur={3}), tree("/usr/lib/systemd/system/\n└── NetworkManager.service")),
    ("Your lines go in `/etc`, in a folder named after the unit + `.d`, with `*.conf` files: the package never touches it.",
     codef("/usr/lib/systemd/system/NetworkManager.service (part)", NM_PKG) + codef("/etc/systemd/system/NetworkManager.service.d/override.conf", NM_DROP),
     tree("/usr/lib/systemd/system/\n└── NetworkManager.service\n/etc/systemd/system/\n└── NetworkManager.service.d/\n    └── override.conf", new=(4, 5))),
    ("systemd reads the unit, then the drop-in: the **empty** `ExecStart=` forgets the package's command, the next line adds yours.",
     codef("/usr/lib/systemd/system/NetworkManager.service (part)", NM_PKG, cur={3}) + codef("/etc/systemd/system/NetworkManager.service.d/override.conf", NM_DROP, cur={2, 3}),
     xtable([("`ExecStart=`", "empty: clear the list"), ("`ExecStart=...DEBUG`", "the new command")])),
    ("`systemctl edit` makes the folder and the file, opens an editor, then runs `daemon-reload` for you.",
     term_out("$ sudo systemctl edit NetworkManager\nSuccessfully installed edited file '/etc/systemd/system/NetworkManager.service.d/override.conf'.", {2: ["override.conf"]}, cls="sc-sh"), None),
]
CAT_OUT = """$ systemctl cat hello
# /etc/systemd/system/hello.service
[Unit]
Description=Say hello every 5 seconds
...

# /usr/lib/systemd/system/service.d/10-timeout-abort.conf
...
TimeoutStopFailureMode=abort

# /etc/systemd/system/hello.service.d/override.conf
[Service]
Environment=GREETING=salut
$ sudo systemctl restart hello
$ systemctl status hello
● hello.service - Say hello every 5 seconds
     Loaded: loaded (/etc/systemd/system/hello.service; enabled; preset: disabled)
    Drop-In: /usr/lib/systemd/system/service.d
             └─10-timeout-abort.conf
             /etc/systemd/system/hello.service.d
             └─override.conf
...
Dec 08 23:21:19 iso hello.sh[1850]: salut from iso"""
MERGE_SH = """$ sudo systemctl daemon-reload
$ sudo systemctl restart NetworkManager
Failed to restart NetworkManager.service: Unit NetworkManager.service has a bad unit file setting.
See system logs and 'systemctl status NetworkManager.service' for details.
$ journalctl -u NetworkManager -n 1
... systemd[1]: NetworkManager.service: Service has more than one ExecStart= setting, which is only allowed for Type=oneshot services. Refusing.
$ sudo systemctl revert NetworkManager
Removed '/etc/systemd/system/NetworkManager.service.d/override.conf'.
Removed '/etc/systemd/system/NetworkManager.service.d'."""


def cycle_svg():
    def st(cx, cy, e, t, l1, l2, c, hl_=False):
        return _r(cx - 125, cy - 38, 250, 76, c, 10, 2.4 if hl_ else 1.8) + _t(cx, cy - 12, e + " " + t, 16, 800, INK) + _t(cx, cy + 10, l1, 12.5, 400, INK, mono=True) + (_t(cx, cy + 28, l2, 12.5, 400, INK, mono=True) if l2 else "")
    b = st(380, 40, "✏️", "edit", "sudo systemctl edit hello", "or the program's file in /etc", FILE)
    b += st(630, 140, "🔄", "reload", "unit: daemon-reload", "config: systemctl reload", SD)
    b += st(380, 240, "🚀", "restart", "sudo systemctl restart hello", None, SVC)
    b += st(130, 140, "🔍", "check", "systemctl status hello", "journalctl -u hello -e", USER)
    b += _a([(506, 52), (600, 100)], "grey") + _a([(600, 180), (506, 228)], "grey") + _a([(254, 228), (160, 180)], "grey") + _a([(160, 100), (254, 52)], "hl", 2.6)
    b += lbl(100, 58, "not right? edit again", 13, HL, it=False, w=700)
    return svgfig(760, 282, b, "edit, reload, restart, check")


page = chapter("config", "Configuring services", "How systemd runs it, and what it does", 14)
page("two", "Two kinds of configuration", "The unit and the program", J(
    p("One file for systemd, one (or more) for the program. A service reads its files when it starts: after a change, tell it to read them again."),
    fig(two_svg()),
))
page("files", "The program's files", "Usually in `/etc`", J(
    duo(codef("/etc/NetworkManager/NetworkManager.conf (part)", NM_CONF),
        ul("`#`: a comment; here every setting is commented out, NetworkManager uses its defaults",
           "`/etc/ssh/sshd_config`: the SSH server", "`/etc/systemd/journald.conf`: the journal", "`man NetworkManager.conf`: every setting")),
    term_out(JOURNAL_OUT.replace("$ journalctl", "$ sudo systemctl reload NetworkManager\n$ journalctl"), {3: ["NetworkManager[910]", "signal: SIGHUP"]},
             caption="Change the file, then `reload`: `ExecReload=` makes it read the file again, the **same** process, PID 910"),
))
page("dropin", "Change a unit without editing it", "Drop-ins", J(
    p("Never touch the package's file: add a **drop-in**, with only the lines you change."),
    scene("A drop-in for NetworkManager", "Turn on its debug messages.", [("drop-in", DROP_STEPS)]),
))
page("cat", "What systemd reads", "`systemctl cat`", J(
    p("`systemctl cat`: the unit file **and** its drop-ins, in the order systemd reads them. Here `hello.service` with a drop-in from `sudo systemctl edit hello`: a variable for `hello.sh`."),
    term_out(CAT_OUT, {2: ["# /etc/systemd/system/hello.service"], 7: ["# /usr/lib/systemd/system/service.d/10-timeout-abort.conf"], 11: ["# /etc/systemd/system/hello.service.d/override.conf"], 13: ["Environment=GREETING=salut"],
                       18: ["Drop-In: /usr/lib/systemd/system/service.d"], 20: ["/etc/systemd/system/hello.service.d"], 23: ["salut from iso"]}),
    p("`status` lists the drop-ins: the unit is not only its file. After a `restart`, the script gets the variable: `salut` instead of `hello`."),
))
page("merge", "Replace or add?", "One value, or a list", J(
    table(["A setting with", "Examples", "The drop-in's line"], [("1️⃣ one value", "`Type=`, `User=`, `Restart=`", "**wins**"),
                                                              ("📋 a list", "`ExecStart=`, `Environment=`, `Wants=`, `After=`", "is **added**; an empty line (`ExecStart=`) clears the list; dependencies can only be added")]),
    duo(codef("override.conf, ❌ without the empty line", NM_DROP_BAD, cur={2}) + p("Now the list has **two** commands: a service may have only one."),
        term_out(MERGE_SH, {3: ["bad unit file setting"], 6: ["more than one ExecStart= setting"], 8: ["Removed"]})),
    p("systemd refuses the unit; the old NetworkManager keeps running, untouched. `systemctl revert` deletes your drop-ins: back to the package's unit."),
))
page("cycle", "The edit cycle", "Every change goes the same way", J(
    fig(cycle_svg()),
    p("`restart` when the change is about how it runs (the unit), or when it cannot `reload`. **Always** check: `status` for the state, `journalctl` for the reason (`-e`: jump to the end)."),
))
page("practice", "Cheat sheet and practice", "Configuring services", J(
    cheat([("`sudo systemctl edit UNIT`", "a drop-in, then `daemon-reload`"), ("`systemctl cat UNIT`", "the unit file and its drop-ins"), ("`sudo systemctl revert UNIT`", "delete your drop-ins and copies"),
           ("`sudo systemctl reload UNIT`", "the program reads its files again"), ("`sudo systemctl restart UNIT`", "after a change of the unit")]),
    term("sd-config", "The lab VM: configuring services", "Here `hello.service` is installed, enabled and running. In `systemctl edit`, write between the two `###` comments, then Ctrl+O, Ctrl+X.", cmds=("systemctl cat hello",), variant="hello"),
))


# ================================================================ 13 the network
def who_svg(perm):
    W = 760 if perm else 400
    b = _r(0, 238, W, 40, ("#ececec", "#7a7a7a"), 6, 1.6) + _t(W / 2, 256, "Linux kernel", 14.5, 800, INK) + _t(W / 2, 272, "the network cards, the IP addresses, the routes", 12.5, 400, MUTED)
    b += _t(70, 16, "⏳ temporary", 14, 800, MUTED)
    b += box(0, 30, 140, 56, USER, "ip", "straight to the kernel", 16, 11.5, mono=True)
    b += _a([(20, 88), (20, 234)], "grey") + box(36, 110, 104, 56, USER, "dhclient", "asks DHCP", 14, 11.5, mono=True) + _a([(88, 168), (88, 234)], "grey")
    if not perm:
        b += _t(170, 60, "no service: nothing", 13.5, 600, INK, "start") + _t(170, 80, "remembers it; lost at", 13.5, 600, INK, "start") + _t(170, 100, "reboot, or changed back", 13.5, 600, INK, "start") + _t(170, 120, "by NetworkManager", 13.5, 600, INK, "start")
    b += _l(160, 0, 160, 226, "#8a8a8a", 1.6, "3 4")
    if perm:
        b += _t(460, 16, "💾 permanent", 14, 800, MUTED)
        b += _t(330, 40, "Fedora, RHEL · Ubuntu Desktop", 12.5, 700, NAVY)
        b += box(180, 52, 140, 50, USER, "nmcli", "command line", 15, 11.5, mono=True) + box(334, 52, 140, 50, USER, "Settings", "graphical", 15, 11.5)
        b += _a([(250, 104), (250, 124)], "grey") + _a([(404, 104), (404, 124)], "grey")
        b += box(180, 128, 300, 50, SD, "NetworkManager", "a service, always running: connects, asks DHCP", 15, 11.5)
        b += box(180, 186, 270, 44, FILE, "/etc/NetworkManager/system-connections/", None, 11, mono=True)
        b += _a([(466, 180), (466, 234)], "grey")
        b += _t(640, 40, "Ubuntu Server", 12.5, 700, NAVY)
        b += box(520, 52, 240, 50, FILE, "/etc/netplan/*.yaml", "what we want", 14, 11.5, mono=True)
        b += _a([(640, 104), (640, 124)], "grey") + box(520, 128, 240, 44, USER, "netplan apply", "translates the YAML file", 14, 11.5, mono=True)
        b += _a([(640, 174), (640, 186)], "grey") + box(520, 188, 240, 42, SD, "systemd-networkd", "a service, or NetworkManager", 13.5, 11)
    return svgfig(W, 280, b, "who configures the network: ip and dhclient, NetworkManager, netplan")


IP_STATIC = """$ ip -br link
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
enp0s31f6        DOWN           8c:16:45:a2:3b:91 <BROADCAST,MULTICAST>
wlp2s0           UP             3c:a9:f4:5e:21:7b <BROADCAST,MULTICAST,UP,LOWER_UP>
$ sudo ip -4 address flush dev enp0s31f6
$ sudo ip address add 192.168.1.50/24 dev enp0s31f6
$ sudo ip link set enp0s31f6 up
$ sudo ip route add default via 192.168.1.1
$ ip -br address show enp0s31f6
enp0s31f6        UP             192.168.1.50/24
$ ip route
default via 192.168.1.1 dev enp0s31f6
192.168.1.0/24 dev enp0s31f6 proto kernel scope link src 192.168.1.50"""
_IL = IP_STATIC.split("\n")
IP_STEPS = [("`ip -br link`: the network cards; we configure `enp0s31f6`, it is `DOWN`.", 4, {3: ["enp0s31f6", "DOWN"]}),
            ("`address flush`: delete the old addresses of the card (each `add` adds **one more** address); `-4`: only IPv4, the automatic `fe80::…` stays.", 5, {}),
            ("`address add`: the **IP address** and the **mask**, `192.168.1.50/24` (`address del` deletes one).", 6, {6: ["192.168.1.50/24"]}),
            ("`link set ... up`: turn the card on.", 7, {}),
            ("`route add default via`: the **gateway** `192.168.1.1`, for all the other networks.", 8, {8: ["192.168.1.1"]}),
            ("Check: `ip -br address show` (the address and the mask) and `ip route` (`default via` the gateway, the local network directly).", 13, {10: ["192.168.1.50/24"], 12: ["192.168.1.1"]}),
            ("⏳ **Temporary**: it is only in the kernel, nothing is saved. A reboot loses it; NetworkManager may change it back when the card reconnects.", 13, {})]
DHCP_OUT = """$ sudo dhclient -v enp0s31f6
DHCPDISCOVER on enp0s31f6 to 255.255.255.255 port 67 interval 3
DHCPOFFER of 192.168.1.105 from 192.168.1.1
DHCPREQUEST for 192.168.1.105 on enp0s31f6 to 255.255.255.255 port 67
DHCPACK of 192.168.1.105 from 192.168.1.1
bound to 192.168.1.105 -- renewal in 41853 seconds.
$ ip -4 address show enp0s31f6
2: enp0s31f6: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP
    inet 192.168.1.105/24 brd 192.168.1.255 scope global dynamic enp0s31f6
       valid_lft 86394sec preferred_lft 86394sec
$ sudo dhclient -r enp0s31f6  # give the address back"""

page = chapter("net", "Example: the network", "A service and its configuration, and the temporary way", 12)
page("service", "The network is a service", "NetworkManager and systemd-networkd", J(
    duo(term_out("$ systemctl is-enabled NetworkManager systemd-networkd\nenabled\nnot-found\n$ systemctl is-active NetworkManager systemd-networkd\nactive\ninactive\n$ ls -1 /etc/NetworkManager/\nNetworkManager.conf\nconf.d\ndispatcher.d\nsystem-connections", {2: ["enabled"], 5: ["active"], 11: ["system-connections"]}),
        ul("**NetworkManager**: Fedora, Ubuntu Desktop", "**systemd-networkd**: Ubuntu Server (with *netplan*)",
           "only **one** of them manages the cards: two services that change the same cards would fight",
           "`NetworkManager.conf`: how it works; `system-connections/`: the saved **connections**; `nmcli` and *Settings* ask the service to change them")),
))
page("ways", "Four ways to configure", "Temporary or permanent, static or dynamic", J(
    p("The IP address, the mask and the gateway (09 - Network Infrastructure):"),
    table(["", "⏳ temporary (until reboot or reconnect)", "💾 permanent (saved, used at every boot)"], [
        ("**static** ✍️ written by hand", "`ip address add`, `ip route add default via`", "Fedora: `nmcli connection modify` or a file · Ubuntu: *netplan* `addresses`"),
        ("**dynamic** 🔄 from a DHCP server", "a DHCP client: `dhclient`", "Fedora: `ipv4.method auto` · Ubuntu: *netplan* `dhcp4: true`")]),
    fig(who_svg(False), "The temporary way: no service, the commands change the kernel directly"),
))
page("temp", "Temporary, static: `ip`", "The IP address, the mask, the gateway", J(
    scene("A static address with `ip`", "One command at a time.", [("ip", [(x, term_out("\n".join(_IL[:n]), m, cls="sc-sh"), None) for x, n, m in IP_STEPS])], layout="stack"),
    sol("Older systems: `ifconfig` and `route`", p("macOS, BSD and old Linux systems have no `ip`: the *net-tools* package has `ifconfig` and `route`.") +
        sh("$ sudo ifconfig enp0s31f6 192.168.1.50 netmask 255.255.255.0 up\n$ sudo route add default gw 192.168.1.1\n$ route -n")),
))
page("dhcp", "Temporary, dynamic: a DHCP client", "`dhclient`", J(
    term_out(DHCP_OUT, {2: ["DISCOVER"], 3: ["OFFER"], 4: ["REQUEST"], 5: ["ACK"], 6: ["192.168.1.105", "41853 seconds"], 9: ["dynamic"], 10: ["valid_lft 86394sec"]}),
    table(["Part", "Means"], [("`DISCOVER` … `ACK`", "the four DHCP messages (09): the card **got** its IP address, mask, gateway, DNS"), ("`192.168.1.105`", "the IP address, **leased** from the server"),
                              ("`dynamic`, `valid_lft`", "the address came from DHCP, and how long it is still valid; the client renews it at about half of the time"),
                              ("`dhclient -r`", "give the address back. ⏳ Nothing is saved: the next boot does not ask again")], "k"),
))
page("practice", "Try it: the temporary way", "The network", J(
    p("The lab VM has one Ethernet card, `enp0s31f6`; NetworkManager gave it an address with DHCP. Change it by hand with `ip`, then restart the service."),
    cheat([("`ip -br address`, `ip route`", "the address and the mask, the gateway"), ("`sudo ip -4 address flush dev enp0s31f6`", "delete the IPv4 addresses"),
           ("`sudo ip address add 192.168.1.50/24 dev enp0s31f6`", "a static address, in the kernel only"), ("`sudo ip route add default via 192.168.1.1`", "the gateway")]),
    term("sd-net", "The lab VM: the network, by hand", "The Fedora lab VM, simulated: `ip`, `systemctl` and the files work; the panel under the terminal shows the card. `reset` starts again.", cmds=("ip -br address",)),
))


# ================================================================ 14 permanent network configuration
NM_FILE = """[connection]
id=lab
type=ethernet
interface-name=enp0s31f6

[ipv4]
method=manual
address1=192.168.1.50/24
gateway=192.168.1.1
dns=1.1.1.1;"""
NM_FILE_SH = """$ cd /etc/NetworkManager/system-connections/
$ sudo nano lab.nmconnection
$ sudo chmod 600 lab.nmconnection
$ sudo nmcli connection reload
$ nmcli -f NAME,TYPE,DEVICE connection show
NAME                TYPE      DEVICE
Wired connection 1  ethernet  enp0s31f6
lab                 ethernet  --
$ sudo nmcli connection up lab"""
NETPLAN_STATIC = """network:
  version: 2
  ethernets:
    enp0s31f6:
      dhcp4: false
      addresses: [192.168.1.50/24]
      routes:
        - to: default
          via: 192.168.1.1
      nameservers:
        addresses: [1.1.1.1]"""
NETPLAN_DHCP = """network:
  version: 2
  ethernets:
    enp0s31f6:
      dhcp4: true"""

page = chapter("netperm", "Permanent network configuration", "The configuration of a service", 10)
page("who", "Who configures the network?", "The permanent way", J(
    fig(who_svg(True), "Permanent: a service remembers the configuration, and applies it at every boot. RHEL 8 and older: ifcfg-* files in /etc/sysconfig/network-scripts/"),
))
page("fedora", "Permanent on Fedora: `nmcli`", "NetworkManager saves the connection", J(
    duo(sh('$ sudo nmcli connection modify "Wired connection 1" \\\n    ipv4.method manual \\\n    ipv4.addresses 192.168.1.50/24 \\\n    ipv4.gateway 192.168.1.1 \\\n    ipv4.dns 1.1.1.1\n$ sudo nmcli connection up "Wired connection 1"', caption="✍️ **static**: `ipv4.method manual`"),
        sh('$ sudo nmcli connection modify "Wired connection 1" \\\n    ipv4.method auto \\\n    ipv4.addresses "" \\\n    ipv4.gateway "" \\\n    ipv4.dns ""\n$ sudo nmcli connection up "Wired connection 1"', caption="🔄 **dynamic**: `ipv4.method auto`, `\"\"` deletes the static values")),
    p("💾 Saved in `/etc/NetworkManager/system-connections/`, used at every boot; `connection up` uses the new configuration now."),
))
page("file", "A new connection, with a file", "`.nmconnection`", J(
    duo(codef("lab.nmconnection", NM_FILE), term_out(NM_FILE_SH, {8: ["lab"]})),
    table(["Step", "Why"], [("📝 the file", "any name that ends in `.nmconnection`; `id` is the name of the connection"), ("🔒 `chmod 600`", "only root may read it: NetworkManager **ignores** the file otherwise (it may hold a Wi-Fi password)"),
                            ("🔄 `connection reload`", "NetworkManager reads the files again: the new connection `lab` is in the list"), ("▶️ `connection up`", "use it now and at every boot; for DHCP: `method=auto`, without `address1`, `gateway` and `dns`")], "k"),
))
page("ubuntu", "Permanent on Ubuntu: netplan", "A YAML file in `/etc/netplan/`", J(
    duo(codef("/etc/netplan/01-lab.yaml (✍️ static)", NETPLAN_STATIC, "yaml"), codef("/etc/netplan/01-lab.yaml (🔄 DHCP)", NETPLAN_DHCP, "yaml") + sh("$ sudo netplan apply")),
    p("💾 Used now **and** at every boot. Ubuntu Desktop uses NetworkManager too: the `nmcli` commands work there."),
))
page("way", "The service way", "What really happens", J(
    table(["What we did", "What really happens"], [
        ("`ip address add`, `dhclient`", "⏳ no service: the kernel is changed directly, lost at reboot"),
        ("`nmcli connection modify`", "💬 a D-Bus message to the **NetworkManager** service: it saves the connection and applies it"),
        ("a `.nmconnection` file + `nmcli connection reload`", "📄 the files of the service, and a request to **read them again**, like `systemctl reload`"),
        ("`netplan apply`", "📄 writes the files of `systemd-networkd` (or NetworkManager) and makes it read them: netplan is not a service"),
        ("at every boot", "🎯 `multi-user.target` wants `NetworkManager.service` (or `systemd-networkd.service`): it configures the cards again")]),
    p("Network down? `systemctl status NetworkManager` and `journalctl -u NetworkManager`: the same edit cycle as every service."),
    quiz("You set a static address with `sudo ip address add 192.168.1.50/24 dev enp0s31f6`. After a reboot it is gone. Why?", ["`ip` needs `--save`", "`ip` changed only the kernel; no service remembers it: use `nmcli connection modify` (or netplan)", "NetworkManager is broken", "the mask is wrong"], 1,
         "`ip` talks directly to the kernel; the permanent configuration is kept by a service, NetworkManager or systemd-networkd, which applies it at every boot."),
))
page("practice", "Try it: the permanent way", "Permanent network configuration", J(
    p("The same card, now through the service: NetworkManager saves the connection, and applies it again after a restart or a reboot."),
    cheat([("`nmcli connection show [NAME]`", "the connections, or the settings of one"), ("`sudo nmcli connection modify NAME ipv4.method manual ipv4.addresses A/P ipv4.gateway G`", "save a static configuration"),
           ("`sudo nmcli connection up NAME`", "apply it now"), ("`sudo nmcli connection reload`", "read the `.nmconnection` files again (they must be `chmod 600`)")]),
    term("sd-netperm", "The lab VM: the network, permanent", "The Fedora lab VM, simulated: `nmcli`, `ip`, `systemctl` and the files work; `~/lab.nmconnection` is a connection file ready to install.", cmds=("nmcli connection show",)),
))


# ================================================================ flashcards
FLASH = [
    ("01", "Boot", "boot/first", "PID 1: `init`", "The kernel starts one program, `/sbin/init`; on Fedora and Ubuntu it is systemd. If it ends, the kernel panics."),
    ("02", "Services", "services/what", "A service: started by PID 1, no terminal", "It runs in the background and waits for requests; its parent is PID 1. Another name: daemon (`sshd`)."),
    ("02", "Services", "services/sysv", "systemd starts in parallel", "It knows the dependencies: each service waits only for what it needs. SysV init ran one script after another."),
    ("03", "systemd", "systemd/unitfile", "A unit file: three sections", "`[Unit]` what it is and what it needs, `[Service]` how to run it, `[Install]` when to start it (only for `enable`)."),
    ("03", "systemd", "systemd/where", "`/etc` first, then `/run`, then `/usr/lib`", "The packages put unit files in `/usr/lib/systemd/system/`; yours go in `/etc/systemd/system/`, which wins."),
    ("04", "D-Bus", "dbus/tools", "A service and its tools", "The service does the work; its CLI (`nmcli`, `systemctl`) and its UI send it messages on the system bus."),
    ("04", "D-Bus", "dbus/calls", "Calls and signals", "A call: one program asks one service, and gets a reply. A signal: news for every program that listens."),
    ("05", "Units", "units/types", "Units and their types", "`.service`, `.socket`, `.target`, `.timer`, `.mount`, `.device`: everything systemd takes care of."),
    ("05", "Units", "units/type", "`Type=`: when has it started?", "`simple`: at once; `oneshot`: when it exits; `dbus`: when it takes its bus name; `notify`: when it says ready."),
    ("05", "Units", "units/socket", "Socket activation", "systemd opens the socket at boot; the first connection starts the service with the same name."),
    ("06", "Managing", "manage/how", "`systemctl` asks PID 1", "It sends a D-Bus message; systemd forks and execs the service. Changing the system needs `sudo`."),
    ("06", "Managing", "manage/states", "`restart` or `reload`?", "`restart`: stop + start, a new PID. `reload`: the same process reads its configuration again (`ExecReload=`)."),
    ("06", "Managing", "manage/boot", "`start` is now, `enable` is at boot", "`enable` makes a link, it starts nothing; `--now` does both. `disable` does not stop it."),
    ("07", "Logs", "journal/read", "`journalctl -u UNIT -n 20`", "The journal keeps what every service prints, with when, who and the priority; `-f` follows, `-p err` only the errors."),
    ("08", "Own service", "own/write", "`ExecStart=` needs a full path", "systemd does not use your `PATH`; `User=` runs it as another user; `Restart=on-failure` restarts it."),
    ("08", "Own service", "own/reload", "Changed a unit file? `daemon-reload`", "systemd keeps a copy of every unit file in its memory; `daemon-reload` reads them again, then `restart`."),
    ("08", "Own service", "own/fail", "`status=203/EXEC`", "The program of `ExecStart=` could not be executed: a wrong path, or not executable. `journalctl -u` says why."),
    ("09", "Dependencies", "deps/what", "`Wants=` is what, `After=` is when", "Usually a unit has both. Without `After=`, both start at the same time."),
    ("09", "Dependencies", "deps/glance", "`Requires=` vs `BindsTo=`", "Both start B and fail if B cannot start; `BindsTo=` also stops A when B stops or crashes, for any reason."),
    ("10", "Boot", "install/who", "`<target>.wants/`: one link, one `Wants=`", "The target file never names your service; `enable` puts a link in its `.wants/` folder in `/etc`."),
    ("10", "Boot", "install/also", "`Also=`", "`enable` also enables the units of `Also=`: NetworkManager brings `NetworkManager-wait-online`."),
    ("11", "Order", "order/which", "`default.target`", "A link to the target of the boot (`multi-user` or `graphical`); `systemctl get-default`, `set-default`."),
    ("11", "Order", "order/start", "Nobody writes the order", "systemd computes it: `Wants=` and `Requires=` give the list, `After=` and `Before=` the order; the rest in parallel."),
    ("12", "Config", "config/dropin", "Drop-ins: `UNIT.d/*.conf`", "`systemctl edit` writes only the lines you change; an empty `ExecStart=` clears the list first. `revert` undoes it."),
    ("12", "Config", "config/cycle", "Edit, reload, restart, check", "`daemon-reload` for the unit, `systemctl reload` for the program's files; always check `status` and `journalctl`."),
    ("13", "Network", "net/ways", "Temporary or permanent", "`ip` and `dhclient` change only the kernel; NetworkManager (`nmcli`) or netplan save it and apply it at every boot."),
]
page = chapter("flashcards", "Flashcards", "The ideas of the lecture, one card each", 10)
page("recap", "The ideas, in short", "Quick recap", J(
    '<p class="txt">One idea per card; the title is the idea, the text says why it matters in practice. <em>Recap</em> shows all the cards, <em>Flashcard</em> one at a time.</p>',
    flash_cards(FLASH)))

CSS = """
.pg h2{margin-top:34px}

/* ---- the interactive parts: a teal frame and a label (as in lectures 02 - 09) ---- */
.wd{container-type:inline-size;border:2px solid #00838f;border-radius:16px;box-shadow:0 0 0 5px #e3f2f3,0 14px 34px rgba(0,77,101,.08);margin:34px 0}
.wd-h{background:linear-gradient(100deg,#dcefF1,#eef6f7 70%);align-items:center;padding:9px 18px}
.wd-h h3{font-size:18px}
.wd-h h3::before{content:"\\25B6  Interactive";display:inline-block;vertical-align:3px;width:max-content;font:800 10.5px/1 system-ui,sans-serif;letter-spacing:1.4px;text-transform:uppercase;color:#fff;background:#00838f;border-radius:999px;padding:5px 10px;margin:0 10px 0 0}
.wd-h p{color:#33555f;margin-top:2px}
.tryjump{display:inline-flex;align-items:center;gap:10px;margin:-6px 0 20px;padding:7px 16px 7px 7px;border:1.5px solid #00838f;border-radius:999px;background:#f0f8f9;color:#004d65;font-size:14px;text-align:left;max-width:100%}
.tryjump:hover{background:#dcefF1}
.tryjump b{color:#00838f}
.tryjump .tj-i{flex:0 0 26px;height:26px;border-radius:50%;background:#00838f;color:#fff;display:grid;place-items:center;font-size:10px}
.side .tri{font-style:normal;font-size:9px;color:#00838f;margin-left:auto;align-self:center;padding-left:6px}
.side li a.on .tri{color:#004d65}
.chip.on{background:#004d65;color:#fff;border-color:#004d65}
.chl{font-size:12.5px;font-weight:700;color:var(--muted);margin-right:2px;align-self:center}
.missions:not(.all):not(.fin) ol{display:block}
.missions:not(.all):not(.fin) li.ok,.missions:not(.all):not(.fin) li:not(.ok)~li{visibility:hidden;height:0;padding:0;overflow:hidden}
.missions .mall{margin-left:10px;border:1px solid #c9d5ec;background:#fff;border-radius:999px;padding:1px 10px;font-size:12px;color:var(--navy)}
.missions .mall:hover{background:#eef3fb}
.missions.fin .mall{display:none}
.missions .mnote{font-size:12px;color:var(--muted);margin-left:10px}
@container (min-width:1150px){.wd .missions ol{grid-template-columns:1fr 1fr;column-gap:32px}}

/* ---- step-by-step: selector and Back/Next on one bar, an orange strip, the picture ---- */
.ps-c{align-items:center;justify-content:space-between;gap:8px 16px;padding:7px 18px}
.ps-c .seg{flex:0 1 auto;min-width:0;flex-wrap:wrap}
.ps-nav{display:flex;align-items:center;gap:10px;margin-left:auto}
.ps-nav .btn{padding:7px 14px}
.ps-nav .btn[disabled]{opacity:.45;cursor:default}
.pdots{display:flex;align-items:center;gap:5px;flex-wrap:nowrap;padding:0 2px}.pdots i{flex:0 0 auto;width:9px;height:9px;border-radius:50%;background:#ccdbe0}.pdots i.dn{background:#00838f}.pdots i.on{background:#e65100;transform:scale(1.3)}
.ps-x{padding:6px 18px;background:#fff6ef;border-bottom:1px solid #f6d6bd;font-size:15px;line-height:1.4}
.ps-x b,.ps-x strong{color:#c2410c}
.ps-x code{background:#fff;border:1px solid #f0d2bb;border-radius:4px;padding:0 4px}

/* ---- the scene widget: a picture per step, and the state it changes ---- */
.wd .sc-b{display:grid;grid-template-columns:minmax(0,1fr);gap:0;padding:0}
.sc-b>div{padding:8px 18px;min-width:0}
.sc-b .sc-st{border-top:1px solid var(--line);background:#fbfcfd}
@container (min-width:760px){.sc-b.l-side.two{grid-template-columns:minmax(0,1fr) 320px}.sc-b.l-side.two .sc-st{border-top:0;border-left:1px solid var(--line)}}
.sc-pic svg.f3{max-height:min(var(--cap,400px),calc(100vh - 300px))}
.sc-pic .cf+.cf{margin-top:8px}
.sc-h{font:700 11.5px system-ui,sans-serif;letter-spacing:.7px;text-transform:uppercase;color:var(--navy);margin:2px 0 6px}
.sc-h code{text-transform:none;letter-spacing:0}
.sc-n{font-size:14.5px;margin:6px 0 0;color:#33555f;line-height:1.45}
table.t.sc-xt{margin:4px 0 0;font-size:14px;width:100%}
.sc-xt td{padding:4px 10px;vertical-align:top}.sc-xt td:first-child{white-space:nowrap;font-weight:700;color:var(--navy);width:1%}
.pg table.t.sc-xt td:first-child code{white-space:nowrap}
.sc-st pre.tree{font-size:12.5px;white-space:pre-wrap}
.sc-st figure.f{margin:0}
pre.sh.sc-sh{margin:0;font-size:12.5px;white-space:pre-wrap;overflow-wrap:anywhere}
.sc-pic pre.sh.sc-sh+figure.f{margin-top:8px}
.lg{display:inline-block;width:12px;height:12px;border-radius:2px;vertical-align:-1px;margin:0 3px 0 10px}.lg:first-child{margin-left:0}
.lg-w{border:1.5px dashed #a0a0a0;background:#f6f6f6}.lg-s{background:#fff3bf;border:1.5px solid #f08c00}.lg-o{background:#d5e8d4;border:1.5px solid #82b366}

/* ---- marked parts of a static output ---- */
mark.nm{background:#ffe6cc;color:inherit;border-radius:3px;box-shadow:0 0 0 1.5px #f0b37a;padding:0 1px}
pre.sh mark.nm{color:#8a4b00}

/* ---- the files of the slides: a title bar, highlighted lines ---- */
figure.cf{margin:14px 0;border:1px solid #c9d6db;border-radius:8px;overflow:hidden;background:#fff}
.cf-h{background:#e6edf0;padding:5px 12px;font:600 13px 'SF Mono',Menlo,Consolas,monospace;color:#33555f;border-bottom:1px solid #d3e0e5;overflow-wrap:anywhere}
pre.cf-b{margin:0;padding:10px 14px;font:13.5px/1.55 'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace;white-space:pre-wrap;overflow-wrap:anywhere;color:#1f2a2e}
pre.cf-b .cur{display:inline-block;width:100%;background:#fff3e0;font-weight:700;border-left:3px solid #e65100;margin-left:-3px;padding-left:0}
pre.cf-b .dimc{opacity:.45}
.sc-pic figure.cf{margin:0}

/* ---- the life of a service ---- */
.sv-c{display:flex;flex-wrap:wrap;align-items:center;gap:6px 6px;padding:8px 18px}
.sv-c .chip{font-family:'SF Mono',Menlo,monospace;font-size:13px}
.sv-c .chip.sv-ev{font-family:system-ui,sans-serif;border-style:dashed}
.sv-c .sv-r{margin-left:auto;padding:5px 12px;font-size:13.5px}
.sv-b{display:grid;grid-template-columns:minmax(0,1fr)}
.sv-b>div{padding:8px 18px;min-width:0}
.sv-b .sv-side{border-top:1px solid var(--line);background:#fbfcfd}
@container (min-width:860px){.sv-b{grid-template-columns:minmax(0,1fr) 290px}.sv-b .sv-side{border-top:0;border-left:1px solid var(--line)}}
.sv-svg{display:block;width:100%;height:auto;max-height:300px}
pre.sh.sv-sh{font-size:12.5px;white-space:pre-wrap;overflow-wrap:anywhere;min-height:120px}
pre.sh .sv-st{color:#004d65;font-weight:700}

/* ---- the dependency keys ---- */
.dp-c{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:8px 18px}
.dp-c .seg button{padding:5px 9px;font-size:13px}
.dp-b{display:grid;grid-template-columns:minmax(0,1fr);gap:0}
.dp-b>div{padding:8px 18px;min-width:0}
@container (min-width:760px){.dp-b{grid-template-columns:230px minmax(0,1fr)}.dp-b>div+div{border-left:1px solid var(--line)}}
pre.code.dp-code{margin:0;padding:10px 12px;border:1px solid #c9d6db;border-radius:8px;background:#fff;font:14px/1.6 'SF Mono',Menlo,monospace}
.dp-svg{display:block;width:100%;height:auto;max-height:280px}

/* ---- D-Bus: a message through the bus ---- */
.db-b{display:grid;grid-template-columns:minmax(0,1fr)}
.db-b>div{padding:8px 18px;min-width:0}
.db-side{border-top:1px solid var(--line);background:#fbfcfd}
@container (min-width:840px){.db-b{grid-template-columns:minmax(0,1fr) 320px}.db-side{border-top:0;border-left:1px solid var(--line)}}
.db-svg{display:block;width:100%;height:auto;max-height:min(250px,calc(100vh - 420px))}
.db-env rect{stroke-width:2}.db-env path{stroke-width:1.6}.db-env text{font:800 10.5px system-ui,sans-serif;fill:#1f2d33}
pre.sh.db-mon{margin:0;font-size:11px;white-space:pre-wrap;overflow-wrap:anywhere;min-height:64px;padding:6px 8px}
.db-row{display:grid;grid-template-columns:minmax(0,1fr);gap:6px 16px;margin-top:4px}
@container (min-width:640px){.db-row{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}}
pre.sh .db-ml{color:#9673a6}
table.nl-t.db-msg td:first-child,table.nl-t.db-tab td:first-child{font:600 11.5px 'SF Mono',Menlo,monospace;color:#004d65;white-space:nowrap}
table.nl-t.db-msg code,table.nl-t.db-tab code{font-size:11px;overflow-wrap:anywhere;white-space:normal;padding:0 2px}
table.nl-t.db-tab td:first-child{font-size:11px}table.nl-t.db-tab:not(.db-rules) td+td{white-space:nowrap}table.nl-t.db-rules td:first-child{width:1%}
table.nl-t.db-msg td,table.nl-t.db-tab td{padding:1px 5px;line-height:1.35}
.db-side .sc-h+table{margin-bottom:4px}
tr.db-hl td{background:#ffe6cc}tr.db-new td{background:#fff3e0;font-weight:700}
/* ---- Type= ---- */
.ty-b{display:grid;grid-template-columns:minmax(0,1fr)}
.ty-b>div{padding:8px 18px;min-width:0}
.ty-side{border-top:1px solid var(--line);background:#fbfcfd}
@container (min-width:860px){.ty-b{grid-template-columns:minmax(0,1fr) 270px}.ty-side{border-top:0;border-left:1px solid var(--line)}}
.ty-svg{display:block;width:100%;height:auto;max-height:min(350px,calc(100vh - 330px))}
pre.cf-b.ty-code{border:1px solid #c9d6db;border-radius:8px;background:#fff;font-size:12.5px;padding:8px 10px}
.ty-h2{margin-top:10px}.ty-n{font-size:13px}
.wd [data-seg=t] button{font-family:'SF Mono',Menlo,monospace;font-size:12.5px;padding:5px 8px}
/* ---- the lab VM terminals: the terminal takes the whole width, the panel goes under it ---- */
.wd .wd-b.sb.ext{grid-template-columns:minmax(0,1fr)!important}
.wd .wd-b.sb.ext>div+div{border-left:0!important;border-top:1px solid var(--line)!important}
.wd .wd-b.sb.ext .term{font-size:13px;overflow-x:auto}
.wd .wd-b.sb.ext .term .tout>div{white-space:pre;word-break:normal;overflow-wrap:normal}
.term .gr{color:#8ae234;font-weight:700}.term .rd{color:#ef2929;font-weight:700}.term .yl{color:#fce94f}
.extp{padding:8px 14px;font-size:13.5px}
.extp .nl-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:4px 28px;align-items:start}
@container (min-width:760px){.extp .nl-cols{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)}}
.nl-h{font:700 11.5px system-ui,sans-serif;letter-spacing:.7px;text-transform:uppercase;color:var(--navy);margin:0 0 6px}
.nl-h code{text-transform:none;letter-spacing:0;font-size:12px}
table.nl-t{width:100%;border-collapse:collapse;font-size:13px}
.nl-t td,.nl-t th{padding:2px 6px;border-bottom:1px solid #e6edf0;vertical-align:top;text-align:left}
.nl-t th{font:700 11px system-ui,sans-serif;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}
.nl-t td:first-child{font:700 12.5px 'SF Mono',Menlo,monospace;color:#004d65;white-space:nowrap}
.nl-t tr.sd-on td{background:#fff6ec}
.nl-up{color:#2e7d46;font-weight:700}.nl-down{color:#b3261e;font-weight:700}.nl-dim{color:#7d8d93}
.sd-warn{margin:6px 0 0;padding:5px 8px;border-radius:6px;background:#fdecea;color:#b3261e;font-size:13px}
.nl-what{padding:6px 10px;border-radius:8px;background:#fff6ec;border:1px solid #f0d2bb;font-size:13.5px;line-height:1.45}
.nl-what b{color:#b35900}
.wd.extw .cmdchips{padding:7px 18px}
.wd .wd-b.sb.ext .term{height:clamp(190px,calc(100vh - 520px),380px)}
.wd.extw .wd-f{display:none}
.wd.extw .missions{padding:8px 18px}

svg.f3{display:block;width:100%;height:auto;margin:0 auto}

/* ---- tables wrap instead of scrolling sideways; terminals wrap their long lines ---- */
.pg table.t td code,.pg table.t th code{white-space:normal}
.pg table.t.k td:first-child{white-space:normal}
.pg pre.sh{white-space:pre-wrap;overflow-wrap:anywhere;overflow-x:hidden}
@media (max-width:520px){.pg table.t{font-size:13px}.pg table.t th,.pg table.t td{padding:7px 6px}.pg table.t td,.pg table.t th{overflow-wrap:anywhere}}

/* ---- wide monitors: a wider page, the widgets use the room ---- */
@media (min-width:1500px){
 .wrap{width:min(1640px,calc(100% - 96px))}
 .layout{grid-template-columns:250px minmax(0,1fr);gap:56px}
 .pg>p,.pg .txt,.pg ul.k{max-width:940px}
 .why{max-width:1040px}.q,details.sol{max-width:980px}
 .duo{gap:40px}
 .hero{grid-template-columns:1.6fr 1fr}
}
@media (min-width:1900px){
 body{font-size:18px}
 .wrap{width:min(1840px,calc(100% - 140px))}
 .layout{grid-template-columns:270px minmax(0,1fr);gap:64px}
}
[data-w=shell]{margin-right:0!important}
"""

META = dict(
    num="10", key="iso-10-services-v1", short="Services",
    title="Services, step by step · ISO Lecture 10",
    description="ISO Lecture 10 – Services: init and PID 1, services and daemons, systemd and its unit files, D-Bus, units and their activation, systemctl, the journal, your own service, dependencies, enable and the start order, drop-ins, and the network as a service, with step-by-step pictures, simulators and a demo Fedora VM.",
    title_html="Services, step by step:<br><span>from PID 1 to your own service.</span>",
    lead="How Linux starts its services and keeps them running: <code>systemd</code>, the unit files, <code>systemctl</code> and <code>journalctl</code>, dependencies and the boot order, and the network as an example.",
    features="the boot and the unit files, step by step · simulators of a service and of the dependencies · a demo Fedora VM with systemctl and missions",
    starth="Start with the first process.",
    maphead="From PID 1 to your own service and the network.",
    how="Text, figures and the simulators were generated with Claude (Anthropic) from the slides of lecture 10 – Services, following the structure of the interactive lectures 02 to 09. The step-by-step pictures are the animations of the slides, redrawn; the demo VM simulates systemd on the Fedora lab VM: it reads the unit files of its own file system.",
    checked="The outputs of the demo VM were checked against the terminals of the slides (systemctl status, start, enable, cat, edit, revert, list-units, list-unit-files, list-dependencies, journalctl, ps, kill); the hostname is iso and the user student, as in the other demo terminals. It is a teaching model, not a real systemd: only the units and commands of the lecture exist.",
)

if __name__ == "__main__":
    render(COURSE, META, OUT, js=["dev.js", "widgets10.js"], css=CSS)
