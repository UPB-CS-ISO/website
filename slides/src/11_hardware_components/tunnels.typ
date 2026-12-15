#import "/src/slides.typ": *
#import "common.typ": *

#slide[
  = Links Inside Links #text(size: 10pt, weight: "regular")[\ _PCIe and USB carry all the other connections_]
]

#slide[
  == Bibliography
  For this section

  #set text(size: 0.9em)
  + #ward
    - Chapter 3 - _Devices_
  + #uso-book
    - Chapter 8 - _Componente hardware_
]

// ---------------------------------------------------------------------------
// Controllers translate
// ---------------------------------------------------------------------------

// one translation: the link the controller hangs on (PCIe or USB), the
// controller, and the link it gives out; `on` colors it orange
// e.g. #at(0pt, 20pt, translate-row([PCIe], [🌐 network card], [Ethernet], true))
#let translate-row(from, ctrl, to, on) = {
  let ink = if on { changed } else { luma(150) }
  box(width: 225pt, height: 20pt, {
    place(top + left, box(width: 34pt, height: 20pt, radius: 3pt, fill: accent, align(center + horizon, text(size: 0.6em, weight: "bold", fill: white, from))))
    place(top + left, line-arrow((35pt, 10pt), (46pt, 10pt), color: ink, thickness: 1pt, head: 4pt))
    place(top + left, dx: 47pt, unit(kind: "slot", width: 104pt, height: 20pt, on: on, size: 0.6em, ctrl))
    place(top + left, line-arrow((152pt, 10pt), (163pt, 10pt), color: ink, thickness: 1pt, head: 4pt))
    place(top + left, dx: 164pt, box(width: 61pt, height: 20pt, radius: 10pt, fill: if on { changed-fill } else { luma(240) }, stroke: 0.8pt + ink, align(center + horizon, text(size: 0.6em, weight: "bold", fill: if on { changed.darken(15%) } else { luma(80) }, to))))
  })
}

// left: the controllers on PCIe, right: the adapters on USB.
// `step` 1: PCIe, 2: USB, 3: the USB controller is itself on PCIe
#let translate-map(step) = drawing(width: 470pt, height: 160pt, {
  let p = step == 1
  let u = step == 2
  at(0pt, 0pt, text(size: 0.7em, weight: "bold")[on PCIe: a card or a chip])
  for (i, (ctrl, to)) in (
    ([🌐 network card], [Ethernet]),
    ([📶 Wi-Fi card], [Wi-Fi]),
    ([🎮 graphics card], [HDMI, DP]),
    ([💾 SATA controller], [SATA]),
    ([🔌 USB controller], [USB]),
  ).enumerate() {
    at(0pt, 18pt + i * 27pt, translate-row([PCIe], ctrl, to, p or (step == 3 and i == 4)))
  }
  at(245pt, 0pt, text(size: 0.7em, weight: "bold")[on USB: an adapter, a dongle])
  for (i, (ctrl, to)) in (
    ([🌐 USB-Ethernet adapter], [Ethernet]),
    ([🔤 USB-serial adapter], [UART]),
    ([🎧 Bluetooth dongle], [Bluetooth]),
    ([📶 Wi-Fi stick], [Wi-Fi]),
  ).enumerate() {
    at(245pt, 18pt + i * 27pt, translate-row([USB], ctrl, to, u))
  }
  if step >= 3 {
    // the USB controller feeds the whole USB column
    line-arrow((226pt, 136pt), (242pt, 136pt), color: changed, thickness: 1.5pt)
    line-arrow((242pt, 136pt), (258pt, 124pt), color: changed, thickness: 1.5pt)
    at(262pt, 128pt, text(size: 0.65em, fill: changed.darken(15%), weight: "bold")[the USB adapters hang on \ the USB controller, on PCIe])
  }
})

#slide[
  == Controllers Translate
  Every other link hangs on PCIe or USB, through a controller

  #only(1, translate-map(1))
  #only(2, translate-map(2))
  #only("3-", translate-map(3))

  #v(0.2em)
  #only(1)[💡 a _controller_ speaks PCIe on one side and Ethernet, Wi-Fi, HDMI, SATA, ... on the other]
  #only(2)[💡 the same links again, through a small adapter on USB: plug it in, a new network card appears]
  #only("3-")[💡 follow any link back to the CPU: it always ends on PCIe]
]

// ---------------------------------------------------------------------------
// Tunnels: USB4 and Thunderbolt
// ---------------------------------------------------------------------------

// one cable between a laptop and a dock: the links come in on the left, the
// router in the laptop wraps their data in USB4 packets with a header (the
// number of the tunnel), the packets take turns on the cable, the router in
// the dock unwraps them and gives each link out on its own port.
// `n`: how many links are shown (1 USB, 2 + DisplayPort, 3 + PCIe);
// `phase`: 0 nothing marked, 1 wrap, 2 share the cable, 3 unwrap
#let kinds = (
  usb: (accent, [USB 3], 1),
  dp: (ok-color, [DisplayPort], 2),
  pcie: (changed, [PCIe], 3),
)
#let tunnel-ids = (dp: 1, pcie: 2, usb: 3)
#let tunnel-packet(k) = box(height: 12pt, stack(
  dir: ltr,
  box(width: 7pt, height: 12pt, radius: (left: 2pt), fill: luma(90), align(center + horizon, text(
    size: 0.4em,
    fill: white,
    weight: "bold",
    str(tunnel-ids.at(k)),
  ))),
  box(width: 13pt, height: 12pt, radius: (right: 2pt), fill: kinds.at(k).at(0)),
))
#let tunnel(n, phase) = drawing(width: 470pt, height: 150pt, {
  let shown(k) = kinds.at(k).at(2) <= n
  let rows = (("dp", 22pt, [🎮 GPU]), ("pcie", 56pt, [#cpu-icon CPU]), ("usb", 90pt, [🔌 USB controller]))
  let outs = (("dp", 22pt, [🖥️ monitor]), ("pcie", 56pt, [💾 SSD, 🎮 GPU]), ("usb", 90pt, [⌨️ keyboard]))
  // the laptop side: each link comes to the router as it is
  at(0pt, 0pt, text(size: 0.6em, weight: "bold")[💻 laptop])
  for (k, y, who) in rows {
    if shown(k) {
      let (c, name, _) = kinds.at(k)
      at(0pt, y - 11pt, box(width: 58pt, height: 22pt, radius: 3pt, stroke: 0.8pt + c, inset: (x: 3pt), align(
        left + horizon,
        text(size: 0.5em)[#who \ #text(weight: "bold", fill: c, name)],
      )))
      at(66pt, y - 5pt, box(width: 14pt, height: 10pt, radius: 2pt, fill: c))
      wire((58pt, y), (90pt, y), stroke: 1.2pt + c)
    }
  }
  // the two routers; the one at work is dark
  let router(x, title, sub, on) = at(x, 6pt, unit(kind: if on { "dark" } else { "unit" }, width: 56pt, height: 100pt, size: 0.55em, sub: sub)[USB4 \ router \ #title])
  router(90pt, [📦 wrap], [adds a header], phase == 1)
  router(318pt, [📭 unwrap], [reads, removes it], phase == 3)
  // the cable, with the packets of the tunnels taking turns
  at(146pt, 46pt, box(width: 172pt, height: 20pt, radius: 10pt, fill: luma(240), stroke: if phase == 2 { 2pt + accent } else {
    1pt + luma(140)
  }))
  let order = ("dp", "pcie", "usb", "dp", "pcie", "dp", "usb").filter(shown)
  for (i, k) in order.enumerate() { at(152pt + i * 23pt, 50pt, tunnel-packet(k)) }
  at(150pt, 30pt, text(size: 0.55em, weight: "bold")[one USB-C cable: 40 or 80 Gbit/s, shared])
  // the dock side: each link rebuilt, on its own port
  at(380pt, 0pt, text(size: 0.6em, weight: "bold")[🔌 dock])
  for (k, y, what) in outs {
    if shown(k) {
      let (c, name, _) = kinds.at(k)
      wire((374pt, y), (404pt, y), stroke: 1.2pt + c)
      at(386pt, y - 5pt, box(width: 14pt, height: 10pt, radius: 2pt, fill: c))
      at(404pt, y - 11pt, box(width: 66pt, height: 22pt, radius: 3pt, stroke: 0.8pt + c, inset: (x: 3pt), align(
        left + horizon,
        text(size: 0.5em)[#text(weight: "bold", fill: c, name) \ #what],
      )))
    }
  }
  // one packet, made big, from the wrap step on
  if phase >= 1 {
    let big(w, fill, body, radius) = box(width: w, height: 26pt, radius: radius, fill: fill, align(center + horizon, text(
      size: 0.55em,
      weight: "bold",
      fill: white,
      body,
    )))
    at(110pt, 114pt, text(size: 0.55em, weight: "bold")[one USB4 packet:])
    at(196pt, 108pt, stack(
      dir: ltr,
      big(80pt, luma(90), [header: tunnel 1], (left: 4pt)),
      big(150pt, kinds.dp.at(0), [a piece of the DisplayPort data], (right: 4pt)),
    ))
    at(196pt, 137pt, text(size: 0.5em, fill: luma(80))[which tunnel it belongs to])
    at(276pt, 137pt, text(size: 0.5em, fill: luma(80))[the original data, not changed])
  }
})

#slide[
  == 🚇 Tunnels
  USB4 and Thunderbolt carry other links inside one cable: the cable only moves USB4 packets

  #only(1, tunnel(1, 0))
  #only(2, tunnel(2, 0))
  #only(3, tunnel(3, 0))
  #only(4, tunnel(3, 1))
  #only(5, tunnel(3, 2))
  #only("6-", tunnel(3, 3))

  #set text(size: 0.85em)
  #only(1)[💡 a fast cable carries data in small packets, like a network]
  #only(2)[💡 packets for the monitor travel next to the USB ones: one cable, one more screen]
  #only(3)[💡 PCIe packets too: a GPU or an SSD in an external box works as if it were inside]
  #only(4)[💡 *wrap*: the router cuts each link's data in pieces and adds a *header*: the number of its tunnel]
  #only(5)[💡 *share*: all the packets take turns on the same wires; the monitor gets its part first, the rest is shared]
  #only(6)[💡 *unwrap*: the dock reads the header, removes it, and sends the data to its port: the monitor sees DisplayPort]

  #only("7-", place(bottom + center, dy: -0.4em, info(width: 420pt)[USB4 is Thunderbolt][
    Intel gave *Thunderbolt 3* to the USB group and it became *USB4*; Thunderbolt 4 and 5 are USB4 with stricter rules. USB 3 is just one of the passengers
  ]))
]

// ---------------------------------------------------------------------------
// See them in Linux
// ---------------------------------------------------------------------------

// `lspci` on a Panther Lake laptop (trimmed with "...")
#let laptop-lspci = (
  "$ lspci",
  "00:00.0 Host bridge: Intel Corporation Core Ultra Processors (Series 3) PTL-H12Xe (rev 04)",
  "00:02.0 VGA compatible controller: Intel Corporation Panther Lake [Arc B390] (rev 04)",
  "...",
  "00:0b.0 Processing accelerators: Intel Corporation Core Ultra Processors (Series 3) NPU (rev 04)",
  "00:0d.0 USB controller: Intel Corporation Core Ultra Processors (Series 3) Type-C Subsystem xHCI (rev 01)",
  "00:0d.2 USB controller: Intel Corporation Core Ultra Processors (Series 3) Thunderbolt DMA0 (rev 01)",
  "...",
  "00:14.0 USB controller: Intel Corporation Core Ultra Processors (Series 3) Standalone xHCI Controller (rev 01)",
  "00:14.3 Network controller: Intel Corporation Core Ultra Processors (Series 3) CNVi Wi-Fi (rev 01)",
  "00:14.7 Bluetooth: Intel Corporation Core Ultra Processors (Series 3) CNVi Bluetooth (rev 01)",
  "00:15.0 Serial bus controller: Intel Corporation Core Ultra Processors (Series 3) I2C #0 (rev 01)",
  "...",
  "00:1f.3 Audio device: Intel Corporation Core Ultra Processors (Series 3) HD Audio (rev 01)",
  "00:1f.4 SMBus: Intel Corporation Core Ultra Processors (Series 3) SMBus (rev 01)",
  "00:1f.5 Serial bus controller: Intel Corporation Core Ultra Processors (Series 3) SPI (flash) Controller (rev 01)",
  "01:00.0 Non-Volatile memory controller: Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less) (rev 01)",
)

#slide[
  == See the Controllers
  Each `lspci` line is a controller: PCIe on one side, something else on the other

  #set text(size: 0.58em)
  #mark-terminal(laptop-lspci, (
    (16, ((2, "VGA compatible controller"), (16, "Non-Volatile memory controller"))),
    (16, ((9, "Network controller"), (10, "Bluetooth"), (13, "Audio device"))),
    (16, ((5, "USB controller"), (6, "Thunderbolt DMA0"), (8, "USB controller"))),
    (16, ((11, "I2C #0"), (14, "SMBus"), (15, "SPI (flash) Controller"))),
    (16, ((4, "NPU"),)),
  ))
  #set text(size: 1em / 0.58)

  #v(0.2em)
  #only(1)[💡 PCIe to the 🖥️ screen (the GPU) and to 💾 flash (the NVMe SSD)]
  #only(2)[💡 PCIe to the 📶 radio (Wi-Fi, Bluetooth) and to 🔊 sound]
  #only(3)[💡 PCIe to 🔌 USB; the Thunderbolt controller carries PCIe and DisplayPort through USB-C: the tunnels]
  #only(4)[💡 even the small buses: I²C (touchpad, sensors), SMBus (RAM modules), SPI (the firmware chip)]
  #only("5-")[💡 and a coprocessor: the NPU; the kernel has a driver for each controller, the controller does the rest]
]
