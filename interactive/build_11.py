#!/usr/bin/env python3
"""Build the interactive page of lecture 11 (Hardware Components).

    python3 interactive/build_11.py
writes website/static/courses/11-hardware/index.html

The step-by-step pictures of the slides (the parts of a computer, the motherboard, the SoC, the boot chain, the CPU
loop, the ISAs, the cores, the memory hierarchy, the chipset, the links, PCIe and USB, the tunnels, the boards, the
outputs of the inspection commands) are drawn here, one SVG per step, and shown by the generic `scene` widget of
widgets11.js; the late bit of a parallel link (`skew`), the speed of a link (`linkcalc`) and the unit for each job
(`jobs`) are small simulators in widgets11.js; the demo terminal is the lab VM (an ARM machine) or a Panther Lake
laptop, with the inspection commands (widgets11.js, profile '11').

Every command output is a linked example (`hx`): its lines and the parts of a drawing of the hardware (`hp` groups with
data-p tokens) light each other up when clicked, and Back/Next follow a tour; the side panel of the demo terminal shows
the same drawing of the machine (vm_svg / lap_svg) and lights the parts the last command looked at.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import *  # noqa
from page import Course, flash as flash_cards, render, REPO

OUT = os.path.join(REPO, "website/static/courses/11-hardware/index.html")
COURSE = Course()
chapter = COURSE.chapter
J = lambda *parts: "\n".join(parts)

# ---------------------------------------------------------------- colors (the slides of lecture 11)
NAVY, TEAL, MUTED, INK = "#004d65", "#00838f", "#5b6b71", "#1f2d33"
HL, HLBG, OKC, BADC = "#e65100", "#fff3e0", "#2e7d46", "#c62828"
PART = ("#eef3f5", NAVY)           # a part that computes (teal)
DARK = (NAVY, NAVY)                # the main part, white text
SLOT = ("#ffffff", "#8c9a9f")      # a connector, a place for a part
ON = (HLBG, HL)                    # what the step talks about
PCB = ("#e3efe3", "#5b8c5a")       # a printed circuit board
PKG = ("#eeeeee", "#9a9a9a")       # a package
OFF = ("#f6f6f6", "#b0b0b0")       # not there, not used
GOLD = "#c9a227"
BROWN = "#c26a2f"
OKF, BADF = ("#e8f5e9", OKC), ("#ffebee", BADC)
BLUE, RED, AMBER, GREY, GREEN = ("#dae8fc", "#6c8ebf"), ("#f8cecc", "#b85450"), ("#fff2cc", "#d6b656"), ("#eef1f3", "#9aa9ae"), ("#d5e8d4", "#82b366")
_ARROWS = {"navy": NAVY, "teal": TEAL, "orange": "#d79b00", "hl": HL, "green": OKC, "red": "#b85450", "grey": "#7d8d93", "blue": "#6c8ebf", "purple": "#9673a6", "lgrey": "#b9c2c6"}
MONO = "'SF Mono',Menlo,Consolas,monospace"


# ---------------------------------------------------------------- SVG helpers (as in build_09 and build_10)
def _t(x, y, s, size=15, w=400, fill=INK, a="middle", mono=False, it=False):
    fam = MONO if mono else "system-ui,sans-serif"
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


def _l(x1, y1, x2, y2, c="#9aa5a9", w=2, dash=None, cap=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    cp = f' stroke-linecap="{cap}"' if cap else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}{cp}/>'


def svgfig(w, h, body, label, cls=""):
    return f'<svg class="f3 {cls}" viewBox="0 0 {w} {h}" style="max-width:{w}px" role="img" aria-label="{E(label)}">{body}</svg>'


def tw(s, size=15, mono=False):
    return len(s) * size * (0.61 if mono else 0.56)


def box(x, y, w, h, c, title, sub=None, size=15, subsize=13, mono=False, submono=False, dash=False, sw=2, rx=8, tc=None, sub2=None, sc=None):
    """a rounded box, a bold title and up to two small lines, centered"""
    lines = 1 + (sub is not None) + (sub2 is not None)
    b = _r(x, y, w, h, c, rx, sw, dash)
    tc = tc or ("#ffffff" if c[0] == NAVY else HL if c == ON else INK)
    sc = sc or ("#d9e8ee" if c[0] == NAVY else "#a04a12" if c == ON else MUTED)
    y0 = y + h / 2 - (lines - 1) * (subsize + 4) / 2 + size * 0.35
    b += _t(x + w / 2, round(y0, 1), title, size, 700, tc, mono=mono)
    if sub is not None:
        b += _t(x + w / 2, round(y0 + subsize + 6, 1), sub, subsize, 400, sc, mono=submono)
    if sub2 is not None:
        b += _t(x + w / 2, round(y0 + 2 * subsize + 10, 1), sub2, subsize, 400, sc, mono=submono)
    return b


def part(x, y, w, h, title, sub=None, on=False, kind="unit", size=15, subsize=13, sub2=None, mono=False):
    """a hardware part, as in the slides: teal (a unit), dark (the main part), slot (white), ghost (dashed); orange when on"""
    c = ON if on else DARK if kind == "dark" else SLOT if kind == "slot" else OFF if kind == "ghost" else PART
    return box(x, y, w, h, c, title, sub, size, subsize, sw=2.6 if on else 1.6, dash=kind == "ghost" and not on, sub2=sub2, mono=mono)


def frame(x, y, w, h, title, c=NAVY, fill="#ffffff", size=14, bar=26):
    """a chip or a panel: a frame with a colored title bar"""
    b = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{c}" stroke-width="2"/>'
    b += f'<path d="M{x},{y + 9} a9,9 0 0 1 9,-9 h{w - 18} a9,9 0 0 1 9,9 v{bar - 9} h{-w} z" fill="{c}"/>'
    return b + _t(x + 10, y + bar - 8, title, size, 700, "#ffffff", "start")


def lbl(x, y, s, size=13, c=MUTED, a="middle", bg=True, it=True, w=400, mono=False):
    """a label on free space, on a white band so that lines never cross it"""
    ww = tw(s, size, mono) + 8
    x0 = x - ww / 2 if a == "middle" else x - 4 if a == "start" else x - ww + 4
    band = f'<rect x="{x0:.1f}" y="{y - size}" width="{ww:.1f}" height="{size + 6}" fill="#fff"/>' if bg else ""
    return band + _t(x, y, s, size, w, c, a, it=it, mono=mono)


def pill(x, y, s, c=HL, size=13, mono=True, bg="#fff"):
    w = tw(s, size, mono) + 14
    return f'<rect x="{x - w / 2:.1f}" y="{y - size + 1}" width="{w:.1f}" height="{size + 8}" rx="5" fill="{bg}" stroke="{c}" stroke-width="1.4"/>' + _t(x, y + 3, s, size, 700, c, mono=mono)


def wire(x1, y1, x2, y2, on=False, thick=False):
    """a link between two parts, orange when the step talks about it"""
    return _l(x1, y1, x2, y2, HL if on else "#a3adb1", (5 if thick else 3.5) if on else (4 if thick else 2.6), cap="round")


def bar(x, y, w, v, vmax, h=18, c=NAVY, on=False):
    ww = max(3, w * v / vmax)
    return f'<rect x="{x}" y="{y}" width="{ww:.1f}" height="{h}" rx="3" fill="{HL if on else c}"/>'


def cardsvg(x, y, w, h, title, c, foot=None, size=17):
    """a panel of the slides: a title bar, a white body, an optional footer"""
    b = frame(x, y, w, h, title, c, size=size, bar=32)
    if foot:
        b += f'<path d="M{x},{y + h - 30} h{w} v21 a9,9 0 0 1 -9,9 h{-w + 18} a9,9 0 0 1 -9,-9 z" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-width="1"/>'
        b += _t(x + w / 2, y + h - 10, foot, 13.5, 700, c)
    return b


# ---------------------------------------------------------------- terminals, tables, the scene widget
def term_out(lines, marks=None, caption=None, cls=""):
    """a static terminal, like sh(), with parts of the output marked: marks {line: [substring, ...]}"""
    marks = marks or {}
    out = []
    for i, l in enumerate(lines.strip("\n").split("\n"), 1):
        if l.startswith("$ "):
            cmd, _, com = l[2:].partition("  #")
            c = color_cmd(cmd)
            for sub_ in marks.get(i, []):
                if E(sub_) in c:
                    c = c.replace(E(sub_), f'<mark class="nm">{E(sub_)}</mark>', 1)
                else:
                    c = re.sub(r"(<span class=\"\w+\">)?" + re.escape(E(sub_)), lambda m_: (m_.group(1) or "") + f'<mark class="nm">{E(sub_)}</mark>', c, 1)
            out.append(f'<span class="p">$</span> <span class="c">{c}</span>' + (f'<span class="k">  #{E(com)}</span>' if com else ""))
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


def scene(title, sub, scs, layout="side", cap=None, cls=""):
    """scs: [(label, [(explanation md, picture html, state html or None), ...]), ...]"""
    labels = "|".join(l for l, _ in scs)
    tpl = []
    for i, (_, steps_) in enumerate(scs):
        for x, pic, st in steps_:
            body = f'<div class="sc-pic">{pic}</div>' + (f'<div class="sc-st">{st}</div>' if st else "")
            tpl.append(f'<template data-s="{i}" data-x="{E(md(x))}" data-c="{"two" if st else "one"}">{body}</template>')
    a = f' data-title="{E(title.replace("`", ""))}" data-sub="{E(md(sub))}" data-labels="{E(labels)}" data-layout="{layout}"'
    if cls:
        a += f' data-cls="{cls}"'
    if cap:
        a += f' style="--cap:{cap}px"'
    return f'<div data-w="scene"{a}>' + "".join(tpl) + "</div>"


def w(name, **attrs):
    a = "".join(f' data-{k}="{E(str(v))}"' for k, v in attrs.items())
    return f'<div data-w="{name}"{a}></div>'


_PICS_DONE = set()


def term(missions, title, sub=None, cmds=(), variant="vm"):
    """the demo terminal of the lecture: the lab VM (ARM) or a Panther Lake laptop, with the side panel of the hardware"""
    a = f' data-profile="11" data-side="hw" data-variant="{variant}" data-title="{E(title)}"' + (f' data-missions="{missions}"' if missions else "")
    dflt = ("The lab VM, simulated: an ARM machine with 4 CPUs. The inspection commands and the files of `/proc` and `/sys` work; the panel shows which part you looked at. `reset` starts again."
            if variant == "vm" else "A Panther Lake laptop (Intel Core Ultra), simulated: `lspci`, `lsusb`, `lscpu` and `lshw` print what the slides show. `reset` starts again.")
    a += f' data-sub="{E(md(sub or dflt))}"'
    if cmds:
        a += f' data-cmds="{E("|".join(cmds))}"'
    pic = ""
    if variant not in _PICS_DONE:
        _PICS_DONE.add(variant)
        pic = f'<template class="hw-pic-{variant}">{vm_svg() if variant == "vm" else lap_svg()}</template>'
    return pic + f'<div data-w="shell"{a}></div>'


def cheat(rows):
    return table(["Command", "Shows"], rows, "k")


def cards(items, cls=""):
    """small HTML cards: [(title, body md)]"""
    return f'<div class="hc {cls}">' + "".join(f'<div class="hc-c"><h4>{md(t)}</h4><p>{md(b)}</p></div>' for t, b in items) + "</div>"


# ================================================================ linked examples: an output and the hardware it describes
# A part of a picture is a <g class="hx-p" data-p="KEY GROUP ..." data-x="what it is">: the first token is its key, the
# others are groups (cpu, pcie, disk ...). An item of an output (a line, or a piece of one) lights the parts whose
# tokens meet its ids; a click on a part lights the items whose ids hold its key. Used by the `hx` widget and by the
# side panel of the demo terminal.
def hp(ids, body, x=None):
    xa = f' data-x="{E(md(x))}"' if x else ""
    return f'<g class="hx-p" data-p="{ids}"{xa}>{body}</g>'


def hbox(ids, x, y, w, h, title, sub=None, kind="unit", size=14, subsize=12.5, info=None, mono=False):
    return hp(ids, part(x, y, w, h, title, sub, kind=kind, size=size, subsize=subsize, mono=mono), info)


def _out_html(out, items):
    """the lines of an output, with the linked items wrapped: items [(line no or regex, substring or None, ids, x)]"""
    lines = out.strip("\n").split("\n")
    html_ = []
    for n, l in enumerate(lines, 1):
        mine = [it for it in items if (it[0] == n if isinstance(it[0], int) else re.search(it[0], l))]
        cmd = l.startswith("$ ")
        if cmd:
            body = f'<span class="p">$</span> <span class="c">{color_cmd(l[2:])}</span>'
        else:
            body = E(l)
        whole = [it for it in mine if it[1] is None]
        if whole:
            it = whole[0]
            body = f'<span class="hx-k hx-w" data-on="{it[2]}" data-x="{E(md(it[3]))}">{body}</span>'
        elif mine and not cmd:
            out_, pos = "", 0
            for it in mine:
                k = l.find(it[1], pos)
                if k < 0:
                    continue
                out_ += E(l[pos:k]) + f'<span class="hx-k" data-on="{it[2]}" data-x="{E(md(it[3]))}">{E(it[1])}</span>'
                pos = k + len(it[1])
            body = out_ + E(l[pos:])
        html_.append(f'<span class="hx-ln{" o" if not cmd else ""}" title="{E(l)}">{body}</span>')
    return "".join(html_)


def hx(title, sub, out, pic, items, tour, layout="side", cap=None):
    """an output linked to a picture of the hardware; tour: [(explanation md, ids)]"""
    import json
    t = json.dumps([{"x": md(x), "on": ids.split()} for x, ids in tour])
    a = f' data-title="{E(title.replace("`", ""))}" data-sub="{E(md(sub))}" data-layout="{layout}" data-tour="{E(t)}"'
    if cap:
        a += f' style="--cap:{cap}px"'
    o = f'<template class="hx-out">{_out_html(out, items)}</template>' if out else ""
    return f'<div data-w="hx"{a}><template class="hx-pic">{pic}</template>{o}</div>'


def explore(title, sub, pic, tour, cap=None):
    """a picture alone: click a part, or follow the tour"""
    return hx(title, sub, None, pic, [], tour, "pic", cap)


# ---------------------------------------------------------------- the two machines of the demo terminal
VM_ROWS = [("00.0", "host bridge", "hb pcie", None, "The **host bridge**: the root of the PCIe tree, inside the (virtual) CPU."),
           ("01.0", "🌐 network · enp0s1", "net pcie", None, "A **virtio network card**: `enp0s1` (*en* = Ethernet, *p0s1* = PCI bus 0, slot 1)."),
           ("05.0", "💾 vda (virtio)", "vda disk pcie", [("vda1", "vda1 disk", "25M, read only")], "A small **virtual disk**, `vda` (26M, read only), with one partition."),
           ("06.0", "💾 nvme0n1", "nvme0 disk pcie", [("p1 /", "p1 disk", "nvme0n1p1: 9.9G, the root file system /"), ("p15 efi", "p15 disk fw", "nvme0n1p15: 99M, the EFI partition (/boot/efi)")],
            "The **system disk**: an NVMe SSD (virtual), 10G: controller `nvme0`, namespace 1 → `nvme0n1`."),
           ("07.0", "💾 nvme1n1", "nvme1 disk pcie", [("/sessions", "nvme1p disk", "nvme1n1 has no partitions: the whole disk is mounted on /sessions")], "A second **NVMe** disk, 10G, mounted on `/sessions`."),
           ("08.0", "🎲 random numbers", "rng pcie", None, "A **hardware random number generator** (`virtio_rng`): keys and passwords need good random numbers."),
           ("0a.0", "🎮 GPU · card0 → 🖥️", "gpu pcie", None, "The **GPU** (`virtio_gpu`): `card0` draws the screen, `renderD128` computes."),
           ("0b.0", "🔌 USB · 2 root hubs", "usb pcie", None, "The **USB controller** (xHCI): a USB 2.0 and a USB 3 root hub, nothing plugged in.")]


def vm_svg():
    b = frame(4, 4, 200, 132, "⚙️ CPU · aarch64", size=13.5)
    for i in range(4):
        x = 14 + i * 46
        b += hp(f"core{i} cpu", _r(x, 38, 42, 34, PART, 5, 1.6) + _t(x + 21, 60, f"CPU {i}", 12.5, 700, NAVY), f"**CPU {i}** = core {i}: a full ARM core, 1 thread.")
        b += hp(f"l1_{i} cpu cache", _r(x, 78, 42, 18, SLOT, 3, 1.2) + _t(x + 21, 92, f"L1 {i}", 12, 400, INK), f"**L1 {i}**: the cache of core {i} only (data + instructions).")
    b += hp("l2 cpu cache", _r(14, 102, 180, 24, SLOT, 4, 1.4) + _t(104, 119, "L2 0: shared by the 4", 12.5, 700, INK), "**L2 0**: one cache shared by the 4 cores.")
    b += hbox("ram", 4, 146, 200, 40, "🧮 RAM 3.8 GiB", size=14, info="**RAM**: 3.8 GiB that Linux can use (`free`, `/proc/meminfo`).")
    b += hbox("fw", 4, 196, 96, 40, "📜 UEFI", size=13.5, info="The **firmware** (UEFI): it started the bootloader from the EFI partition.")
    b += hbox("tpm", 108, 196, 96, 40, "🔒 TPM", size=13.5, info="A **TPM** (`tpm0`): a safe for keys that measures the boot.")
    b += _l(222, 16, 222, 292, "#7d8d93", 3) + _t(232, 14, "PCIe bus 00", 12.5, 700, MUTED, "start")
    for i, (adr, name, ids, pills, info) in enumerate(VM_ROWS):
        y = 24 + i * 34
        g = _l(222, y + 14, 236, y + 14, "#7d8d93", 2) + _r(236, y, 300, 28, PART, 5, 1.4) + _t(244, y + 19, adr, 12.5, 700, MUTED, "start", mono=True)
        g += _t(286, y + 19, name, 13, 700, NAVY, "start")
        inner = ""
        if pills:
            x = 532
            for lab, pid, pinfo in reversed(pills):
                ww = tw(lab, 12, True) + 12
                x -= ww + 4
                inner += hp(pid, _r(x, y + 4, ww, 20, SLOT, 3, 1.2) + _t(x + ww / 2, y + 18, lab, 12, 700, INK, mono=True), pinfo)
        b += hp(ids, g, info) + inner
    return svgfig(540, 296, b, "the lab VM: its CPU, its memory and the devices on its PCIe bus")


LAP_SOC = [  # (row, col, ids, title, info)
    (0, 0, "hb pcie", "00.0 host bridge", "The **host bridge** (`00:00.0`): the root of the PCIe tree, the old northbridge."),
    (0, 1, "gpu pcie", "02.0 🎮 Arc B390", "The **integrated GPU** (driver `xe`), in the same chip as the CPU: no VRAM, it uses the RAM."),
    (0, 2, "npu pcie", "0b.0 🤖 NPU", "The **NPU** (driver `intel_vpu`): runs AI models with little power; `/dev/accel/accel0`."),
    (1, 0, "usbc usb pcie", "0d.0 🔌 xHCI Type-C", "A **USB controller** (xHCI) for the USB-C sockets: buses 1 and 2."),
    (1, 1, "usbs usb pcie", "14.0 🔌 xHCI", "The other **USB controller**: buses 3 and 4; the webcam, the fingerprint reader and the HDMI card hang on bus 3."),
    (1, 2, "tb pcie", "0d.2 🚇 Thunderbolt", "The **Thunderbolt** controller: it tunnels PCIe and DisplayPort through the USB-C cables."),
    (2, 0, "net pcie", "14.3 📶 Wi-Fi", "The **Wi-Fi** (CNVi, driver `iwlwifi`): `wlp0s20f3`."),
    (2, 1, "bt pcie", "14.7 🎧 Bluetooth", "**Bluetooth**, on PCIe too."),
    (2, 2, "audio pcie", "1f.3 🔊 audio", "The **sound** controller (HD Audio)."),
    (3, 0, "i2c small pcie", "15.0 I²C", "An **I²C** controller: the touchpad, the sensors."),
    (3, 1, "smbus small pcie", "1f.4 SMBus", "**SMBus** (a kind of I²C): the RAM modules, the sensors."),
    (3, 2, "spi small fw pcie", "1f.5 SPI flash", "The **SPI** controller: the firmware (UEFI) chip is on it."),
    (4, 2, "rp6 pcie", "06.0 root port", "A **root port**: a PCIe link out of the chip; behind it, bus `01`: the SSD."),
    (4, 1, "rp7 tb pcie", "07.0-3 root ports", "4 **root ports** for the USB-C sockets (buses `02` - `a9`): empty until you plug in a PCIe device."),
]


def lap_svg():
    b = _r(4, 4, 400, 348, PKG, 10, 1.6) + _t(14, 22, "⚙️ Core Ultra X9 388H: one package", 13, 700, "#555", "start")
    for ids, x, w_, n, lab, info in (("p cpu", 14, 116, 4, "4 P-cores", "**P-cores** (CPU 0 - 3): the fastest, up to 5.1 GHz, own L2 each."),
                                     ("e cpu", 136, 150, 8, "8 E-cores", "**E-cores** (CPU 4 - 11): 4.0 GHz, two groups of 4, one L2 per group."),
                                     ("lp cpu", 292, 104, 4, "4 LP E-cores", "**LP E-cores** (CPU 12 - 15): a low-power island, no L3.")):
        g = _r(x, 32, w_, 48, PART, 6, 1.6) + _t(x + w_ / 2, 50, lab, 12.5, 700, NAVY)
        s = (w_ - 16) / n
        for k in range(n):
            g += f'<rect x="{x + 8 + k * s:.1f}" y="58" width="{s - 4:.1f}" height="14" rx="2" fill="{NAVY}"/>'
        b += hp(ids, g, info)
    b += hp("l3 cpu cache", _r(14, 86, 272, 20, SLOT, 4, 1.2) + _t(150, 101, "L3: shared by P and E", 12, 700, INK), "The **L3** cache, shared by the P- and the E-cores.")
    for r, c, ids, t, info in LAP_SOC:
        x, y = 14 + c * 130, 114 + r * 46
        b += hp(ids, _r(x, y, 124, 38, PART, 6, 1.4) + _t(x + 62, y + 24, t, 12.5, 700, NAVY), info)
    for x1, y1, x2, y2 in ((404, 28, 420, 28), (404, 78, 420, 78), (404, 156, 420, 156), (404, 252, 420, 252), (398, 318, 420, 318)):
        b += _l(x1, y1, x2, y2, "#7d8d93", 2.5)
    b += hbox("ram", 420, 8, 176, 40, "🧮 RAM 64 GB", "LPDDR5, 8533 MT/s", size=13.5, subsize=12, kind="slot", info="**RAM**: 64 GiB of LPDDR5, soldered; the iGPU uses it too.")
    b += hbox("usbc tb", 420, 58, 176, 40, "🔌 4 × USB-C", "USB4 / Thunderbolt", size=13.5, subsize=12, kind="slot", info="The **USB-C sockets**: USB, DisplayPort and PCIe, tunneled in USB4.")
    for i, (ids, t, info) in enumerate((("cam usb", "📷 webcam · 480M", "The **webcam**: on USB bus 3, port 6, driver `uvcvideo`, 480 Mb/s."),
                                        ("fp usb", "👆 fingerprint · 12M", "The **fingerprint reader** (Goodix): on USB bus 3, port 7, no driver."),
                                        ("hdmi usb", "🖥️ HDMI card · 12M", "The **HDMI expansion card**: DisplayPort over USB-C; on USB it only shows a *Billboard* and a HID interface."))):
        b += hbox(ids, 420, 112 + i * 40, 176, 34, t, size=12.5, kind="slot", info=info)
    b += hbox("fw spi", 420, 236, 86, 34, "📜 UEFI", size=12.5, kind="slot", info="The **firmware** chip, on SPI.")
    b += hbox("tpm", 510, 236, 86, 34, "🔒 TPM", size=12.5, kind="slot", info="The **TPM**.")
    g = _r(420, 280, 176, 72, SLOT, 6, 1.6) + _t(508, 298, "💾 NVMe SSD 2 TB", 13, 700, INK)
    b += hp("ssd disk", g, "The **SSD**: WD_BLACK SN7100, M.2 2280, NVMe over PCIe 4.0 x4; behind the root port `06.0`, on bus `01`.")
    for i, (lab, pid, info) in enumerate((("p1", "p1 disk", "nvme0n1p1: 599M, the EFI partition (/boot/efi)"), ("p2", "p2 disk", "nvme0n1p2: /boot"), ("p3 /", "p3 disk", "nvme0n1p3: 1.8T, the root file system /"))):
        b += hp(pid, _r(428 + i * 56, 308, 50, 34, PART, 4, 1.2) + _t(453 + i * 56, 330, lab, 12.5, 700, NAVY, mono=True), info)
    return svgfig(600, 356, b, "a Panther Lake laptop: the SoC package and what hangs on it")


# ---------------------------------------------------------------- the pictures of the examples
def arch_pic():
    b = hbox("cpu", 4, 64, 150, 76, "⚙️ this CPU", "ARM: aarch64", kind="dark", size=15, info="**This CPU** speaks ARM (`aarch64`): only ARM machine code runs on it.")
    b += hbox("kern", 182, 64, 130, 76, "🐧 the kernel", "reads the header", size=14, info="Before it runs a program, the **kernel** reads its ELF header: the wrong ISA → *Exec format error*.")
    b += _a([(180, 102), (158, 102)], "grey", 1.8)
    for i, (k, f, isa, ok) in enumerate((("x86", "ruff-x86", "x86-64", False), ("arm", "ruff-arm", "ARM aarch64", True), ("riscv", "ruff-riscv", "RISC-V", False))):
        y = 10 + i * 64
        c = OKF if ok else BADF
        b += hp(k, _r(352, y, 180, 52, ("#ffffff", c[1]), 6, 1.8) + _t(362, y + 22, "📄 " + f, 13.5, 700, INK, "start", mono=True) + _t(362, y + 42, isa + " code", 12.5, 400, MUTED, "start"),
                f"`{f}`: {isa} machine code; " + ("the same ISA as this CPU: ✅ it runs." if ok else "❌ *Exec format error* on this ARM machine."))
        b += _a([(350, y + 26), (314, 102)], "green" if ok else "red", 1.6)
    return svgfig(536, 200, b, "a program and the CPU it was compiled for")


def lscpu_pic():
    b = frame(4, 4, 452, 152, "⚙️ the CPU of the lab VM", size=13.5)
    for i in range(4):
        x = 16 + i * 110
        b += hp(f"core{i} cpu", _r(x, 38, 100, 40, PART, 5, 1.6) + _t(x + 50, 63, f"CPU {i} = core {i}", 13, 700, NAVY), f"**CPU {i}** runs on **core {i}**: one thread per core.")
        b += hp(f"l1_{i} cache", _r(x, 84, 100, 24, SLOT, 4, 1.2) + _t(x + 50, 101, f"L1d {i} · L1i {i}", 12.5, 400, INK), f"The **L1** caches of core {i} (data `{i}` and instructions `{i}`): its own.")
    b += hp("l2 cache", _r(16, 116, 430, 30, SLOT, 5, 1.6) + _t(231, 136, "L2 0: shared by all 4 cores", 13.5, 700, INK), "One **L2** (`0`): the same number on every line = shared.")
    return svgfig(460, 160, b, "4 cores, an L1 each, one shared L2")


def hychip_pic():
    b = ""
    for ids, y, lab, n, w_, info in (("p cpu", 4, "🏎️ 4 P-cores · 5.1 GHz", 4, 40, "**P-cores**, CPU 0 - 3: the fastest; their own L2 each (`0` - `3`)."),
                                     ("e cpu", 92, "🌱 8 E-cores · 4.0 GHz", 8, 26, "**E-cores**, CPU 4 - 11: two groups of 4; one L2 per group (`4`, `5`).")):
        g = _t(4, y + 14, lab, 13.5, 700, NAVY, "start")
        for k in range(n):
            x = 4 + k * (w_ + 6) + (12 if ids.startswith("e") and k >= 4 else 0)
            g += f'<rect x="{x}" y="{y + 22}" width="{w_}" height="{w_ if w_ < 40 else 34}" rx="3" fill="{NAVY}"/>'
        b += hp(ids, g, info)
    for k in range(4):
        b += hp(f"l2p cache", _r(4 + k * 46, 64, 40, 12, SLOT, 2, 1.2), "**L2** of each P-core: its own.")
    for g_ in range(2):
        b += hp("l2e cache", _r(4 + g_ * 140, 148, 122, 12, SLOT, 2, 1.2), "**L2** of a group of 4 E-cores.")
    b += hp("l3 cache", _r(4, 172, 326, 24, ("#e4e8ea", "#b5bfc3"), 4, 1) + _t(167, 189, "L3: shared by the P- and the E-cores", 12.5, 700, INK), "The **L3** (`0`): shared by the P- and the E-cores, not by the LP E-cores.")
    g = _r(30, 210, 274, 96, ("#ffffff", "#8c9a9f"), 8, 1.6, True) + _t(167, 232, "🔋 4 LP E-cores · 3.7 GHz", 13.5, 700, NAVY)
    for k in range(4):
        g += f'<rect x="{64 + k * 54}" y="244" width="32" height="26" rx="3" fill="{NAVY}"/>'
    g += _r(64, 276, 194, 9, SLOT, 2, 1.2) + _t(167, 300, "low-power island: no L3", 12.5, 400, MUTED)
    b += hp("lp cpu", g, "**LP E-cores**, CPU 12 - 15: one L2 (`8`), **no L3**: they run the background work while the big cores sleep.")
    b += hp("mhz cpu", _r(200, 6, 130, 58, ("#fff8ef", "#d79b00"), 6, 1.4) + _t(265, 28, "now: 0.6 - 1.3", 12.5, 700, "#8a5a00") + _t(265, 46, "GHz, they slow", 12.5, 400, "#8a5a00") + _t(265, 60, "down when idle", 12, 400, "#8a5a00"),
            "`MHZ`: the speed **right now**; the cores slow down when there is little to do.")
    return svgfig(334, 310, b, "the cores and caches of a Panther Lake laptop")


def gpu_pic():
    b = hbox("pci pcie", 4, 8, 236, 52, "🎮 PCIe 00:0a.0", "Display controller", size=14, info="It **is there**: a PCI device of class *Display controller* (or *VGA*, *3D*).")
    b += _a([(122, 62), (122, 84)], "grey") + hbox("drv", 4, 86, 236, 52, "🧩 driver: virtio_gpu", "+ virtio_dma_buf", size=14, info="Its **driver**: the kernel module `virtio_gpu` (it uses `virtio_dma_buf`).")
    b += _a([(122, 140), (122, 162)], "grey")
    b += hbox("card", 4, 164, 114, 56, "card0", "draws the screen", size=14, subsize=12, mono=True, info="`card0` (`/dev/dri/card0`): the screen, the *display* part of the GPU.")
    b += hbox("render", 126, 164, 114, 56, "renderD128", "renders, computes", size=13.5, subsize=12, mono=True, info="`renderD128` (`/dev/dri/renderD128`): drawing and computing, for programs (Mesa, Vulkan).")
    b += _a([(61, 222), (61, 238), (300, 238), (300, 222)], "grey") + hbox("conn", 284, 164, 236, 56, "card0-Virtual-1", "a connector: connected", size=13.5, subsize=12, mono=True, info="A **connector** of `card0`; its `status` file says `connected`: a screen is plugged in.")
    b += _a([(402, 162), (402, 120)], "grey") + hbox("screen", 312, 58, 180, 60, "🖥️ a screen", kind="slot", size=15, info="The screen of the VM.")
    b += hbox("sys", 284, 8, 236, 40, "/sys/class/drm", size=13.5, mono=True, kind="slot", info="Where the driver shows its devices: `/sys/class/drm` (and `/dev/dri`).")
    return svgfig(524, 244, b, "the GPU of the lab VM: the device, its driver, its devices and its connector")


def other_pic():
    b = hbox("npu", 4, 6, 250, 60, "🤖 NPU: none", "no accel0 here", kind="ghost", size=14.5, info="`/sys/class/accel` is **empty**: no NPU (or no driver). A laptop with an NPU shows `accel0`.")
    b += hbox("rng", 266, 6, 250, 60, "🎲 virtio_rng.0", "hardware random numbers", size=14, mono=True, info="The **hardware random number generator** the kernel uses (`/dev/hwrng`).")
    b += hbox("tpm", 4, 78, 250, 60, "🔒 tpm0", "→ /dev/tpm0", size=14.5, mono=True, info="A **TPM**: keys, measured boot.")
    g = frame(266, 78, 250, 94, "⚙️ CPU instructions", size=13)
    for i, (k, t) in enumerate((("aes", "aes"), ("sha2", "sha2"), ("sha512", "sha512"))):
        g += hp(k + " cpu", _r(276 + i * 78, 114, 70, 30, ON, 4, 1.6) + _t(311 + i * 78, 134, t, 13.5, 700, HL, mono=True), f"`{t}`: the CPU can " + ("encrypt (AES)" if k == "aes" else "hash (" + t.upper() + ")") + " itself: no driver needed.")
    b += g + _t(266, 190, "flags read from /proc/cpuinfo", 12.5, 400, MUTED, "start", it=True)
    return svgfig(520, 196, b, "other coprocessors of the lab VM")


def disks_pic():
    b = ""
    rows = (("vda", "📦 vda · 26M · virtio", "ROTA 1: a virtual disk may say anything", [("vda1", "vda1 25M (ro)", "vda1: the partition of vda; RO 1 = read only")]),
            ("nvme0", "💾 nvme0n1 · 10G · nvme", "ROTA 0: flash", [("p1", "p1 9.9G → /", "nvme0n1p1, mounted on /"), ("p15", "p15 99M → /boot/efi", "nvme0n1p15, the EFI partition")]),
            ("nvme1", "💾 nvme1n1 · 10G · nvme", "ROTA 0: flash", [("nvme1p", "whole disk → /sessions", "no partitions: the whole disk is mounted")]))
    for i, (k, t, rota, parts_) in enumerate(rows):
        y = 6 + i * 72
        b += hp(k + " disk", _r(4, y, 532, 62, ("#f7f9fa", "#9aa9ae"), 7, 1.6) + _t(16, y + 22, t, 14, 700, INK, "start"), {"vda": "`vda`: a small virtual disk (virtio), read only.", "nvme0": "`nvme0n1`: NVMe controller 0, namespace 1: the system disk.", "nvme1": "`nvme1n1`: a second NVMe disk."}[k])
        b += hp("rota", _t(16, y + 46, rota, 12.5, 400, MUTED, "start"), "`ROTA`: 1 = a rotating disk (HDD), 0 = flash; `TRAN`: the interface (nvme, sata, usb).")
        x = 268
        for pid, lab, info in parts_:
            ww = tw(lab, 12.5, True) + 16
            b += hp(pid, _r(x, y + 14, ww, 34, PART, 5, 1.4) + _t(x + ww / 2, y + 36, lab, 12.5, 700, NAVY, mono=True), info)
            x += ww + 8
    return svgfig(540, 222, b, "the disks of the lab VM and their partitions")


def usb_pic():
    b = ""
    for ids, x, t, info in (("c0d pcie", 4, "PCIe 0d.0: xHCI (Type-C)", "The **USB controller** of the USB-C sockets: buses 1 and 2."), ("c14 pcie", 304, "PCIe 14.0: xHCI", "The other **USB controller**: buses 3 and 4.")):
        b += hbox(ids, x, 4, 292, 36, t, size=13.5, info=info)
    for ids, x, t, s, info in (("b1 hub", 4, "bus 1: 2.0 root hub", "1 port · 480M", "Bus 001: the **USB 2.0 root hub** of the first controller, 480 Mb/s."),
                               ("b2 hub", 152, "bus 2: 3.x root hub", "4 ports · 20000M/x2", "Bus 002: the **USB 3 root hub**: `20000M/x2` = 2 lanes of 10 Gb/s."),
                               ("b3 hub", 304, "bus 3: 2.0 root hub", "10 ports · 480M", "Bus 003: a **USB 2.0 root hub** with 10 ports: the devices inside the laptop."),
                               ("b4 hub", 452, "bus 4: 3.x root hub", "2 ports · 20000M/x2", "Bus 004: a **USB 3 root hub**, 2 lanes of 10 Gb/s.")):
        b += _l(x + 72, 40, x + 72, 58, "#7d8d93", 2) + hbox(ids, x, 58, 144, 50, t, s, size=12.5, subsize=12, kind="slot", info=info)
    for i, (ids, t, s, info) in enumerate((("hdmi", "🖥️ port 2: HDMI card", "Billboard + HID · 12M", "Port 2: the **HDMI card**: a *Billboard* (DisplayPort over USB-C) and a HID interface, 12 Mb/s."),
                                           ("cam", "📷 port 6: webcam", "Video × 2 · uvcvideo · 480M", "Port 6: the **webcam**, 3 interfaces (2 × Video with `uvcvideo`), 480 Mb/s."),
                                           ("fp", "👆 port 7: fingerprint", "Vendor Specific · 12M", "Port 7: the **fingerprint reader**: no driver in the kernel, 12 Mb/s."))):
        y = 132 + i * 44
        b += _l(376, 108, 376, y + 18, "#7d8d93", 2) + _l(376, y + 18, 392, y + 18, "#7d8d93", 2)
        b += hbox(ids + " dev", 392, y, 204, 38, t, s, size=12.5, subsize=11.5, kind="slot", info=info)
    b += hp("vendor", _r(4, 132, 352, 126, ("#ffffff", "#c9d6db"), 7, 1.2, True) + _t(16, 154, "ID = maker : product", 13.5, 700, INK, "start") +
            _t(16, 178, "1d6b: the Linux Foundation (the root hubs)", 12.5, 400, MUTED, "start") + _t(16, 200, "32ac: Framework (HDMI card, webcam)", 12.5, 400, MUTED, "start") +
            _t(16, 222, "27c6: Goodix (fingerprint)", 12.5, 400, MUTED, "start") + _t(16, 244, "the root hubs are part of the controllers", 12.5, 400, MUTED, "start", it=True),
            "`ID vendor:product`: two numbers from the USB device; `lsusb` looks the names up in a list.")
    return svgfig(600, 264, b, "the USB of a Panther Lake laptop: 2 controllers, 4 buses, 3 devices")


def ram_pic():
    T_, U_, C_, F_ = 3.8, 192 / 1024, 1.0, 2.6
    W0, x0 = 520, 10
    k = W0 / T_
    b = hp("total", _r(x0 - 4, 28, W0 + 8, 52, ("#ffffff", "#7d8d93"), 6, 1.4) + _t(x0, 20, "total 3.8 GiB: all the RAM the kernel can use", 13, 700, INK, "start"), "**total**: all the RAM the kernel can use.")
    b += hp("used", f'<rect class="keep" x="{x0}" y="34" width="{U_ * k:.1f}" height="40" fill="{HL}"/>' + _t(x0 + 2, 92, "used 192Mi", 12.5, 700, HL, "start"), "**used**: taken by the processes.")
    b += hp("cache", f'<rect class="keep" x="{x0 + U_ * k:.1f}" y="34" width="{C_ * k:.1f}" height="40" fill="#f3c48f"/>' + _t(x0 + U_ * k + C_ * k / 2, 59, "buff/cache 1.0Gi", 12.5, 700, INK), "**buff/cache**: copies of files kept in RAM, to read them faster; the kernel drops them when a program needs the RAM.")
    b += hp("free", f'<rect class="keep" x="{x0 + (U_ + C_) * k:.1f}" y="34" width="{F_ * k:.1f}" height="40" fill="#d5e8d4"/>' + _t(x0 + (U_ + C_ + F_ / 2) * k, 59, "free 2.6Gi", 12.5, 700, OKC), "**free**: not used for anything at all.")
    xa = x0 + (U_ + 0.1) * k
    b += hp("avail", f'<path d="M{xa:.1f},100 v8 H{x0 + W0} v-8" fill="none" stroke="{OKC}" stroke-width="2"/>' + _t((xa + x0 + W0) / 2, 126, "available 3.5Gi = free + the cache it can drop", 12.5, 700, OKC),
            "**available**: what a new program can still get: free + most of the cache. This is the number to watch.")
    b += hp("shared", _r(x0, 138, 150, 28, SLOT, 4, 1.2) + _t(x0 + 75, 157, "shared 4.0Mi", 12.5, 700, INK), "**shared**: memory shared between processes (tmpfs, shared memory), counted in the cache.")
    b += hp("swap", _r(x0 + 170, 138, 350, 28, ("#ffffff", "#9aa5a9"), 4, 1.2, True) + _t(x0 + 345, 157, "💾 swap 0B: none on this VM", 12.5, 700, MUTED), "**swap**: disk space used as slow extra RAM when the RAM runs out; this VM has none.")
    return svgfig(540, 172, b, "the RAM of the lab VM as free -h sees it")


def top_pic():
    b = hbox("bash", 4, 6, 150, 46, "⌨️ bash", "PID 4100", size=14, info="Your shell: it started `yes` in the background (`&`), as job `[1]`.")
    b += _a([(156, 29), (196, 29)], "grey") + hbox("yes", 198, 6, 150, 46, "🔁 yes", "PID 4302, job [1]", size=14, info="`yes` prints `y` forever: it never waits, it always wants a CPU.")
    b += _t(360, 34, "→ /dev/null", 13, 400, MUTED, "start", mono=True)
    b += frame(4, 64, 512, 106, "⚙️ 4 CPUs", size=13)
    for i in range(4):
        x = 16 + i * 124
        busy = i == 0
        g = _r(x, 98, 114, 60, ON if busy else PART, 6, 2 if busy else 1.4) + _t(x + 57, 120, f"CPU {i}", 13, 700, HL if busy else NAVY)
        g += f'<rect class="keep" x="{x + 8}" y="130" width="{98 if busy else 2}" height="16" rx="2" fill="{HL if busy else "#9aa5a9"}"/>' + _t(x + 57, 143, "100% yes" if busy else "idle", 12, 700, "#fff" if busy else MUTED)
        b += hp(f"cpu{i} cpu" + (" yes" if busy else ""), g, f"CPU {i}: " + ("**100%** for `yes`: one whole CPU." if busy else "idle."))
    b += hp("total", _r(4, 180, 512, 26, ("#fff8ef", "#d79b00"), 5, 1.2) + _t(260, 198, "the whole machine: 25% busy (us), 75% idle (id)", 13, 700, "#8a5a00"), "`%Cpu(s)` is the **whole** machine: 1 busy CPU of 4 = 25% `us`, 75% `id`.")
    return svgfig(520, 210, b, "a busy process on one of 4 CPUs")


def dd_pic():
    b = hbox("zero", 4, 20, 130, 50, "/dev/zero", "zeros, forever", size=14, mono=True, info="`/dev/zero`: a device that gives zeros forever: the data to write.")
    b += hbox("cache ram", 196, 20, 150, 50, "🧮 RAM cache", "page cache", size=14, kind="slot", info="The **page cache**: files are kept in RAM; without `direct` the writes and reads stop here, and `dd` measures the RAM.")
    b += hbox("disk", 404, 20, 132, 50, "💾 nvme0n1", "test.img, 1 GiB", size=14, info="The **disk**: `test.img` on the NVMe SSD.")
    b += hbox("null", 404, 132, 132, 50, "/dev/null", "throws it away", size=14, mono=True, info="`/dev/null`: everything written there is thrown away.")
    b += hp("w", _a([(136, 96), (400, 96)], "hl", 2.6) + lbl(268, 88, "write, oflag=direct: 2.1 GB/s", 12.5, HL, w=700, it=False), "**Write** with `oflag=direct`: past the cache, straight to the disk: ~2.1 GB/s.")
    b += hp("r", _a([(470, 72), (470, 128)], "hl", 2.6) + lbl(462, 122, "read, iflag=direct: 2.2 GB/s", 12.5, HL, "end", w=700, it=False), "**Read** with `iflag=direct`: from the disk, past the cache: ~2.2 GB/s.")
    b += hp("mem", _a([(70, 72), (70, 157), (400, 157)], "teal", 2.6) + lbl(236, 150, "no disk: 23.1 GB/s", 12.5, TEAL, w=700, it=False), "From `/dev/zero` to `/dev/null`: no disk at all, only the CPU and the RAM: 10 × faster.")
    return svgfig(540, 190, b, "what dd moves: from /dev/zero to the disk, from the disk to /dev/null")


def vmstat_pic():
    b = hbox("procs", 4, 6, 252, 58, "🧍 procs: r and b", "r: want a CPU · b: wait for the disk", size=14, subsize=12, info="**procs**: `r` = processes that want a CPU now; `b` = blocked, waiting for the disk.")
    b += hbox("mem ram", 268, 6, 252, 58, "🧮 memory (KiB)", "swpd, free, buff, cache", size=14, subsize=12, kind="slot", info="**memory**, in KiB: swap used, free, buffers, cache (like `free`).")
    b += hbox("io disk", 4, 76, 252, 58, "💾 io: bi, bo", "blocks in / out per second", size=14, subsize=12, kind="slot", info="**io**: blocks read (`bi`) and written (`bo`) per second.")
    b += hbox("sys", 268, 76, 252, 58, "⚡ system: in, cs", "interrupts, context switches /s", size=14, subsize=12, kind="slot", info="**system**: interrupts and context switches per second.")
    g = _r(4, 146, 516, 46, PART, 6, 1.4)
    x = 12
    for lab, v, c in (("us 6", 6, NAVY), ("sy 4", 4, "#5a8797"), ("id 79", 79, "#d5e8d4"), ("wa 11", 11, HL)):
        ww = v * 5
        g += f'<rect class="keep" x="{x}" y="164" width="{ww}" height="20" fill="{c}"/>' + (_t(x + ww / 2, 179, lab, 12, 700, "#fff" if c in (NAVY, HL) else INK) if ww > 34 else _t(x + ww / 2, 160, lab, 11.5, 700, c))
        x += ww
    b += hp("cpu", g + _t(452, 162, "cpu %", 12.5, 700, NAVY), "**cpu**, in %: `us` programs, `sy` the kernel, `id` idle, `wa` waiting for I/O (orange), `st` stolen by the host, `gu` guests.")
    return svgfig(524, 196, b, "the four groups of vmstat")


def boot_pic():
    b = hbox("fw", 4, 6, 120, 56, "📜 UEFI", "the firmware", size=14.5, info="The **firmware** (UEFI): it left its data in `/sys/firmware/efi`, so the folder exists.")
    b += _a([(126, 34), (152, 34)], "grey") + hbox("efi p15", 154, 6, 172, 56, "nvme0n1p15", "/EFI/BOOT/BOOTAA64.EFI", size=13.5, subsize=11.5, mono=True, info="The **EFI partition**: the firmware runs the bootloader file from it.")
    b += _a([(328, 34), (354, 34)], "grey") + hbox("kern boot", 356, 6, 164, 56, "🐧 /boot", "vmlinuz-6.8, initrd", size=14, subsize=12, mono=False, info="`/boot`: the **kernel** (`vmlinuz-6.8`) and its first file system (`initrd.img-6.8`).")
    b += hbox("cmd", 4, 80, 516, 44, "/proc/cmdline: BOOT_IMAGE=/vmlinuz-6.8 root=/dev/nvme0n1p1 ro quiet", size=12.5, mono=True, kind="slot", info="The **parameters** the bootloader gave the kernel: which kernel, which partition is `/` (`root=`), read only at first (`ro`), few messages (`quiet`).")
    b += hbox("tk", 4, 140, 250, 50, "kernel: 1.712 s", "drivers, mount /", size=14, subsize=12, info="**kernel**: from its start to running PID 1. A VM reports no firmware or loader time.")
    b += _a([(256, 165), (268, 165)], "grey") + hbox("tu init", 270, 140, 250, 50, "user space: 3.201 s", "systemd starts the services", size=14, subsize=12, info="**user space**: systemd (PID 1) starts the services, up to `graphical.target`.")
    return svgfig(524, 196, b, "how the lab VM booted")


# ================================================================ 01 the computer
COMP = [  # (col, row, step, icon+name, role, example)
    (0, 0, 1, "⚙️ CPU (processor)", "runs the instructions", "4 to 24 cores"),
    (1, 0, 2, "🧮 RAM (memory)", "the running programs", "16 GB, lost at power off"),
    (2, 0, 3, "💾 storage", "the files", "1 TB SSD, kept at power off"),
    (3, 0, 7, "⚡ power + firmware", "energy; starts the PC", "power supply, UEFI"),
    (0, 1, 4, "⌨️ input", "data comes in", "keyboard, mouse, camera"),
    (1, 1, 5, "🖥️ output", "data goes out", "screen, speakers"),
    (2, 1, 5, "🌐 network", "in and out", "Wi-Fi, Ethernet"),
    (3, 1, 4, "🔌 USB devices", "in and out", "stick, printer"),
]


def comp_svg(step):
    W, H = 860, 268
    on6 = step == 6
    b = wire(16, 134, 844, 134, on6, True)
    for c in range(4):
        x = 20 + c * 210 + 95
        b += wire(x, 96, x, 134, on6) + wire(x, 134, x, 172, on6)
    b += pill(212, 139, "links (buses)", HL if on6 else MUTED, 13, False)
    for c, r, s, name, role, ex in COMP:
        x, y = 20 + c * 210, 8 + r * 164
        b += part(x, y, 190, 88, name, role, s == step, size=15.5, subsize=13, sub2=ex)
    return svgfig(W, H, b, "the main parts of a computer around the links that connect them")


def drivers_svg():
    b = box(10, 30, 170, 70, PART, "🐧 the OS", "Linux", 17, 14)
    b += _a([(184, 65), (262, 65)], "grey") + box(266, 30, 230, 70, ON, "driver", "nvme, usbhid, ...", 17, 14, submono=True)
    b += _a([(500, 65), (578, 65)], "grey") + box(582, 30, 230, 70, SLOT, "device", "SSD, keyboard, ...", 17, 14)
    b += _t(411, 132, "everything that is not CPU or RAM is a device: the OS talks to it through its driver", 14.5, 400, MUTED)
    return svgfig(822, 146, b, "the OS talks to every device through its driver")


def _pc_board(x0, y0):
    b = _r(x0, y0, 400, 196, PCB, 8, 1.6) + _t(x0 + 12, y0 + 20, "motherboard", 13, 700, PCB[1], "start")
    tr = "".join(_l(x0 + x1, y0 + y1, x0 + x2, y0 + y2, GOLD, 3) for x1, y1, x2, y2 in ((112, 74, 170, 74), (60, 118, 60, 146), (140, 166, 236, 166), (232, 74, 290, 74)))
    b += hp("pctrace pc", tr, "**Copper traces**: the wires of the board, between the chips; longer and slower than wires inside a chip.")
    b += hp("pccpu pc", part(x0 + 16, y0 + 32, 96, 84, "⚙️ CPU", None, kind="dark", size=16), "The **CPU**, in a socket: you can change it (same socket family).")
    b += hp("pcram pc", "".join(_r(x0 + 172 + i * 20, y0 + 30, 13, 86, SLOT, 2, 1.4) for i in range(3)) + _t(x0 + 202, y0 + 134, "🧮 RAM", 13.5, 700, INK), "**RAM modules** in slots: add more, or bigger ones.")
    b += hp("pcgpu pc", part(x0 + 290, y0 + 32, 96, 84, "🎮 GPU", "card", kind="slot", size=15), "A **graphics card** in a PCIe slot, with its own memory (VRAM).")
    b += hp("pcssd pc", part(x0 + 16, y0 + 146, 124, 40, "💾 SSD", kind="slot", size=14), "An **SSD** in an M.2 slot.")
    b += hp("pcchip pc", part(x0 + 236, y0 + 146, 96, 40, "chipset", size=14), "The **chipset**: more ports (USB, SATA, network), behind one link.")
    return b


def _soc_pkg(x0, y0):
    b = _r(x0, y0, 400, 196, PKG, 8, 1.6) + _t(x0 + 12, y0 + 20, "one package", 13, 700, "#666", "start")
    b += hp("socchip soc", frame(x0 + 14, y0 + 28, 270, 158, "one chip"), "**One chip** (one die): every block inside, joined by microscopic wires.")
    for ids, x, y, w_, h_, t, sz, k, info in (("soccpu soc", 24, 62, 124, 36, "⚙️ CPU", 14, "unit", "The **CPU cores**, often two kinds: fast and frugal."), ("socgpu soc", 152, 62, 124, 36, "🎮 GPU", 14, "unit", "The **GPU**, in the same chip: it shares the RAM."),
                                              ("socnpu soc", 24, 104, 80, 36, "🤖 NPU", 13, "unit", "The **NPU**: AI models with little power."), ("socvid soc", 108, 104, 80, 36, "🎬 video", 13, "unit", "The **video engine**: plays and records video with a few watts."),
                                              ("socio soc", 192, 104, 84, 36, "🔌 I/O", 13, "unit", "The **I/O**: USB, PCIe, display: no chipset needed."), ("socmem soc", 24, 146, 252, 30, "memory controller, cache", 12.5, "slot", "The **memory controller** and a cache shared by all the blocks.")):
        b += hp(ids, part(x0 + x, y0 + y, w_, h_, t, kind=k, size=sz), info)
    b += hp("socram soc", part(x0 + 298, y0 + 28, 88, 74, "🧮 RAM", kind="slot", size=14) + part(x0 + 298, y0 + 112, 88, 74, "🧮 RAM", kind="slot", size=14), "The **RAM**, soldered next to the chip, in the same package: one memory for everyone, nothing to upgrade.")
    return b


def pcsoc_svg():
    b = cardsvg(4, 4, 424, 280, "🖥️ PC: separate chips and cards", BROWN, "desktops, servers, gaming laptops", 15.5) + _pc_board(16, 44)
    b += cardsvg(448, 4, 424, 280, "📱 SoC: System on a Chip", NAVY, "phones, Macs, Raspberry Pi, consoles", 15.5) + _soc_pkg(460, 44)
    return svgfig(876, 290, b, "a PC: many chips on a board; an SoC: one chip with almost everything")


def mobo_svg(step):
    S = lambda n: step == n
    b = _r(4, 4, 560, 352, PCB, 8, 3 if S(1) else 1.6)
    if S(1):
        b = _r(4, 4, 560, 352, (PCB[0], HL), 8, 3)
    for x1, y1, x2, y2 in ((232, 100, 252, 100), (160, 176, 160, 204), (160, 236, 160, 248), (268, 220, 400, 232), (340, 262, 400, 262), (444, 288, 444, 296), (488, 236, 508, 236)):
        b += _l(x1, y1, x2, y2, GOLD, 3)
    b += _r(12, 12, 60, 168, ON if S(6) else SLOT, 6, 2.4 if S(6) else 1.4)
    for i, t in enumerate(("🔌", "USB", "LAN", "audio", "video")):
        b += _t(42, 44 + i * 28, t, 13, 700, HL if S(6) else INK)
    b += part(88, 12, 144, 36, "⚡ power for the CPU", on=S(2), size=12.5)
    b += part(88, 56, 144, 120, "⚙️ CPU socket", on=S(2), kind="dark", size=15)
    for i in range(4):
        b += _r(252 + 24 * i, 12, 16, 164, ON if S(3) else SLOT, 2, 2 if S(3) else 1.3)
    b += _t(300, 195, "🧮 RAM slots", 13.5, 700, HL if S(3) else INK)
    b += _r(360, 12, 28, 120, ON if S(6) else SLOT, 4, 2.4 if S(6) else 1.3)
    b += f'<text transform="translate(379,72) rotate(-90)" text-anchor="middle" style="font:700 12.5px system-ui,sans-serif" fill="{HL if S(6) else INK}">power in</text>'
    b += part(88, 204, 180, 32, "💾 M.2 (SSD)", on=S(4), kind="slot", size=13.5)
    b += part(20, 248, 320, 28, "🎮 PCIe x16 (graphics card)", on=S(4), kind="slot", size=13.5)
    b += part(20, 296, 128, 28, "PCIe x1", on=S(4), kind="slot", size=13)
    b += part(400, 192, 88, 88, "chipset", on=S(5), size=14)
    b += part(400, 296, 88, 52, "📜 UEFI", "flash", on=S(5), size=13, subsize=12)
    b += _r(508, 192, 36, 88, ON if S(6) else SLOT, 4, 2.4 if S(6) else 1.3)
    b += f'<text transform="translate(531,236) rotate(-90)" text-anchor="middle" style="font:700 12.5px system-ui,sans-serif" fill="{HL if S(6) else INK}">SATA</text>'
    b += part(500, 296, 56, 52, "front", on=S(6), kind="slot", size=12)
    return svgfig(568, 360, b, "a desktop motherboard seen from above")


MOBO_X = [
    "A **printed circuit board** (PCB): copper wires in layers of fiberglass. Sizes (*form factors*): ATX 30.5 × 24.4 cm, micro-ATX 24.4 × 24.4 cm, mini-ITX 17 × 17 cm.",
    "The **CPU socket** and its power stage. A socket fits one CPU family only, e.g. AMD `AM5`, Intel `LGA 1851`: check before you buy.",
    "**RAM slots** for *DIMM* modules: you can add or replace them; the board decides the type (DDR4 or DDR5) and the maximum.",
    "**PCIe** and **M.2** slots: the graphics card, the SSD. Slots let you add or change parts: this is why a PC can be upgraded.",
    "The **chipset** and the **firmware** chip (UEFI): the firmware starts the computer, then it starts the operating system.",
    "The **connectors**: USB, network, audio, SATA, power. The back ones are soldered on the board, the front ones are wired to the case.",
]


def soc_svg(step):
    S = lambda n: step == n
    b = _r(4, 4, 560, 340, PKG, 10, 1.6) + _t(16, 22, "package", 12.5, 400, "#666", "start")
    b += frame(16, 32, 392, 302, "SoC: one piece of silicon", size=14)
    b += part(28, 72, 180, 62, "🏎️ CPU", "performance cores", on=S(2), size=15)
    b += part(216, 72, 180, 62, "🌱 CPU", "efficiency cores", on=S(2), size=15)
    b += part(28, 144, 180, 58, "🎮 GPU", on=S(3), size=15)
    b += part(216, 144, 86, 58, "🤖 NPU", on=S(3), size=14)
    b += part(310, 144, 86, 58, "🎬 video", on=S(3), size=14)
    b += part(28, 212, 120, 54, "🧮 memory", "controller", on=S(4), size=13.5, subsize=12)
    b += part(156, 212, 120, 54, "🔌 USB, PCIe,", "display", on=S(4), size=13, subsize=12)
    b += part(284, 212, 112, 54, "📷 camera,", "🔊 audio", on=S(3), size=13, subsize=12)
    b += part(28, 276, 368, 46, "shared cache · 🔒 security (keys, encryption)", on=S(4), kind="slot", size=13)
    b += part(424, 40, 128, 136, "🧮 RAM", on=S(4), kind="slot", size=15)
    b += part(424, 188, 128, 136, "🧮 RAM", on=S(4), kind="slot", size=15)
    return svgfig(568, 348, b, "a System on a Chip: every block in one die, the RAM next to it")


SOC_X = [
    "One piece of silicon (*die*) with many blocks. 💻 **Apple M4** (MacBook): one SoC for the whole laptop. The wires between the blocks are microscopic: faster, and much less power than wires on a board.",
    "**CPU cores**, often two kinds: fast cores for work, frugal cores for the background. 💻 M4: 4 performance + 6 efficiency cores (ARM).",
    "**Coprocessors**: special hardware for one kind of job. 💻 M4: a 10-core GPU, a 16-core *Neural Engine* (NPU), a media engine for video.",
    "The **memory controller** and the **I/O**; the RAM sits *on the package*, shared by the CPU, the GPU and the NPU (*unified memory*). 💻 M4: a *Secure Enclave* keeps the keys.",
]


# who gets the RAM: the chip(s) on top, the RAM as pages below; orange pages belong to the GPU
def _pages(x, y, n, gpu, pw=30, gap=6, h=34):
    b = ""
    for i in range(n):
        on = i in gpu
        b += f'<rect x="{x + i * (pw + gap)}" y="{y}" width="{pw}" height="{h}" rx="3" fill="{HL if on else "#fff"}" stroke="{HL if on else "#8c9a9f"}" stroke-width="1.4"/>'
    return b


def _tag(x, y):
    return f'<rect x="{x}" y="{y}" width="78" height="24" rx="4" fill="{HLBG}" stroke="{HL}" stroke-width="1.5"/>' + _t(x + 39, y + 17, "🖼️ image", 13, 700, "#a04a12")


def share_svg(kind):
    W, H = 700, 272
    b = ""
    if kind == "pc":
        b += part(20, 20, 200, 60, "⚙️ CPU", size=16) + part(440, 20, 240, 60, "🎮 GPU", "graphics card", size=16)
        b += wire(120, 80, 120, 130, thick=True) + wire(560, 80, 560, 130, thick=True)
        b += _r(20, 130, 230, 80, SLOT, 8, 1.6) + _t(36, 176, "🧮 RAM", 16, 700, INK, "start") + _tag(156, 158)
        b += _r(440, 130, 240, 80, SLOT, 8, 1.6) + _t(456, 176, "⚡ VRAM", 16, 700, INK, "start") + _tag(586, 158)
        b += _a([(254, 170), (434, 170)], "hl", 3) + lbl(344, 158, "copy", 15, HL, w=700, it=False) + lbl(344, 196, "over PCIe", 13, HL)
        b += _t(350, 250, "two memories: the image is copied to the GPU before it can draw it", 14.5, 400, MUTED)
    elif kind == "soc":
        b += _r(20, 10, 660, 214, PKG, 10, 1.6) + _t(32, 28, "one package", 12.5, 700, "#666", "start")
        b += frame(34, 38, 632, 96, "one chip: the SoC")
        for i, t in enumerate(("⚙️ CPU", "🎮 GPU", "🤖 NPU")):
            b += part(52 + i * 206, 72, 184, 50, t, size=16)
        for i in range(3):
            b += wire(144 + i * 206, 134, 144 + i * 206, 160, True)
        b += part(34, 160, 632, 52, "🧮 one RAM for all", kind="slot", size=16) + _tag(470, 174)
        b += _t(350, 252, "nothing to copy: the CPU, the GPU and the NPU see the same image", 14.5, 400, MUTED)
    else:
        nv = kind == "nvidia"
        b += _r(20, 10, 660, 214, ("#ffffff", "#a0a0a0"), 10, 1.4, True) + _t(32, 28, "one package" if nv else "motherboard", 12.5, 700, "#777", "start")
        if nv:
            b += _r(36, 38, 260, 92, DARK, 8, 1) + _t(46, 56, "CPU chip", 13, 700, "#fff", "start") + box(52, 64, 228, 52, ("#ffffff", "#ffffff"), "⚙️ Arm cores", None, 15)
            b += _r(404, 38, 260, 92, DARK, 8, 1) + _t(414, 56, "GPU chip", 13, 700, "#fff", "start") + box(420, 64, 228, 52, ("#ffffff", "#ffffff"), "🎮 GPU", None, 15)
            b += wire(296, 84, 404, 84, True, True) + lbl(350, 74, "NVLink", 13.5, HL, w=700, it=False)
        else:
            b += _r(36, 38, 628, 92, DARK, 8, 1) + _t(46, 56, "one chip", 13, 700, "#fff", "start")
            b += box(52, 64, 290, 52, ("#ffffff", "#ffffff"), "⚙️ CPU cores", None, 15) + box(358, 64, 290, 52, ("#ffffff", "#ffffff"), "🎮 iGPU", None, 15)
        b += wire(166, 130, 166, 154, thick=True) + wire(534, 130, 534, 154, thick=True) + lbl(350, 147, "memory bus", 12.5, MUTED, it=False)
        if kind == "amd":
            b += _r(36, 156, 420, 56, ("#eeeeee", "#9a9a9a"), 6, 1.2) + _pages(48, 167, 11, {3, 7}, 30, 7)
            b += box(470, 156, 194, 56, ON, "🧮 RAM for the GPU", "fixed size, from the BIOS", 14, 12)
        else:
            b += _r(36, 156, 628, 56, ("#eeeeee", "#9a9a9a"), 6, 1.2)
            gpu = {1, 4, 5, 9, 12} if kind == "intel" else {0, 2, 3, 5, 6, 8, 10, 12, 14}
            b += _pages(48, 167, 16, gpu, 30, 9)
        note = {"intel": "not split: the iGPU takes pages of the RAM sticks when it needs them",
                "nvidia": "128 GB on the package: the CPU and the GPU use the same pages",
                "amd": "split in the BIOS: a fixed part only for the GPU (missing from free), plus pages when needed"}[kind]
        b += _t(350, 250, note, 14.5, 400, MUTED)
    return svgfig(W, H, b, "how the CPU and the GPU share the memory")


SHARE = [
    ("pc", "🖥️ **A PC with a graphics card**: two memories. The GPU has its own, very fast *VRAM*: the data is **copied** over PCIe first."),
    ("soc", "📱 **An SoC**: the CPU, the GPU and the NPU are in one chip and share **one RAM** (*unified memory*). The trade-off: the GPU shares the RAM's speed and size with everyone."),
    ("intel", "💻 **A PC with an integrated GPU** (Intel Graphics / Arc, Panther Lake): no VRAM; the iGPU takes **pages** of the RAM sticks when it needs them."),
    ("nvidia", "🟩 **NVIDIA DGX Spark** (GB10): a CPU chip and a GPU chip in **one package**, joined by NVLink; every page of the 128 GB can be used by both."),
    ("amd", "🟥 **AMD Ryzen**: a part of the RAM is **split** in the BIOS, only for the GPU; the GPU may still borrow pages of the rest. The GPU driver (`xe`, `nvidia`, `amdgpu`) decides which pages the GPU gets."),
]


def bw_svg():
    rows = [("graphics card", 1792, "≈ 1800 GB/s"), ("SoC (Apple M4 Max)", 546, "≈ 550 GB/s"), ("laptop iGPU", 136, "≈ 135 GB/s"), ("desktop iGPU", 90, "≈ 90 GB/s")]
    b = ""
    for i, (n, v, t) in enumerate(rows):
        y = 10 + i * 40
        b += _t(190, y + 19, n, 14.5, 700, INK, "end") + bar(204, y + 4, 420, min(v, 1792), 1792, 20, NAVY, i == 2)
        b += _t(204 + max(3, 420 * v / 1792) + 10, y + 19, t, 14, 700, HL if i == 2 else INK, "start")
    return svgfig(760, 172, b, "how fast the GPU can read its memory")


page = chapter("computer", "The computer", "Its main parts, and two ways to put them together", 14)
page("parts", "The main components", "From a phone to a server", J(
    p("Every computer, from a phone to a server, has the same parts. Go through them one at a time."),
    scene("The parts of a computer", "Each step lights one part.", [("parts", [(x, comp_svg(s), None) for s, x in enumerate([
        "**CPU**: runs the instructions of the programs, 4 to 24 cores in a PC.",
        "**RAM**: holds the programs that run now and their data; lost at power off.",
        "**Storage**: keeps the files when the power is off, e.g. a 1 TB SSD.",
        "**Input**: data comes in, from the keyboard, the mouse, the camera; USB devices go both ways.",
        "**Output**: data goes out, to the screen and the speakers; the network goes both ways.",
        "**The links** (buses): they connect all the parts; every byte travels over one of them.",
        "**Power and firmware**: the power supply, and the firmware (UEFI) that starts the computer.",
    ], 1)] + [("**Devices and drivers**: everything that is not CPU or RAM is a *device*; the OS talks to each one through its **driver**.", drivers_svg(), None)])]),
))
page("ways", "Two ways to build it: PC or SoC", "Many chips, or one chip", J(
    p("Many chips and cards on a board, or one chip with almost everything. More and more laptops are built around an SoC too."),
    explore("PC or SoC: click a part", "Two ways to build a computer.", pcsoc_svg(), [
        ("A **PC**: separate chips and cards on a motherboard, joined by copper traces.", "pccpu pcram pcgpu pcssd pcchip pctrace"),
        ("You can change the parts of a PC: the CPU in its socket, the RAM modules, the graphics card, the SSD.", "pccpu pcram pcgpu pcssd"),
        ("An **SoC**: one chip with the CPU, the GPU, the NPU, the video engine and the I/O.", "socchip soccpu socgpu socnpu socvid socio socmem"),
        ("The RAM sits next to the chip, in the same package: fast and frugal, but you cannot change it.", "socram")]),
    table(["", "🖥️ PC (motherboard)", "📱 SoC"], [
        ("**upgrade**", "✅ change the CPU, RAM, GPU, SSD", "❌ almost nothing, the RAM is soldered"),
        ("**repair**", "✅ replace one part", "❌ replace the whole board"),
        ("**power**", "❌ 100 - 1000 W", "✅ a few W to ~100 W, long battery"),
        ("**memory**", "❌ a graphics card needs its own memory", "✅ one memory shared by everyone"),
        ("**size**", "❌ a box", "✅ a phone, a thin laptop"),
        ("**speed**", "✅ huge power for games and AI", "✅ fast links inside the chip")]),
    note("The line blurs", "Today's x86 CPUs hold the memory controller, PCIe and a GPU; laptop chips (Intel Core Ultra, AMD Ryzen AI) are almost SoCs."),
))
page("board", "The motherboard", "A board that holds and connects the parts of a PC", J(
    scene("A desktop motherboard", "Each step lights one group of parts.", [("board", [(x, mobo_svg(i + 1), None) for i, x in enumerate(MOBO_X)])], cap=380),
))
page("soc", "System on a Chip (SoC)", "Almost the whole computer in one chip", J(
    scene("Inside an SoC", "Each step lights one group of blocks; the example is the Apple M4 of a MacBook.", [("SoC", [(x, soc_svg(i + 1), None) for i, x in enumerate(SOC_X)])], cap=370),
    table(["Where", "SoC", "CPU ISA"], [
        ("📱 **phones, tablets**", "Apple A, Snapdragon, Dimensity, Exynos", "ARM"),
        ("💻 **laptops**", "Apple M (MacBook), Snapdragon X (Windows)", "ARM"),
        ("🍓 **Raspberry Pi 5**", "Broadcom BCM2712: 4 Arm Cortex-A76 cores and a GPU", "ARM"),
        ("🎮 **PlayStation 5, Xbox Series**", "custom AMD chip, GDDR6 shared by CPU and GPU", "**x86-64**"),
        ("🎮 **Nintendo Switch 2**", "one custom NVIDIA chip", "ARM")]),
    p("Most SoCs are ARM, but the PS5 and Xbox SoCs are x86-64. The phone board holds the SoC, the storage, the modem, the power chip and the connectors."),
))
page("memory", "Who gets the RAM?", "Unified memory and integrated GPUs", J(
    p("The CPU and the GPU both need memory. Five machines, five ways to give it to them."),
    scene("Who gets the RAM?", "One machine per step; orange: the memory of the GPU.", [("RAM", [(x, share_svg(k), None) for k, x in SHARE])], cap=300),
    fig(bw_svg(), "How fast can the GPU read its memory? An iGPU waits for data: its RAM is outside the chip, on a narrow bus shared with the CPU."),
    quiz("On an AMD laptop, `free -h` shows 13 GiB of RAM, but the box says 16 GB. Where did the rest go?",
         ["the kernel hides it", "it is split in the BIOS for the integrated GPU: that part is not given to Linux", "a broken RAM module", "the swap"], 1,
         "Some chips split the RAM in the BIOS: a fixed part is only for the iGPU, so it is missing from `free` (and the box counts in GB, Linux in GiB)."),
))


# ================================================================ 02 how it boots
PC_BOOT = [("⚡", "power on", "the CPU wakes up"), ("📜", "firmware", "UEFI or BIOS", "in a flash chip"), ("🥾", "bootloader", "GRUB, on the disk"),
           ("🐧", "kernel", "Linux, in /boot"), ("⚙️", "init", "systemd, PID 1"), ("🔑", "login", "a login screen")]
PC_RAM = [[], [], [("GRUB", GREY)], [("GRUB", GREY), ("kernel", PART), ("initramfs", AMBER)], [("kernel", PART), ("systemd (PID 1)", GREEN)],
          [("kernel", PART), ("systemd", GREEN), ("services", GREEN), ("login", ON)]]
PC_RAMNOTE = ["empty: no operating system yet", "the firmware runs from its flash chip; it tests and sets up the RAM", "the firmware loaded the bootloader",
              "GRUB loaded the kernel and a first small file system", "the kernel runs; it mounted / and started PID 1", "the services and the login screen"]


def chain_svg(stages, on, ram=None, ramnote="", sw=128, gap=22, ramtitle="🧮 what is in the RAM"):
    W = len(stages) * (sw + gap) - gap + 8
    b = ""
    for i, st in enumerate(stages):
        icon, name, where = st[0], st[1], st[2]
        sub2 = st[3] if len(st) > 3 else None
        x = 4 + i * (sw + gap)
        b += part(x, 8, sw, 92, f"{icon} {name}", where, on=i == on, kind="unit" if i == on else "slot", size=15.5, subsize=12.5, sub2=sub2)
        if i < len(stages) - 1:
            b += _a([(x + sw + 2, 54), (x + sw + gap - 2, 54)], "hl" if i == on else "grey", 2)
    H = 112
    if ram is not None:
        b += _t(4, 136, ramtitle, 14, 700, NAVY, "start") + _t(W - 4, 136, ramnote, 13, 400, MUTED, "end")
        b += _r(4, 146, W - 8, 50, ("#f7f9fa", "#9aa9ae"), 6, 1.4)
        x = 12
        if not ram:
            b += _t(W / 2, 177, "(empty)", 14, 400, "#8a9599", it=True)
        for name, c in ram:
            ww = tw(name, 14) + 30
            b += box(x, 154, ww, 34, c, name, None, 14, sw=1.6)
            x += ww + 8
        H = 202
    return svgfig(W, H, b, "a chain of boot stages")


SOC_BOOT = [("🔒", "boot ROM", "inside the SoC,", "cannot change"), ("🪜", "SPL", "small first stage,", "sets up the RAM"), ("🥾", "U-Boot", "the bootloader"), ("🐧", "kernel", "+ the device tree")]
SOC_MEM = [[("boot ROM code", ON)], [("SPL", GREY)], [("U-Boot", GREY)], [("kernel", PART), ("bcm2712.dtb", AMBER)]]
PI_BOOT = [("🔒", "boot ROM", "inside the BCM2712"), ("📟", "EEPROM", "bootloader,", "reads config.txt"), ("🐧", "kernel", "kernel_2712.img", "+ its .dtb")]


def soc_chain(on, pi=False):
    st = PI_BOOT if pi else SOC_BOOT
    sw, gap = (260, 46) if pi else (196, 32)
    if pi:
        ram = [[("boot ROM code", ON), ("(small RAM inside the chip)", GREY)], [("EEPROM bootloader", GREY)], [("kernel_2712.img", PART), ("bcm2712-rpi-5-b.dtb", AMBER)]][on]
        note = ["the boot ROM uses only the small RAM inside the chip", "the EEPROM bootloader starts the RAM and finds the system", "the kernel and its device tree, loaded from the SD card or NVMe"][on]
    else:
        ram = [[("(only the small RAM inside the chip)", GREY)], [("SPL (in the chip's small RAM)", GREY)], [("U-Boot", GREY)], [("kernel", PART), ("device tree (.dtb)", AMBER)]][on]
        note = ["the external RAM is not started yet", "the SPL starts the external RAM", "U-Boot runs from the external RAM", "the kernel gets the list of the hardware"][on]
    return chain_svg(st, on, ram, note, sw, gap, "🧮 the memory")


def bios_svg():
    b = cardsvg(4, 4, 420, 224, "👴 BIOS (1981)", BROWN, "16-bit, a text setup screen", 16)
    b += _r(24, 50, 380, 116, ("#f3f3f3", "#a0a0a0"), 8, 1.4) + _t(38, 76, "💾 the disk", 13.5, 400, "#666", "start")
    b += hp("mbr bios", box(40, 86, 110, 70, PART, "first", "512 bytes", 15, 14), "The **first 512 bytes** of the disk (the *MBR*): raw code at a fixed place; the BIOS copies it into RAM and jumps to it.") + _t(166, 120, "raw code at a fixed place:", 14, 400, MUTED, "start") + _t(166, 142, "no files, no names", 14, 400, MUTED, "start")
    b += cardsvg(444, 4, 420, 224, "🆕 UEFI (PCs since ~2011)", NAVY, "64-bit, graphics, mouse, network boot", 16)
    b += _r(464, 50, 380, 116, ("#f3f3f3", "#a0a0a0"), 8, 1.4) + _t(478, 76, "💾 the disk", 13.5, 400, "#666", "start")
    b += hp("esp uefi", _r(474, 86, 190, 26, ("#f3f3f3", "#f3f3f3"), 4, 1) + _t(482, 104, "📁 EFI", 14, 400, INK, "start", mono=True), "The **EFI partition**: a small FAT partition with a folder per system (`/boot/efi` in Linux).")
    b += _t(506, 128, "📁 fedora", 14, 400, INK, "start", mono=True)
    b += hp("grub uefi", _r(526, 138, 150, 26, PART, 4, 1.6) + _t(534, 157, "📄 grubx64.efi", 14, 700, NAVY, "start", mono=True), "`grubx64.efi`: the bootloader, a **program stored as a file**; UEFI finds it by its name. With Secure Boot it must be signed.")
    b += _t(700, 112, "a program,", 14, 400, MUTED, "start") + _t(700, 134, "stored as a file", 14, 700, MUTED, "start")
    b += _t(214, 186, "runs the first 512 bytes of the disk", 13.5, 700, INK) + _t(654, 186, "understands files: runs a program", 13.5, 700, INK)
    return svgfig(868, 232, b, "what the firmware reads from the disk: BIOS, the first 512 bytes; UEFI, a file")


BOOT_SH = """$ ls /sys/firmware/efi
config_table  efivars  esrt  fw_platform_size  runtime  runtime-map  systab
$ ls /boot
efi  grub  initrd.img-6.8  vmlinuz-6.8
$ cat /proc/cmdline
BOOT_IMAGE=/vmlinuz-6.8 root=/dev/nvme0n1p1 ro quiet
$ systemd-analyze
Startup finished in 1.712s (kernel) + 3.201s (userspace) = 4.913s
graphical.target reached after 3.158s in userspace."""

page = chapter("boot", "How it boots", "From pressing the power button to the login screen", 10)
page("chain", "From power to login", "The boot chain", J(
    p("*Boot* comes from *bootstrap*: a small program that pulls the whole system up. Each stage loads the next one into RAM and starts it."),
    scene("From power to login", "One stage per step; the bar below shows what is in the RAM.", [("PC", [(x, chain_svg(PC_BOOT, i, PC_RAM[i], PC_RAMNOTE[i]), None) for i, x in enumerate([
        "The RAM is empty, there is no operating system yet; the CPU starts at a fixed address, wired to the **firmware** chip.",
        "The **firmware** tests the hardware (*POST*), sets up the RAM, finds a disk it can boot from and starts the **bootloader** on it.",
        "The **bootloader** shows a menu (several kernels, Windows, ...) and loads the **kernel** and a small first file system (*initramfs*) into RAM.",
        "The **kernel** starts the drivers, finds the hardware, mounts the root file system `/` and starts the first process.",
        "**init** (`systemd`, PID 1) starts the services: the network, the logs, the graphical interface.",
        "Finally, a **login** screen or a text prompt: the system is ready."])])], cap=230),
))
page("uefi", "BIOS or UEFI?", "The firmware of a PC, old and new", J(
    explore("What does the firmware read from the disk?", "Click a part.", bios_svg(), [
        ("👴 The **BIOS** runs the first 512 bytes of the disk: raw code at a fixed place.", "mbr"),
        ("🆕 **UEFI** understands files: it reads the EFI partition ...", "esp"), ("... and runs a program stored there: the bootloader, `grubx64.efi`.", "grub")]),
    p("Everybody still says *BIOS*, even when the computer has UEFI. UEFI is a small operating system of its own: it runs before yours."),
    note("Secure Boot", "UEFI runs only bootloaders **signed** with a trusted key: malware cannot replace GRUB. Linux distributions use a small signed loader, *shim*, that then checks GRUB."),
    quiz("`ls /sys/firmware/efi` prints *No such file or directory*. What does it tell you?", ["the disk is broken", "the system booted with the old BIOS (or a BIOS compatibility mode), not UEFI", "Secure Boot is on", "GRUB is missing"], 1,
         "The UEFI firmware leaves its data for the kernel in `/sys/firmware/efi`; with BIOS the folder is missing."),
))
page("soc", "Booting an SoC", "A tiny program in the chip, then U-Boot", J(
    p("Phones, routers and boards have no UEFI: the first code is burned into the chip."),
    scene("Booting an SoC", "Most boards, or the Raspberry Pi 5.", [
        ("most boards", [(x, soc_chain(i), None) for i, x in enumerate([
            "The **boot ROM** is burned into the SoC: it looks for code on the SD card, the eMMC or the SPI flash, using only the small RAM inside the chip.",
            "The **SPL** (*Secondary Program Loader*) is tiny: it starts the external RAM, then loads U-Boot into it.",
            "**U-Boot** is the bootloader of most boards: it loads the kernel from the SD card, the eMMC or the network.",
            "The **kernel** gets a *device tree* (`.dtb`), a file that lists the hardware: many parts of an SoC cannot be asked who they are, like on PCIe or USB."])]),
        ("🍓 Raspberry Pi 5", [(x, soc_chain(i, True), None) for i, x in enumerate([
            "The boot ROM of the BCM2712 reads the next stage from a small **EEPROM** chip on the board (a Pi 4 or 5 first looks for `recovery.bin`, to rewrite the EEPROM).",
            "The **bootloader in the EEPROM** starts the RAM and finds the system (SD card, NVMe, USB, network); no U-Boot by default: it reads `config.txt` and loads the kernel itself. (On a Pi 1 to 3, `bootcode.bin` on the SD card did this.)",
            "The kernel `kernel_2712.img` with `bcm2712-rpi-5-b.dtb`; `dtoverlay=` lines in `config.txt` add the boards you plug on top (*HATs*)."])]),
    ], cap=230),
))
page("practice", "Cheat sheet and practice", "See the boot in Linux", J(
    p("A few commands look back at how this boot went: `/sys/firmware` is what the firmware left for the kernel to read."),
    cheat([("`ls /sys/firmware/efi`", "exists: the system booted with UEFI; missing: BIOS"),
           ("`sudo efibootmgr`", "the boot entries of the UEFI firmware, in order"),
           ("`ls /boot`", "the kernels (`vmlinuz-...`) and their *initramfs* (`initrd.img-...`)"),
           ("`cat /proc/cmdline`", "the parameters the bootloader gave to the kernel"),
           ("`sudo dmesg | less`", "the messages of the kernel, from the first second"),
           ("`systemd-analyze`", "how long each stage took (`systemd-analyze blame`: which service made the boot slow)")]),
    hx("How did the lab VM boot?", "Click a line or a stage.", BOOT_SH, boot_pic(), [
        (2, None, "b2 fw", "The folder **exists**: the system booted with **UEFI** (with BIOS it would be missing); `efivars` are the variables of the firmware (`efibootmgr` reads them)."),
        (4, "efi", "b4 efi", "`efi`: the EFI partition (`nvme0n1p15`) is mounted here; the firmware ran the bootloader from it."),
        (4, "grub", "b4g kern", "`grub`: the menu and the files of the bootloader."),
        (4, "initrd.img-6.8", "b4i kern", "`initrd.img-6.8`: the first small file system, loaded with the kernel."),
        (4, "vmlinuz-6.8", "b4v kern", "`vmlinuz-6.8`: the **kernel**, compressed."),
        (6, "BOOT_IMAGE=/vmlinuz-6.8", "b6k cmd kern", "`BOOT_IMAGE=`: which kernel the bootloader loaded."),
        (6, "root=/dev/nvme0n1p1", "b6r cmd", "`root=`: the partition the kernel mounts as `/`."),
        (6, "ro quiet", "b6q cmd", "`ro`: mount `/` read only at first; `quiet`: few messages."),
        (8, "1.712s (kernel)", "b8k tk", "**1.712 s in the kernel**: drivers, finding the hardware, mounting `/`."),
        (8, "3.201s (userspace)", "b8u tu", "**3.201 s in user space**: systemd starts the services."),
        (9, None, "b9 tu", "The graphical target was reached 3.158 s after the kernel handed over.")],
       [("`/sys/firmware/efi` exists: the **UEFI** firmware started this boot.", "b2 fw"),
        ("`/boot` holds the kernel and its *initramfs*; `/boot/efi` is the EFI partition.", "b4 b4g b4i b4v efi kern"),
        ("`/proc/cmdline`: the parameters the bootloader gave to the kernel.", "b6k b6r b6q cmd"),
        ("`systemd-analyze`: how long each stage took (a VM reports no firmware or loader time).", "b8k b8u b9 tk tu")]),
    term("hw-boot", "The lab VM: how did it boot?", cmds=("ls /sys/firmware/efi",)),
    sol("GRUB's menu", p("GRUB reads its menu from `/boot/grub/grub.cfg`; do not edit it: change `/etc/default/grub` and run `sudo update-grub` (Fedora: `sudo grub2-mkconfig -o /boot/grub2/grub.cfg`).")),
))


# ================================================================ 03 processor architectures
PROGRAM = [("0x1000", "load  r0, x", True), ("0x1004", "add   r0, r0, 1", True), ("0x1008", "store r0, x", True), ("0x100c", "jump  0x1000", True), ("0x2000", "x = 5", False)]


def badge(x, y, n, on):
    return f'<circle cx="{x}" cy="{y}" r="11" fill="{HL if on else "#9aa5a9"}"/>' + _t(x, y + 5, str(n), 13, 700, "#fff")


def reg(x, y, w, name, val, on):
    c = ON if on else PART
    return _r(x, y, w, 58, c, 6, 2.6 if on else 1.6) + _t(x + w / 2, y + 22, "register " + name, 12.5, 400, MUTED) + _t(x + w / 2, y + 46, val, 18, 700, HL if on else NAVY, mono=True)


def cpu_loop_svg(stage):
    pc = 2 if stage == 4 else 1
    rowy = lambda i: 46 + i * 50 + (10 if i == 4 else 0)
    b = frame(40, 4, 262, 322, "🧮 RAM", "#6f7d82")
    for i, (addr, txt, code) in enumerate(PROGRAM):
        cur = i == pc and stage in (1, 4)
        c = ON if cur else ("#ffffff", "#b5bfc3") if code else ("#eeeeee", "#b5bfc3")
        b += _r(52, rowy(i), 238, 40, c, 5, 2.4 if cur else 1.2)
        b += _t(62, rowy(i) + 26, addr, 13, 400, "#8a9599", "start", mono=True)
        b += _t(126, rowy(i) + 26, txt, 14.5, 700 if i == 1 else 400, HL if cur else INK, "start", mono=True)
    y = rowy(pc) + 20
    b += _a([(2, y), (48, y)], "hl", 2.6) + _t(6, y - 9, "pc", 14, 700, HL, "start", mono=True)
    b += frame(326, 4, 550, 322, "⚙️ CPU")
    for n, x, name in ((1, 342, "📥 fetch"), (2, 524, "🔍 decode"), (3, 706, "⚙️ execute")):
        b += _r(x, 44, 154, 48, ON if stage == n else PART, 8, 2.6 if stage == n else 1.6)
        b += badge(x + 22, 68, n, stage == n) + _t(x + 88, 73, name, 15, 700, HL if stage == n else NAVY)
    b += _a([(498, 68), (522, 68)], "grey", 1.8) + _a([(680, 68), (704, 68)], "grey", 1.8)
    c4 = "hl" if stage == 4 else "lgrey"
    b += _a([(783, 92), (783, 112), (419, 112), (419, 94)], c4, 2.4 if stage == 4 else 1.6)
    b += lbl(601, 117, "④ next: pc + 4, repeat", 13.5, HL if stage == 4 else MUTED, w=700, it=False)
    ir_on = stage in (1, 2)
    b += _r(342, 136, 316, 82, ON if ir_on else PART, 7, 2.6 if ir_on else 1.6) + _t(356, 156, "current instruction", 12.5, 400, MUTED, "start")
    if stage == 2:
        for x, t, what in ((360, "add", "do"), (452, "r0", "put it in"), (546, "r0, 1", "add these")):
            ww = tw(t, 15, True) + 18
            b += _r(x, 166, ww, 26, ("#ffffff", HL), 4, 1.6) + _t(x + ww / 2, 184, t, 15, 700, HL, mono=True) + _t(x + ww / 2, 208, what, 12, 400, MUTED)
    elif stage:
        b += _t(500, 194, "add r0, r0, 1", 19, 700, HL if ir_on else NAVY, mono=True)
    b += _r(676, 136, 184, 82, ON if stage == 3 else PART, 7, 2.6 if stage == 3 else 1.6)
    b += _t(768, 166, "🧮 ALU (calculator)", 14, 700, HL if stage == 3 else NAVY) + (_t(768, 196, "5 + 1 = 6", 16, 700, HL if stage == 3 else MUTED, mono=True) if stage >= 3 else "")
    b += _r(342, 236, 518, 80, ("#ffffff", NAVY), 8, 1.4, True)
    b += reg(356, 247, 150, "pc", PROGRAM[pc][0], stage == 4) + _t(601, 282, "registers", 14, 700, NAVY)
    b += reg(696, 247, 150, "r0", "6" if stage >= 3 else "5", stage == 3)
    if stage == 1:
        b += _a([(292, rowy(1) + 20), (340, 176)], "hl", 2.6)
    if stage == 3:
        b += _a([(726, 245), (726, 220)], "hl", 2.4) + _t(714, 238, "5", 13, 700, HL, "end")
        b += _a([(818, 220), (818, 245)], "hl", 2.4) + _t(830, 238, "6", 13, 700, HL, "start")
    return svgfig(880, 330, b, "the fetch - decode - execute loop, running add r0, r0, 1")


CPU_X = [
    "A program is a list of **instructions** in RAM; `pc` (*program counter*) is the register that points to the next one.",
    "① **fetch**: copy the instruction at address `pc` from RAM into the CPU.",
    "② **decode**: the instruction is just bytes; the CPU finds out what to do, and with what.",
    "③ **execute**: the ALU computes `r0 + 1` and writes the result back to `r0`: 5 becomes 6.",
    "④ **next**: `pc` moves to the next instruction (4 bytes further) and the loop starts again, billions of times per second.",
]


def bytes_svg(x, y, bs, size=14):
    b = ""
    for i, v in enumerate(bs):
        b += _r(x + i * 30, y, 26, 24, ("#ffffff", "#9aa5a9"), 3, 1.2) + _t(x + i * 30 + 13, y + 17, v, size, 400, INK, mono=True)
    return b


ISAS = [("x86-64", "add eax, 1", ["83", "c0", "01"], "x86-64 CPU", "Intel, AMD", BROWN),
        ("ARM", "add w0, w0, #1", ["00", "04", "00", "11"], "ARM CPU", "Apple, Qualcomm, ...", NAVY),
        ("RISC-V", "addi a0, a0, 1", ["13", "05", "15", "00"], "RISC-V CPU", "SiFive, ...", "#4a148c")]


def isa_svg(n):
    b = _r(4, 112, 150, 76, ("#ffffff", "#9aa5a9"), 7, 1.4) + f'<path d="M4,119 a7,7 0 0 1 7,-7 h136 a7,7 0 0 1 7,7 v13 h-150 z" fill="#e6edf0"/>'
    b += _t(14, 128, "📄 add.c", 13, 700, MUTED, "start", mono=True) + _t(79, 166, "a = a + 1;", 15, 700, INK, mono=True)
    b += _a([(158, 150), (190, 150)], "grey") + box(194, 116, 128, 68, PART, "compiler", "gcc, clang", 15, 13, submono=True)
    if n >= 2:
        b += _t(520, 18, "one machine code per ISA", 13, 700, MUTED) + _t(788, 18, "runs only on", 13, 700, MUTED)
    for i, (isa, ins, bs, cpu, who, c) in enumerate(ISAS):
        if i + 2 > n:
            break
        y = 30 + i * 92
        b += _a([(326, 150), (370, y + 38)], "grey", 2)
        b += _r(374, y, 292, 76, ("#ffffff", c), 7, 1.8) + f'<path d="M374,{y + 7} a7,7 0 0 1 7,-7 h278 a7,7 0 0 1 7,7 v17 h-292 z" fill="{c}"/>'
        b += _t(384, y + 18, isa + " machine code", 12.5, 700, "#fff", "start") + _t(386, y + 54, ins, 14, 700, INK, "start", mono=True)
        b += bytes_svg(658 - len(bs) * 30, y + 36, bs, 13)
        b += _a([(670, y + 38), (700, y + 38)], "grey") + box(704, y, 170, 76, SLOT, cpu, who, 15, 12.5)
    return svgfig(880, 304, b, "one line of C, compiled for three ISAs")


ISA_X = [
    "The **ISA** (*Instruction Set Architecture*) is the **contract** between hardware and software: which instructions exist, and how they are written in bytes.",
    "The compiler turns `a = a + 1;` into **x86-64** machine code: 3 bytes, for Intel and AMD CPUs.",
    "The same line for **ARM**: other bytes, another \"language\".",
    "And for **RISC-V**: the bytes mean nothing to the other CPUs.",
    "A program compiled for one ISA does **not** run on another: this is why you download `x86_64` or `arm64` versions.",
]


def arch_cards():
    A = [("x86-64", ["x86_64", "amd64"], "🖥️ 💻 🗄️", "PCs and servers", "Intel, AMD", "🔒 closed", BADC, "`x86` comes from the Intel 8086 (1978); AMD made it 64-bit (2003)."),
         ("ARM", ["aarch64", "arm64"], "📱 🍎 🍓 ☁️", "phones, Macs, Raspberry Pi, cloud", "Apple, Qualcomm, ...", "💰 licensed from Arm", HL, "Almost every phone runs ARM."),
         ("RISC-V", ["riscv64"], "🔌 🎓 🧪", "microcontrollers, research", "anyone", "🆓 open", OKC, "Open like open source: anyone can build a RISC-V CPU, for free.")]
    out = []
    for name, names, icons, where, who, lic, c, tip in A:
        out.append(f'<div class="ac"><div class="ac-h">{name}</div><div class="ac-b"><div>{" ".join(f"<code>{n}</code>" for n in names)}</div><div class="ac-i">{icons}</div>'
                   f'<div>{where}</div><div class="ac-w">built by {who}</div><div class="ac-l" style="--c:{c}">{lic}</div><p>{md(tip)}</p></div></div>')
    return '<div class="acs">' + "".join(out) + "</div>"


def cisc_svg():
    def panel(x, title, kind, rows):
        n, tot = len(rows), sum(len(r[1]) for r in rows)
        b = cardsvg(x, 4, 430, 246, title, NAVY, f"{n} instructions · {tot} bytes", 16)
        b += _t(x + 420, 26, kind, 12.5, 400, "#d9e8ee", "end")
        for i, (ins, bs, what, ids, info) in enumerate(rows):
            y = 52 + i * 40
            b += hp(ids, _r(x + 6, y - 5, 418, 34, ("#ffffff", "#ffffff"), 5, 1) + _t(x + 14, y + 18, ins, 14, 700, INK, "start", mono=True) + bytes_svg(x + 186, y, bs, 13) + _t(x + 314, y + 17, what, 12.5, 400, MUTED, "start"), info)
        return b
    b = panel(4, "x86-64", "CISC: complex, 1 - 15 bytes", [("add dword [rdi], 1", ["83", "07", "01"], "read, add, write", "x_add", "One x86-64 instruction, 3 bytes: **read** `*x` from RAM, **add** 1, **write** it back."),
                                                              ("ret", ["c3"], "return", "x_ret a_ret", "`ret`: one byte on x86-64.")])
    b += panel(450, "ARM (AArch64)", "RISC: simple, 4 bytes", [("ldr w1, [x0]", ["01", "00", "40", "b9"], "read RAM", "a_ldr x_add", "`ldr`: **load** `*x` from RAM into the register `w1`."),
                                                                ("add w1, w1, #1", ["21", "04", "00", "11"], "add 1", "a_add x_add", "`add`: add 1, only between registers."),
                                                                ("str w1, [x0]", ["01", "00", "00", "b9"], "write RAM", "a_str x_add", "`str`: **store** `w1` back to RAM."),
                                                                ("ret", ["c0", "03", "5f", "d6"], "return", "a_ret x_ret", "`ret`: 4 bytes too: every ARM instruction is 4 bytes.")])
    return svgfig(884, 254, b, "the same C function compiled for x86-64 (CISC) and ARM (RISC)")


ARCH_SH = """$ uname -m
aarch64
$ file ruff-x86 ruff-arm ruff-riscv
ruff-x86:   ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), static-pie linked, stripped
ruff-arm:   ELF 64-bit LSB pie executable, ARM aarch64, version 1 (SYSV), static-pie linked, stripped
ruff-riscv: ELF 64-bit LSB pie executable, UCB RISC-V, RVC, double-float ABI, version 1 (SYSV), static-pie linked, stripped
$ ./ruff-x86 --version
bash: ./ruff-x86: cannot execute binary file: Exec format error"""


def cores_svg(step):
    W, H = 640, 318
    if step == 1:
        b = frame(4, 4, 632, 310, "⚙️ CPU chip with 4 cores")
        for i, prog in enumerate(("🌐 firefox", "🎵 music", "⌨️ bash", "🛠️ gcc")):
            x, y = 24 + (i % 2) * 306, 48 + (i // 2) * 134
            b += part(x, y, 286, 92, f"core {i}", "fetch, decode, execute", size=16) + pill(x + 143, y + 100, "runs " + prog, HL, 13.5, False, HLBG)
        return svgfig(W, H, b, "four cores, each running a program")
    if step == 2:
        b = frame(4, 4, 632, 310, "⚙️ one core, 2 hardware threads")
        for i, prog in enumerate(("🌐 firefox", "⌨️ bash")):
            y = 54 + i * 132
            b += part(24, y, 270, 80, f"thread {i}", "own pc and registers", size=16) + pill(159, y + 92, "runs " + prog, HL, 13.5, False, HLBG)
            b += _a([(298, y + 40), (376, 164 + (i * 2 - 1) * 22)], "navy", 2)
        b += part(380, 110, 236, 110, "execute units", "one set, shared", kind="dark", size=17)
        return svgfig(W, H, b, "one core with two hardware threads")
    b = frame(4, 4, 632, 310, "⚙️ Intel Core i9-14900K")
    b += _t(24, 56, "🏎️ 8 P-cores, 2 threads each", 14, 700, NAVY, "start") + _t(336, 56, "🌱 16 E-cores, 1 thread each", 14, 700, NAVY, "start")
    for i in range(8):
        x, y = 24 + (i % 4) * 72, 68 + (i // 4) * 84
        b += _r(x, y, 62, 76, PART, 6, 1.6) + _t(x + 31, y + 32, "P", 17, 700, NAVY)
        b += f'<circle cx="{x + 22}" cy="{y + 54}" r="7" fill="{HL}"/><circle cx="{x + 40}" cy="{y + 54}" r="7" fill="{HL}"/>'
    for c in range(4):
        cx, cy = 336 + (c % 2) * 144, 68 + (c // 2) * 84
        b += _r(cx, cy, 136, 76, ("#ffffff", "#9aa5a9"), 6, 1.2, True)
        for e in range(4):
            x, y = cx + 8 + (e % 2) * 62, cy + 8 + (e // 2) * 32
            b += _r(x, y, 58, 28, PART, 4, 1.2) + _t(x + 22, y + 19, "E", 13, 700, NAVY) + f'<circle cx="{x + 42}" cy="{y + 14}" r="5" fill="{HL}"/>'
    b += part(24, 244, 592, 30, "L3 cache: 36 MB, shared by all the cores", kind="slot", size=13.5)
    b += _t(320, 302, "● = one hardware thread: 8 × 2 + 16 = 32 CPUs for Linux", 14, 700, HL)
    return svgfig(W, H, b, "a hybrid chip: 8 performance cores and 16 efficiency cores")


CORES_X = [
    "A **core** is a full processor inside the chip: 4 to 24 in a PC, hundreds in a server. 4 cores = 4 programs running at the very same moment.",
    "**Hardware threads** (*SMT*, *Hyper-Threading*): one core runs **two** programs, taking turns on the same execute units. When one waits for RAM, the other uses the core; Linux shows each thread as a CPU.",
    "**Hybrid** chips: 🏎️ big, fast *P-cores* and 🌱 small, frugal *E-cores*. 24 cores, 32 threads: `nproc` says **32**; the OS puts the game on P-cores, mail sync on E-cores.",
]

LSCPU_VM = """$ nproc
4
$ lscpu -e
CPU NODE CLUSTER CORE L1d:L1i:L2 ONLINE
  0    0       0    0 0:0:0         yes
  1    0       0    1 1:1:0         yes
  2    0       0    2 2:2:0         yes
  3    0       0    3 3:3:0         yes"""


HY_ROWS = [(0, "0:0:0:0", "5100.0000", "1000.2170"), (1, "4:4:1:0", "5100.0000", "1000.0100"), (2, "8:8:2:0", "5100.0000", "616.8610"), (3, "12:12:3:0", "5200.0000", "620.5800"),
           (4, "32:32:4:0", "4000.0000", "999.3280"), (5, "34:34:4:0", "4000.0000", "1096.9500"), (6, "36:36:4:0", "4000.0000", "999.9120"), (7, "38:38:4:0", "4000.0000", "999.6950"),
           (8, "40:40:5:0", "4000.0000", "1099.8380"), (9, "42:42:5:0", "4000.0000", "1100.0770"), (10, "44:44:5:0", "4000.0000", "1073.9640"), (11, "46:46:5:0", "4000.0000", "1185.3230"),
           (12, "64:64:8", "3700.0000", "1299.9730"), (13, "66:66:8", "3700.0000", "1300.1600"), (14, "68:68:8", "3700.0000", "1299.3879"), (15, "70:70:8", "3700.0000", "1299.9460")]
HY_OUT = "$ lscpu -e=CPU,CORE,CACHE,MAXMHZ,MHZ\n" + f"{'CPU':>3} {'CORE':>4} {'L1d:L1i:L2:L3':<15} {'MAXMHZ':>9} {'MHZ':>9}\n" + "\n".join(f"{c:>3} {c:>4} {k:<15} {mx:>9} {mh:>9}" for c, k, mx, mh in HY_ROWS)




def bits_svg():
    def row(y, label, n, c, reach):
        b = _t(4, y + 20, label, 16, 700, c, "start")
        cell = 9 if n == 32 else 6.6
        for k in range(n):
            x = 84 + k * cell + (k // 8) * 4
            b += f'<rect x="{x:.1f}" y="{y + 4}" width="{cell - 1:.1f}" height="22" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-width=".8"/>'
        return b + _t(84 + n * cell + n // 8 * 4 + 14, y + 21, reach, 15, 700, INK, "start")
    b = row(4, "32 bit", 32, BROWN, "2³² addresses = 4 GiB") + row(44, "64 bit", 64, NAVY, "2⁶⁴ = 16 EiB")
    b += _t(440, 106, "a laptop with 16 GB of RAM, seen by a 32-bit program:", 15, 400, INK)
    b += _r(20, 118, 210, 34, OKF, 3, 1.6) + _t(125, 140, "the first 4 GiB: reachable", 13.5, 700, OKC)
    b += _r(230, 118, 630, 34, BADF, 3, 1.6) + _t(545, 140, "❌ the rest: a 32-bit address cannot point here", 13.5, 700, BADC)
    return svgfig(880, 158, b, "the size of a register, and so of a memory address: 32 or 64 bits")


page = chapter("cpu", "Processor architectures", "The language the processor speaks", 18)
page("loop", "The processor (CPU)", "Fetch, decode, execute", J(
    p("The CPU runs instructions, one after the other, billions of times per second. Follow one instruction, `add r0, r0, 1`."),
    scene("The CPU loop", "RAM on the left, the CPU on the right; orange: what moves in this step.", [("loop", [(x, cpu_loop_svg(i), None) for i, x in enumerate(CPU_X)])], cap=340),
))
page("isa", "The ISA", "Instruction Set Architecture", J(
    p("The instructions a processor understands, and how they look in **bytes**."),
    scene("One line of C, three ISAs", "The compiler writes a different machine code for each ISA.", [("ISA", [(x, isa_svg(min(i + 1, 4)), None) for i, x in enumerate(ISA_X)])], cap=310),
))
page("archs", "Architectures today", "x86-64, ARM, RISC-V", J(
    p("Three families you will meet; Linux calls each by one or two names (`uname -m`, the packages you download)."),
    arch_cards(),
))
page("cisc", "CISC and RISC", "The same C function, compiled for two ISAs", J(
    p("`void inc(int *x) { *x = *x + 1; }`, compiled with `gcc -O2`; each small box is one byte."),
    explore("CISC and RISC: click an instruction", "The same function on two ISAs; one small box = one byte.", cisc_svg(), [
        ("x86-64 (**CISC**): one instruction reads RAM, adds 1 and writes RAM back: 3 bytes.", "x_add"),
        ("ARM (**RISC**): three simple instructions do the same: read, add, write; 4 bytes each.", "a_ldr a_add a_str"),
        ("`ret` returns: 1 byte on x86-64, 4 on ARM. Total: 2 instructions, 4 bytes, against 4 instructions, 16 bytes.", "x_ret a_ret")]),
    note("CISC or RISC? Today the line is blurry", "Inside, an x86-64 CPU splits each **CISC** instruction into **RISC**-like *micro-operations*."),
))
page("which", "Which architecture?", "The same program, downloaded for three ISAs", J(
    p("Ask Linux: `uname -m` gives the ISA of **this machine** (`x86_64` on most PCs), `file` reads the header of a program and tells which ISA it was compiled for:"),
    hx("`uname -m` and `file`", "Click a line or a part: the program, the CPU it needs, and who checks.", ARCH_SH, arch_pic(), [
        (1, None, "a1 cpu", "`uname -m`: the ISA of **this machine**."),
        (2, None, "a2 cpu", "`aarch64`: ARM, 64-bit (`x86_64` on most PCs)."),
        (3, None, "a3 x86 arm riscv", "`file` reads the first bytes (the ELF header) of each program."),
        (4, None, "a4 x86", "`ruff-x86`: **x86-64** machine code, for Intel and AMD CPUs."),
        (5, None, "a5 arm", "`ruff-arm`: **ARM aarch64** machine code: the one for this machine."),
        (6, None, "a6 riscv", "`ruff-riscv`: **RISC-V** machine code (RVC: compressed instructions)."),
        (7, None, "a7 kern x86", "Run the x86-64 version on this ARM machine ..."),
        (8, None, "a8 kern x86", "... the kernel reads the header first and refuses: **Exec format error**; the bytes `83 c0 01` mean nothing to an ARM CPU.")],
       [("`uname -m`: the ISA of **this machine**: `aarch64`, ARM 64-bit.", "a1 a2 cpu"),
        ("`file` reads the header of a program and tells which ISA it was compiled for.", "a3 a4 a5 a6 x86 arm riscv"),
        ("The kernel checks the header before it starts a program: x86-64 code on an ARM CPU → **Exec format error**.", "a7 a8 kern x86")], "stack"),
    p("The kernel checks the header first: the bytes `83 c0 01` mean nothing to an ARM CPU, so it refuses to start the program."),
    note("🐢 Emulators: run x86-64 programs on ARM, slower", "**macOS**: Rosetta 2 · **Windows**: Prism · **Linux** (e.g. NVIDIA DGX Spark): FEX, `box64`, `qemu-user`. A macOS *Universal binary* holds x86-64 **and** ARM code in one file: no emulation needed."),
))
page("cores", "Cores and threads", "One chip, many processors", J(
    scene("Cores, threads, hybrid chips", "Three ways to put many processors in one chip.", [("cores", [(x, cores_svg(i + 1), None) for i, x in enumerate(CORES_X)])], cap=330),
))
page("lscpu", "Ask Linux: the CPUs", "`nproc` and `lscpu -e`", J(
    p("`nproc` counts how many programs can run **at the same time**: Linux calls each hardware thread a **CPU**. `lscpu -e` shows one line per CPU."),
    hx("`nproc` and `lscpu -e` on the lab VM", "Click a line, a column or a part of the CPU.", LSCPU_VM, lscpu_pic(), [
        (2, None, "n2 core0 core1 core2 core3", "`nproc`: **4** CPUs: 4 programs can run at the very same moment."),
        (4, "CPU", "hcpu core0 core1 core2 core3", "`CPU`: the number Linux uses for each hardware thread."),
        (4, "NODE", "hnode", "`NODE`: the memory bank, for big servers; one here."),
        (4, "CLUSTER", "hclu", "`CLUSTER`: a group of cores."),
        (4, "CORE", "hcore core0 core1 core2 core3", "`CORE`: the core it runs on; all different: **1 thread per core**."),
        (4, "L1d:L1i:L2", "hcache l1_0 l1_1 l1_2 l1_3 l2", "`L1d:L1i:L2`: the caches each CPU uses; the **same number = shared**: one L2 for all."),
        (4, "ONLINE", "hon", "`ONLINE`: `yes`, Linux uses it.")] + [
        (5 + i, None, f"r{i} core{i} l1_{i} l2", f"CPU {i} runs on core {i}; its caches: L1d `{i}`, L1i `{i}` (its own) and L2 `0` (shared).") for i in range(4)],
       [("`nproc`: Linux sees **4 CPUs**: how many programs can run at the same time.", "n2 core0 core1 core2 core3"),
        ("`CORE`: every CPU is on a different core: **1 thread per core**, no SMT.", "hcore core0 core1 core2 core3"),
        ("`L1d:L1i:L2`: each core has its own L1 (`0` to `3`); all share L2 `0`.", "hcache l1_0 l1_1 l1_2 l1_3 l2"),
        ("One line, one CPU: CPU 2 is core 2, with L1d `2`, L1i `2` and the shared L2 `0`.", "r2 core2 l1_2 l2")]),
    hx("A hybrid laptop CPU", "The same command on a Panther Lake laptop (Intel Core Ultra): 16 cores of three kinds.", HY_OUT, hychip_pic(), [
        (2, "CORE", "hcore p e lp", "`CORE`: 16 CPUs on 16 different cores: no Hyper-Threading here."),
        (2, "L1d:L1i:L2:L3", "hcache l2p l2e l3", "The caches: L1d, L1i, L2 and L3; the same number = shared."),
        (2, "MAXMHZ", "hmax p e lp", "`MAXMHZ`: the top speed of each core: 5.1 (5.2), 4.0 or 3.7 GHz."),
        (2, "MHZ", "hmhz mhz", "`MHZ`: the speed **right now**.")] + [
        (3 + c, None, f"r{c} " + ("p l2p l3" if c < 4 else "e l2e l3" if c < 12 else "lp"),
         f"CPU {c}: " + ("a **P-core**, its own L2 `%d`, the shared L3, up to %s GHz." % (c, "5.2" if c == 3 else "5.1") if c < 4 else
                         "an **E-core**, L2 `%d` shared with 3 others, the shared L3, up to 4.0 GHz." % (4 if c < 8 else 5) if c < 12 else
                         "an **LP E-core**, L2 `8`, **no L3**, up to 3.7 GHz.")) for c in range(16)],
       [("16 CPUs on 16 **different** cores (`CPU` = `CORE`): no Hyper-Threading here.", "hcore p e lp"),
        ("**P-cores** (CPU 0 - 3): the fastest, up to 5.1 GHz (CPU 3 even 5.2); each has its **own L2**.", "r0 r1 r2 r3 p l2p l3"),
        ("**E-cores** (CPU 4 - 11): 4.0 GHz, in two groups of 4; each group shares **one L2** (`4` and `5`).", "r4 r5 r6 r7 r8 r9 r10 r11 e l2e l3"),
        ("**LP E-cores** (CPU 12 - 15): one L2 (`8`) and **no L3**: they run the background work while the big cores sleep.", "r12 r13 r14 r15 lp"),
        ("`MHZ` is the speed **right now**: 600 - 1300 MHz. The cores slow down when there is little to do.", "hmhz mhz")], cap=330),
))
page("bits", "32 or 64 bit?", "The size of a register, and so of a memory address", J(
    fig(bits_svg(), "One small box = one bit, grouped by 8 in bytes."),
    p("Real 64-bit CPUs use 48 to 57 address bits: 256 TiB to 128 PiB, still far more than any computer has. Today almost everything is 64-bit: `x86_64` / `amd64`, `aarch64` / `arm64`, `riscv64`; 32-bit lives on in microcontrollers and old programs."),
    quiz("A 32-bit program runs on a laptop with 16 GB of RAM. How much of it can the program address?", ["16 GB", "at most 4 GiB", "8 GB", "it cannot run"], 1,
         "A 32-bit address has 2³² values: 4 GiB. The rest of the RAM is out of its reach (the OS can still give it to other programs)."),
))
page("practice", "Cheat sheet and practice", "The processor", J(
    cheat([("`uname -m`", "the ISA of this machine: `x86_64`, `aarch64`, `riscv64`"), ("`file PROGRAM`", "the ISA a program was compiled for"),
           ("`nproc`", "how many CPUs (hardware threads) Linux can use"), ("`lscpu`", "the model, the cores, the threads, the caches"),
           ("`lscpu -e`", "one line per CPU: its core, its caches, its speed"), ("`grep -c processor /proc/cpuinfo`", "the file `lscpu` reads: one block per CPU")]),
    term("hw-cpu", "The lab VM: which processor?", cmds=("uname -m", "nproc")),
    quiz("`nproc` prints 16 on a laptop with 8 cores. Why?", ["the laptop has 16 cores", "each core runs 2 hardware threads (Hyper-Threading): Linux counts each thread as a CPU", "Linux counts the GPU cores too", "a bug"], 1,
         "A *CPU* in Linux is a hardware thread; with SMT each core gives two."),
))


# ================================================================ 04 coprocessors
def units_svg():
    U = [("🎮 GPU", "graphics"), ("🤖 NPU", "neural networks"), ("🎬 media", "video"), ("📷 ISP", "camera"), ("🔊 DSP", "sound, radio"), ("🔒 security", "keys, TPM")]
    I = ["**GPU**: thousands of small cores, the same math on many pixels; also AI.", "**NPU**: matrix multiplications for AI models, with little power.",
         "**Media engine**: decodes and encodes video (H.264, HEVC, AV1) with a few watts.", "**ISP** (*Image Signal Processor*): turns the raw data of the camera sensor into a photo.",
         "**DSP** (*Digital Signal Processor*): sound, the radio of a phone modem.", "**Security**: keys that never leave the chip; a TPM measures the boot."]
    K = ["gpu", "npu", "media", "isp", "dsp", "sec"]
    return svgfig(880, 76, "".join(hp(K[i], part(4 + i * 146, 4, 136, 66, t, s, size=15, subsize=12.5), I[i]) for i, (t, s) in enumerate(U)), "six kinds of coprocessors")


def _grid(x, y, cols, rows, s, gap, c=NAVY):
    return "".join(f'<rect x="{x + i * (s + gap)}" y="{y + j * (s + gap)}" width="{s}" height="{s}" rx="1" fill="{c}"/>' for j in range(rows) for i in range(cols))


def gpu_svg(step):
    b = frame(4, 4, 270, 250, "⚙️ CPU: 8 large cores")
    b += _grid(22, 46, 4, 2, 50, 12) + _t(139, 192, "each one: any code, decisions,", 13, 400, MUTED) + _t(139, 212, "one instruction after the other", 13, 400, MUTED)
    if step >= 2:
        b += frame(290, 4, 300, 250, "🎮 GPU: thousands of small cores", "#8e3b00")
        b += _grid(306, 44, 34, 16, 5, 3, "#8e3b00") + _t(440, 192, "all run the same instruction,", 13, 400, MUTED) + _t(440, 212, "each on its own piece of data", 13, 400, MUTED)
    if step >= 3:
        b += _t(612, 22, "🖼️ a 4K picture", 14, 700, INK, "start") + _t(612, 42, "one core, one pixel", 13, 700, HL, "start")
        for yy in range(6):
            for xx in range(10):
                b += f'<rect x="{612 + xx * 25}" y="{54 + yy * 25}" width="24" height="24" fill="rgb({40 + xx * 20},{80 + yy * 20},160)"/>'
        for (cc, cr), (px, py) in (((30, 2), (1, 1)), ((32, 7), (4, 2)), ((31, 12), (2, 4))):
            cx, cy = 306 + cc * 8, 44 + cr * 8
            b += f'<rect x="{cx - 1}" y="{cy - 1}" width="7" height="7" fill="{HL}"/>' + _r(612 + px * 25, 54 + py * 25, 24, 24, ("none", HL), 1, 2.4)
            b += _a([(cx + 6, cy + 3), (610 + px * 25, 66 + py * 25)], "hl", 1.4)
        b += _t(612, 228, "8.3 million pixels,", 13, 400, MUTED, "start") + _t(612, 246, "the same math for each", 13, 400, MUTED, "start")
    return svgfig(880, 258, b, "a CPU with 8 large cores and a GPU with thousands of small ones")


def igpu_svg():
    b = frame(4, 4, 410, 130, "⚙️ CPU chip with an integrated GPU")
    b += hp("cores", _r(14, 36, 192, 92, ("#ffffff", "#ffffff"), 4, 1) + _grid(22, 44, 4, 2, 34, 10), "The **CPU cores**.")
    b += hp("ig", part(214, 42, 184, 80, "🎮 iGPU", "inside the CPU", size=16), "The **integrated GPU**: in the CPU chip, no memory of its own.")
    b += wire(209, 134, 209, 160, thick=True) + hp("igram ig", part(30, 160, 360, 50, "🧮 RAM", "shared by the cores and the iGPU", kind="slot", size=15), "The **RAM**, shared by the cores and the iGPU: the iGPU waits for it more than a card waits for its VRAM.")
    b += _t(209, 240, "✅ cheap, cool, low power: office, video, light games", 13.5, 400, INK)
    b += _r(450, 4, 426, 186, ("#f4f4f4", "#8e3b00"), 9, 2) + _t(464, 26, "graphics card", 14, 700, "#8e3b00", "start")
    b += hp("dg", part(466, 40, 150, 92, "🎮 GPU chip", kind="dark", size=16), "The **GPU chip** of the card: thousands of cores.")
    b += hp("vram dg", "".join(part(632 + (i % 2) * 118, 40 + (i // 2) * 48, 108, 42, "VRAM", kind="slot", size=13) for i in range(4)), "**VRAM** (GDDR7): the card's own, very fast memory.")
    b += _t(466, 162, "🌀 🌀 fans    ⚡ 75 - 600 W", 13.5, 400, INK, "start")
    b += hp("slot16", _r(520, 190, 290, 14, (GOLD, GOLD), 2, 1) + _t(663, 224, "PCIe x16 slot, to the CPU", 13.5, 700, INK), "The **PCIe x16** link to the CPU: the data is copied over it into the VRAM.")
    b += _t(663, 248, "✅ much faster, own fast memory (GDDR7): games, 3D, AI", 13.5, 400, INK)
    return svgfig(880, 256, b, "a GPU inside the CPU chip, or on its own card")


def mtx(x, y, rows, on=False):
    c = ON if on else PART
    w, h = len(rows[0]) * 32 + 12, len(rows) * 28 + 10
    b = _r(x, y, w, h, c, 5, 1.6)
    for j, r in enumerate(rows):
        for i, v in enumerate(r):
            b += _t(x + 22 + i * 32, y + 25 + j * 28, str(v), 15, 700, HL if on else INK, mono=True)
    return b, w


def npu_svg():
    A, B = [[1, 2, 0], [3, -1, 2]], [[2, 1], [0, 4], [1, -3]]
    C = [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(2)] for i in range(2)]
    assert C == [[2, 9], [8, -7]]
    b, x = "", 8
    m, w_ = mtx(x, 18, A); b += m; x += w_ + 10
    b += _t(x + 8, 54, "×", 20, 700, INK); x += 26
    m, w_ = mtx(x, 4, B); b += m; x += w_ + 10
    b += _t(x + 8, 54, "=", 20, 700, INK); x += 26
    m, w_ = mtx(x, 18, C, True); b += m
    return svgfig(x + w_ + 6, 102, b, "a matrix multiplication, the job of an NPU")


TPM_ST = [("firmware", "UEFI"), ("bootloader", "GRUB"), ("kernel", "Linux")]


def tpm_svg(step):
    b = ""
    for i, (n, s) in enumerate(TPM_ST):
        bad = step >= 4 and i == 1
        x = 4 + i * 230
        b += part(x, 6, 190, 60, n, "GRUB, changed!" if bad else s, on=bad, size=16)
        if i < 2:
            b += _a([(x + 192, 36), (x + 226, 36)], "grey")
        if step >= 2:
            b += _a([(x + 95, 68), (250 + i * 100, 146)], "hl" if bad else "navy", 1.8, True)
    if step >= 2:
        b += lbl(584, 104, "hashed", 13, MUTED, "start") + lbl(584, 124, "before it starts", 13, MUTED, "start")
    pcr = "PCR = 0000…" if step < 2 else "PCR = a3f1… (expected)" if step < 4 else "PCR = 7c02… (different)"
    b += box(190, 150, 320, 68, ON if step >= 4 else DARK, "🔒 TPM chip", pcr, 17, 14, submono=True)
    if step >= 3:
        ok = step < 4
        c = OKF if ok else BADF
        b += _r(60, 236, 580, 40, c, 20, 1.6) + _t(350, 262, "🔑 disk key: released ✅ the disk unlocks, no password" if ok else "🔑 disk key: stays locked ❌ asks for the recovery key", 15, 700, c[1])
    return svgfig(700, 282, b, "measured boot: each stage hashed into the TPM; the disk key is released only for the expected PCR value")


TPM_X = [
    "A small **security chip** on the board, or a part of the CPU firmware (*fTPM*). It makes and keeps **keys**: they never leave the chip. Every PC sold with Windows since 2016 has one: TPM 2.0.",
    "It **measures the boot**: each stage hashes the next one *before* starting it, into the *PCR* registers. A PCR can only be extended, never set.",
    "It **seals** secrets: the disk key is given back only if the PCRs have the expected values. A normal boot unlocks the disk by itself.",
    "A changed bootloader gives another PCR value: the key stays locked, the disk stays safe. Windows 11 uses this for BitLocker; on Linux, `systemd-cryptenroll --tpm2-device=auto` seals the disk key the same way.",
]

JOBS = [("⌨️", "run `bash`, compile with `gcc`", "cpu"), ("🍿", "watch a 4K movie", "media"), ("🕹️", "play a 3D game", "gpu"), ("📹", "blur the background in a video call", "npu"),
        ("👆", "unlock with your fingerprint", "sec"), ("🏭", "train a large language model", "dc"), ("⏱️", "switch a pin every millisecond, exactly", "mcu")]

GPU_SH = """$ lspci | grep -i display
00:0a.0 Display controller: Red Hat, Inc. Virtio GPU (rev 01)
$ lsmod | grep gpu
virtio_gpu             90112  0
virtio_dma_buf         12288  1 virtio_gpu
$ ls /sys/class/drm
card0
card0-Virtual-1
renderD128
version
$ cat /sys/class/drm/card0-Virtual-1/status
connected"""
OTHER_SH = """$ ls /sys/class/accel
$ cat /sys/class/misc/hw_random/rng_current
virtio_rng.0
$ ls /sys/class/tpm
tpm0
$ grep -o -w -E 'aes|sha2|sha512' /proc/cpuinfo | sort -u
aes
sha2
sha512"""

page = chapter("copro", "Coprocessors", "Special hardware for special jobs", 16)
page("why", "Why coprocessors?", "The CPU can do anything, but not everything fast", J(
    cards([("⚙️ CPU: general purpose", "A few **strong** cores, good at code full of decisions (`if`, loops, function calls); it can do **any** job, one step after the other. It runs the OS and your programs."),
           ("🛠️ Coprocessor: special purpose", "Many **simple** units, built for **one kind** of work, often the same math on lots of data: **10 - 100 × faster**, and less energy.")], "two"),
    explore("Six kinds of coprocessors", "Click one.", units_svg(), []),
))
page("gpu", "The GPU", "Graphics Processing Unit", J(
    scene("CPU or GPU?", "Thousands of simple cores, the same work on different data.", [("GPU", [(x, gpu_svg(i + 1), None) for i, x in enumerate([
        "A **CPU** has a few large cores: each can run any code, with decisions, one instruction after the other.",
        "A **GPU** has thousands of small cores: they all run **the same instruction**, each on its own piece of data.",
        "A 4K picture has 8.3 million pixels, and the same math for each: **one core, one pixel**. A large GPU has more than 10 000 cores: it trains and runs most AI models."])])], cap=270),
    table(["Use", "Through"], [("🖼️ **graphics**", "OpenGL, Vulkan, DirectX, Metal"), ("🧮 **compute** (AI, science)", "CUDA (NVIDIA), ROCm (AMD), oneAPI (Intel), OpenCL")]),
))
page("igpu", "Integrated or dedicated?", "A GPU inside the CPU chip, or on its own card", J(
    explore("Integrated or dedicated: click a part", "A GPU inside the CPU chip, or on its own card.", igpu_svg(), [
        ("**Integrated**: the GPU is in the CPU chip ...", "ig"), ("... and uses the same RAM as the cores: cheap, cool, low power.", "igram"),
        ("**Dedicated**: a card with its own GPU chip ...", "dg"), ("... its own fast memory, VRAM ...", "vram"), ("... and a PCIe x16 link to the CPU.", "slot16")]),
    p("Laptops often have both: the integrated GPU draws the desktop, the dedicated one wakes up when a game starts."),
))
page("npu", "The NPU", "Neural Processing Unit", J(
    duo(fig(npu_svg(), "Millions of these every second, on small numbers: 8-bit or 4-bit integers, not 32-bit floats.") +
        p("Apple Neural Engine · Qualcomm Hexagon · Intel NPU · AMD XDNA · Google TPU (data centers)"),
        ul("A small, efficient engine for running AI models: **matrix multiplications**.", "🔋 **Why not the GPU?** Much less power: it can run **all the time**: blur the background in a video call, speech to text, photo search, small AI models on your laptop.",
           "Its speed is in **TOPS**: trillions of operations per second. Windows *Copilot+* PCs need an NPU of at least 40 TOPS.")),
    note("Running, not training", "An NPU **runs** trained models (*inference*); training is done on data center GPUs and TPUs."),
))
page("tpm", "The TPM", "Trusted Platform Module", J(
    p("A small safe for keys, that also watches the boot."),
    scene("Measured boot", "The TPM keeps a hash of every stage; the disk key depends on it.", [("TPM", [(x, tpm_svg(i + 1), None) for i, x in enumerate(TPM_X)])], cap=290),
))
page("jobs", "Who does the job?", "The OS and the libraries pick the right unit", J(
    p("For each job, pick the unit that does it. The right unit is faster **and** uses less battery: a video decoder plays a movie with a few watts, the CPU alone would need much more."),
    w("jobs"),
))
page("linux", "Coprocessors in Linux", "Three questions for each one", J(
    p("Drivers make them visible. Ask the same three questions for each: ① **is it there?** `lspci` ② **which driver?** `lsmod` ③ **what does it show?** `ls /sys/class/...`"),
    table(["Unit", "In `/sys/class`", "Device file", "Driver (`lsmod`)"], [
        ("🎮 **GPU**", "`drm`", "`/dev/dri/card0`", "`i915`, `xe`, `amdgpu`, `nvidia`"), ("🤖 **NPU**", "`accel`", "`/dev/accel/accel0`", "`intel_vpu`, `amdxdna`"),
        ("🎲 **random numbers**", "`misc/hw_random`", "`/dev/hwrng`", "`virtio_rng` (in a VM)"), ("🔒 **TPM**", "`tpm`", "`/dev/tpm0`", "`tpm_tis`, `tpm_crb`")]),
    hx("Inspect the GPU of the lab VM", "The three questions; click a line or a part.", GPU_SH, gpu_pic(), [
        (2, None, "g2 pci", "① **It is there**: PCI device `00:0a.0`, class *Display controller*."),
        (4, None, "g4 drv", "② **Its driver**: the module `virtio_gpu`, 90 KiB, used by 0 other modules."),
        (5, None, "g5 drv", "`virtio_dma_buf`: a helper module, used by `virtio_gpu`."),
        (6, None, "g6 sys", "③ **What does it show?** `/sys/class/drm`: the devices of the GPU drivers."),
        (7, None, "g7 card", "`card0`: the display part: it draws the screen (`/dev/dri/card0`)."),
        (8, None, "g8 conn", "`card0-Virtual-1`: a **connector** of `card0`, where a screen plugs in."),
        (9, None, "g9 render", "`renderD128`: drawing and computing for programs (`/dev/dri/renderD128`)."),
        (10, None, "g10 sys", "`version`: the version of the DRM layer of the kernel."),
        (12, None, "g12 conn screen", "`connected`: a screen is plugged in this connector.")],
       [("① **It is there**: a PCI device, `Display controller` (or `VGA`, `3D`).", "g2 pci"),
        ("② **Its driver**: `virtio_gpu`, a kernel module.", "g4 g5 drv"),
        ("③ **Its devices**: `card0` draws the screen, `renderD128` renders and computes; both are also in `/dev/dri`.", "g6 g7 g9 card render sys"),
        ("**The screen**: `card0-Virtual-1` is a connector, and something is plugged in. Programs use the GPU through libraries: Mesa, Vulkan, CUDA.", "g8 g12 conn screen")]),
))
page("watch", "Watch the GPU", "Each vendor has its own tool", J(
    table(["Vendor", "Command", "Shows"], [
        ("NVIDIA", "`nvidia-smi` (`-l 1`: every second)", "load, memory, temperature, power, the processes; comes with the driver"),
        ("AMD", "`amd-smi monitor`, `radeontop`", "load, memory, temperature, power (ROCm; the old one: `rocm-smi`); the load of each part, live"),
        ("Intel", "`sudo intel_gpu_top`", "the load of each engine (3D, video, ...), live; package `intel-gpu-tools`"),
        ("all of them", "`nvtop`", "like `htop`, for GPUs: live graphs of the load and the memory of each GPU and of each process")]),
    p("`nvtop` on a Panther Lake laptop shows an **integrated** GPU (Arc B390): its `MEM` is counted out of the **62 GiB** of system RAM (*unified memory*); `ENC/DEC` is the video engine, apart from the 3D cores; the processes have a `TYPE`: `Graphic` draws, `Compute` calculates."),
))
page("practice", "Cheat sheet and practice", "Coprocessors", J(
    p("The NPU, the hardware random number generator, the TPM, and crypto inside the CPU:"),
    hx("Other coprocessors of the lab VM", "Click a line or a part.", OTHER_SH, other_pic(), [
        (1, None, "o1 npu", "`/sys/class/accel` is **empty**: no NPU here (or no driver). A laptop with an NPU shows `accel0`."),
        (3, None, "o3 rng", "`virtio_rng.0`: the hardware random number generator the kernel uses."),
        (5, None, "o5 tpm", "`tpm0`: a TPM, used through `/dev/tpm0`."),
        (6, None, "o6 aes sha2 sha512", "`grep -o -w` prints each match on its own line; `sort -u` keeps one of each."),
        (7, None, "o7 aes", "`aes`: the CPU encrypts with AES itself."),
        (8, None, "o8 sha2", "`sha2`: SHA-256 hashing in the CPU."),
        (9, None, "o9 sha512", "`sha512`: SHA-512 hashing in the CPU.")],
       [("🤖 **NPU**: runs AI models; the folder is empty here.", "o1 npu"),
        ("🎲 **Random numbers**: a hardware generator for keys and passwords.", "o3 rng"),
        ("🔒 **TPM**: keeps keys, checks the boot.", "o5 tpm"),
        ("🔐 **Crypto in the CPU**: `aes`, `sha2`: instructions that encrypt and hash, no driver needed.", "o7 o8 o9 aes sha2 sha512")]),
    p("An **empty folder is an answer too**: no device, so the hardware is missing or its driver is not loaded (check with `lsmod`). `aes`, `sha2`: CPU instructions that encrypt and hash, no driver needed."),
    cheat([("`lspci | grep -i -E 'vga|display|3d'`", "is there a GPU?"), ("`lsmod | grep gpu`", "its driver"), ("`ls /sys/class/drm`, `ls /dev/dri`", "its devices"),
           ("`ls /sys/class/accel`", "an NPU (`accel0`)"), ("`ls /sys/class/tpm`", "a TPM (`tpm0`)"), ("`grep -o -w aes /proc/cpuinfo`", "crypto instructions in the CPU")]),
    term("hw-copro", "The lab VM: find the coprocessors", cmds=("lspci",)),
))


# ================================================================ 05 memory and storage
LEVELS = [("registers", "a few KiB", 0.3, "⚡"), ("L1 cache", "32-192 KiB / core", 1, "👆"), ("L2 cache", "1-4 MiB", 4, "🚶"), ("L3 cache", "10-128 MiB", 15, "🚪"),
          ("RAM", "8-64 GiB", 100, "☕"), ("NVMe SSD", "0.5-4 TB", 50000, "🛌"), ("hard disk", "1-30 TB", 5000000, "✉️")]


def human(ns):
    s = ns
    if s < 60:
        return f"{round(s, 1):g} s"
    if s < 3600:
        return f"{round(s / 60, 1):g} minutes"
    if s < 86400 * 2:
        return f"{round(s / 3600):g} hours"
    return f"{round(s / 86400):g} days"


assert human(100) == "1.7 minutes" and human(50000) == "14 hours" and human(5000000) == "58 days"


def latency(ns):
    return f"{ns:g} ns" if ns < 1000 else f"{ns / 1000:g} µs" if ns < 1e6 else f"{ns / 1e6:g} ms"


def pyramid_svg(shown, new=None):
    import math
    h, top, cx = 36, 34, 130
    width = lambda i: 76 + i * 25
    x0, cw = 520, 280
    logx = lambda t: (math.log10(t) + 1) / 8 * cw
    b = _t(282, 20, "size", 14, 700, INK, "start") + _t(420, 20, "real time", 14, 700, INK, "start") + _t(x0, 20, "if L1 took 1 second ...", 14, 700, HL, "start")
    for lab, t in (("1 s", 1), ("1 min", 60), ("1 h", 3600), ("1 day", 86400), ("1 month", 2592000)):
        x = x0 + logx(t)
        b += _l(x, top - 4, x, top + 7 * h + 2, "#c9d0d3", 1, "4 4") + _t(x, top + 7 * h + 18, lab, 12, 400, "#7d8d93")
    for i, (name, size, ns, emo) in enumerate(LEVELS):
        if i >= shown:
            continue
        y = top + i * h
        wt, wb = width(i), width(i + 1)
        fill = ["#004d65", "#2d6a7e", "#5a8797", "#88a5b0", "#bac8d3", "#d8d8d8", "#d8d8d8"][i]
        b += f'<polygon points="{cx - wt / 2},{y} {cx + wt / 2},{y} {cx + wb / 2},{y + h} {cx - wb / 2},{y + h}" fill="{fill}" stroke="#fff" stroke-width="1.5"/>'
        b += _t(cx, y + 23, name, 14, 700, "#fff" if i < 3 else INK)
        b += _t(282, y + 23, size, 13.5, 400, INK, "start") + _t(420, y + 23, latency(ns), 13.5, 400, INK, "start")
        bw = max(logx(ns), 4)
        on = i == new
        b += f'<rect x="{x0}" y="{y + 8}" width="{bw:.1f}" height="{h - 16}" rx="2" fill="{HL if on else fill}" stroke="{"none" if on or i < 3 else "#8c9a9f"}" stroke-width=".8"/>'
        b += _t(x0 + bw + 8, y + 23, f"{emo} {human(ns)}", 13.5, 700 if i >= 4 else 400, HL if on else INK, "start")
    return svgfig(880, top + 7 * h + 26, b, "the memory hierarchy: small and fast close to the CPU, large and slow far from it")


PYR_X = [
    "Inside the CPU chip: the registers and the **caches**. A cache keeps a copy of the data used recently.",
    "**RAM**: lost at power off (*volatile*); a coffee break for every access, compared to L1.",
    "**Storage** keeps the data at power off (*persistent*): an NVMe SSD is about 500 × slower than RAM.",
    "Waiting for a **hard disk** is like waiting two months for a letter.",
    "Why not all as fast as L1? A cache bit (SRAM) needs 6 transistors, a RAM bit (DRAM) only 1 + a capacitor: fast memory is big and expensive, so there is little of it.",
]


def _cells(x, y, cols, rows, on=(), off=False, c=13, gap=3):
    b = ""
    for r in range(rows):
        for k in range(cols):
            hot = (k, r) in on
            fill = "#fff" if off else HL if hot else "#8fb3bf"
            st = ' stroke="#b0b0b0" stroke-dasharray="3 3"' if off else ""
            b += f'<rect x="{x + k * (c + gap)}" y="{y + r * (c + gap)}" width="{c}" height="{c}" rx="2" fill="{fill}"{st}/>'
    return b


def ramstore_svg(step):
    off = step >= 3
    b = frame(4, 4, 430, 236, "🧮 Memory (RAM)", size=16, bar=32)
    b += part(20, 64, 88, 56, "⚙️ CPU", kind="dark", size=15) + _cells(170, 50, 12, 5, {(2, 2)}, off, 17, 4)
    if not off:
        b += _a([(110, 92), (210, 92)], "hl", 2.4)
    b += _t(20, 178, "reads any byte, directly", 14, 700, INK, "start") + _t(20, 200, "⚡ ~100 ns    📏 tens of GB", 14, 400, INK, "start")
    if off:
        b += _t(20, 224, "🔌 power off: all lost ❌ (volatile)", 14, 700, BADC, "start")
    if step >= 2:
        b += frame(446, 4, 430, 236, "💾 Storage (SSD, disk)", "#8e3b00", size=16, bar=32)
        b += part(460, 64, 76, 56, "⚙️ CPU", kind="dark", size=14) + _a([(538, 92), (552, 92)], "grey", 1.8) + part(554, 64, 80, 56, "driver", "kernel", size=14, subsize=12)
        b += _a([(636, 92), (664, 92)], "hl", 2.4) + _cells(668, 50, 9, 5, {(k, 2) for k in range(9)}, False, 17, 4)
        b += _r(665, 89, 190, 23, ("none", HL), 3, 2.2)
        b += _t(460, 178, "reads and writes a block (4 KiB) at a time", 14, 700, INK, "start") + _t(460, 200, "🐢 µs to ms    📏 TBs", 14, 400, INK, "start")
        if off:
            b += _t(460, 224, "🔌 power off: kept ✅ (persistent)", 14, 700, OKC, "start")
    return svgfig(880, 244, b, "RAM: the CPU reads any byte; storage: the CPU asks a driver for a whole block")


def hdd_svg(step):
    on = step >= 2
    c = HL if on else "#6b6b6b"
    b = _r(4, 4, 372, 300, ("#e1e1e1", "#9a9a9a"), 12, 1.6) + '<circle cx="154" cy="154" r="134" fill="#c3c3c3" stroke="#888" stroke-width="1.5"/>'
    for r in (112, 92, 72, 52):
        b += f'<circle cx="154" cy="154" r="{r}" fill="none" stroke="#9c9c9c" stroke-dasharray="2 4"/>'
    b += f'<circle cx="154" cy="154" r="92" fill="none" stroke="{HL if on else "#9c9c9c"}" stroke-width="{2.6 if on else 1}"/>' + '<circle cx="154" cy="154" r="20" fill="#959595"/>'
    b += _l(338, 262, 216, 86, c, 10, cap="round") + '<circle cx="330" cy="254" r="17" fill="#777"/>' + f'<rect x="206" y="76" width="16" height="16" rx="2" fill="{c}"/>'
    b += _t(268, 56, "head", 14, 700, c) + _t(356, 200, "arm", 14, 700, c, "end") + _t(70, 296, "platter", 14, 700, INK) + _t(154, 190, "spins 🔄", 12.5, 400, INK)
    return svgfig(380, 308, b, "a hard disk seen from above: the platter, the arm, the head")


def ssd_svg(step):
    b = _r(30, 40, 540, 140, ("#26332c", "#3a3a3a"), 6, 1)
    for i in range(14):
        if i != 3:
            b += f'<rect x="32" y="{50 + i * 9}" width="20" height="6" fill="{HL if step == 3 else GOLD}"/>'
    b += '<circle cx="550" cy="110" r="9" fill="#fff" stroke="#888"/>'
    b += part(70, 64, 100, 90, "controller", on=step == 2, kind="dark", size=14)
    b += part(186, 74, 60, 70, "DRAM", kind="slot", size=12.5)
    for i in range(2):
        b += part(262 + i * 136, 58, 124, 102, "NAND flash", on=step == 1, kind="slot", size=14)
    b += _t(120, 26, "a small CPU", 13.5, 400, HL if step == 2 else MUTED, it=True) + _t(390, 26, "the bits live here", 13.5, 400, HL if step == 1 else MUTED, it=True)
    b += _t(70, 206, "M.2 connector (M key)", 13.5, 400, HL if step == 3 else MUTED, "start", it=True) + _t(450, 206, "22 × 80 mm (M.2 2280)", 13.5, 400, MUTED, it=True)
    return svgfig(580, 214, b, "an M.2 NVMe SSD seen from above")


def m2_svg():
    def card(y, keys, name, speed):
        b = f'<path d="M64,{y} h276 a12,12 0 0 1 12,12 v60 a12,12 0 0 1 -12,12 h-276 z" fill="#26332c"/>'
        cut = {"B": (2, 3), "M": (8, 9)}
        gone = {k2 for k in keys for k2 in cut[k]}
        for i in range(12):
            if i not in gone:
                b += f'<rect class="keep" x="64" y="{y + 4 + i * 6.8:.1f}" width="20" height="5" fill="{GOLD}"/>'
        b += f'<rect class="keep" x="104" y="{y + 18}" width="58" height="48" rx="3" fill="{NAVY}"/>' + "".join(f'<rect class="keep" x="{176 + j * 76}" y="{y + 12}" width="66" height="60" rx="3" fill="#555"/>' for j in range(2))
        b += f'<circle cx="334" cy="{y + 42}" r="7" fill="#fff"/>'
        return b
    def keys(y, ks):
        return "".join(hp(("bkey" if k == "B" else "mkey") + " keys", f'<rect x="60" y="{y + 3 + (2 if k == "B" else 8) * 6.8:.1f}" width="16" height="13" fill="#fff" stroke="{HL}" stroke-width="1.6"/>' + _t(52, y + 14 + (2 if k == "B" else 8) * 6.8, f"{k} key", 13, 700, HL, "end"),
                          "The **B key**: a notch at pins 12 - 19; B + M on one card: usually SATA." if k == "B" else "The **M key**: a notch at pins 59 - 66; M alone: NVMe (PCIe x4).") for k in ks)
    b = hp("sata", card(6, "BM", "", "") + _t(372, 44, "M.2 SATA SSD", 15, 700, HL, "start") + _t(372, 66, "SATA: ~550 MB/s", 14, 400, INK, "start"), "An **M.2 SATA SSD**: the M.2 shape, but the old SATA protocol: ~550 MB/s.") + keys(6, "BM")
    b += hp("nvme", card(110, "M", "", "") + _t(372, 148, "M.2 NVMe SSD", 15, 700, HL, "start") + _t(372, 170, "PCIe x4: 7 - 14 GB/s", 14, 400, INK, "start"), "An **M.2 NVMe SSD**: the same shape, NVMe over PCIe x4: 7 - 14 GB/s.") + keys(110, "M")
    return svgfig(600, 200, b, "two M.2 cards: B + M key (SATA) and M key (NVMe)")


SPEEDS = [("🐢 hard disk", 0.25, "0.25 GB/s"), ("🔌 SATA SSD", 0.55, "0.55 GB/s"), ("⚡ NVMe, PCIe 3.0", 3.5, "3.5 GB/s"), ("⚡ NVMe, PCIe 4.0", 7, "7 GB/s"),
          ("⚡ NVMe, PCIe 5.0", 14, "14 GB/s"), ("🧮 RAM, DDR5", 96, "96 GB/s, off the chart")]
assert 6000e6 * 8 * 2 / 1e9 == 96.0


SPEED_X = ["A **hard disk**: in order ~0.25 GB/s; small random pieces far slower (the arm must move).", "A **SATA SSD**: flash, but the old SATA link stops it at ~0.55 GB/s.",
           "**NVMe on PCIe 3.0 x4**: 4 lanes of ~1 GB/s.", "**NVMe on PCIe 4.0 x4**: 4 lanes of ~2 GB/s: most SSDs today.", "**NVMe on PCIe 5.0 x4**: 4 lanes of ~4 GB/s.",
           "**RAM** (DDR5-6000, two channels): 6000 MT/s × 8 bytes × 2 = 96 GB/s, and a latency hundreds of times lower."]


def speeds_svg():
    b = ""
    for i, (n, v, t) in enumerate(SPEEDS):
        y = 6 + i * 38
        ram = i == 5
        g = _r(4, y, 870, 30, ("#ffffff", "#ffffff"), 4, 1) + _t(190, y + 19, n, 14.5, 700, INK, "end") + bar(204, y + 4, 520, min(v, 15), 15, 20, NAVY, ram).replace("<rect ", '<rect class="keep" ')
        if ram:
            g += f'<path d="M716,{y + 2} l8,12 l-8,12" fill="none" stroke="#fff" stroke-width="3"/>'
        g += _t(204 + 520 * min(v, 15) / 15 + 10 if not ram else 720, y + 19 if not ram else y + 42, t, 14, 700, HL if ram else INK, "start" if not ram else "end")
        b += hp(f"sp{i}", g, SPEED_X[i])
    return svgfig(880, 252, b, "sequential read speed, in GB/s")


LSBLK = """$ lsblk
NAME         MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vda          253:0    0   26M  1 disk
└─vda1       253:1    0   25M  1 part
nvme0n1      259:0    0   10G  0 disk
├─nvme0n1p1  259:2    0  9.9G  0 part /
└─nvme0n1p15 259:3    0   99M  0 part /boot/efi
nvme1n1      259:1    0   10G  0 disk /sessions
$ lsblk -d -o NAME,SIZE,ROTA,TRAN,MODEL
NAME    SIZE ROTA TRAN   MODEL
vda      26M    1
nvme0n1  10G    0 nvme   Apple Virtual NVMe Controller
nvme1n1  10G    0 nvme   Apple Virtual NVMe Controller"""

page = chapter("storage", "Memory and storage", "Small and fast, or large and slow; lost at power off, or kept", 16)
page("hierarchy", "The memory hierarchy", "Small and fast close to the CPU", J(
    scene("The memory hierarchy", "If an access to L1 took one second, how long would the others take? (a log scale)", [("levels", [(x, pyramid_svg(sh_, nw), None) for (sh_, nw), x in zip(((4, None), (5, 4), (6, 5), (7, 6), (7, None)), PYR_X)])], cap=300),
))
page("ramstore", "RAM or storage?", "Two different jobs", J(
    scene("RAM or storage?", "Then switch the power off.", [("RAM, storage", [(x, ramstore_svg(i + 1), None) for i, x in enumerate([
        "**RAM**: the CPU reads **any byte**, directly, in about 100 ns.",
        "**Storage**: the CPU asks a **driver** for a whole **block** (4 KiB), in microseconds to milliseconds.",
        "🔌 **Power off**: the RAM loses everything (*volatile*), the disk keeps its data (*persistent*)."])])], cap=250),
    quiz("You bought a 1 TB disk. Why does Linux show `931G`?", ["the disk is broken", "1 TB = 10¹² bytes; Linux counts in GiB (2³⁰ bytes): 10¹² / 2³⁰ ≈ 931", "the file system takes 69 GB", "the partition table"], 1,
         "Makers count **TB** = 10¹² bytes, Linux counts **TiB** = 2⁴⁰ bytes: 1 TB ≈ 0.91 TiB = 931 GiB, shown as `931G`."),
))
page("drives", "Hard disks and SSDs", "Platters that spin, or flash memory", J(
    scene("Inside the drives", "A hard disk (HDD) or a solid state drive (SSD).", [
        ("💿 HDD", [(x, hdd_svg(i + 1), None) for i, x in enumerate([
            "Metal or glass **platters**, covered with magnetic material, spin at 5400 - 7200 rotations per minute; a moving **arm** has a read / write **head** for each side.",
            "🐢 To read, the arm moves to the track and waits for the data to pass under it: **milliseconds**. In order (*sequential*) 100 - 280 MB/s; small pieces all over the disk: very slow.",
            "💰 The cheapest per TB, 📦 up to 30 TB and more: backups, NAS, data centers. ⚠️ Moving parts: an HDD does not like shocks."])]),
        ("⚡ SSD", [(x, ssd_svg(i + 1), None) for i, x in enumerate([
            "**NAND flash** chips keep the bits as electric charge: any block in **microseconds**; silent, small, shock resistant.",
            "A **controller** (a small CPU) manages them: it spreads the writes (*wear leveling*); `TRIM`: the OS tells it which blocks are free. The DRAM holds the map from block numbers to places in the flash; cheaper SSDs borrow RAM from the PC (*HMB*).",
            "⚠️ The cells **wear out** after many writes: SLC (1 bit per cell), MLC (2), TLC (3), QLC (4): more bits, cheaper, slower, wears faster. The warranty gives the *TBW* (terabytes written), e.g. 600 TBW for a 1 TB TLC SSD."])]),
    ], cap=310),
))
page("interfaces", "Storage interfaces", "How it talks, and what you plug in", J(
    p("Two separate questions: how it talks (the **protocol**), and what you plug in (the **shape**)."),
    table(["protocol · shape", "🗄️ drive + cable", "📏 M.2 card", "📌 soldered", "💳 removable"], [
        ("🔌 **SATA** (2003), made for HDDs, ~550 MB/s", "HDDs, 2.5\" SSDs", "M.2 SATA SSD", "-", "-"),
        ("⚡ **NVMe** over PCIe, made for flash, 7 - 14 GB/s", "U.2 (servers)", "**most new SSDs**", "some laptops", "-"),
        ("📱 **eMMC** (old), **UFS** (new), up to ~4 GB/s", "-", "-", "phones, cheap laptops", "-"),
        ("💳 **SD**, **USB**, 0.1 - 1 GB/s", "-", "-", "-", "SD card, USB stick")]),
    p("NVMe talks to the CPU over PCIe, with many queues in parallel: made for fast flash. The same **M.2** shape carries SATA **or** NVMe: look at the notches (*keys*)."),
    explore("M.2 cards: click a card or a notch", "The same shape, two protocols.", m2_svg(), [
        ("Two M.2 cards: same size, same screw, very different speeds.", "sata nvme"), ("**B + M** key: two notches, usually a SATA SSD.", "bkey sata"),
        ("**M** key: one notch, an NVMe SSD on PCIe x4.", "mkey nvme")]),
    p("M.2 is a shape and a slot, not a speed: 22 mm wide, several lengths (2242, 2260, **2280**). Check the slot too: it may take NVMe only."),
))
page("speed", "How fast?", "Sequential read speed, in GB/s", J(
    explore("How fast?", "Sequential read speed, in GB/s; click a bar.", speeds_svg(), [(SPEED_X[i], f"sp{i}") for i in range(6)]),
    p("An NVMe SSD reads in order 15 - 50 times faster than a hard disk, small random pieces thousands of times faster. RAM is still faster, and its *latency* (the time to the first byte) is hundreds of times lower."),
))
page("practice", "Cheat sheet and practice", "Storage in Linux", J(
    J(table(["Name", "Disk"], [("`/dev/sda`", "🔌 SATA, USB (disks `a`, `b`, ...)"), ("`/dev/nvme0n1`", "⚡ NVMe (controller 0, namespace 1)"), ("`/dev/mmcblk0`", "💳 SD card, eMMC"), ("`/dev/vda`", "📦 a virtual disk in a VM")]) +
        p("Partitions: `sda1`, `nvme0n1p1`, `mmcblk0p1`. `ROTA` 1 = rotating (HDD); `TRAN` = the interface; a virtual disk may report anything (`vda`)."),
        ""),
    hx("`lsblk` on the lab VM", "Click a line, a column or a disk.", LSBLK, disks_pic(), [
        (3, None, "s3 vda", "`vda`: a 26M virtual disk; `RO 1`: read only."), (4, None, "s4 vda1", "`vda1`: its partition."),
        (5, None, "s5 nvme0", "`nvme0n1`: the system disk, 10G; `MAJ:MIN 259:0`: the numbers of its block device."),
        (6, None, "s6 p1", "`nvme0n1p1`: partition 1, 9.9G, mounted on `/`."), (7, None, "s7 p15", "`nvme0n1p15`: partition 15, 99M, the EFI partition on `/boot/efi`."),
        (8, None, "s8 nvme1 nvme1p", "`nvme1n1`: the second disk, no partitions, mounted whole on `/sessions`."),
        (10, "ROTA", "srota rota", "`ROTA`: 1 = rotating (a hard disk), 0 = flash."), (10, "TRAN", "stran rota", "`TRAN`: the interface: `nvme`, `sata`, `usb` ..."),
        (10, "MODEL", "smodel", "`MODEL`: what the disk says it is."),
        (11, None, "s11 vda rota", "`vda`: ROTA 1 and no TRAN: a virtual disk may report anything."),
        (12, None, "s12 nvme0", "`nvme0n1`: not rotating, NVMe, a virtual NVMe controller."), (13, None, "s13 nvme1", "`nvme1n1`: the same kind.")],
       [("Three disks: `vda`, `nvme0n1`, `nvme1n1`.", "s3 s5 s8 vda nvme0 nvme1"),
        ("Their partitions and where they are mounted: `/`, `/boot/efi`, `/sessions`.", "s4 s6 s7 s8 vda1 p1 p15 nvme1p"),
        ("`-d -o ...`: only the disks; `ROTA` 0 = flash, `TRAN` = the interface.", "srota stran s11 s12 s13 rota")]),
    cheat([("`lsblk`", "the disks, their partitions, where they are mounted"), ("`lsblk -d -o NAME,SIZE,ROTA,TRAN,MODEL`", "only the disks: rotating or not, the interface, the model"),
           ("`df -h`", "how full each mounted file system is"), ("`ls -l /dev/nvme*`", "the block devices (`b`)")]),
    term("hw-storage", "The lab VM: its disks", cmds=("lsblk",)),
))


# ================================================================ 06 the chipset
def dev(x, y, t, on=False, w=140, h=46):
    return part(x, y, w, h, t, on=on, kind="slot", size=14)


def old_pc_svg(step):
    nb, sb = step in (2, 4), step in (3, 4)
    b = part(220, 4, 160, 58, "⚙️ CPU", kind="dark", size=16)
    b += wire(300, 62, 300, 124, thick=True) + lbl(312, 98, "front side bus", 13, MUTED, "start")
    b += part(204, 124, 192, 70, "northbridge", "memory controller", on=nb, size=16)
    b += wire(396, 159, 452, 159, nb, True) + dev(452, 136, "🧮 RAM", nb) + wire(204, 159, 148, 159, nb, True) + dev(8, 136, "🎮 graphics", nb)
    b += wire(300, 194, 300, 252)
    b += part(204, 252, 192, 70, "southbridge", "slow I/O", on=sb, size=16)
    b += wire(204, 287, 148, 287, sb) + dev(8, 264, "🔌 USB, audio", sb) + wire(396, 287, 452, 287, sb) + dev(452, 264, "💾 disks, BIOS", sb)
    if step == 4:
        b += _r(190, 112, 220, 222, ("none", HL), 12, 2, True) + lbl(300, 346, "the chipset", 14, HL, w=700, it=False)
    return svgfig(600, 354, b, "a PC of the 2000s: the CPU, the northbridge and the southbridge")


def modern_cpu_svg(step):
    nb, on3 = step >= 2, step >= 3
    b = _r(120, 4, 360, 222, PKG, 10, 1.6) + _t(132, 24, "⚙️ CPU package (what you put in the socket)", 13, 700, "#555", "start")
    b += part(136, 36, 152, 74, "🏎️ cores", "and caches", kind="dark", size=15) + part(312, 36, 152, 74, "🌱 cores", "and caches", kind="dark", size=15)
    b += wire(212, 110, 212, 126) + wire(388, 110, 388, 126)
    b += part(136, 126, 328, 84, "the northbridge", "🧮 memory controller · 🛣️ PCIe · 🖥️ display", on=nb, size=16, subsize=13)
    b += wire(136, 168, 112, 168, on3, True) + wire(112, 130, 112, 200, on3, True)
    b += dev(4, 108, "🧮 RAM", on3, 108, 44) + dev(4, 160, "🎮 GPU x16", on3, 108, 44)
    b += wire(464, 168, 488, 168, on3, True) + wire(488, 130, 488, 200, on3, True)
    b += dev(488, 108, "💾 SSD x4", on3, 108, 44) + dev(488, 160, "🔌 USB4", on3, 108, 44)
    b += wire(300, 210, 300, 280) + lbl(312, 252, "one link", 13, MUTED, "start")
    b += part(210, 280, 180, 60, "chipset", "the old southbridge", kind="slot", size=15)
    return svgfig(600, 346, b, "a CPU package today: the cores and the northbridge in the same package")


def new_pc_svg(step):
    s1, s2, s3 = step == 1, step == 2, step == 3
    b = part(200, 4, 220, 96, "⚙️ CPU", "cores + northbridge", kind="dark", size=16)
    b += wire(200, 28, 152, 28, s1, True) + dev(8, 4, "🧮 RAM", s1) + wire(200, 76, 152, 76, s1, True) + dev(8, 54, "🎮 GPU x16", s1)
    b += wire(420, 28, 468, 28, s1, True) + dev(468, 4, "💾 SSD x4", s1) + wire(420, 76, 468, 76, s1, True) + dev(468, 54, "🔌 USB4", s1)
    b += wire(310, 100, 310, 200, s2, True)
    b += _t(324, 128, "one link", 13.5, 700, HL if s2 else MUTED, "start") + _t(324, 148, "Intel: DMI 4.0 x4 / x8", 13, 400, HL if s2 else MUTED, "start") + _t(324, 166, "AMD: PCIe 4.0 x4", 13, 400, HL if s2 else MUTED, "start")
    b += part(220, 200, 180, 60, "chipset", "Intel PCH, AMD B850 ...", on=s2, size=15, subsize=12)
    b += wire(220, 230, 152, 230, s3) + dev(8, 206, "🔌 USB, SATA", s3) + wire(400, 230, 468, 230, s3) + dev(468, 206, "💾 more M.2", s3)
    b += wire(270, 260, 270, 310, s3) + wire(270, 310, 152, 310, s3) + dev(8, 286, "🌐 Wi-Fi, LAN", s3)
    b += wire(350, 260, 350, 310, s3) + wire(350, 310, 468, 310, s3) + dev(468, 286, "🔊 audio, x1", s3)
    return svgfig(616, 338, b, "a PC today: the fast parts on the CPU, the rest behind the chipset")


def pipe(x1, y1, x2, y2, gbs, on, n=4):
    c = HL if on else "#c3c9cc"
    b = _l(x1, y1, x2, y2, c, gbs * 2.4, cap="round")
    if on:
        for k in range(n):
            t = (k + .5) / n
            b += f'<rect x="{x1 + (x2 - x1) * t - 4:.1f}" y="{y1 + (y2 - y1) * t - 4:.1f}" width="8" height="8" rx="1.5" fill="#fff"/>'
    return b


def dataflow_svg(step):
    d, c = step == 1, step >= 2
    b = part(764, 4, 112, 236, "⚙️ CPU", "+ RAM", kind="dark", size=16)
    b += dev(4, 6, "💾 SSD A", d, 150, 44) + pipe(162, 28, 756, 28, 7, d, 10)
    b += _t(300, 72, "✅ its own link: 7 GB/s, full speed", 14.5, 700, HL if d else MUTED, "start")
    b += dev(4, 108, "💾 SSD B", c, 150, 44) + dev(4, 188, "💾 SSD C", c, 150, 44)
    b += pipe(162, 130, 386, 164, 7, c, 3) + pipe(162, 210, 386, 180, 7, c, 3)
    b += part(392, 140, 120, 64, "chipset", "+ USB, LAN", on=c, size=15)
    b += pipe(520, 172, 756, 172, 8, c, 4)
    b += _t(540, 222, "⚠️ one shared link: ~8 GB/s", 14.5, 700, HL if c else MUTED, "start")
    b += _t(170, 246, "7 + 7 = 14 GB/s in ⏳ waits", 14, 700, HL if c else MUTED, "start")
    return svgfig(880, 254, b, "two ways from the SSDs to the CPU: a direct link, or through the chipset")


def board_svg(step):
    g, m, ch = step == 2, step == 3, step >= 4
    b = _r(4, 4, 592, 348, PCB, 8, 1.6)
    b += part(264, 20, 128, 116, "⚙️ CPU", kind="dark", size=17)
    for i in range(4):
        b += f'<rect x="{428 + i * 18}" y="16" width="10" height="104" rx="2" fill="#444"/>'
    b += _t(462, 140, "RAM", 13, 700, "#555")
    b += part(474, 222, 100, 80, "chipset", on=ch, size=15)
    b += _l(324, 136, 324, 222, HL if g else "#8c9a9f", 4 if g else 2) + _l(280, 136, 222, 176, HL if m else "#8c9a9f", 4 if m else 2)
    b += _l(524, 222, 392, 104, "#8c9a9f", 2, "6 5") + _l(474, 256, 300, 278, HL if ch else "#8c9a9f", 3.5 if ch else 2, "6 5") + _l(500, 302, 420, 318, HL if ch else "#8c9a9f", 3.5 if ch else 2, "6 5")
    b += f'<rect x="40" y="172" width="180" height="20" rx="2" fill="{HL if m else "#333"}"/>' + _t(48, 162, "M.2 #1: CPU", 14, 700, HL if m else INK, "start")
    b += f'<rect x="24" y="224" width="420" height="18" rx="2" fill="{HL if g else "#333"}"/>' + _t(32, 214, "PCIe x16 #1: CPU, all 16 lanes", 14, 700, HL if g else INK, "start")
    b += f'<rect x="120" y="272" width="180" height="20" rx="2" fill="{HL if ch else "#777"}"/>' + _t(128, 262, "M.2 #2: chipset", 14, 700, HL if ch else "#555", "start")
    b += f'<rect x="24" y="320" width="420" height="18" rx="2" fill="{HL if ch else "#777"}"/>' + _t(32, 310, "PCIe x16 size #2: chipset, only x4", 14, 700, HL if ch else "#555", "start")
    return svgfig(600, 356, b, "a motherboard: the slots wired to the CPU and the ones behind the chipset")


page = chapter("chipset", "The chipset", "Northbridge, southbridge and where they are today", 10)
page("bridges", "Northbridge and southbridge", "From 2005 to today", J(
    scene("The chipset, then and now", "How a PC was built 20 years ago, and where those chips are today.", [
        ("2005", [(x, old_pc_svg(i + 1), None) for i, x in enumerate([
            "The CPU only computes; two chips around it do the rest. The names come from the block diagram: the CPU drawn at the top, \"north\".",
            "The **northbridge** (north = close to the CPU): the fast parts, 🧮 RAM and 🎮 the graphics card. Every byte from RAM went through it: one more chip on the way.",
            "The **southbridge**: the slow parts: 🔌 USB, 💾 disks, 🔊 audio, 🌐 network, the BIOS.",
            "The two together: the **chipset**."])]),
        ("today: the CPU", [(x, modern_cpu_svg(i + 1), None) for i, x in enumerate([
            "The package holds one or more pieces of silicon: the cores and the *uncore* (everything that is not a core).",
            "The **northbridge moved inside** the CPU package: one chip less between the CPU and RAM (AMD since 2003, Intel since 2008). Intel: *System Agent*, now the *SoC tile*; AMD Ryzen: the *I/O die*. Linux still sees it: the `Host bridge` at `00:00.0` in `lspci`.",
            "RAM, the graphics card, the first SSD and fast USB connect **directly** to it; everything slower goes through the chipset."])]),
        ("today: the chipset", [(x, new_pc_svg(i + 1), None) for i, x in enumerate([
            "The fast parts hang on the CPU: fast things need short paths.",
            "The **chipset** (the old southbridge) hangs on **one** link: Intel *Platform Controller Hub* (PCH), AMD B850, X870 ... The link is PCIe-like: ~8 GB/s (AMD, cheaper Intel boards) to ~16 GB/s (Intel Z boards).",
            "It adds more ports than the CPU has: USB, SATA, M.2, network, audio, small PCIe slots. Most laptops: the chipset is in the CPU package (Intel) or inside the chip (AMD); an SoC has no chipset."])]),
    ], cap=360),
))
page("flow", "Direct or through the chipset?", "How the data flows from the SSDs to the CPU", J(
    scene("From the SSDs to the CPU", "The pipes are as thick as their speed.", [("flow", [(x, dataflow_svg(i + 1), None) for i, x in enumerate([
        "The first M.2 slot is wired to the CPU: a link only for this SSD.",
        "The other M.2 slots, USB, network: all behind the chipset, all on one link."])])], cap=260),
    quiz("SSD B and SSD C could read 7 GB/s each. Together, through the chipset, they read only ~8 GB/s. Why?",
         ["the SSDs slow down when they are hot", "the slowest link on the path decides: both share the chipset's ~8 GB/s link to the CPU", "the RAM is too slow", "NVMe cannot read two disks at once"], 1,
         "Two SSDs, one ~8 GB/s link above them: the narrowest pipe wins."),
))
page("slot", "Which slot?", "Put the fast parts on the slots wired to the CPU", J(
    scene("Which slot?", "The slots look the same, but are wired to different chips.", [("slots", [(x, board_svg(i + 1), None) for i, x in enumerate([
        "A long slot is not always a fast slot: an x16 slot may have only 4 lanes wired.",
        "🎮 The graphics card: the **first** x16 slot, closest to the CPU; the GPU needs the most bandwidth, 16 lanes straight to the CPU.",
        "💾 The system SSD: the **first** M.2 slot; it is read all the time: its own link, no sharing.",
        "The others hang on the chipset: fine for a second disk, Wi-Fi, a sound card. 📖 The motherboard manual has a table: for each slot, CPU or chipset, and how many lanes."])])], cap=360),
))


# ================================================================ 07 communication
def linkmap_svg(on=()):
    O = lambda k: k in on
    b = _r(4, 4, 682, 320, ("none", "#b5bfc3"), 12, 1.4, True) + _t(800, 150, "outside the box", 13, 400, MUTED, it=True)
    b += part(284, 14, 176, 130, "⚙️ CPU", "with the northbridge", kind="dark", size=17, subsize=13)
    b += part(284, 214, 176, 56, "chipset", size=15)

    def ln(x1, y1, x2, y2, k, name, dx=0, dy=-9):
        return wire(x1, y1, x2, y2, O(k), True) + lbl((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, name, 13, HL if O(k) else MUTED, w=700, it=False)
    b += ln(162, 40, 284, 40, "mem", "DDR5") + ln(162, 118, 284, 118, "pcie", "PCIe x4") + ln(460, 40, 540, 40, "pcie", "PCIe x16")
    b += ln(372, 144, 372, 214, "pcie", "DMI / PCIe", 48, 5) + ln(460, 242, 540, 242, "pcie", "PCIe x1") + ln(162, 226, 284, 226, "usb", "USB")
    b += wire(284, 258, 230, 258, O("sata"), True) + wire(230, 258, 230, 290, O("sata"), True) + ln(230, 290, 162, 290, "sata", "SATA", 0, -9)
    b += ln(670, 40, 760, 40, "screen", "HDMI / DP") + wire(670, 242, 760, 242, O("net"), True)
    b += lbl(715, 232, "Ethernet,", 13, HL if O("net") else MUTED, w=700, it=False) + lbl(715, 262, "Wi-Fi", 13, HL if O("net") else MUTED, w=700, it=False)
    for x, y, t, k, ww in ((12, 14, "🧮 RAM", "mem", 150), (12, 92, "💾 NVMe SSD", "pcie", 150), (12, 200, "🔌 USB ports", "usb", 150), (12, 266, "💾 SATA disk", "sata", 150),
                           (540, 14, "🎮 GPU", "pcie", 130), (540, 216, "📶 network card", "net", 130), (760, 14, "🖥️ monitor", "screen", 116), (760, 216, "🌐 router", "net", 116)):
        b += part(x, y, ww, 52, t, on=O(k), kind="slot", size=14.5)
    return svgfig(880, 330, b, "the links in a PC")


def lanes_svg():
    def bits(x, y, s, c, sz=8):
        return "".join(f'<rect x="{x + i * (sz + 2)}" y="{y}" width="{sz}" height="{sz}" rx="1.5" fill="{c if ch == "1" else "#fff"}" stroke="{c}" stroke-width="1"/>' for i, ch in enumerate(s))
    b = _t(210, 18, "serial: one lane = a pair of wires each way", 14, 700, INK)
    b += part(4, 30, 56, 96, "A", kind="dark", size=16) + part(360, 30, 56, 96, "B", kind="dark", size=16)
    b += _a([(62, 62), (356, 62)], "hl", 2.2) + _a([(358, 96), (64, 96)], "hl", 2.2) + bits(84, 46, "0110100111010010", HL) + bits(120, 102, "1101001011", HL)
    b += _t(670, 18, "x4: 4 lanes side by side, 4 × the speed", 14, 700, INK)
    b += part(464, 30, 56, 96, "A", kind="dark", size=16) + part(820, 30, 56, 96, "B", kind="dark", size=16)
    for i, st in enumerate(("0110100111010010", "1011001110100101", "1100101001101101", "0011011010011010")):
        y = 44 + i * 24
        b += _a([(522, y), (816, y)], "hl", 1.6) + _a([(816, y + 8), (522, y + 8)], "lgrey", 1) + bits(544, y - 9, st, HL, 6)
    return svgfig(880, 132, b, "a serial link with one lane, and an x4 link")


def pcie_tree_svg(step):
    a, bb = step == 1, step == 2
    ink = lambda on: HL if on else "#9aa5a9"

    def lanes(x, y0, y1, n, on):
        g = 5
        x0 = x - (n - 1) * g / 2
        out = "".join(_l(x0 + i * g, y0, x0 + i * g, y1, ink(on), 2) for i in range(n))
        return out + _t(x + (n - 1) * g / 2 + 8, (y0 + y1) / 2 + 5, "x" + str(n), 14, 700, HL if on else MUTED, "start", mono=True)
    b = part(4, 4, 592, 64, "⚙️ CPU", "the root complex starts the links", kind="dark", size=16, subsize=13)
    b += lanes(70, 68, 140, 16, a) + lanes(222, 68, 140, 4, a) + lanes(450, 68, 140, 4, a or bb)
    b += part(4, 140, 140, 56, "🎮 GPU", on=a, kind="slot", size=15) + part(170, 140, 112, 56, "💾 SSD", on=a, kind="slot", size=15)
    b += part(316, 140, 280, 56, "chipset", "a PCIe switch", on=bb, size=15)
    b += lanes(354, 196, 264, 1, bb) + lanes(450, 196, 264, 1, bb) + lanes(540, 196, 264, 4, bb)
    b += part(316, 264, 82, 56, "📶 Wi-Fi", on=bb, kind="slot", size=13.5) + part(410, 264, 82, 56, "🌐 LAN", on=bb, kind="slot", size=13.5) + part(504, 264, 92, 56, "💾 SSD 2", on=bb, kind="slot", size=13.5)
    return svgfig(600, 326, b, "PCIe: a tree of point-to-point links, the CPU at the root")


LSPCI_TV = """$ lspci -tv
-[0000:00]-+-00.0  Intel Corporation Core Ultra Processors (Series 3) PTL-H12Xe
           +-02.0  Intel Corporation Panther Lake [Arc B390]
           +-06.0-[01]----00.0  Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less)
           +-07.0-[02-2b]--
           +-07.1-[2c-55]--
           +-07.2-[56-7f]--
           +-07.3-[80-a9]--
           +-0b.0  Intel Corporation Core Ultra Processors (Series 3) NPU
           +-0d.0  Intel Corporation Core Ultra Processors (Series 3) Type-C Subsystem xHCI
           +-14.3  Intel Corporation Core Ultra Processors (Series 3) CNVi Wi-Fi
           \\-1f.5  Intel Corporation Core Ultra Processors (Series 3) SPI (flash) Controller"""
TV_STEPS = [("Bus `00`: the GPU, the NPU, USB, Wi-Fi, all **inside the SoC**; a laptop has no separate chipset.", {2: ["[0000:00]", "00.0"], 3: ["02.0"], 9: ["0b.0"], 10: ["0d.0"], 11: ["14.3"], 12: ["1f.5"]}),
            ("`06.0` is a **root port**, a link out of the chip; behind it, bus `01`: the M.2 SSD.", {4: ["06.0-[01]", "Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less)"]}),
            ("4 empty root ports for the USB-C sockets: buses `02` to `a9` wait for devices plugged in later.", {5: ["07.0-[02-2b]"], 6: ["07.1-[2c-55]"], 7: ["07.2-[56-7f]"], 8: ["07.3-[80-a9]"]})]

PCIE_GEN = [("3.0", 2010, 1), ("4.0", 2017, 2), ("5.0", 2019, 4), ("6.0", 2022, 8), ("7.0", 2025, 16)]


def pcie_table():
    rows = []
    for g, y, v in PCIE_GEN:
        x4 = f"**{v * 4} 💾**" if g == "4.0" else str(v * 4)
        x16 = f"**{v * 16} 🎮**" if g == "5.0" else str(v * 16)
        rows.append((f"**{g}**", str(y), str(v), x4, x16))
    return table(["PCIe", "year", "x1", "x4", "x16"], rows)


def usb_tree_svg(step):
    c, d, h = step == 1, step == 2, step == 3
    b = part(4, 4, 120, 70, "⚙️ CPU", kind="dark", size=16) + wire(124, 39, 200, 39, c, True) + lbl(162, 30, "PCIe", 13, HL if c else MUTED, w=700, it=False)
    b += part(200, 4, 240, 70, "USB controller", "xHCI, with its root hub", on=c, size=15)
    b += wire(260, 74, 74, 156, d) + wire(320, 74, 264, 156, d) + wire(380, 74, 462, 156, h)
    b += part(4, 156, 140, 60, "⌨️ keyboard", "12 Mb/s", on=d, kind="slot", size=14) + part(184, 156, 160, 60, "💾 USB stick", "10 Gb/s", on=d, kind="slot", size=14)
    b += part(392, 156, 140, 60, "🔀 hub", "480 Mb/s", on=h, size=14)
    b += wire(430, 216, 352, 270, h) + wire(494, 216, 512, 270, h)
    b += part(280, 270, 140, 60, "🖱️ mouse", "12 Mb/s", on=h, kind="slot", size=14) + part(440, 270, 150, 60, "📷 webcam", "480 Mb/s", on=h, kind="slot", size=14)
    return svgfig(600, 336, b, "USB: a tree of devices behind one controller")


LSUSB = """$ lsusb
Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
Bus 002 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub
Bus 003 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
Bus 003 Device 002: ID 32ac:0002 Framework HDMI Expansion Card
Bus 003 Device 004: ID 32ac:001c Framework Laptop Webcam Module (2nd Gen)
Bus 003 Device 005: ID 27c6:609c Shenzhen Goodix Technology Co.,Ltd. Goodix Fingerprint USB Device
Bus 004 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub
$ lsusb -t
/:  Bus 001.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/1p, 480M
/:  Bus 002.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/4p, 20000M/x2
/:  Bus 003.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/10p, 480M
    |__ Port 002: Dev 002, If 0, Class=Billboard, Driver=[none], 12M
    |__ Port 002: Dev 002, If 1, Class=Human Interface Device, Driver=usbhid, 12M
    |__ Port 006: Dev 004, If 0, Class=Video, Driver=uvcvideo, 480M
    |__ Port 006: Dev 004, If 1, Class=Video, Driver=uvcvideo, 480M
    |__ Port 006: Dev 004, If 2, Class=Application Specific Interface, Driver=[none], 480M
    |__ Port 007: Dev 005, If 0, Class=Vendor Specific Class, Driver=[none], 12M
/:  Bus 004.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/2p, 20000M/x2"""
USB_STEPS = [("4 buses: the 2 USB controllers of `lspci`, each with a USB 2.0 and a USB 3 **root hub**.", {2: ["2.0 root hub"], 3: ["3.0 root hub"], 4: ["2.0 root hub"], 8: ["3.0 root hub"]}),
             ("`ID` = maker:product; the webcam and the fingerprint reader are **inside** the laptop, on USB.", {5: ["32ac:0002", "Framework HDMI Expansion Card"], 6: ["Framework Laptop Webcam Module (2nd Gen)"], 7: ["Goodix Fingerprint USB Device"]}),
             ("`480M` = USB 2.0, `12M` is enough for a keyboard; `20000M/x2` = **2 lanes** of 10 Gb/s.", {10: ["480M"], 11: ["20000M/x2"], 12: ["480M"], 13: ["12M"], 15: ["480M"], 18: ["12M"], 19: ["20000M/x2"]}),
             ("A driver per **interface**: `uvcvideo` = the camera; *Billboard* = the HDMI card (DisplayPort over USB-C).", {13: ["Class=Billboard"], 14: ["Driver=usbhid"], 15: ["Driver=uvcvideo"], 16: ["Driver=uvcvideo"]})]

USB_SPEEDS = [("USB 2.0", "Hi-Speed", 1, 0.48), ("USB 3.2 Gen 1", "USB 3.0, \"USB 5Gbps\"", 1, 5), ("USB 3.2 Gen 2", "USB 3.1, \"USB 10Gbps\"", 1, 10),
              ("USB 3.2 Gen 2x2", "\"USB 20Gbps\"", 2, 10), ("USB4", "\"USB 40Gbps\", Thunderbolt 4", 2, 20), ("USB4 v2", "\"USB 80Gbps\", Thunderbolt 5", 2, 40)]


def gbps(x):
    return f"{int(x * 1000)} Mb/s" if x < 1 else f"{x:g} Gb/s"


def buses_svg(step):
    c1, c2, c3 = step == 1, step == 2, step == 3
    b = part(200, 110, 160, 90, "🔌 microcontroller", "Arduino, ESP32", kind="dark", size=15, subsize=13)
    b += wire(280, 110, 280, 70, c1) + wire(80, 70, 480, 70, c1) + wire(80, 70, 80, 52, c1) + wire(480, 70, 480, 52, c1)
    b += part(4, 4, 152, 48, "🌡️ sensor 0x48", on=c1, kind="slot", size=13.5) + part(404, 4, 152, 48, "🧭 sensor 0x68", on=c1, kind="slot", size=13.5)
    b += lbl(280, 62, "I²C", 14, HL if c1 else MUTED, w=700, it=False)
    b += wire(200, 160, 124, 160, c2, True) + part(4, 136, 120, 48, "💾 flash", on=c2, kind="slot", size=14) + lbl(162, 150, "SPI", 14, HL if c2 else MUTED, w=700, it=False)
    b += wire(360, 160, 436, 160, c3) + part(436, 136, 120, 48, "💻 laptop", on=c3, kind="slot", size=14) + lbl(398, 150, "UART", 14, HL if c3 else MUTED, w=700, it=False)
    b += wire(280, 200, 280, 246) + part(220, 246, 120, 44, "💡 LED", kind="slot", size=14) + lbl(312, 228, "GPIO", 14, MUTED, "start", w=700, it=False)
    return svgfig(560, 296, b, "small buses for sensors and microcontrollers")


page = chapter("links", "Communication", "How the parts talk to each other and to the world", 22)
page("map", "The links in a PC", "Every line on the board is a link", J(
    p("A *link* (or *bus*) = wires + the rules to send data over them (the *protocol*). Each one has its own name, speed and rules."),
    scene("The links in a PC", "One family of links per step.", [("links", [(x, linkmap_svg(o), None) for o, x in [
        ((), "The links of a desktop PC: inside the box, and out of it."),
        (("mem", "pcie"), "The fast links, close to the CPU: RAM (**DDR5**) and **PCIe** for the GPU, the SSD and the chipset."),
        (("usb", "sata"), "The slower links, behind the chipset: **USB** for the devices you plug in, **SATA** for older disks."),
        (("screen", "net"), "The links that leave the box: **HDMI** or **DisplayPort** to the screen, **Ethernet** or **Wi-Fi** to the network.")]])], cap=330),
))
page("serial", "Parallel and serial", "Why today's links send one bit after the other", J(
    p("**Parallel** (old: PCI, PATA, the printer port): 8, 16, 32 wires side by side, one bit each: a whole byte in one clock tick. Sounds faster. Make the clock faster and see what happens to the late bit:"),
    w("skew"),
    p("**Serial** (today: PCIe, SATA, USB, Ethernet, HDMI): one bit after the other, billions per second. A serial lane can tick much faster: it carries its own timing. Need more speed? Add more **lanes**: x1, x4, x16; the bytes are spread over the lanes, the receiver lines them up."),
    fig(lanes_svg()),
))
page("speed", "Link speed", "Count the lanes, then mind the bits and the bytes", J(
    p("speed of the link = **number of lanes** × speed of one lane. Storage counts in **bytes** (GB/s), cables and networks in **bits** (Gb/s, Gbps): always check the letter b or B, 1 byte = 8 bits."),
    w("linkcalc"),
    p("Real transfers are a bit slower: each link also sends its own control data (encoding, headers), so less is left for your data."),
))
page("pcie", "PCIe", "PCI Express: the main road inside a computer", J(
    scene("PCIe is a tree", "Point-to-point links, the CPU at the root.", [("PCIe", [(x, pcie_tree_svg(i + 1), None) for i, x in enumerate([
        "**Point-to-point**: each device has **its own** link, nothing to share (the old PCI was one shared bus: all the cards took turns). The *root complex* in the CPU starts the links.",
        "A **switch** turns one link into many: the chipset is one. The devices behind it share its link up to the CPU.",
        "Together: a **tree**, with the CPU at the root. `lspci -tv` prints it."])])], cap=330),
    hx("`lspci -tv` on a Panther Lake laptop", "The PCIe tree as Linux sees it, and the parts of the laptop.", LSPCI_TV, lap_svg(), [
        (2, None, "t2 hb", "Bus `00` (`[0000:00]`), device `00.0`: the host bridge, the root of the tree."),
        (3, None, "t3 gpu", "`02.0`: the integrated GPU, Arc B390."),
        (4, None, "t4 rp6 ssd", "`06.0` is a **root port**; `[01]`: the bus behind it, with the SSD as `00.0`."),
        (5, None, "t5 rp7 usbc", "`07.0`: a root port for a USB-C socket; buses `02` - `2b` wait for a PCIe device."),
        (6, None, "t6 rp7 usbc", "`07.1`: another USB-C root port."), (7, None, "t7 rp7 usbc", "`07.2`: another one."), (8, None, "t8 rp7 usbc", "`07.3`: the fourth one."),
        (9, None, "t9 npu", "`0b.0`: the NPU."), (10, None, "t10 usbc", "`0d.0`: a USB controller (xHCI) for the USB-C sockets."),
        (11, None, "t11 net", "`14.3`: the Wi-Fi."), (12, None, "t12 spi fw", "`1f.5`: the SPI controller of the firmware chip.")],
       [(x, ids) for (x, _), ids in zip(TV_STEPS, ("t2 t3 t9 t10 t11 t12 hb gpu npu usbc net spi", "t4 rp6 ssd", "t5 t6 t7 t8 rp7 usbc"))], "wide"),
))
page("pcie-speed", "PCIe speeds", "Lanes × generation", J(
    duo(ul("**x4** (read \"by four\") = a link of **4 lanes**; one lane is a pair of wires each way. Links come as x1, x2, x4, x8 or x16: 📶 Wi-Fi x1, 💾 SSD x4, 🎮 GPU x16.",
           "Every **generation** doubles the speed of one lane: 3.0 to 7.0 give 1, 2, 4, 8, 16 GB/s.",
           "PCs today use 4.0 and 5.0; 6.0 and 7.0 start in data centers."),
        pcie_table() + p("≈ GB/s, in each direction at the same time. 💾 an NVMe SSD: PCIe 4.0 x4 = 8 GB/s; 🎮 a new GPU: PCIe 5.0 x16 = 64 GB/s.")),
    note("Old and new work together", "An x4 card in an x16 slot fits and works, at x4 speed (12 lanes unused). A PCIe 4.0 card in a 5.0 slot works too, at the speed of the **slower** side: 2 GB/s per lane."),
))
page("usb", "USB", "A tree of devices, behind one controller", J(
    scene("USB is a tree too", "One controller, its root hub, hubs and devices.", [("USB", [(x, usb_tree_svg(i + 1), None) for i, x in enumerate([
        "The **USB controller** is itself a PCIe device (`USB controller` in `lspci`, in the chipset or the CPU); its **root hub** holds the ports of the computer.",
        "Each device talks at its **own** speed: a keyboard needs only 12 Mb/s, a fast USB stick 10 Gb/s.",
        "A **hub** turns one port into many: the devices behind it **share** that port; a webcam and a mouse behind a USB 2.0 hub share its 480 Mb/s.",
        "Together: a **tree**, like PCIe. `lsusb -t` prints it."])])], cap=340),
    hx("`lsusb` on a Panther Lake laptop", "The devices, then the tree with the speeds; click a line or a part.", LSUSB, usb_pic(), [
        (2, None, "u2 b1", "Bus 001: the USB 2.0 root hub of the first controller."), (3, None, "u3 b2", "Bus 002: its USB 3 root hub."),
        (4, None, "u4 b3", "Bus 003: the USB 2.0 root hub of the second controller."), (5, None, "u5 hdmi vendor", "The HDMI expansion card: `32ac` = Framework, product `0002`."),
        (6, None, "u6 cam vendor", "The webcam, inside the laptop, on USB."), (7, None, "u7 fp vendor", "The fingerprint reader (Goodix, `27c6`)."),
        (8, None, "u8 b4", "Bus 004: the USB 3 root hub of the second controller."),
        (10, None, "u10 b1", "Bus 001: driver `xhci_hcd`, 1 port, **480M** = USB 2.0."), (11, None, "u11 b2", "Bus 002: 4 ports, **20000M/x2** = 2 lanes of 10 Gb/s."),
        (12, None, "u12 b3", "Bus 003: 10 ports, 480M."), (13, None, "u13 hdmi", "Port 2, interface 0: *Billboard*: it says the cable carries DisplayPort; 12M."),
        (14, None, "u14 hdmi", "Port 2, interface 1: a HID interface, driver `usbhid`."), (15, None, "u15 cam", "Port 6: the webcam, interface 0: Video, driver `uvcvideo`, 480M."),
        (16, None, "u16 cam", "Interface 1: Video too."), (17, None, "u17 cam", "Interface 2: no driver."), (18, None, "u18 fp", "Port 7: the fingerprint reader, *Vendor Specific*, no driver, 12M."),
        (19, None, "u19 b4", "Bus 004: 2 ports, 20000M/x2.")],
       [(x, ids) for (x, _), ids in zip(USB_STEPS, ("u2 u3 u4 u8 b1 b2 b3 b4", "u5 u6 u7 hdmi cam fp vendor", "u10 u11 u12 u13 u15 u18 u19 b1 b2 b3 b4", "u13 u14 u15 u16 hdmi cam"))], "wide"),
))
page("usb-speed", "USB speeds", "Lanes × one lane, like PCIe, but in bits", J(
    table(["Name", "Also sold as", "Lanes × one lane", "Speed"], [(f"**{n}**", aka, (f"**{l}** × " if l > 1 else f"{l} × ") + gbps(g), f"**{gbps(l * g)}** = {round(l * g * 1000 / 8)} MB/s") for n, aka, l, g in USB_SPEEDS]),
    p("The same speed got renamed: USB 3.0 = USB 3.1 Gen 1 = USB 3.2 Gen 1; the new logos just say *USB 10Gbps*. \"2x2\" and USB4 use **2 lanes**, both pairs of wires of a USB-C cable."),
    note("USB-C is a shape, not a speed", "A USB-C port may be USB 2.0 (480 Mb/s) or USB4 (40 Gb/s); one cable can carry 📦 data, ⚡ power up to 240 W, 🖥️ a display, 🛣️ PCIe (USB4). A device works at the speed of the slowest of: the port, the cable, itself."),
    quiz("A fast USB stick (10 Gb/s) is plugged in a USB 10Gbps port with an old USB 2.0 cable. How fast can it copy?", ["10 Gb/s", "480 Mb/s, about 60 MB/s: the cable is the slowest part", "20 Gb/s, two lanes", "it does not work at all"], 1,
         "The link runs at the speed of the slowest of the port, the cable and the device: 480 Mb/s ÷ 8 = 60 MB/s."),
))
page("out", "Leaving the box", "Screens and networks", J(
    cards([("📺 HDMI", "TVs, monitors, projectors; 2.1: 48 Gb/s, 2.2: 96 Gb/s; also carries sound."), ("🖥️ DisplayPort", "monitors; 2.1: up to 80 Gb/s; also over USB-C."),
           ("🌐 Ethernet", "a cable (RJ45); 1 / 2.5 / 10 Gb/s; stable, low latency."), ("📶 Wi-Fi 6, 6E, 7", "radio; a few Gb/s, shared by everyone around; the number on the box is the best case."),
           ("🎧 Bluetooth", "headphones, mice, watches; 1 - 3 Mb/s; low power, a few meters.")], "three"),
    p("The screen decides the bandwidth: 4K at 144 Hz with 10-bit color is ~36 Gb/s of pixels. The network cards are PCIe devices too, behind the chipset or inside the SoC."),
))
page("small", "I²C, SPI, UART", "Simple buses for sensors and microcontrollers", J(
    scene("Small buses", "Small devices talk slowly.", [("buses", [(x, buses_svg(i), None) for i, x in [
        (1, "**I²C**: 2 wires, many devices, each with an **address** (`0x48`, `0x68`)."),
        (2, "**SPI**: 4 wires, faster: flash chips, small displays."),
        (3, "**UART**: 2 wires, the serial console: text in, text out."),
        (0, "**GPIO**: one pin, on or off. A PC uses them too: the firmware chip is on SPI, the RAM modules and the sensors on I²C (*SMBus*). In Linux: `/sys/bus/i2c`, `/sys/bus/spi`, `/dev/ttyS0`, `/dev/ttyUSB0`.")]])], cap=300),
))
page("practice", "Cheat sheet and practice", "Communication", J(
    cheat([("`lspci`", "the PCIe devices: one line per controller"), ("`lspci -tv`", "the PCIe tree"), ("`lspci -k`", "the driver of each device"),
           ("`lsusb`", "the USB devices: `ID` maker:product"), ("`lsusb -t`", "the USB tree, with the speed and the driver of each interface")]),
    term("hw-links", "A Panther Lake laptop: its links", cmds=("lspci -tv",), variant="laptop"),
))


# ================================================================ 08 links inside links
def translate_svg(step):
    p_, u = step == 1, step == 2

    def row(x, y, frm, ctrl, to, on, cw=196):
        ink = "hl" if on else "lgrey"
        b = box(x, y, 56, 34, DARK, frm, None, 13) + _a([(x + 58, y + 17), (x + 76, y + 17)], ink, 1.6)
        b += part(x + 78, y, cw, 34, ctrl, on=on, kind="slot", size=13.5) + _a([(x + 80 + cw, y + 17), (x + 98 + cw, y + 17)], ink, 1.6)
        b += _r(x + 100 + cw, y, 116, 34, ON if on else ("#f3f3f3", "#9aa5a9"), 17, 1.6) + _t(x + 158 + cw, y + 22, to, 13.5, 700, HL if on else "#555")
        return b
    b = _t(4, 20, "on PCIe: a card or a chip", 14.5, 700, INK, "start") + _t(456, 20, "on USB: an adapter, a dongle", 14.5, 700, INK, "start")
    for i, (c, t) in enumerate((("🌐 network card", "Ethernet"), ("📶 Wi-Fi card", "Wi-Fi"), ("🎮 graphics card", "HDMI, DP"), ("💾 SATA controller", "SATA"), ("🔌 USB controller", "USB"))):
        b += row(4, 34 + i * 46, "PCIe", c, t, p_ or (step == 3 and i == 4))
    for i, (c, t) in enumerate((("🌐 USB-Ethernet adapter", "Ethernet"), ("🔤 USB-serial adapter", "UART"), ("🎧 Bluetooth dongle", "Bluetooth"), ("📶 Wi-Fi stick", "Wi-Fi"))):
        b += row(456, 34 + i * 46, "USB", c, t, u, 186)
    if step >= 3:
        b += _a([(420, 235), (440, 235), (440, 52), (452, 52)], "hl", 2.4)
        b += _t(470, 252, "the USB adapters hang on the USB controller, on PCIe:", 13.5, 700, HL, "start") + _t(470, 272, "follow any link back to the CPU, it ends on PCIe", 13.5, 700, HL, "start")
    return svgfig(880, 282, b, "controllers translate: PCIe or USB on one side, another link on the other")


TUN = {"usb": (NAVY, "USB 3", 1), "dp": (OKC, "DisplayPort", 2), "pcie": (HL, "PCIe", 3)}
TUN_ID = {"dp": 1, "pcie": 2, "usb": 3}


def tunnel_svg(n, phase):
    shown = lambda k: TUN[k][2] <= n
    b = _t(4, 18, "💻 laptop", 14, 700, INK, "start") + _t(756, 18, "🔌 dock", 14, 700, INK, "start")
    for k, y, who, out in (("dp", 50, "🎮 GPU", "🖥️ monitor"), ("pcie", 112, "⚙️ CPU", "💾 SSD, 🎮 GPU"), ("usb", 174, "🔌 USB controller", "⌨️ keyboard")):
        if not shown(k):
            continue
        c, name, _ = TUN[k]
        b += _r(4, y - 24, 128, 48, ("#ffffff", c), 6, 1.8) + _t(12, y - 4, who, 13, 700, INK, "start") + _t(12, y + 15, name, 13, 700, c, "start")
        b += _l(132, y, 160, y, c, 3) + _r(748, y - 24, 128, 48, ("#ffffff", c), 6, 1.8) + _t(756, y - 4, name, 13, 700, c, "start") + _t(756, y + 15, out, 13, 700, INK, "start")
        b += _l(720, y, 748, y, c, 3)
    b += part(160, 26, 96, 172, "USB4 router", "📦 wrap", kind="dark" if phase == 1 else "unit", size=13.5, subsize=13)
    b += part(624, 26, 96, 172, "USB4 router", "📭 unwrap", kind="dark" if phase == 3 else "unit", size=13.5, subsize=13)
    b += _r(256, 96, 368, 32, ("#f0f0f0", NAVY if phase == 2 else "#9aa5a9"), 16, 3 if phase == 2 else 1.4)
    b += _t(440, 86, "one USB-C cable: 40 or 80 Gbit/s, shared", 13, 700, INK)
    order = [k for k in ("dp", "pcie", "usb", "dp", "pcie", "dp", "usb", "pcie", "dp") if shown(k)]
    for i, k in enumerate(order[:9]):
        x = 268 + i * 38
        b += f'<rect x="{x}" y="101" width="14" height="22" rx="2" fill="#555"/><rect x="{x + 14}" y="101" width="20" height="22" rx="2" fill="{TUN[k][0]}"/>' + _t(x + 7, 117, str(TUN_ID[k]), 12.5, 700, "#fff")
    if phase >= 1:
        b += _t(256, 248, "one USB4 packet:", 14, 700, INK, "end")
        b += f'<path d="M268,228 h150 v34 h-150 a6,6 0 0 1 -6,-6 v-22 a6,6 0 0 1 6,-6 z" fill="#555"/>' + _t(343, 250, "header: tunnel 1", 13.5, 700, "#fff")
        b += f'<path d="M418,228 h254 a6,6 0 0 1 6,6 v22 a6,6 0 0 1 -6,6 h-254 z" fill="{OKC}"/>' + _t(548, 250, "a piece of the DisplayPort data", 13.5, 700, "#fff")
        b += _t(343, 282, "which tunnel it belongs to", 12.5, 400, MUTED) + _t(548, 282, "the original data, not changed", 12.5, 400, MUTED)
    return svgfig(880, 290, b, "USB4 tunnels: DisplayPort, PCIe and USB packets in one cable")


TUN_X = [(1, 0, "A fast cable carries data in small **packets**, like a network: here the USB 3 packets."),
         (2, 0, "Packets for the **monitor** (DisplayPort) travel next to the USB ones: one cable, one more screen."),
         (3, 0, "**PCIe** packets too: a GPU or an SSD in an external box works as if it were inside."),
         (3, 1, "📦 **Wrap**: the router cuts each link's data in pieces and adds a **header**: the number of its tunnel."),
         (3, 2, "🔀 **Share**: all the packets take turns on the same wires; the monitor gets its part first, the rest is shared."),
         (3, 3, "📭 **Unwrap**: the dock reads the header, removes it, and sends the data to its port: the monitor sees plain DisplayPort. USB4 **is** Thunderbolt: Intel gave Thunderbolt 3 to the USB group; Thunderbolt 4 and 5 are USB4 with stricter rules.")]

LSPCI_LAPTOP = """$ lspci
00:00.0 Host bridge: Intel Corporation Core Ultra Processors (Series 3) PTL-H12Xe (rev 04)
00:02.0 VGA compatible controller: Intel Corporation Panther Lake [Arc B390] (rev 04)
00:0b.0 Processing accelerators: Intel Corporation Core Ultra Processors (Series 3) NPU (rev 04)
00:0d.0 USB controller: Intel Corporation Core Ultra Processors (Series 3) Type-C Subsystem xHCI (rev 01)
00:0d.2 USB controller: Intel Corporation Core Ultra Processors (Series 3) Thunderbolt DMA0 (rev 01)
00:14.0 USB controller: Intel Corporation Core Ultra Processors (Series 3) Standalone xHCI Controller (rev 01)
00:14.3 Network controller: Intel Corporation Core Ultra Processors (Series 3) CNVi Wi-Fi (rev 01)
00:14.7 Bluetooth: Intel Corporation Core Ultra Processors (Series 3) CNVi Bluetooth (rev 01)
00:15.0 Serial bus controller: Intel Corporation Core Ultra Processors (Series 3) I2C #0 (rev 01)
00:1f.3 Audio device: Intel Corporation Core Ultra Processors (Series 3) HD Audio (rev 01)
00:1f.4 SMBus: Intel Corporation Core Ultra Processors (Series 3) SMBus (rev 01)
00:1f.5 Serial bus controller: Intel Corporation Core Ultra Processors (Series 3) SPI (flash) Controller (rev 01)
01:00.0 Non-Volatile memory controller: Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less) (rev 01)"""
CTRL_STEPS = [("PCIe to the 🖥️ screen (the GPU) and to 💾 flash (the NVMe SSD).", {3: ["VGA compatible controller"], 14: ["Non-Volatile memory controller"]}),
              ("PCIe to the 📶 radio (Wi-Fi, Bluetooth) and to 🔊 sound.", {8: ["Network controller"], 9: ["Bluetooth"], 11: ["Audio device"]}),
              ("PCIe to 🔌 USB; the **Thunderbolt** controller carries PCIe and DisplayPort through USB-C: the tunnels.", {5: ["USB controller"], 6: ["Thunderbolt DMA0"], 7: ["USB controller"]}),
              ("Even the small buses: I²C (the touchpad, the sensors), SMBus (the RAM modules), SPI (the firmware chip).", {10: ["I2C #0"], 12: ["SMBus"], 13: ["SPI (flash) Controller"]}),
              ("And a coprocessor: the NPU. The kernel has a driver for each controller; the controller does the rest.", {4: ["NPU"]})]

page = chapter("tunnels", "Links inside links", "PCIe and USB carry all the other connections", 8)
page("translate", "Controllers translate", "Every other link hangs on PCIe or USB", J(
    scene("Controllers translate", "A controller speaks PCIe (or USB) on one side, another link on the other.", [("controllers", [(x, translate_svg(i + 1), None) for i, x in enumerate([
        "A **controller** speaks PCIe on one side and Ethernet, Wi-Fi, HDMI, SATA, ... on the other.",
        "The same links again, through a small adapter on **USB**: plug it in, and a new network card appears.",
        "Follow any link back to the CPU: it always ends on **PCIe**."])])], cap=290),
))
page("tunnel", "Tunnels", "USB4 and Thunderbolt carry other links inside one cable", J(
    p("The cable only moves USB4 packets; inside them travel DisplayPort, PCIe and USB 3."),
    scene("Tunnels in a USB-C cable", "A laptop and a dock, one cable between them.", [("USB4", [(x, tunnel_svg(n, ph), None) for n, ph, x in TUN_X])], cap=300),
    quiz("A monitor on a USB4 dock shows a picture. What travels in the cable between the laptop and the dock?", ["an HDMI signal", "USB4 packets; some carry DisplayPort data, with the number of their tunnel in the header", "only USB 3 packets", "the GPU itself"], 1,
         "The cable only moves USB4 packets; the dock reads the header and gives the DisplayPort data to its port."),
))
page("controllers", "See the controllers", "Each `lspci` line is a controller", J(
    hx("`lspci` on a Panther Lake laptop", "PCIe on one side, something else on the other (some lines left out); click a line or a part.", LSPCI_LAPTOP, lap_svg(), [
        (2, None, "c2 hb", "`00:00.0` Host bridge: the root of the PCIe tree."), (3, None, "c3 gpu", "`00:02.0` the GPU: PCIe to 🖥️ the screen."),
        (4, None, "c4 npu", "`00:0b.0` the NPU: a coprocessor."), (5, None, "c5 usbc", "`00:0d.0` a USB controller, for the USB-C sockets."),
        (6, None, "c6 tb", "`00:0d.2` Thunderbolt: PCIe and DisplayPort through USB-C, the tunnels."), (7, None, "c7 usbs", "`00:14.0` the other USB controller."),
        (8, None, "c8 net", "`00:14.3` Wi-Fi: PCIe to 📶 radio."), (9, None, "c9 bt", "`00:14.7` Bluetooth."), (10, None, "c10 i2c", "`00:15.0` I²C: the touchpad, the sensors."),
        (11, None, "c11 audio", "`00:1f.3` audio: PCIe to 🔊 sound."), (12, None, "c12 smbus", "`00:1f.4` SMBus: the RAM modules."), (13, None, "c13 spi", "`00:1f.5` SPI: the firmware chip."),
        (14, None, "c14 ssd", "`01:00.0` the NVMe SSD: bus `01`, behind the root port `06.0`: PCIe to 💾 flash.")],
       [(x, ids) for (x, _), ids in zip(CTRL_STEPS, ("c3 c14 gpu ssd", "c8 c9 c11 net bt audio", "c5 c6 c7 usbc usbs tb", "c10 c12 c13 i2c smbus spi", "c4 npu"))], "wide"),
))


# ================================================================ 09 single-board computers
def pi_svg(step):
    s1, s2, s3, s4 = (step == i for i in (1, 2, 3, 4))
    b = _r(4, 4, 872, 330, ("#e8f2e8", "#5b8c5a"), 12, 1.6) + _t(18, 26, "🍓 Raspberry Pi 5 (a block diagram)", 14, 700, "#3d6b3c", "start")
    b += part(300, 44, 240, 128, "BCM2712", "the SoC: 4 × Cortex-A76,", on=s1, kind="dark", size=17, sub2="GPU, video decoder")
    b += wire(300, 108, 236, 108, s2, True) + part(80, 72, 156, 72, "🧮 RAM", "1 - 16 GB, one chip", on=s2, kind="slot", size=15, subsize=12.5)
    b += wire(420, 172, 420, 236, s3, True) + lbl(470, 206, "PCIe x4", 13.5, HL if s3 else MUTED, w=700, it=False)
    b += part(330, 236, 180, 70, "RP1", "the slow I/O chip", on=s3, size=17)
    for i, t in enumerate(("🔌 2 × USB 3, 2 × USB 2", "🌐 Gigabit Ethernet", "📌 40 GPIO pins", "📷 2 cameras / displays")):
        y = 196 + i * 34
        b += wire(510, 271, 590, y + 14, s3) + part(590, y, 274, 28, t, on=s3, kind="slot", size=13)
    for i, t in enumerate(("🖥️ 2 × micro HDMI", "💳 SD card (underneath)", "🛣️ PCIe x1 (an NVMe SSD)")):
        y = 44 + i * 42
        b += wire(540, 108, 604, y + 16, s4) + part(604, y, 260, 32, t, on=s4, kind="slot", size=13)
    b += part(30, 236, 200, 70, "⚡ USB-C 5 V", "→ PMIC (the power chip)", on=s4, kind="slot", size=14, subsize=12)
    return svgfig(880, 338, b, "the Raspberry Pi 5: an SoC, its RAM and an I/O chip on a small board")


PI_X = ["**BCM2712**: the SoC, with the CPU, the GPU and the video decoder, under a metal lid. The whole computer is the SoC; the board only brings power and connectors.",
        "🧮 **RAM**: one chip next to the SoC, 1 to 16 GB; a separate chip here, not on the SoC package (on a phone it often sits on top of the SoC).",
        "**RP1**: a second chip for the slow I/O, on a PCIe x4 link: USB, Ethernet, GPIO, cameras. It works like the old **southbridge**: the slow ports, behind one link.",
        "The SoC itself drives the 2 HDMI ports, the SD card and a small PCIe connector (for an NVMe SSD); 5 V comes in over USB-C, a power chip (*PMIC*) shares it out."]


def unoq_svg(step):
    S = lambda *k: step in k
    b = _r(4, 4, 872, 334, ("#e6f3f3", "#008184"), 12, 1.6) + _t(18, 26, "🔌 Arduino UNO Q (a block diagram)", 14, 700, "#006468", "start")
    b += _r(16, 38, 420, 288, ("#ffffff", "#9aa5a9"), 10, 1.2, True) + _t(28, 58, "🐧 the Linux side", 13.5, 700, NAVY, "start")
    b += _r(448, 38, 418, 288, ("#ffffff", "#9aa5a9"), 10, 1.2, True) + _t(460, 58, "🔌 the Arduino side", 13.5, 700, "#006468", "start")
    b += part(120, 72, 210, 86, "QRB2210", "the SoC: 4 × Cortex-A53,", on=S(1), kind="dark", size=16, sub2="Adreno GPU")
    b += wire(120, 98, 96, 98, S(1), True) + part(28, 74, 68, 48, "🧮 RAM", "2 GB", on=S(1), kind="slot", size=12.5, subsize=11.5)
    b += wire(225, 158, 225, 176, S(5)) + part(150, 176, 150, 34, "💾 16 GB eMMC", on=S(5), kind="slot", size=13)
    b += part(28, 228, 128, 40, "🔌 USB-C", on=S(4), kind="slot", size=13) + part(164, 228, 124, 40, "📶 Wi-Fi + BT", on=S(4), kind="slot", size=13) + part(296, 228, 128, 40, "⚡ power chip", on=S(4), kind="slot", size=13)
    b += part(28, 278, 196, 40, "🖥️ USB-C → DisplayPort", on=S(4), kind="slot", size=12.5) + part(232, 278, 192, 40, "📷 cameras, displays, audio", on=S(5), kind="slot", size=12)
    b += part(560, 84, 200, 80, "STM32", "a microcontroller", on=S(3), kind="dark", size=16)
    b += wire(330, 115, 560, 124, S(3), True) + lbl(445, 110, "Linux hands it the pins", 12.5, HL if S(3) else MUTED)
    b += wire(600, 164, 600, 297, S(2))
    for i, t in enumerate(("📌 the UNO pins (shields fit)", "🔴 an LED matrix", "🔗 Qwiic (I²C)")):
        y = 196 + i * 42
        b += wire(600, y + 17, 624, y + 17, S(2)) + part(624, y, 232, 34, t, on=S(2), kind="slot", size=13)
    return svgfig(880, 342, b, "the Arduino UNO Q: a Linux SoC and a microcontroller on one board")


UNOQ_X = ["🐧 **The Linux side**: the Qualcomm **QRB2210** SoC (4 Cortex-A53, a GPU) and its RAM. The SoC runs Debian Linux: programs in Python, a web browser on the board.",
          "🔌 **The Arduino side**: the classic UNO pins, an LED matrix, a *Qwiic* (I²C) connector. The same pins as the classic Arduino UNO: the old add-on boards (*shields*) still fit.",
          "They are driven by an STM32 **microcontroller**, on the back: a *real-time coprocessor*. Linux hands it the pins, it answers in microseconds.",
          "One **USB-C** for power, data and a screen (a small chip turns it into DisplayPort: plug in a screen and it is a tiny PC); Wi-Fi + Bluetooth; a power chip.",
          "On the back: the **eMMC** storage (a Kingston chip, like an SSD soldered on the board) and two connectors for cameras, displays and audio."]

page = chapter("boards", "Single-board computers", "An SoC, some RAM and the connectors on one small board", 8)
page("pi", "The Raspberry Pi 5", "An SoC on a small board", J(
    scene("The Raspberry Pi 5", "Its chips and what hangs on each.", [("Pi 5", [(x, pi_svg(i + 1), None) for i, x in enumerate(PI_X)])], cap=340),
))
page("unoq", "The Arduino UNO Q", "Two computers on one board: Linux and a microcontroller", J(
    scene("The Arduino UNO Q", "A Linux SoC and a microcontroller.", [("UNO Q", [(x, unoq_svg(i + 1), None) for i, x in enumerate(UNOQ_X)])], cap=340),
    table(["", "🍓 Raspberry Pi 5", "🔌 Arduino UNO Q"], [("**SoC**", "Broadcom BCM2712", "Qualcomm QRB2210"), ("**CPU**", "4 × Cortex-A76", "4 × Cortex-A53 + an STM32 **microcontroller** (real-time coprocessor)"),
                                                        ("**extra**", "VideoCore VII GPU", "Adreno GPU"), ("**RAM**", "1 - 16 GB", "2 GB, 16 GB eMMC"), ("**for**", "a small, cheap PC", "Linux + real-time pins")]),
    p("The same idea: an SoC on a small board. The Pi is a general-purpose computer, the reference for SoC boards; the UNO Q has two processors: Linux runs the programs, the microcontroller drives the pins on time."),
    quiz("Why does the Arduino UNO Q have a microcontroller next to its Linux SoC?", ["Linux cannot run Python", "to switch the pins at exact times: Linux may be busy, the microcontroller answers in microseconds", "to save the battery only", "for the Wi-Fi"], 1,
         "The STM32 is a real-time coprocessor: Linux hands it the pins, it drives them on time."),
))


# ================================================================ 10 inspect and measure
LSHW_USER = """$ lshw -short
H/W path       Device        Class          Description
=======================================================
                             system         Computer
/0                           bus            Motherboard
/0/0                         memory         64GiB System memory
/0/1                         processor      Intel(R) Core(TM) Ultra X9 388H
/0/100                       bridge         Core Ultra Processors (Series 3) PTL-H12Xe
/0/100/2                     display        Panther Lake [Arc B390]
/0/100/6                     bridge         Core Ultra Processors (Series 3) PCIe Root
/0/100/6/0     /dev/nvme0    storage        WD_BLACK SN7100 2TB
/0/100/b                     accelerator    Core Ultra Processors (Series 3) NPU
/0/100/14.3    wlp0s20f3     network        Core Ultra Processors (Series 3) CNVi Wi-Fi
/0/100/1f.3    card0         multimedia     Core Ultra Processors (Series 3) HD Audio
/4             input12       input          PIXA3854:00 093A:1343 Touchpad"""
LSHW_ROOT = """$ sudo lshw -short
H/W path        Device          Class          Description
==========================================================
                                system         Laptop 13 Pro (Intel Core Ultra Series 3
/0                              bus            FRANMJCP09
/0/0                            memory         1MiB BIOS
/0/4                            processor      Intel(R) Core(TM) Ultra X9 388H
/0/4/5                          memory         1600KiB L1 cache
/0/4/6                          memory         24MiB L2 cache
/0/4/7                          memory         18MiB L3 cache
/0/11/0                         memory         64GiB Synchronous 8533 MHz (0.1 ns)
/0/100/6/0/1    /dev/nvme0n1    disk           2TB NVMe disk
/0/100/6/0/1/1                  volume         599MiB Windows FAT volume
/0/100/14/0     usb3            bus            xHCI Host Controller
/0/100/14/0/6                   multimedia     Laptop Webcam Module (2nd Gen)
/0/100/14/0/7                   generic        Goodix Fingerprint USB Device"""
LSHW_STEPS = [
    ("`H/W path`: the place in the tree; `/0/100/...` hangs behind the bridge `100`, the host bridge (`00:00.0` in `lspci`): everything else hangs behind it.", LSHW_USER,
     {2: ["H/W path"], 7: ["/0/100"], 8: ["/0/100/2"], 9: ["/0/100/6"], 10: ["/0/100/6/0"], 11: ["/0/100/b"], 12: ["/0/100/14.3"], 13: ["/0/100/1f.3"]}),
    ("`Class`: `memory`, `processor`, `display`, `storage`, `network`, ...; the descriptions are the names that `lspci` shows.", LSHW_USER,
     {2: ["Class"], 5: ["memory"], 6: ["processor"], 8: ["display"], 10: ["storage"], 11: ["accelerator"], 12: ["network"], 13: ["multimedia"]}),
    ("With `sudo`: what the **firmware** knows: the model, the BIOS, the caches, the RAM speed. These tables (*DMI*) are for root only: the same data as `sudo dmidecode`.", LSHW_ROOT,
     {1: ["sudo"], 4: ["Laptop 13 Pro (Intel Core Ultra Series 3"], 6: ["1MiB BIOS"], 8: ["1600KiB L1 cache"], 9: ["24MiB L2 cache"], 10: ["18MiB L3 cache"], 11: ["64GiB Synchronous 8533 MHz (0.1 ns)"]}),
    ("Deeper in the tree: the partitions, the USB devices. The webcam and the fingerprint reader hang on USB, the USB controller on PCIe: **one tree**.", LSHW_ROOT,
     {12: ["/0/100/6/0/1"], 13: ["/0/100/6/0/1/1"], 14: ["/0/100/14/0"], 15: ["/0/100/14/0/6"], 16: ["/0/100/14/0/7"]})]

FREE = """$ free -h
               total        used        free      shared  buff/cache   available
Mem:           3.8Gi       192Mi       2.6Gi       4.0Mi       1.0Gi       3.5Gi
Swap:             0B          0B          0B"""
assert abs(192 / 1024 + 2.6 + 1.0 - 3.8) < 0.02
FREE_STEPS = [("📦 **total**: all the RAM the kernel can use: 3.8 GiB.", {2: ["total"], 3: ["3.8Gi"]}),
              ("🏃 **used**: taken by the processes: only 192 MiB.", {2: ["used"], 3: ["192Mi"]}),
              ("💤 **free**: not used for anything at all: 2.6 GiB.", {2: [" free"], 3: ["2.6Gi"]}),
              ("📄 **buff/cache**: copies of files kept in RAM, to read them again faster: 1.0 GiB.", {2: ["buff/cache"], 3: ["1.0Gi"]}),
              ("✅ **available**: what a new program can still get: free + the cache the kernel can drop = 3.5 GiB. A \"full\" RAM is good: unused RAM is wasted, so Linux fills it with cache and gives it back when needed.", {2: ["available"], 3: ["3.5Gi"]}),
              ("💾 **Swap**: disk space used as slow extra RAM when the RAM runs out; `0B`: this VM has none.", {4: ["Swap:", "0B"]})]

TOP = """$ yes > /dev/null &
[1] 4302
$ top
top - 12:47:55 up 45 min,  1 user,  load average: 0.32, 0.21, 0.12
Tasks:  10 total,   2 running,   8 sleeping,   0 stopped,   0 zombie
%Cpu(s): 25.0 us,  0.0 sy,  0.0 ni, 75.0 id,  0.0 wa,  0.0 hi,  0.0 si,  0.0 st
MiB Mem :   3906.7 total,   2656.9 free,    182.9 used,   1067.0 buff/cache
    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
   4302 student   20   0    5628   1452   1340 R 100.0   0.0   0:02.15 yes
      1 root      20   0   22300  13024   9580 S   0.0   0.3   0:01.20 systemd"""
TOP_STEPS = [("`yes` prints `y` forever: a CPU-hungry job; `&` starts it in the background (job `[1]`, PID `4302`).", {1: ["&"], 2: ["[1] 4302"]}),
             ("`yes` uses **100%** of a CPU: one core, all the time.", {8: ["%CPU"], 9: ["100.0"]}),
             ("But the whole machine is only **25%** busy (`75.0 id` = idle): this machine has 4 CPUs.", {6: ["25.0 us", "75.0 id"]}),
             ("A program that uses one core does not go faster on a CPU with more cores. Stop it with `kill %1`, leave `top` with [[q]]; try `htop`.", {})]

DD = """$ dd if=/dev/zero of=test.img bs=1M count=1024 oflag=direct
1024+0 records in
1024+0 records out
1073741824 bytes (1.1 GB, 1.0 GiB) copied, 0.518263 s, 2.1 GB/s
$ dd if=test.img of=/dev/null bs=1M iflag=direct
1024+0 records in
1024+0 records out
1073741824 bytes (1.1 GB, 1.0 GiB) copied, 0.486887 s, 2.2 GB/s
$ rm test.img
$ dd if=/dev/zero of=/dev/null bs=1M count=20000
20000+0 records in
20000+0 records out
20971520000 bytes (21 GB, 20 GiB) copied, 0.909327 s, 23.1 GB/s"""
DD_STEPS = [("`dd` copies blocks from `if` to `of`; `/dev/zero` gives zeros forever; `oflag=direct` skips the RAM cache: ~2.1 GB/s to the disk.", 4, {1: ["if=/dev/zero", "of=test.img", "oflag=direct"], 4: ["2.1 GB/s"]}),
            ("Read it back: ~2.2 GB/s, a (virtual) NVMe SSD. ⚠️ Without `direct` you would measure the cache, not the disk.", 8, {5: ["if=test.img", "iflag=direct"], 8: ["2.2 GB/s"]}),
            ("No disk at all, only the CPU and the memory: **10 ×** faster. Real benchmarks: `fio` (disks), `iperf3` (the network).", 14, {10: ["of=/dev/null"], 14: ["23.1 GB/s"]})]

VMSTAT = """$ vmstat 1 3
procs -----------memory---------- ---swap-- -----io---- -system-- -------cpu-------
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st gu
 3  3      0 49774780   6524 6861976    0    0  6726  3938 19757   44  6  4 79 11  0  0
 0  4      0 49774528   6524 6861972    0    0     0    36 8430 10240  1  2 79 18  0  0
 0  4      0 49775676   6524 6861972    0    0     0     0 5069 4778  1  1 80 18  0  0"""
VM_STEPS = [("`1 3`: one line every second, 3 lines; the **first** line is the average since boot (here: a laptop with 64 GB, its disk busy).", {1: ["1 3"]}),
            ("**procs**: `r` waits for a CPU, `b` is **blocked**, waiting for the disk. Here `b` = 3 to 4: some processes wait for the disk.", {2: ["procs"], 3: [" r  b"]}),
            ("**io**: `bi` / `bo` = blocks read / written per second. After the first line the disk moves almost nothing, yet the processes in `b` keep waiting.", {2: ["-----io----"], 3: ["bi    bo"]}),
            ("**cpu**, in %: `us` programs, `sy` the kernel, `id` idle, `wa` waiting for I/O, `st` taken by the host (in a VM), `gu` running VMs. `wa` = 11 to 18%: the CPUs wait for the disk. A high `wa` or `b`: the disk is the bottleneck; a high `r`: you need more CPU.", {2: ["-------cpu-------"], 3: ["us sy id wa st gu"]})]

page = chapter("inspect", "Inspect and measure", "What hardware do I have, and how fast is it?", 16)
page("toolbox", "The toolbox", "One command for every part", J(
    table(["Part", "Commands"], [("⚙️ **CPU**", "`lscpu`, `nproc`"), ("🧮 **memory**", "`free -h`, `lsmem`"), ("💾 **storage**", "`lsblk`, `df -h`"), ("🛣️ **PCIe**", "`lspci`, `lspci -tv`, `lspci -k`"),
                               ("🔌 **USB**", "`lsusb`, `lsusb -t`"), ("🌐 **network**", "`ip link`, `ethtool`"), ("📋 **everything**", "`lshw -short`, `sudo dmidecode`")]),
    note("📂 Where the data comes from", "The kernel finds the hardware at boot and shows it as files: `/proc/cpuinfo`, `/proc/meminfo`, `/sys/class/...`, `/sys/bus/...`; the firmware tables (`dmidecode`). The commands only read and format them. Most work as a normal user; some show more with `sudo`."),
))
page("lshw", "Everything at once: `lshw`", "The hardware as a tree", J(
    hx("`lshw -short` on a Panther Lake laptop", "As a user, then with `sudo` (some lines left out); click a line or a part.", LSHW_USER + "\n" + LSHW_ROOT, lap_svg(), [
        (r"System memory|64GiB Synchronous", None, "hram ram", "The **RAM**: 64 GiB; with `sudo`, its type and speed from the firmware."),
        (r"processor", None, "hcpu p e lp", "The **processor**, the model name from the CPU."),
        (r"^/0/100 ", None, "hhb hb", "`/0/100`: the host bridge (`00:00.0` in `lspci`): everything else hangs behind it."),
        (r"display", None, "hgpu gpu", "`/0/100/2`: the GPU, PCI device `02.0`."),
        (r"PCIe Root", None, "hrp rp6", "`/0/100/6`: the root port `06.0` ..."),
        (r"storage|NVMe disk", None, "hssd ssd", "... and the SSD behind it: `/dev/nvme0`, `/dev/nvme0n1`."),
        (r"volume", None, "hvol p1", "A partition of the SSD: the 599 MiB EFI partition (FAT)."),
        (r"accelerator", None, "hnpu npu", "The NPU, `0b.0`."), (r"network", None, "hnet net", "The Wi-Fi, `14.3`, interface `wlp0s20f3`."),
        (r"HD Audio", None, "haud audio", "The sound, `1f.3`."), (r"Touchpad", None, "htp i2c", "The touchpad: on I²C."),
        (r"BIOS", None, "hfw fw", "The firmware: 1 MiB (only with `sudo`: from the DMI tables)."),
        (r"cache", None, "hcache l3", "The caches, from the firmware tables."),
        (r"xHCI Host", None, "hxhci usbs", "`/0/100/14/0`: the USB controller `14.0`, as a bus ..."),
        (r"Webcam", None, "hcam cam", "... the webcam on it ..."), (r"Fingerprint", None, "hfp fp", "... and the fingerprint reader."),
        (r"Laptop 13 Pro|FRANMJCP09", None, "hsys", "With `sudo`: the model of the laptop and of its board, from the firmware."),
        (r"H/W path", None, "hpath", "`H/W path`: the place in the tree; `Class`: the kind of device.")],
       [(x, ids) for (x, _, _), ids in zip(LSHW_STEPS, ("hpath hhb hgpu hrp hssd hnpu hnet haud hb gpu rp6 ssd npu net audio",
                                                        "hram hcpu hgpu hssd hnpu hnet haud ram p e lp gpu ssd npu net audio",
                                                        "hsys hfw hcache hram fw l3 ram", "hvol hxhci hcam hfp p1 usbs cam fp"))], "wide"),
))
page("free", "How much memory? `free`", "Used, free and available are not the same thing", J(
    hx("`free -h`, column by column", "The lab VM, 3.8 GiB of RAM; click a number, a column or a part of the RAM.", FREE, ram_pic(), [
        (2, "total", "ftot total", "**total**: all the RAM the kernel can use."), (2, "used", "fused used", "**used**: taken by the processes."),
        (2, "free", "ffree free", "**free**: not used for anything."), (2, "shared", "fsh shared", "**shared**: shared memory and tmpfs."),
        (2, "buff/cache", "fcache cache", "**buff/cache**: files kept in RAM."), (2, "available", "favail avail", "**available**: what a new program can still get."),
        (3, "3.8Gi", "ftot total", "3.8 GiB in all."), (3, "192Mi", "fused used", "Only 192 MiB for the processes."), (3, "2.6Gi", "ffree free", "2.6 GiB not used at all."),
        (3, "4.0Mi", "fsh shared", "4 MiB shared."), (3, "1.0Gi", "fcache cache", "1 GiB of cache."), (3, "3.5Gi", "favail avail", "3.5 GiB available: free + the cache the kernel can drop."),
        (4, None, "fswap swap", "**Swap**: none on this VM.")],
       [(x, ids) for (x, _), ids in zip(FREE_STEPS, ("ftot total", "fused used", "ffree free", "fcache cache", "favail avail", "fswap swap"))], "stack"),
    quiz("`free -h` says `free 0.4Gi`, `available 11Gi` on a 16 GB laptop. Is the RAM full?", ["yes, close every program", "no: most of it is file cache, which the kernel drops when a program needs it; 11 GiB are still available", "yes, add swap", "the numbers are wrong"], 1,
         "Unused RAM is wasted, so Linux fills it with cache; `available` is what a new program can still get."),
))
page("top", "Who uses the CPU? `top`", "Start a busy process and watch it", J(
    hx("A busy process in `top`", "The lab VM: 4 CPUs; click a line, a number or a CPU.", TOP, top_pic(), [
        (1, None, "t1 bash yes", "Start `yes` in the background (`&`), its output thrown away."), (2, None, "t2 yes", "The shell prints the job number `[1]` and the PID `4302`."),
        (4, None, "t4", "The time, how long the machine runs, the load average (1, 5, 15 minutes)."), (5, None, "t5", "10 processes, 2 running (`yes` and `top`)."),
        (6, "25.0 us", "tus total cpu0", "`us`: 25% of the whole machine runs programs: one CPU of 4."), (6, "75.0 id", "tid total cpu1 cpu2 cpu3", "`id`: 75% idle: 3 CPUs have nothing to do."),
        (7, None, "tmem", "The memory, in MiB (like `free -m`)."), (8, "%CPU", "tpc yes cpu0", "`%CPU`: of **one** CPU: 100 = a whole CPU."),
        (9, None, "t9 yes cpu0", "`yes`: state `R` (running), **100%** of a CPU."), (10, None, "t10", "`systemd`: sleeping (`S`), 0%.")],
       [(x, ids) for (x, _), ids in zip(TOP_STEPS, ("t1 t2 bash yes", "tpc t9 yes cpu0", "tus tid total cpu0 cpu1 cpu2 cpu3", "t9 yes cpu0"))], "stack"),
))
page("dd", "How fast is the disk? `dd`", "Write 1 GiB, read it back, compare with RAM", J(
    hx("Measure with `dd`", "The lab VM; click a line or a part.", DD, dd_pic(), [
        (1, None, "d1 zero w disk", "Write 1024 blocks of 1 MiB from `/dev/zero` to `test.img`; `oflag=direct`: past the RAM cache."),
        (4, None, "d4 w", "1 GiB in 0.52 s: **2.1 GB/s** to the disk."),
        (5, None, "d5 r disk null", "Read `test.img` into `/dev/null`; `iflag=direct`: past the cache."),
        (8, None, "d8 r", "**2.2 GB/s** from the disk: a (virtual) NVMe SSD."), (9, None, "d9 disk", "Delete the test file."),
        (10, None, "d10 mem zero null", "From `/dev/zero` to `/dev/null`: no disk at all."), (14, None, "d14 mem", "**23.1 GB/s**: only the CPU and the RAM, 10 × faster.")],
       [(x, ids) for (x, _, _), ids in zip(DD_STEPS, ("d1 d4 zero w disk", "d5 d8 r disk null", "d10 d14 mem zero null"))], "stack"),
))
page("vmstat", "Over time: `vmstat`", "One line per second: processes, memory, disk and CPU", J(
    hx("Read `vmstat 1 3`", "A laptop whose disk is busy; click a column or a group.", VMSTAT, vmstat_pic(), [
        (1, None, "v1", "One line every second, 3 lines."),
        (2, "procs", "vp procs", "**procs**"), (2, "-----memory----------", "vm mem", "**memory**, in KiB"), (2, "---swap--", "vs mem", "**swap**: `si`, `so` swapped in / out"),
        (2, "-----io----", "vi io", "**io**"), (2, "-system--", "vy sys", "**system**"), (2, "-------cpu-------", "vc cpu", "**cpu**, in %"),
        (3, " r  b", "vrb procs", "`r` waits for a CPU, `b` is blocked on the disk."), (3, "swpd   free   buff  cache", "vmc mem", "swap used, free, buffers, cache (KiB)."),
        (3, "bi    bo", "vbo io", "blocks read / written per second."), (3, "in   cs", "vic sys", "interrupts, context switches per second."),
        (3, "us sy id wa st gu", "vcu cpu", "`us` programs, `sy` kernel, `id` idle, `wa` waiting for I/O, `st` stolen, `gu` guests."),
        (4, None, "v4 procs io cpu", "The first line: the average since boot."), (5, None, "v5 procs cpu", "`b` = 4, `wa` = 18: waiting for the disk."),
        (6, None, "v6 procs cpu", "The same: the disk is the bottleneck.")],
       [(x, ids) for (x, _), ids in zip(VM_STEPS, ("v1 v4", "vp vrb procs", "vi vbo io", "vc vcu cpu"))], "stack"),
))
page("more", "More tools", "Install them when you need them", J(
    cards([("📋 Inventory", "`inxi -F`, `hwinfo`, `sudo dmidecode -t memory`"), ("🌡️ Temperatures", "`sensors` (`lm-sensors`), `sudo smartctl -a /dev/nvme0` (disk health)"),
           ("📈 Live load", "`htop`, `btop`, `iostat -x 1` (`sysstat`), `nvtop` (GPU)"), ("💾 Disk speed", "`fio`, `sudo hdparm -t /dev/sda`, GNOME Disks"),
           ("🌐 Network speed", "`iperf3` between two machines, `ping` for latency"), ("🔬 Deep dive", "`perf stat`: instructions, cycles, cache misses")], "three"),
))
page("practice", "Cheat sheet and practice", "Inspect and measure", J(
    cheat([("`lshw -short`", "everything, as a tree (`sudo`: more)"), ("`lscpu`, `nproc`", "the CPUs"), ("`free -h`", "the memory: `available` is what counts"), ("`lsblk`, `df -h`", "the disks"),
           ("`lspci`, `lsusb`", "the devices on PCIe and USB"), ("`top`", "who uses the CPU now ([[q]] to leave)"), ("`dd if=... of=... oflag=direct`", "a rough disk speed"), ("`vmstat 1 5`", "the load over time")]),
    term("hw-all", "The lab VM: inspect and measure", cmds=("lshw -short", "free -h")),
))


# ================================================================ flashcards
FLASH = [
    ("01", "Computer", "computer/parts", "Everything but the CPU and RAM is a device", "The OS talks to each device through its driver: `nvme` for the SSD, `usbhid` for the keyboard."),
    ("01", "Computer", "computer/ways", "PC or SoC", "A PC: chips and cards on a board, upgradable. An SoC: almost everything in one chip, small and frugal, nothing to upgrade."),
    ("01", "Computer", "computer/memory", "Unified memory", "In an SoC the CPU, the GPU and the NPU share one RAM: nothing to copy; a graphics card has its own, faster VRAM."),
    ("02", "Boot", "boot/chain", "Firmware → bootloader → kernel → init", "Each stage loads the next one into RAM and starts it; init (systemd, PID 1) starts the services."),
    ("02", "Boot", "boot/uefi", "BIOS or UEFI", "BIOS runs the first 512 bytes of the disk; UEFI runs a program stored as a file (`grubx64.efi`); Secure Boot checks its signature."),
    ("02", "Boot", "boot/soc", "Boot ROM, SPL, U-Boot, device tree", "An SoC starts from code burned in the chip; the kernel gets a `.dtb` that lists the hardware it cannot discover."),
    ("03", "CPU", "cpu/loop", "Fetch, decode, execute", "`pc` points to the next instruction in RAM; the CPU fetches it, decodes it, executes it, and moves on."),
    ("03", "CPU", "cpu/isa", "One program, one ISA", "x86-64, ARM, RISC-V speak different machine codes: `file` tells the ISA of a program, `uname -m` that of the machine; the wrong one gives *Exec format error*."),
    ("03", "CPU", "cpu/cisc", "CISC and RISC", "x86-64: complex instructions of 1 - 15 bytes; ARM: simple instructions of 4 bytes. Inside, x86 splits them into micro-operations."),
    ("03", "CPU", "cpu/cores", "A Linux CPU is a hardware thread", "`nproc` counts them: cores × threads per core; hybrid chips mix P-cores and E-cores."),
    ("04", "Coprocessors", "copro/gpu", "A GPU: the same work on lots of data", "Thousands of small cores, one pixel each; integrated (shares the RAM) or on its own card (with VRAM)."),
    ("04", "Coprocessors", "copro/tpm", "The TPM measures the boot", "It keeps a hash of each stage in its PCRs and releases a sealed key only if they match."),
    ("04", "Coprocessors", "copro/linux", "Three questions", "Is it there (`lspci`)? Which driver (`lsmod`)? What does it show (`/sys/class/drm`, `accel`, `tpm`)?"),
    ("05", "Storage", "storage/hierarchy", "Small and fast, or large and slow", "Registers, caches, RAM, SSD, HDD: if L1 took 1 s, RAM would take 1.7 minutes and a hard disk 58 days."),
    ("05", "Storage", "storage/ramstore", "1 TB = 931 GiB", "Makers count TB = 10¹² bytes, Linux counts GiB = 2³⁰ bytes."),
    ("05", "Storage", "storage/interfaces", "M.2 is a shape, not a speed", "An M.2 card speaks SATA (~550 MB/s, B + M key) or NVMe over PCIe (7 - 14 GB/s, M key)."),
    ("06", "Chipset", "chipset/bridges", "The northbridge moved into the CPU", "The memory controller and the fast PCIe are in the CPU package; the chipset (the old southbridge) hangs on one link."),
    ("06", "Chipset", "chipset/flow", "The slowest link decides", "Two SSDs behind the chipset share its ~8 GB/s link: put the fast parts on the slots wired to the CPU."),
    ("07", "Links", "links/speed", "lanes × one lane; b or B", "PCIe 4.0 x4 = 8 GB/s; USB 10 Gbps = 1.25 GB/s; gigabit Ethernet = 125 MB/s."),
    ("07", "Links", "links/serial", "Why serial", "At high speed the bits of a parallel byte arrive at different times; a serial lane carries its own timing: add lanes for speed."),
    ("07", "Links", "links/usb-speed", "USB-C is a shape, not a speed", "The port, the cable and the device: the slowest decides."),
    ("08", "Tunnels", "tunnels/tunnel", "USB4 tunnels", "DisplayPort, PCIe and USB 3 travel in USB4 packets with a tunnel header; the dock unwraps them."),
    ("09", "Boards", "boards/pi", "A board around an SoC", "The Raspberry Pi 5: BCM2712 + RAM + RP1 (the slow I/O, on PCIe x4), like a southbridge."),
    ("10", "Inspect", "inspect/free", "`available`, not `free`", "Linux fills unused RAM with cache and gives it back: `available` is what a new program can get."),
    ("10", "Inspect", "inspect/dd", "Measure the disk, not the cache", "`dd ... oflag=direct` / `iflag=direct` skips the RAM cache; real benchmarks: `fio`, `iperf3`."),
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



/* ---- the lab VM terminals: the terminal takes the whole width, the panel goes under it ---- */
.wd .wd-b.sb.ext{grid-template-columns:minmax(0,1fr)!important}
.wd .wd-b.sb.ext>div+div{border-left:0!important;border-top:1px solid var(--line)!important}
.wd .wd-b.sb.ext .term{font-size:13px;overflow-x:auto}
.wd .wd-b.sb.ext .term .tout>div{white-space:pre;word-break:normal;overflow-wrap:normal}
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
.term .gr{color:#8ae234;font-weight:700}.term .rd{color:#ef2929;font-weight:700}.term .yl{color:#fce94f}

/* ---- lecture 11: cards ---- */
.acs{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;margin:18px 0}
.ac{border:2px solid #004d65;border-radius:12px;overflow:hidden;background:#fff;display:flex;flex-direction:column}
.ac-h{background:#004d65;color:#fff;font:700 20px system-ui,sans-serif;text-align:center;padding:8px}
.ac-b{padding:12px 14px;text-align:center;display:flex;flex-direction:column;gap:6px;flex:1;font-size:15px}
.ac-i{font-size:28px;line-height:1.2}.ac-w{color:var(--muted);font-size:14px}
.ac-l{margin-top:auto;border:1.5px solid var(--c);border-radius:999px;padding:4px 8px;font-weight:700;color:var(--c);background:color-mix(in srgb,var(--c) 10%,#fff)}
.ac-b p{font-size:13.5px;color:#33555f;margin:4px 0 0;text-align:left}
.hc{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:18px 0}
.hc.two{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}
.hc-c{border:1.5px solid #c9d6db;border-left:4px solid #00838f;border-radius:10px;padding:10px 14px;background:#fff}
.hc-c h4{margin:0 0 4px;font:700 16px system-ui,sans-serif;color:#004d65}.hc-c p{margin:0;font-size:14.5px;line-height:1.5}
.hc-c code{white-space:normal}

/* ---- the scene: a wider side for the hybrid CPU ---- */
@container (min-width:760px){.sc-b.l-side.two.sc-hy{grid-template-columns:minmax(0,1fr) 350px}}
.sc-hy pre.sh.sc-sh{font-size:12.5px}
.sc-hy .sc-st svg.f3{max-height:none}
pre.sh.sc-sh.sc-wide{font-size:12px}

/* ---- who does the job ---- */
.jb-b{padding:12px 18px 16px;display:grid;gap:10px}
.jb-q{font-size:17px;font-weight:600}.jb-q b{font-size:22px;margin-right:8px}
.jb-o{display:flex;flex-wrap:wrap;gap:6px}
.jb-o button{border:1.5px solid #c9d6db;background:#fff;border-radius:999px;padding:5px 12px;font-size:14px;cursor:pointer;color:#1f2d33}
.jb-o button:hover:not([disabled]){border-color:#00838f}
.jb-o button.ok{background:#e8f5e9;border-color:#2e7d46;color:#1b5e20;font-weight:700}
.jb-o button.no{background:#fdecea;border-color:#c62828;color:#b3261e;text-decoration:line-through}
.jb-dots{display:flex;gap:4px;flex-wrap:wrap}
.jb-dots span{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;border:1.5px solid #c9d6db;background:#fff;font-size:15px}
.jb-dots span.ok{background:#e8f5e9;border-color:#2e7d46}.jb-dots span.on{border-color:#e65100;box-shadow:0 0 0 2px #ffe0c2}

/* ---- the late bit, the link calculator ---- */
.sk-c,.lc-c{display:flex;flex-wrap:wrap;align-items:center;gap:6px 14px;padding:8px 18px}
.sk-b,.lc-b{padding:6px 18px 12px}
.sk-svg,.lc-svg{display:block;width:100%;height:auto;max-height:min(330px,calc(100vh - 340px))}
.lc-c .seg button{padding:5px 9px;font-size:13px}
.lc-r{display:grid;grid-template-columns:minmax(0,1fr);gap:8px 20px;align-items:start}
@container (min-width:760px){.lc-r{grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)}}
table.lc-t{width:100%;border-collapse:collapse;font-size:14px}
.lc-t td{padding:4px 8px;border-bottom:1px solid #e6edf0}.lc-t td:first-child{color:var(--muted);white-space:nowrap}
.lc-t td b{color:#004d65}.lc-t tr.hl td{background:#fff3e0}.lc-t tr.hl td b{color:#c2410c}
.lc-c select{font:inherit;font-size:13.5px;padding:4px 8px;border:1.5px solid #c9d6db;border-radius:8px;background:#fff}

/* ---- linked examples: an output and the hardware it describes ---- */
.hx-hint{font-size:13px;color:var(--muted)}
.hx-b{display:grid;grid-template-columns:minmax(0,1fr)}
.hx-b>div{padding:10px 16px;min-width:0}
@container (min-width:800px){.hx-b.l-side{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.hx-b.l-wide{grid-template-columns:minmax(0,1.45fr) minmax(0,1fr)}
 .hx-b.l-side>.hx-out,.hx-b.l-wide>.hx-out{border-left:1px solid var(--line)}}
.hx-b.l-stack>.hx-out{border-top:1px solid var(--line)}
.hx-pic svg.f3{max-height:min(var(--cap,400px),calc(100vh - 330px))}
.hx-b.l-stack .hx-pic svg.f3{max-height:max(150px,min(var(--cap,240px),calc(100vh - 555px)))}
.hx-out{position:relative;max-height:min(430px,calc(100vh - 330px));overflow:auto;background:#f4f6f7}
.hx-b.l-stack .hx-out{max-height:max(130px,min(320px,calc(100vh - 540px)))}
.pg pre.sh.hx-o{margin:0;font-size:12.5px;padding:8px 6px;background:transparent;border:0;white-space:normal;box-shadow:none}
.hx-ln{display:block;white-space:pre;overflow:hidden;text-overflow:ellipsis;min-height:1.45em}
@container (max-width:599px){.hx-ln{white-space:pre-wrap;overflow-wrap:anywhere}}
.hx-k{cursor:pointer;border-radius:3px;transition:background .12s}
.hx-k:hover{background:rgba(0,131,143,.14);box-shadow:0 0 0 1px rgba(0,131,143,.5)}
.hx-k.on{background:#ffe6cc;box-shadow:0 0 0 1.5px #f0b37a;color:#8a4b00}
.hx-k.on .cn,.hx-k.on .fl,.hx-k.on .c{color:#8a4b00}
.hx-p{cursor:pointer}
.hx-p:hover>rect:first-child,.hx-p:hover>polygon:first-child{stroke:#00838f;stroke-width:2.8}
.hx-p.on>rect:not(.keep),.hx-p.on>polygon{fill:#fff3e0;stroke:#e65100;stroke-width:3}
.hx-p.on>rect.keep{stroke:#e65100;stroke-width:3}
.hx-p.on>path,.hx-p.on>polyline,.hx-p.on>line{stroke:#e65100}
.hx-p.on>text{fill:#b23c00}
.hx-p.busy>rect:not(.keep){fill:#e65100;stroke:#b23c00}.hx-p.busy>text{fill:#fff}

/* ---- the side panel of the demo machine: its drawing ---- */
.hw-wrap{display:grid;grid-template-columns:minmax(0,1fr);gap:8px 18px;align-items:start}
@container (min-width:720px){.hw-wrap{grid-template-columns:minmax(0,1.35fr) minmax(0,1fr)}}
.hw-svg svg.f3{max-height:300px}
.hw-side{display:grid;gap:6px}
.hw-src{font-size:12.5px;color:var(--muted)}.hw-src:empty{display:none}.hw-src code{font-size:12px}
.hw-tip{margin:0;font-size:12px;color:var(--muted)}
"""


META = dict(
    num="11", key="iso-11-hardware-v1", short="Hardware",
    title="Hardware components, step by step · ISO Lecture 11",
    description="ISO Lecture 11 – Hardware Components: the parts of a computer, PC and SoC, how it boots, the CPU and its ISA (x86-64, ARM, RISC-V), cores and threads, coprocessors (GPU, NPU, TPM), the memory hierarchy and storage, the chipset, PCIe, USB and the other links, USB4 tunnels, single-board computers, and the commands that inspect and measure the hardware, with step-by-step pictures, simulators and a demo terminal.",
    title_html="Hardware, step by step:<br><span>from the CPU to the cable.</span>",
    lead="What is inside a computer and how the parts talk: the processor and its instruction set, the coprocessors, the memory and the disks, the chipset and the links (PCIe, USB), and how Linux shows all of it (<code>lscpu</code>, <code>lspci</code>, <code>lsusb</code>, <code>lsblk</code>, <code>free</code>).",
    features="every command output linked to a drawing of the hardware it describes: click a line or a part · the drawings of the slides, step by step · simulators of a parallel link, of the speed of a link and of who does the job · a demo terminal that lights up the parts each command looks at",
    starth="Start with the parts of a computer.",
    maphead="From the parts of a computer to the tools that inspect them.",
    how="Text, figures and the simulators were generated with Claude (Anthropic) from the slides of lecture 11 – Hardware Components, following the structure of the interactive lectures 02 to 10. The step-by-step pictures are the drawings of the slides, redrawn; the photos of the boards became block diagrams; every command output is linked, line by line, to a drawing of the machine it describes (the lab VM, a Panther Lake laptop). The demo terminal simulates the lab VM (an ARM machine, as in the slides) and a Panther Lake laptop.",
    checked="The outputs shown are the terminals of the slides (lscpu, lspci, lsusb, lsblk, lshw, free, top, dd, vmstat); the demo terminal prints the same, and adds a few outputs the slides do not show (lspci and lsmod of the VM, uname -a, systemd-analyze, df), written to be realistic. The byte encodings of the ISA examples and the arithmetic of the speeds were checked. It is a teaching model, not a real machine.",
)

if __name__ == "__main__":
    render(COURSE, META, OUT, js=["dev.js", "widgets11.js"], css=CSS)
