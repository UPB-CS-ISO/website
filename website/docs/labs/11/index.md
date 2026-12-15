# 11. Hardware Components

In the tenth lab you saw how systemd starts the services of the computer. In this lab you look at the **hardware**
that all of them run on, with the commands that **inspect** it: the **processor** and its **instruction set**
(`uname -m`, `file`), its **cores** and **threads** (`nproc`, `lscpu`), the **memory** (`free`), the **disks**
(`lsblk`), the devices on the **PCIe** and **USB** buses (`lspci`, `lsusb`), the **coprocessors** (the GPU), the whole
tree at once (`lshw`) and the **boot** (`systemd-analyze`). At the end, you **measure**: who uses the processor
(`top`), how fast the disk is (`dd`), and what the system waits for (`vmstat`).

The most important idea of this lab is that the **kernel** finds the hardware at boot and shows it as **files** in
`/proc` and `/sys`: every part hangs on a **bus**, and each inspection command reads these files and prints one part of
the tree.

## Objectives

- Find where the hardware commands take their data from: `/proc` and `/sys`
- Find the architecture of the processor with `uname -m`, and the architecture of a program with `file`
- Count the CPUs, the cores and the threads, and find the caches they share, with `nproc` and `lscpu`
- Read the memory of the system with `free -h`, and tell `free` from `available`
- List the disks and their partitions with `lsblk`, and tell an SSD from a hard disk
- List the PCIe devices and their drivers with `lspci`, `lspci -k` and `lspci -tv`
- List the USB devices and their speeds with `lsusb` and `lsusb -t`
- Find the GPU and the other coprocessors in `/sys/class` and `/dev`, and their drivers with `lsmod`
- See the whole hardware tree with `lshw -short`, and the data of the firmware with `dmidecode`
- Find how the system booted with `/sys/firmware/efi`, `/proc/cmdline`, `dmesg` and `systemd-analyze`
- Measure the load of the processor with `top`, the speed of a disk with `dd`, and the waits of the system with
  `vmstat`

## Resources

1. _[Razvan Deaconescu, Razvan Rughinis, Mihai Carabas, Alexandru Radovici, Utilizarea Sistemelor de
   Operare, Printech 2021](https://github.com/systems-cs-pub-ro/carte-uso/releases/download/uso-ed1-2021/uso.pdf)_
   - Chapter 8 - _Componente hardware_, section 8.6
2. _Brian Ward, How LINUX Works, 3rd Edition, No Starch Press, 2021_
   - Chapter 1 - _The Big Picture_, section 1.2
   - Chapter 3 - _Devices_, sections 3.2, 3.4 and 3.6
   - Chapter 8 - _A Closer Look at Processes and Resource Utilization_
3. _David A. Patterson, John L. Hennessy, Computer Organization and Design RISC-V Edition, 2nd Edition, Morgan
   Kaufmann, 2020_ (for the curious: how a processor and its caches work)
4. The lecture slides: [11. Hardware Components](/docs/lectures/11)
5. The manual pages: `man uname`, `man file`, `man nproc`, `man lscpu`, `man free`, `man lsblk`, `man df`, `man lspci`,
   `man lsusb`, `man lsmod`, `man lshw`, `man dmidecode`, `man dmesg`, `man systemd-analyze`, `man efibootmgr`,
   `man top`, `man dd`, `man vmstat`, `man 5 proc` (search for `/proc/cpuinfo` and `/proc/meminfo`) and `man 5 sysfs`

## Fedora and Ubuntu

The commands are the same on both. The examples come from two computers: a laptop with an Intel Core Ultra X9 388H
(`lscpu`, `lspci`, `lsusb`, `lshw`) and a virtual machine (the rest). **Your computer has other parts**: compare the
form of the output, not the values.

|                                           | Fedora                                                             | Ubuntu                                      |
| ----------------------------------------- | ------------------------------------------------------------------ | ------------------------------------------- |
| `lshw`, if it is missing                  | `sudo dnf install lshw`                                            | `sudo apt install lshw`                     |
| the kernel and its _initramfs_ in `/boot` | `vmlinuz-<VERSION>`, `initramfs-<VERSION>.img`                     | `vmlinuz-<VERSION>`, `initrd.img-<VERSION>` |
| the file system of the home directory     | `btrfs`, which compresses the files                                | `ext4`                                      |
| programs for other processors             | `sudo dnf install qemu-user-static-aarch64 qemu-user-static-riscv` | `sudo apt install qemu-user-static`         |

In a **virtual machine** (VirtualBox), the commands show the hardware that VirtualBox invents, not the parts of your
computer: a `VMware SVGA II Adapter` GPU, a `VirtualBox USB Tablet`, a disk `sda`. A Mac with an Apple processor runs an
ARM virtual machine: there, `uname -m` prints `aarch64`.

## Where the Data Comes From

The kernel finds the hardware at boot, loads a **driver** for each part, and shows what it found as files in two
directories: `/proc` (you met it for processes in [lab 03](/docs/labs/03#the-proc-file-system)) and `/sys`. The
inspection commands only read these files and print them as a table.

![How Linux sees the hardware](./images/hardware-tree.svg)

| Part      | Command                         | The files it reads                           |
| --------- | ------------------------------- | -------------------------------------------- |
| processor | `nproc`, `lscpu`                | `/proc/cpuinfo`, `/sys/devices/system/cpu`   |
| memory    | `free -h`                       | `/proc/meminfo`                              |
| disks     | `lsblk`, `df -h`                | `/sys/block`                                 |
| PCIe      | `lspci`, `lspci -k`             | `/sys/bus/pci/devices`                       |
| USB       | `lsusb`, `lsusb -t`             | `/sys/bus/usb/devices`                       |
| network   | `ip link` (lab 09)              | `/sys/class/net`                             |
| all       | `lshw -short`, `sudo dmidecode` | all of the above; the tables of the firmware |

Most of them work as a normal user; `lshw` and `dmidecode` show more with `sudo`. `/sys/class/<KIND>` groups the
devices by what they do (`net`, `drm` for GPUs, `block` for disks), whatever bus they hang on.

## The Processor

### Architecture: `uname -m` and `file`

A processor understands only one language of machine instructions: its **instruction set architecture** (**ISA**). A
program is compiled for one ISA and runs only on a processor with that ISA. Think of a book printed in one language:
a reader who does not know it cannot use it, however good the story is.

| ISA    | `uname -m` | Found in                           |
| ------ | ---------- | ---------------------------------- |
| x86-64 | `x86_64`   | most PCs and servers (Intel, AMD)  |
| ARM    | `aarch64`  | phones, Raspberry Pi, Apple Macs   |
| RISC-V | `riscv64`  | microcontrollers, new boards; open |

```shell-session
[student@fedora lab11]$ uname -m
x86_64
[student@fedora lab11]$ file hello-x86 hello-arm
hello-x86: ELF 64-bit LSB executable, x86-64, version 1 (SYSV), statically linked, no section header
hello-arm: ELF 64-bit LSB executable, ARM aarch64, version 1 (SYSV), statically linked, no section header
[student@fedora lab11]$ ./hello-x86
hello from x86-64
[student@fedora lab11]$ ./hello-arm
bash: ./hello-arm: cannot execute binary file: Exec format error
```

- `uname -m` printed the ISA of the computer; `file` read the header of each program and printed its ISA.
- The kernel refused `hello-arm` before running it: `Exec format error` means "a program for another ISA".

All the systems of today are **64-bit**: a register, and so a memory address, has 64 bits. A 32-bit program can address
only 4 GiB of memory.

### Cores and Threads: `nproc` and `lscpu`

A **core** is a full processor inside the chip. A core with **SMT** (_Simultaneous Multithreading_, Intel calls it
Hyper-Threading) runs 2 **hardware threads**: two programs share the same execution units. Linux calls each hardware
thread a **CPU**: `nproc` counts them, and that is how many programs can run at the same time. A **hybrid** processor
has two kinds of cores: fast **P-cores** (_performance_) and small **E-cores** (_efficiency_).

| Command                           | What it shows                                                       |
| --------------------------------- | ------------------------------------------------------------------- |
| `nproc`                           | the number of CPUs                                                  |
| `lscpu`                           | a summary: `Model name`, `CPU(s)`, `Thread(s) per core`, the caches |
| `lscpu -e`                        | one line per CPU: its core, its caches, its frequency               |
| `grep -c processor /proc/cpuinfo` | the same number as `nproc`, from the file                           |

```shell-session
[student@fedora ~]$ nproc
16
[student@fedora ~]$ lscpu -e
CPU NODE SOCKET CORE L1d:L1i:L2:L3 ONLINE    MAXMHZ   MINMHZ       MHZ
  0    0      0    0 0:0:0:0          yes 5100.0000 400.0000 1000.2170
  1    0      0    1 4:4:1:0          yes 5100.0000 400.0000 1000.0100
  2    0      0    2 8:8:2:0          yes 5100.0000 400.0000  616.8610
  3    0      0    3 12:12:3:0        yes 5200.0000 400.0000  620.5800
  4    0      0    4 32:32:4:0        yes 4000.0000 400.0000  999.3280
  5    0      0    5 34:34:4:0        yes 4000.0000 400.0000 1096.9500
...
 11    0      0   11 46:46:5:0        yes 4000.0000 400.0000 1185.3230
 12    0      0   12 64:64:8          yes 3700.0000 400.0000 1299.9730
...
 15    0      0   15 70:70:8          yes 3700.0000 400.0000 1299.9460
```

- The column `CORE` is different on every line: 16 cores, **one** thread each. With SMT, every core number appears
  **twice**.
- `L1d:L1i:L2:L3` names the caches of each CPU: the **same number means a shared cache**. CPUs `0` to `3` each have
  their own L2 (`0` to `3`): the P-cores, the fastest (`MAXMHZ` 5100). CPUs `4` to `7` share the L2 `4`: a group of 4
  E-cores. CPUs `12` to `15` have no L3: the low-power E-cores.

## Memory: `free`

The **RAM** keeps the programs that run and their data; it is fast, and lost at power off. Linux uses the RAM that the
programs do not need to keep **copies of files** (the **cache**), and gives it back when a program asks for it.

```shell-session
[student@fedora ~]$ free -h
               total        used        free      shared  buff/cache   available
Mem:           3.8Gi       192Mi       2.6Gi       4.0Mi       1.0Gi       3.5Gi
Swap:             0B          0B          0B
```

| Column       | Meaning                                                                     |
| ------------ | --------------------------------------------------------------------------- |
| `total`      | the RAM that the kernel can use                                             |
| `used`       | taken by the processes                                                      |
| `free`       | not used for anything                                                       |
| `buff/cache` | copies of files, to read them again faster                                  |
| `available`  | what a new program can still get: `free` plus the cache that can be dropped |
| `Swap`       | disk space used as slow, extra RAM when the RAM runs out                    |

:::caution

Look at `available`, not at `free`, to know whether the RAM is enough. A small `free` is good: unused RAM is wasted.

:::

## Storage: `lsblk`

A **disk** keeps the files when the power is off. A **hard disk** (**HDD**) has spinning platters; an **SSD** has flash
chips, with no moving parts, and is much faster. An SSD connects through **SATA** (the cable of the hard disks) or
**NVMe** (PCIe lanes, usually in an **M.2** slot). Linux shows each disk as a **block device** in `/dev`:

| Device         | What it is                                     | Its partitions           |
| -------------- | ---------------------------------------------- | ------------------------ |
| `/dev/sda`     | a SATA or USB disk (the next ones: `sdb`, ...) | `sda1`, `sda2`           |
| `/dev/nvme0n1` | an NVMe SSD (controller `0`, namespace `1`)    | `nvme0n1p1`, `nvme0n1p2` |
| `/dev/mmcblk0` | an SD card or eMMC                             | `mmcblk0p1`              |
| `/dev/vda`     | a virtual disk, in some virtual machines       | `vda1`                   |

```shell-session
[student@fedora ~]$ lsblk
NAME         MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
nvme0n1      259:0    0   10G  0 disk
├─nvme0n1p1  259:2    0  9.9G  0 part /
└─nvme0n1p15 259:3    0   99M  0 part /boot/efi
...
[student@fedora ~]$ lsblk -d -o NAME,SIZE,ROTA,TRAN,MODEL
NAME    SIZE ROTA TRAN   MODEL
nvme0n1  10G    0 nvme   Apple Virtual NVMe Controller
...
```

- `lsblk` showed the disks (`TYPE` `disk`), their partitions (`part`) and the directory where each one is mounted.
- `-d` kept only the disks; `-o` chose the columns: `ROTA` `1` is a rotating disk (HDD), `0` an SSD; `TRAN` is the
  interface (`sata`, `nvme`, `usb`). A virtual disk may report anything.

`df -h` shows how full each mounted file system is. The makers sell disks in **GB** (10⁹ bytes); `lsblk` prints
**GiB** (2³⁰ bytes), so a "512 GB" SSD shows as `476.9G`. `lsblk -b` prints the size in bytes.

## PCIe Devices: `lspci`

**PCIe** (_PCI Express_) is the bus that joins the processor to the fast devices: the GPU, the NVMe SSDs, the USB and
network controllers. Every device has an address `bus:device.function`, such as `00:02.0`. Most of these devices are a
**controller**: PCIe on one side, something else (a screen, flash chips, USB, the radio) on the other.

| Command              | What it shows                                                           |
| -------------------- | ----------------------------------------------------------------------- |
| `lspci`              | one line per device: its address, its class, its name                   |
| `lspci -k`           | also the driver that the kernel uses for each device                    |
| `lspci -s <ADDR> -k` | only the device at `<ADDR>`                                             |
| `lspci -tv`          | the devices as a tree: what hangs behind what                           |
| `sudo lspci -vv`     | everything, also the speed of each link (see [Link Speed](#link-speed)) |

```shell-session
[student@fedora ~]$ lspci
00:00.0 Host bridge: Intel Corporation Core Ultra Processors (Series 3) PTL-H12Xe (rev 04)
00:02.0 VGA compatible controller: Intel Corporation Panther Lake [Arc B390] (rev 04)
...
00:0b.0 Processing accelerators: Intel Corporation Core Ultra Processors (Series 3) NPU (rev 04)
00:0d.0 USB controller: Intel Corporation Core Ultra Processors (Series 3) Type-C Subsystem xHCI (rev 01)
...
00:14.3 Network controller: Intel Corporation Core Ultra Processors (Series 3) CNVi Wi-Fi (rev 01)
...
00:1f.3 Audio device: Intel Corporation Core Ultra Processors (Series 3) HD Audio (rev 01)
...
01:00.0 Non-Volatile memory controller: Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less) (rev 01)
```

- The class says what each device does: `VGA compatible controller` (or `Display`, `3D`) is a GPU,
  `Non-Volatile memory controller` an NVMe SSD, `Network controller` or `Ethernet controller` a network card.
- Bus `00` is inside the processor chip; the SSD is on bus `01`, behind a link that leaves the chip.

```shell-session
[student@fedora ~]$ lspci -k -s 00:05.0
00:05.0 Non-Volatile memory controller: Apple Inc. Device 1a09
	Subsystem: Apple Inc. Device 0000
	Kernel driver in use: nvme
	Kernel modules: nvme
```

- `Kernel driver in use` is the driver that runs the device; `Kernel modules` are the modules that could. A device with
  no `Kernel driver in use` does not work.

On a desktop PC, the slow devices (more USB and SATA ports, audio, the network card) hang on the **chipset**, a chip on
the motherboard joined to the processor by **one** link: `lspci -tv` shows them behind it.

## USB Devices: `lsusb`

**USB** joins the external devices: keyboards, mice, sticks, webcams. A **USB controller** is a PCIe device (`lspci`);
each controller has **root hubs**, and the devices hang on their ports.

```shell-session
[student@fedora ~]$ lsusb
Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
Bus 002 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub
Bus 003 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
Bus 003 Device 002: ID 32ac:0002 Framework HDMI Expansion Card
Bus 003 Device 004: ID 32ac:001c Framework Laptop Webcam Module (2nd Gen)
Bus 003 Device 005: ID 27c6:609c Shenzhen Goodix Technology Co.,Ltd. Goodix Fingerprint USB Device
Bus 004 Device 001: ID 1d6b:0003 Linux Foundation 3.0 root hub
[student@fedora ~]$ lsusb -t
/:  Bus 001.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/1p, 480M
/:  Bus 002.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/4p, 20000M/x2
/:  Bus 003.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/10p, 480M
    |  |
    |  |
    |  |
    |  |
    |  |
    |  |
/:  Bus 004.Port 001: Dev 001, Class=root_hub, Driver=xhci_hcd/2p, 20000M/x2
```

- `ID` is `maker:product`; the webcam and the fingerprint reader are **inside** the laptop, on USB.
- `lsusb -t` drew the tree, with the driver and the **speed** of each link, in megabits per second: `12M` (enough for a
  keyboard), `480M` (USB 2.0), `5000M`, `10000M`, `20000M/x2` (2 lanes of 10 Gb/s).
- A device has one line per **interface** (`If 0`, `If 1`), each with its driver: `uvcvideo` is the webcam.

A USB-C socket is a **shape**, not a speed: it may be USB 2.0 or USB4. A device works at the speed of the slowest of
the port, the cable and itself.

## Coprocessors

A **coprocessor** does one kind of work faster than the CPU: the **GPU** draws the screen and computes in parallel, the
**NPU** runs neural networks, the **TPM** keeps keys safe. Each one is a device with a driver, and appears in three
places:

| Unit | Is it there?                        | Its driver                                              | In `/sys/class` | Device file                             |
| ---- | ----------------------------------- | ------------------------------------------------------- | --------------- | --------------------------------------- |
| GPU  | `lspci` (`VGA`, `Display`, `3D`)    | `i915`, `xe`, `amdgpu`, `nvidia`, `vmwgfx` (VirtualBox) | `drm`           | `/dev/dri/card0`, `/dev/dri/renderD128` |
| NPU  | `lspci` (`Processing accelerators`) | `intel_vpu`, `amdxdna`                                  | `accel`         | `/dev/accel/accel0`                     |
| TPM  | `ls /dev/tpm*`                      | `tpm_tis`, `tpm_crb`                                    | `tpm`           | `/dev/tpm0`                             |

```shell-session
[student@fedora ~]$ lspci | grep -i display
00:0a.0 Display controller: Red Hat, Inc. Virtio GPU (rev 01)
[student@fedora ~]$ lsmod | grep gpu
virtio_gpu             90112  0
virtio_dma_buf         12288  1 virtio_gpu
[student@fedora ~]$ ls /sys/class/drm
card0  card0-Virtual-1  renderD128  version
[student@fedora ~]$ cat /sys/class/drm/card0-Virtual-1/status
connected
```

- `lsmod` listed the loaded **kernel modules** (drivers): `virtio_gpu` runs this GPU.
- `card0` draws the screen, `renderD128` renders and computes; `card0-Virtual-1` is a **connector**, an output for a
  screen, and `status` says whether a screen is plugged in. On Fedora, the GPU may be `card1`.

To watch the load of a GPU, use `nvtop` (any GPU, `sudo dnf install nvtop`), `sudo intel_gpu_top` (package
`intel-gpu-tools`) or `nvidia-smi`.

## The Whole Tree: `lshw` and `dmidecode`

`lshw -short` prints all the hardware as one tree: the motherboard, then what hangs on each bus. With `sudo`, it also
reads the tables of the **firmware** (_DMI_): the model of the computer, the caches, the speed of the RAM.

```shell-session
[student@fedora ~]$ sudo lshw -short
H/W path        Device          Class          Description
==========================================================
                                system         Laptop 13 Pro (Intel Core Ultra Series 3
/0                              bus            FRANMJCP09
/0/4                            processor      Intel(R) Core(TM) Ultra X9 388H
/0/4/6                          memory         24MiB L2 cache
/0/11/0                         memory         64GiB Synchronous 8533 MHz (0.1 ns)
...
/0/100/6/0/1    /dev/nvme0n1    disk           2TB NVMe disk
...
/0/100/14/0     usb3            bus            xHCI Host Controller
/0/100/14/0/6                   multimedia     Laptop Webcam Module (2nd Gen)
...
```

- `H/W path` is the place in the tree: `/0/100/...` hangs behind the bridge `100`, the host bridge `00:00.0` of
  `lspci`. The disk hangs on the NVMe controller, the webcam on the USB controller.

| Command                                 | What it shows                                               |
| --------------------------------------- | ----------------------------------------------------------- |
| `lshw -short`                           | the tree, without the data of the firmware                  |
| `sudo lshw -short -class memory`        | only one class: `memory`, `disk`, `display`, `network`, ... |
| `sudo dmidecode -t system`              | the maker, the model and the serial number                  |
| `sudo dmidecode -t memory`              | each RAM module: size, type (`DDR5`), speed, slot           |
| `sudo dmidecode -s system-product-name` | one value only                                              |

## The Boot

When you press the power button, the **firmware** (**UEFI** on PCs since about 2011, **BIOS** before) checks the
hardware, then starts the **bootloader** (GRUB), which loads the **kernel** and its **initramfs** (a small file system
with the drivers needed to reach the disk). The kernel finds the hardware and starts `systemd` ([lab 10](/docs/labs/10#the-first-process-init)).

| Command                | What it shows                                                  |
| ---------------------- | -------------------------------------------------------------- |
| `ls /sys/firmware/efi` | exists: the system booted with UEFI; missing: BIOS             |
| `sudo efibootmgr`      | the boot entries of the UEFI firmware, in order (`BootOrder`)  |
| `ls /boot`             | the kernels (`vmlinuz-...`) and their initramfs                |
| `cat /proc/cmdline`    | the parameters that the bootloader gave to the kernel          |
| `sudo dmesg`           | the messages of the kernel since boot: the hardware it found   |
| `systemd-analyze`      | how long each stage took: firmware, loader, kernel, user space |

`sudo dmesg | grep -i nvme` finds what the kernel said about the NVMe disks; `sudo dmesg -w` waits and prints the
new messages: plug in a USB stick and watch the kernel find it.

## Measuring

### Who Uses the Processor: `top`

`top` shows the processes that use the processor most, refreshed every 3 seconds (you met `&` and `kill %1` in
[lab 04](/docs/labs/04#starting-a-job-)).

```shell-session
[student@fedora ~]$ yes > /dev/null &
[1] 14
[student@fedora ~]$ top
top - 12:47:55 up 45 min,  0 users,  load average: 0.32, 0.21, 0.12
Tasks:  10 total,   2 running,   8 sleeping,   0 stopped,   0 zombie
%Cpu(s):  5.0 us, 20.0 sy,  0.0 ni, 75.0 id,  0.0 wa,  0.0 hi,  0.0 si,  0.0 st
MiB Mem :   3906.7 total,   2656.9 free,    182.9 used,   1067.0 buff/cache
    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
     14 student   20   0    5628   1452   1340 R 100.0   0.0   0:02.15 yes
...
```

- `yes` used `100.0` `%CPU`: **one** CPU, all the time. The whole system was only 25% busy (`75.0 id`, idle): it has 4
  CPUs. A program that uses one CPU does not run faster on a processor with more cores.
- In `top`, <kbd>1</kbd> shows one line per CPU, <kbd>q</kbd> quits. Then `kill %1` stops `yes`.

### How Fast Is the Disk: `dd`

`dd` copies blocks from a file (`if=`) to another (`of=`) and prints the speed. `/dev/zero` gives zeros forever,
`/dev/null` throws away what it gets. `oflag=direct` and `iflag=direct` skip the cache in RAM: without them, you
measure the RAM, not the disk.

```shell-session
[student@fedora lab11]$ dd if=/dev/zero of=test.img bs=1M count=1024 oflag=direct
1024+0 records in
1024+0 records out
1073741824 bytes (1.1 GB, 1.0 GiB) copied, 0.518263 s, 2.1 GB/s
[student@fedora lab11]$ dd if=test.img of=/dev/null bs=1M iflag=direct
...
1073741824 bytes (1.1 GB, 1.0 GiB) copied, 0.486887 s, 2.2 GB/s
[student@fedora lab11]$ rm test.img
[student@fedora lab11]$ dd if=/dev/zero of=/dev/null bs=1M count=20000
...
20971520000 bytes (21 GB, 20 GiB) copied, 0.909327 s, 23.1 GB/s
```

- `bs=1M count=1024` wrote 1024 blocks of 1 MiB. The disk wrote 2.1 GB/s and read 2.2 GB/s: an NVMe SSD. The last
  `dd` used no disk at all, only the processor and the RAM: 10 times faster.

:::caution

**Write random data on Fedora**: the file system of Fedora (`btrfs`) compresses files, and zeros take almost no space.
Write a file of random data first, then copy it: `head -c 1G /dev/urandom > random.img`.

:::

### What the System Waits For: `vmstat`

`vmstat 1 5` prints one line every second, 5 times; the **first** line is the average since boot.

```shell-session
[student@fedora ~]$ vmstat 1 3
procs -----------memory---------- ---swap-- -----io---- -system-- -------cpu-------
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st gu
 3  3      0 49774780   6524 6861976    0    0  6726  3938 19757   44  6  4 79 11  0  0
 0  4      0 49774528   6524 6861972    0    0     0    36 8430 10240  1  2 79 18  0  0
 0  4      0 49775676   6524 6861972    0    0     0     0 5069 4778  1  1 80 18  0  0
```

| Column     | Meaning                                                                      |
| ---------- | ---------------------------------------------------------------------------- |
| `r`        | processes that wait for a CPU: if it stays above `nproc`, you need more CPUs |
| `b`        | processes blocked, waiting for the disk                                      |
| `bi`, `bo` | blocks read from and written to the disks, per second                        |
| `us`, `sy` | % of CPU time in programs, in the kernel                                     |
| `id`, `wa` | % of CPU time idle, idle while waiting for the disk                          |

- Here `b` stayed at 4 and `wa` at 18%: processes wait for the disk. A high `wa` or `b` means the disk is the
  bottleneck.

## Link Speed

:::note

**Going deeper**

You do not need this section for the exercises of the lab, the 🧪 First Steps. Read it at home: the 🏠 Going Further
exercises and the 📝 Challenges use it.

:::

Every link of the computer (PCIe, USB, network) is **serial**: it sends the bits one after another on a pair of wires
in each direction, a **lane**. A link may have several lanes. The speed of a link is:

```
speed of the link = number of lanes × speed of one lane
```

Storage counts in **bytes** (**GB/s**); cables and networks count in **bits** (**Gb/s**, Gbps). One byte has 8 bits:
divide the bits by 8.

| PCIe generation | One lane, in the specification | One lane, in bytes | x4 (an NVMe SSD) | x16 (a GPU) |
| --------------- | ------------------------------ | ------------------ | ---------------- | ----------- |
| 3.0             | `8GT/s`                        | ~1 GB/s            | ~4 GB/s          | ~16 GB/s    |
| 4.0             | `16GT/s`                       | ~2 GB/s            | ~8 GB/s          | ~32 GB/s    |
| 5.0             | `32GT/s`                       | ~4 GB/s            | ~16 GB/s         | ~64 GB/s    |

| USB             | `lsusb -t`  | In bytes  |
| --------------- | ----------- | --------- |
| USB 2.0         | `480M`      | 60 MB/s   |
| USB 3.2 Gen 1   | `5000M`     | 625 MB/s  |
| USB 3.2 Gen 2   | `10000M`    | 1.25 GB/s |
| USB 3.2 Gen 2x2 | `20000M/x2` | 2.5 GB/s  |
| USB4 (40 Gbps)  | `40000M/x2` | 5 GB/s    |

A "gigabit" Ethernet card moves 1 Gb/s = 125 MB/s: a 1 GB file needs 8 seconds. Real transfers are a bit slower: each
link also sends its own control data.

PCIe shows the speed that a device **can** use (`LnkCap`, _capability_) and the speed it **uses now** (`LnkSta`,
_status_); a device in a slower slot, or one that saves power, uses less:

| Command                                                   | What it shows                                     |
| --------------------------------------------------------- | ------------------------------------------------- |
| `sudo lspci -vv -s <ADDR> \| grep -E 'LnkCap:\|LnkSta:'`  | `Speed 16GT/s, Width x4`: generation 4.0, 4 lanes |
| `cat /sys/bus/pci/devices/0000:<ADDR>/current_link_speed` | the same speed, from the file                     |
| `cat /sys/bus/pci/devices/0000:<ADDR>/current_link_width` | the number of lanes                               |
| `cat /sys/class/net/<IF>/speed`                           | the speed of a wired network card, in Mb/s        |

A virtual device has no real link: in a virtual machine, these commands print nothing, or values that mean nothing.

## Troubleshooting

| Problem                                                                   | Solution                                                                                                             |
| ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `bash: lshw: command not found`                                           | Install it: `sudo dnf install lshw` (Ubuntu: `sudo apt install lshw`)                                                |
| `WARNING: you should run this program as super-user.`                     | `lshw` works without `sudo`, but shows less: run `sudo lshw -short`                                                  |
| `cannot execute binary file: Exec format error`                           | The program is for another ISA: compare `file <PROGRAM>` with `uname -m`                                             |
| `lspci` shows `VMware SVGA II Adapter`, `lsusb` a `VirtualBox USB Tablet` | You are in a virtual machine: it shows the virtual hardware                                                          |
| `dmesg: read kernel buffer failed: Operation not permitted`               | Reading the kernel messages needs `sudo dmesg`                                                                       |
| `dd` prints a speed of many GB/s for a disk                               | You measured the cache: add `oflag=direct` (write) or `iflag=direct` (read); on Fedora, write random data, not zeros |
| `dd: failed to open 'test.img': Invalid argument`                         | The file system does not allow `direct` there (such as `/tmp`, in RAM): work in `~/lab11`                            |
| `dd: error writing 'test.img': No space left on device`                   | Write a smaller file (`count=256`), and delete it at the end                                                         |
| `top` does not quit                                                       | Press <kbd>q</kbd>; a `yes` started with `&` still runs: `kill %1`                                                   |
| `cat: /sys/class/net/<IF>/speed: Invalid argument`                        | The card is Wi-Fi or disconnected: only a connected wired card has a speed there                                     |

## Exercises

- 🧪 [First Steps](#first-steps) (exercises 1 - 14): one idea at a time, in the order of the lab, to do in the lab;
- 🏠 [Going Further](#going-further) (exercises 15 - 33): longer exercises, to do at home; several of them compute the
  speed of a link, explained in [Link Speed](#link-speed);
- 📝 [Challenges](#challenges) (exercises 34 - 41): the hardest ones, like the ones at the exam.

:::danger

This lab only **reads** the hardware. Use `sudo` only for the commands that read (`lshw`, `dmidecode`, `dmesg`,
`lspci -vv`, `efibootmgr` with no options); never give `dd` a device of `/dev` as `of=`: it overwrites the disk.

:::

### 🧪 First Steps {/* #first-steps */}

Do these exercises in order, during the lab. Each one starts with what it wants you to achieve, and tries **one** idea
from the lab: read the section linked under its goal if you get stuck. Run the commands in `~/lab11`, unless the
exercise says otherwise.

1. **The practice tree**: Create the files that the other exercises use, in `~/lab11`.
    <small>→ [Fedora and Ubuntu](#fedora-and-ubuntu)</small>

    1. run these commands (they write three small programs, one for each ISA, that print a line):

       ```bash
       mkdir -p ~/lab11
       cd ~/lab11
       python3 << 'END'
       import struct
       def elf(name, machine, code, msg):
           msg = msg.encode()
           body = code(len(msg)) + msg
           head = b"\x7fELF\x02\x01\x01" + bytes(9) + struct.pack("<HHIQQQIHHHHHH", 2, machine, 1, 0x400078, 64, 0, 0, 64, 56, 1, 0, 0, 0)
           prog = struct.pack("<IIQQQQQQ", 1, 5, 0, 0x400000, 0x400000, 120 + len(body), 120 + len(body), 0x1000)
           open(name, "wb").write(head + prog + body)
       x86 = lambda n: bytes.fromhex("b801000000bf01000000488d3510000000ba") + struct.pack("<I", n) + bytes.fromhex("0f05b83c00000031ff0f05")
       arm = lambda n: struct.pack("<8I", 0xd2800020, 0x100000e1, 0xd2800002 | n << 5, 0xd2800808, 0xd4000001, 0xd2800000, 0xd2800ba8, 0xd4000001)
       rv = lambda n: struct.pack("<9I", 0x00100513, 0x00000597, 0x02058593, n << 20 | 0x613, 0x04000893, 0x73, 0x00000513, 0x05d00893, 0x73)
       elf("hello-x86", 0x3E, x86, "hello from x86-64\n")
       elf("hello-arm", 0xB7, arm, "hello from ARM\n")
       elf("hello-riscv", 0xF3, rv, "hello from RISC-V\n")
       END
       chmod +x hello-*
       ```

    2. list the files of `~/lab11` with their sizes and permissions.

    <details className="reveal">
    <summary>Check</summary>

    2. `ls -l`: `hello-arm` (167 bytes), `hello-riscv` (174 bytes) and `hello-x86` (171 bytes), all `-rwxr-xr-x`.

    </details>

**Where the data comes from**

2. **Only files**: Show that two inspection commands print what is written in files of the kernel.
    <small>→ [Where the Data Comes From](#where-the-data-comes-from)</small>

    1. count the CPUs with `nproc`, then count the lines `processor` of `/proc/cpuinfo`;
    2. print the first line of `/proc/meminfo`, and compare it with the column `total` of `free`;
    3. list `/sys/class/net`, and compare it with the names of `ip link`.

    <details className="reveal">
    <summary>Hint</summary>

    `man grep`: search for `-c`; `man free`: search for `--kibi`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `grep -c processor /proc/cpuinfo` prints the same number as `nproc`.
    2. `head -1 /proc/meminfo`: `MemTotal:` and a number of kB, the same as `free` (in KiB, without `-h`) in the
       column `total`.
    3. The same names: `lo` and your card (`enp0s3` in VirtualBox, `enp...` or `wlp...` on a PC).

    **Why:** the commands only read the files of `/proc` and `/sys`, and print them as a table.

    </details>

**The processor**

3. **Which ISA**: Find the ISA of your computer, the ISA of each program of `~/lab11`, and which ones can run.
    <small>→ [Architecture](#architecture-uname--m-and-file)</small>

    1. print the ISA of your computer;
    2. print the ISA of the three programs `hello-*`, and of `/usr/bin/ls`;
    3. run the three programs; which ones run, and what does the shell say for the others?

    <details className="reveal">
    <summary>Check</summary>

    1. `uname -m`: `x86_64` (a Mac with an Apple processor: `aarch64`).
    2. `file hello-* /usr/bin/ls`: `ARM aarch64`, `UCB RISC-V`, `x86-64`; `/usr/bin/ls` has the ISA of `uname -m`.
    3. On `x86_64`, `./hello-x86` prints `hello from x86-64`; the other two fail with
       `cannot execute binary file: Exec format error` (on `aarch64`, only `hello-arm` runs).

    **Why:** a program runs only on a processor with its ISA; the kernel checks the header before running it.

    </details>

4. **Cores and threads**: Find out how many cores your processor has, and whether they have SMT.
    <small>→ [Cores and Threads](#cores-and-threads-nproc-and-lscpu)</small>

    1. print the model of the processor, the number of CPUs, the threads per core and the cores per socket;
    2. print one line per CPU, and count the **different** cores;
    3. find two CPUs that share an L2 cache, if there are any.

    <details className="reveal">
    <summary>Hint</summary>

    `lscpu | grep -E '...'`; `man lscpu`: search for `--extended` and `--parse`; count with `sort -u` and `wc -l`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `lscpu`: `Model name`, `CPU(s)` (the same number as `nproc`), `Thread(s) per core` (`2` with SMT, `1` without),
       `Core(s) per socket`.
    2. `lscpu -e`; `lscpu -p=CORE | grep -v '^#' | sort -u | wc -l`: the number of cores, half of `nproc` with SMT.
    3. Two CPUs with the same third number in `L1d:L1i:L2`: with SMT, the two threads of a core share all the caches;
       on a hybrid processor, a group of E-cores shares one L2. In a virtual machine, every CPU may have its own.

    **Why:** Linux counts hardware threads, not cores: `nproc` is the number of programs that can run at the same time.

    </details>

**Memory and storage**

5. **How much memory**: Find how much RAM your system has, and how much a new program could still get.
    <small>→ [Memory](#memory-free)</small>

    1. print the memory in units that are easy to read;
    2. read many files with `cat /usr/bin/* &> /dev/null`, then print the memory again; which columns changed?
    3. which number tells you whether you can start one more program?

    <details className="reveal">
    <summary>Check</summary>

    1. `free -h`: `total` a few GiB (the RAM of the PC, or of the virtual machine).
    2. `buff/cache` grew by the size of the files that were not in the cache yet (tens or hundreds of MiB), `free`
       shrank by the same amount; `available` stayed almost the same.
    3. `available`: the cache is given back when a program needs the memory.

    </details>

6. **The disks**: Find your disks, their type and their partitions.
    <small>→ [Storage](#storage-lsblk)</small>

    1. list the disks and their partitions, and where each partition is mounted;
    2. print only the disks, with their name, size, whether they rotate, the interface and the model;
    3. print the size of your first disk in bytes, and turn it into GB (10⁹ bytes): the number the maker sold.

    <details className="reveal">
    <summary>Hint</summary>

    `man lsblk`: search for `--nodeps`, `--output` and `--bytes`; divide with `$((...))` (lab 08) or `bc`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `lsblk`: a disk (`nvme0n1` or `sda`) with partitions; one is mounted on `/`, one on `/boot/efi` (UEFI), Fedora
       also has `/boot`. Fedora also lists `zram0`: swap kept compressed in RAM, not a disk.
    2. `lsblk -d -o NAME,SIZE,ROTA,TRAN,MODEL`: an NVMe SSD has `ROTA` `0` and `TRAN` `nvme`; a VirtualBox disk is
       `sda`, `sata`, `VBOX HARDDISK`, often with `ROTA` `1`.
    3. `lsblk -b -d -o NAME,SIZE`; a "512 GB" SSD: `512110190592` bytes = 512 GB, shown as `476.9G` without `-b`.

    </details>

**Buses and devices**

7. **The PCIe devices**: Find the GPU, the disk controller and the network card of your computer, and their drivers.
    <small>→ [PCIe Devices](#pcie-devices-lspci)</small>

    1. list the PCIe devices; write down the address of the GPU, of the disk controller and of the network card;
    2. print the driver of each of the three, one device at a time;
    3. draw the devices as a tree; which devices are **not** on bus `00`?

    <details className="reveal">
    <summary>Hint</summary>

    `man lspci`: search for `-s`, `-k` and `-t`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `lspci`: the GPU is a `VGA compatible controller` (or `Display`, `3D`); the disk controller is a
       `Non-Volatile memory controller` (NVMe) or a `SATA controller`; the network card is an `Ethernet controller` or
       a `Network controller`. In VirtualBox: `VMware SVGA II Adapter`, `82801HM/HEM ... SATA Controller`,
       `82540EM Gigabit Ethernet Controller`.
    2. `lspci -k -s <ADDR>`: `Kernel driver in use:` such as `i915`, `xe`, `amdgpu`, `nvidia` (VirtualBox: `vmwgfx`);
       `nvme` or `ahci`; `e1000e`, `r8169`, `iwlwifi` (VirtualBox: `e1000`).
    3. `lspci -tv`: the devices behind a bridge or a root port, on buses `01`, `02`, ...: usually the NVMe SSD, the
       dedicated GPU, the network card. A virtual machine often has everything on bus `00`.

    </details>

8. **The USB devices**: Find the USB devices of your computer, their speeds, and watch the kernel find a new one.
    <small>→ [USB Devices](#usb-devices-lsusb) · [The Boot](#the-boot)</small>

    1. list the USB devices; find your keyboard and your mouse (or the webcam of a laptop);
    2. draw the USB tree with the speeds; at what speed does the keyboard work? Why is that enough?
    3. in a second terminal, watch the new messages of the kernel; plug in a USB stick (or the mouse), then list the
       devices again;
    4. find the speed of the stick: is it on a USB 2.0 or on a USB 3 root hub?

    <details className="reveal">
    <summary>Hint</summary>

    `man dmesg`: search for `--follow`; in VirtualBox, the menu Devices → USB passes a device to the virtual machine.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `lsusb`: the root hubs (`1d6b:0002` 2.0, `1d6b:0003` 3.0) and the devices, with their maker; in VirtualBox,
       `80ee:0021 VirtualBox USB Tablet`.
    2. `lsusb -t`: a keyboard works at `12M` or `1.5M`: a few keys per second need very little.
    3. `sudo dmesg -w`: `usb ...: new high-speed USB device number ...` (or `SuperSpeed`), the name of the device, and
       for a stick `sd 6:0:0:0: [sdb] ... Attached SCSI removable disk`; `lsusb` now lists it.
       <kbd>Ctrl</kbd>+<kbd>C</kbd> stops `dmesg`.
    4. `480M`: USB 2.0; `5000M` or more: USB 3, under a root hub with the same speed.

    </details>

9. **The GPU**: Find the GPU of your computer in the three places: on the bus, in the drivers and in `/sys`.
    <small>→ [Coprocessors](#coprocessors)</small>

    1. find the GPU among the PCIe devices, and the name of its driver;
    2. find that driver among the loaded modules;
    3. list the GPUs in `/sys/class/drm` and their device files; which connector has a screen plugged in?
    4. find out whether your computer has an NPU and a TPM.

    <details className="reveal">
    <summary>Hint</summary>

    `cat /sys/class/drm/*/status`, with `grep -H` to see the file names; `ls /dev/accel /dev/tpm*`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `lspci -k | grep -A3 -E 'VGA|Display|3D'`: `Kernel driver in use: i915` (or `xe`, `amdgpu`, `nvidia`,
       `vmwgfx`).
    2. `lsmod | grep <DRIVER>`: one line, with its size and the modules that use it.
    3. `ls /sys/class/drm /dev/dri`: `card0` or `card1`, `renderD128`, and the connectors (`card1-HDMI-A-1`,
       `card1-eDP-1`, `card0-Virtual-1`); `grep -H . /sys/class/drm/*/status`: the screen is on the line `connected`.
    4. `/dev/accel/accel0` only on the new laptops with an NPU; `/dev/tpm0` and `/dev/tpmrm0` on most PCs since 2016,
       not in a virtual machine (`No such file or directory`).

    </details>

10. **The whole tree**: See all the hardware in one tree, and what only the firmware knows.
    <small>→ [The Whole Tree](#the-whole-tree-lshw-and-dmidecode)</small>

    1. print the hardware tree as a normal user, then with `sudo`; which lines appear only with `sudo`?
    2. print only the disks and the network cards of the tree;
    3. print the maker and the model of your computer, then the type and speed of each RAM module.

    <details className="reveal">
    <summary>Hint</summary>

    `man lshw`: search for `-class`; `man dmidecode`: search for `--type` and `--string`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `lshw -short` and `sudo lshw -short`: with `sudo` appear the model of the computer (`system`), the `BIOS`, the
       caches and the RAM modules (`memory`).
    2. `sudo lshw -short -class disk -class network`.
    3. `sudo dmidecode -t system`: `Manufacturer`, `Product Name` (VirtualBox: `innotek GmbH`, `VirtualBox`);
       `sudo dmidecode -t memory`: `Type: DDR4` or `DDR5`, `Speed: ... MT/s`, one block per slot (`No Module Installed`
       for an empty slot).

    </details>

**The boot**

11. **How it booted**: Find out how your system started, and how long each stage took.
    <small>→ [The Boot](#the-boot)</small>

    1. find out whether the system booted with UEFI or BIOS;
    2. list the kernels in `/boot`, and find the one that runs now;
    3. print the parameters that the kernel got from the bootloader;
    4. print how long the boot took, by stage.

    <details className="reveal">
    <summary>Hint</summary>

    `uname -r` prints the version of the running kernel.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ls /sys/firmware/efi`: a list of files on a UEFI system; `No such file or directory` with BIOS (a VirtualBox
       virtual machine boots with BIOS unless EFI is turned on in its settings).
    2. `ls /boot`: one or more `vmlinuz-<VERSION>`; the one whose version is `uname -r` runs now.
    3. `cat /proc/cmdline`: `BOOT_IMAGE=... root=UUID=... ro ...`; on Fedora also `rootflags=subvol=root`, `rhgb quiet`.
    4. `systemd-analyze`: `Startup finished in ... (firmware) + ... (loader) + ... (kernel) + ... (initrd) + ...
       (userspace)`; a virtual machine has no `firmware` and `loader` times.

    </details>

**Measuring**

12. **Who uses the processor**: Show that a busy program uses only one CPU, whatever the number of CPUs.
    <small>→ [Who Uses the Processor](#who-uses-the-processor-top)</small>

    1. start `yes > /dev/null` in the background, then open `top`; what are the `%CPU` of `yes` and the `id` of the
       system?
    2. show one line per CPU in `top`; how many CPUs are busy?
    3. **first** write down the `id` you expect with 2 `yes` running, then start a second one and check;
    4. quit `top` and stop both `yes`.

    <details className="reveal">
    <summary>Hint</summary>

    The keys of `top` are in [Who Uses the Processor](#who-uses-the-processor-top); `jobs` and `kill %<N>` (lab 04).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `yes` near `100.0`; `id` about `100 × (nproc - 1) / nproc` (`75.0` with 4 CPUs, `87.5` with 8).
    2. <kbd>1</kbd>: one `%Cpu` line is near `0.0 id` (the CPU of `yes` may move from one line to another).
    3. With `nproc` CPUs, 2 busy: `id` about `100 × (nproc - 2) / nproc`; each `yes` is at `100.0`.
    4. <kbd>q</kbd>, then `kill %1 %2`; `jobs` prints nothing.

    </details>

13. **How fast is the disk**: Measure how fast your disk writes and reads, and compare it with the RAM.
    <small>→ [How Fast Is the Disk](#how-fast-is-the-disk-dd)</small>

    1. write 512 MiB of random data to `random.img`, without measuring;
    2. copy `random.img` to `test.img`, writing directly to the disk; write down the speed;
    3. read `test.img` directly from the disk, then again **without** `direct`; compare the speeds;
    4. copy 10 GiB of zeros from `/dev/zero` to `/dev/null`, then delete `random.img` and `test.img`.

    <details className="reveal">
    <summary>Hint</summary>

    `man dd`: search for `oflag`, `iflag` and `count`; `man head`: search for `--bytes`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `head -c 512M /dev/urandom > random.img`.
    2. `dd if=random.img of=test.img bs=1M oflag=direct`: about 0.5 - 7 GB/s for an NVMe SSD, 0.3 - 0.5 GB/s for a
       SATA SSD, 0.1 - 0.2 GB/s for a hard disk; a virtual machine shows the speed of the disk of the host, or more.
    3. `dd if=test.img of=/dev/null bs=1M iflag=direct`: the speed of the disk; without `iflag=direct`, many GB/s: the
       file came from the cache in RAM.
    4. `dd if=/dev/zero of=/dev/null bs=1M count=10240`: 10 GB/s or more; `rm random.img test.img`.

    **Why:** without `direct`, `dd` measures the cache in RAM, not the disk.

    </details>

14. **What the system waits for**: Watch the system wait for the disk.
    <small>→ [What the System Waits For](#what-the-system-waits-for-vmstat)</small>

    1. print one line of `vmstat` every second, 5 times, while nothing runs; write down `bi`, `bo` and `wa`;
    2. in a second terminal, write 1 GiB to the disk with `dd if=/dev/zero of=test.img bs=1M count=1024 oflag=direct`
       and, at the same time, run `vmstat 1 5` again; which columns grew?
    3. delete `test.img`.

    <details className="reveal">
    <summary>Check</summary>

    1. `vmstat 1 5`: after the first line, `bi` and `bo` near `0`, `wa` near `0`, `id` near `100`.
    2. `bo` grows to hundreds of thousands (blocks of 1 KiB written per second: the speed of the disk); `b` is `1` and
       `wa` grows. On Fedora, the zeros are compressed: `bo` grows less, `sy` grows.
    3. `rm test.img`.

    **Why:** a process blocked on the disk waits in `b`; its CPU sits idle in `wa`.

    </details>

### 🏠 Going Further {/* #going-further */}

Each exercise starts with its **goal**; you choose the commands. At the end, check the goal itself, not only that each
command worked. The exercises use the programs `hello-*` of `~/lab11` from the First Steps.

**Processors**

15. **Another ISA, emulated**: A program for another ISA cannot run on your processor, but an **emulator** can
    translate its instructions one by one. Run `hello-arm` and `hello-riscv` on your computer.
    <small>→ [Architecture](#architecture-uname--m-and-file) · [Fedora and Ubuntu](#fedora-and-ubuntu)</small>

    1. install the emulators of ARM and RISC-V for user programs;
    2. run `hello-riscv` through its emulator, with the name of the emulator in front;
    3. run `./hello-arm` and `./hello-riscv` directly; what changed since exercise 3?
    4. find the file of the kernel that sends the RISC-V programs to the emulator.

    <details className="reveal">
    <summary>Hint</summary>

    `rpm -ql qemu-user-static-riscv` (Ubuntu: `dpkg -L qemu-user-static`); `ls /proc/sys/fs/binfmt_misc`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo dnf install qemu-user-static-aarch64 qemu-user-static-riscv` (Ubuntu: `sudo apt install qemu-user-static`).
    2. `qemu-riscv64-static ./hello-riscv`: `hello from RISC-V`.
    3. Both run: `hello from ARM`, `hello from RISC-V`. If they still fail, `sudo systemctl restart systemd-binfmt`.
    4. `/proc/sys/fs/binfmt_misc/qemu-riscv64`: `enabled`, the `interpreter` (the emulator) and the `magic` bytes of
       the header that it recognizes.

    **Why:** the kernel reads the header (the same bytes as `file`) and gives the program to the emulator, which
    translates it to your ISA: it works, but much slower than a native program.

    </details>

16. **Read a hybrid processor**: The laptop of [Cores and Threads](#cores-and-threads-nproc-and-lscpu) has three kinds
    of cores. Answer from the output of the section, on paper.

    1. how many cores, and how many threads per core?
    2. group the CPUs by their L2 cache; how many groups are there, and which CPUs are in each?
    3. which CPUs have no L3? Which are the fastest?
    4. a program with one thread starts; on which CPU would you like the kernel to run it, and why?

    <details className="reveal">
    <summary>Check</summary>

    1. 16 cores (16 different values in `CORE`), one thread each: no SMT.
    2. 7 groups: `0`, `1`, `2`, `3` (each alone, own L2), `4`-`7` (L2 `4`), `8`-`11` (L2 `5`), `12`-`15` (L2 `8`).
    3. `12`-`15` have no L3 (only `64:64:8`): the low-power E-cores; the fastest are `0`-`3` (`MAXMHZ` 5100 and 5200),
       the P-cores.
    4. On CPU `3` (5200 MHz) or another P-core: one thread runs only on one core, so it needs the fastest one.

    </details>

17. **Am I in a virtual machine?**: A virtual machine shows the hardware of its host only in part. Find three proofs,
    on your computer, of whether it is a virtual machine.
    <small>→ [Where the Data Comes From](#where-the-data-comes-from)</small>

    1. find the word `hypervisor` among the `flags` of `/proc/cpuinfo`;
    2. print the product name of the computer from the firmware;
    3. print the name of the hypervisor with a command of systemd.

    <details className="reveal">
    <summary>Hint</summary>

    `grep -c` or `grep -o`; `man systemd-detect-virt`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `grep -o -w hypervisor /proc/cpuinfo | head -1`: `hypervisor` in a virtual machine, nothing on a PC.
    2. `sudo dmidecode -s system-product-name`: `VirtualBox`, or the model of the PC.
    3. `systemd-detect-virt`: `oracle` (VirtualBox), `kvm`, `vmware`, `apple`, ...; `none` on a PC.

    </details>

18. **The features of the processor**: Two processors with the same ISA may know different extra instructions. Find
    which ones yours has.
    <small>→ [Cores and Threads](#cores-and-threads-nproc-and-lscpu)</small>

    1. print the flags of the first CPU, one per line, and count them;
    2. find out whether your processor has `avx2` and `avx512f` (vector instructions) and `aes` (encryption);
    3. find out whether it can run virtual machines fast: `vmx` (Intel) or `svm` (AMD).

    <details className="reveal">
    <summary>Hint</summary>

    `grep -m1 flags /proc/cpuinfo`, `tr ' ' '\n'` (lab 06).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `grep -m1 '^flags' /proc/cpuinfo | tr ' ' '\n' | tail -n +3 | wc -l`: about 100 - 200.
    2. Most processors since 2013 have `avx2` and `aes`; `avx512f` only some Intel servers and AMD Zen 4 and newer.
    3. `vmx` or `svm` on a PC; in a virtual machine, usually neither: the host keeps them.

    </details>

**Memory and storage**

19. **The cache at work**: Show that Linux keeps a file in RAM after the first read, and that the second read is faster.
    <small>→ [Memory](#memory-free) · [How Fast Is the Disk](#how-fast-is-the-disk-dd)</small>

    1. write 512 MiB of random data to `cache.img`, then drop the cache of the kernel;
    2. print `buff/cache`, read the file with `dd` (no `direct`), print `buff/cache` again;
    3. read the file again with `dd`, and compare the two speeds; then delete it.

    <details className="reveal">
    <summary>Hint</summary>

    `man 5 proc`: search for `drop_caches`; write to it with `echo 3 | sudo tee ...` (lab 05).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `head -c 512M /dev/urandom > cache.img`; `sync; echo 3 | sudo tee /proc/sys/vm/drop_caches`.
    2. `buff/cache` grows by about 512 MiB.
    3. The first `dd if=cache.img of=/dev/null bs=1M`: the speed of the disk; the second: many GB/s, from RAM.
       `rm cache.img`.

    </details>

20. **What is full**: A colleague says "my disk is full". Find, on your computer, how full each file system is and
    which directories of your home are the biggest.
    <small>→ [Storage](#storage-lsblk)</small>

    1. print how full each mounted file system is, in units easy to read, only for the real disks;
    2. print the file system type of each partition;
    3. print the 5 biggest directories directly under your home.

    <details className="reveal">
    <summary>Hint</summary>

    `man df`: search for `--exclude-type`; `man lsblk`: search for `--fs`; `du -sh ~/* ~/.[!.]* | sort -h` (lab 02).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `df -h -x tmpfs -x devtmpfs`: `/` and `/boot` with their `Use%`; on Fedora, `/` and `/home` are on the same
       `btrfs` partition, with the same numbers.
    2. `lsblk -f`: `btrfs` (Ubuntu: `ext4`), `vfat` for `/boot/efi`, `ext4` for `/boot` on Fedora.
    3. `du -sh ~/* ~/.[!.]* 2> /dev/null | sort -h | tail -5`: often `.cache` and `.local`.

    </details>

21. **The RAM modules**: Your computer may have free RAM slots. Find, from the firmware, how many slots it has, how
    many are used, and the most RAM it can take.
    <small>→ [The Whole Tree](#the-whole-tree-lshw-and-dmidecode)</small>

    1. print the number of slots and the maximum capacity;
    2. print, for each slot, its size, or that it is empty;
    3. check that the sizes add up to the `total` of `free` (or a bit more).

    <details className="reveal">
    <summary>Hint</summary>

    `man dmidecode`: search for `Physical Memory Array`; `grep -E 'Size|Maximum|Number Of Devices'`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo dmidecode -t memory | grep -E 'Maximum Capacity|Number Of Devices'`: such as `64 GB` and `2` or `4`.
    2. `sudo dmidecode -t memory | grep -E '^\s+Size:'`: `Size: 8 GB`, `Size: No Module Installed`.
    3. `free` shows a bit less: the firmware and the GPU keep part of the RAM. A virtual machine shows the RAM that
       VirtualBox gives it.

    </details>

**Links**

22. **How fast is the link of the SSD**: Find the PCIe generation and the number of lanes of your NVMe SSD, and the
    most it could move. <small>→ [Link Speed](#link-speed)</small>

    1. find the address of the SSD;
    2. print what its link can do and what it uses now;
    3. compute the speed of the link in GB/s, and compare it with what `dd` measured in exercise 13.

    <details className="reveal">
    <summary>Check</summary>

    1. `lspci | grep -i 'non-volatile'`: such as `01:00.0`.
    2. `sudo lspci -vv -s 01:00.0 | grep -E 'LnkCap:|LnkSta:'`: such as `Speed 16GT/s, Width x4` on both lines (PCIe
       4.0, 4 lanes); `LnkSta` may be lower while the SSD sleeps. A SATA SSD or a virtual machine: no NVMe line.
    3. 4 lanes × ~2 GB/s = ~8 GB/s; `dd` measured less: the flash chips are slower than the link.

    </details>

23. **The links of the GPU**: A GPU uses 16 lanes. Find the link of your GPU, and whether it works at its full speed.
    <small>→ [Link Speed](#link-speed)</small>

    1. find the address of the GPU, then the speed and width of its link, from `/sys`;
    2. compare them with `LnkCap`; are they the same?
    3. compute the speed of the link in GB/s.

    <details className="reveal">
    <summary>Check</summary>

    1. `cat /sys/bus/pci/devices/0000:<ADDR>/current_link_speed` and `current_link_width`: such as `16.0 GT/s PCIe`
       and `16` for a dedicated GPU. An integrated GPU, inside the chip of the processor, has no real link: the files
       are missing, or show a value that means nothing.
    2. `LnkSta` may be lower than `LnkCap` while the GPU is idle: it lowers the speed to save power.
    3. Such as 16 lanes × ~2 GB/s = ~32 GB/s for PCIe 4.0 x16.

    </details>

24. **USB in bits and bytes**: Your colleague copies a 4 GB film to a stick and says that USB is slow. Find out from
    `lsusb -t` how long the copy should take, at best.
    <small>→ [Link Speed](#link-speed) · [USB Devices](#usb-devices-lsusb)</small>

    1. plug in a stick (or use any USB device) and find its speed in `lsusb -t`;
    2. turn the speed into MB/s, and compute the time to copy 4 GB;
    3. plug the stick into another port (or use a USB 2.0 cable or hub); does the speed change?

    <details className="reveal">
    <summary>Check</summary>

    1. Such as `480M` or `5000M`.
    2. `480M`: 480 / 8 = 60 MB/s, 4000 / 60 ≈ 67 s; `5000M`: 625 MB/s, ≈ 6.4 s. The stick itself is often slower
       than the link.
    3. A USB 3 stick in a USB 2.0 port: `480M`: the slowest of the port, the cable and the device decides.

    </details>

25. **The network card**: Find the speed of your network card, and how long a 1 GB download needs, at best.
    <small>→ [Link Speed](#link-speed)</small>

    1. find the name of your card and its driver;
    2. print its speed from `/sys`;
    3. compute the time to download 1 GB at this speed.

    <details className="reveal">
    <summary>Hint</summary>

    `ip route` names the card of the default route (lab 09); `readlink /sys/class/net/<IF>/device/driver`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `ip route | grep default`: such as `enp0s31f6`; the driver:
       `basename "$(readlink /sys/class/net/<IF>/device/driver)"`, such as `e1000e` (VirtualBox: `e1000`).
    2. `cat /sys/class/net/<IF>/speed`: `1000` (Mb/s), or `Invalid argument` for Wi-Fi.
    3. 1000 Mb/s = 125 MB/s: 1000 / 125 = 8 s.

    </details>

26. **The tree of PCIe**: Find which devices of your computer hang directly on the processor and which ones behind a
    bridge or the chipset. <small>→ [PCIe Devices](#pcie-devices-lspci)</small>

    1. print the PCIe tree with the names of the devices;
    2. find the root ports (`PCI bridge`) and what hangs behind each;
    3. which devices share one link to the processor?

    <details className="reveal">
    <summary>Check</summary>

    1. `lspci -tv`.
    2. Lines `+-<DEV>-[<BUS>]--` are bridges: the devices behind them are on bus `<BUS>`; an empty `--` is a port with
       nothing plugged in.
    3. On a desktop PC, the devices behind the chipset bridge (SATA, more USB, the network card, audio) share its one
       link; a laptop SoC has them all on bus `00`. In a virtual machine, everything is on bus `00`.

    </details>

**Coprocessors and drivers**

27. **A driver for each device**: Write a loop that prints, for every PCIe device, its address and its driver, from
    `/sys`. <small>→ [PCIe Devices](#pcie-devices-lspci)</small>

    1. list `/sys/bus/pci/devices`;
    2. for one device, print the target of its link `driver`;
    3. write the loop; mark the devices with no driver with `-`.

    <details className="reveal">
    <summary>Hint</summary>

    `for d in /sys/bus/pci/devices/*; do ...; done`, `[[ -e $d/driver ]]` and `basename` (lab 08).

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. One link per device: `0000:00:00.0`, `0000:00:02.0`, ...
    2. `readlink /sys/bus/pci/devices/0000:00:02.0/driver`: `../../../bus/pci/drivers/i915` (or another GPU driver).
    3. One line per device, the same drivers as `lspci -k`:

       ```bash
       for d in /sys/bus/pci/devices/*; do
           if [[ -e $d/driver ]]; then drv=$(basename "$(readlink "$d/driver")"); else drv=-; fi
           echo "$(basename "$d") $drv"
       done
       ```

    </details>

28. **Watch the GPU**: Your GPU has a load, like the processor. Watch it while it works.
    <small>→ [Coprocessors](#coprocessors)</small>

    1. install `nvtop` and start it;
    2. play a video in the browser (or move windows around), and watch the load and the memory of the GPU;
    3. find the processes that use the GPU now.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo dnf install nvtop` (Ubuntu: `sudo apt install nvtop`); `nvtop` shows one block per GPU. In a virtual
       machine: `No GPU to monitor.`
    2. The load grows; the video may use the line `DEC` (the video decoder), not the 3D cores. An integrated GPU uses
       the RAM of the system: `MEM` is part of `total` in `free`.
    3. The table at the bottom: the browser, `sway` (`Graphic`).

    </details>

**The boot**

29. **What slowed the boot**: The boot of your computer took a few seconds. Find what took the most.
    <small>→ [The Boot](#the-boot)</small>

    1. print the 5 units that took the longest to start;
    2. print the chain of units that the graphical target waited for;
    3. find the first message of the kernel, and the time of its last message about your disk.

    <details className="reveal">
    <summary>Hint</summary>

    `man systemd-analyze`: search for `blame` and `critical-chain`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `systemd-analyze blame | head -5`: often `NetworkManager-wait-online.service`, `plymouth-...`, `dnf-makecache`.
    2. `systemd-analyze critical-chain graphical.target`: a tree, with the time after `@` and the duration after `+`.
    3. `sudo dmesg | head -1`: `[    0.000000] Linux version ...`; `sudo dmesg | grep -i -E 'nvme|sda' | tail -1`: a
       time under a few seconds.

    </details>

30. **The boot entries**: The UEFI firmware keeps a list of operating systems to start. Find it.
    <small>→ [The Boot](#the-boot)</small>

    1. print the boot entries of the firmware;
    2. find the entry that started this boot and the order in which the firmware tries them;
    3. find, on the EFI partition, the file of the entry of Fedora.

    <details className="reveal">
    <summary>Check</summary>

    1. `sudo efibootmgr`: `Boot0000* Fedora`, ... With BIOS: `EFI variables are not supported on this system.`
    2. `BootCurrent: 0000` and `BootOrder: 0000,0001,...`.
    3. `sudo ls /boot/efi/EFI/fedora`: `shimx64.efi`, `grubx64.efi` (Ubuntu: `/boot/efi/EFI/ubuntu`).

    </details>

**Measuring**

31. **All the CPUs at work**: Load every CPU of your computer, and show that the system is then 0% idle.
    <small>→ [Who Uses the Processor](#who-uses-the-processor-top)</small>

    1. start as many `yes > /dev/null` as `nproc` says, with one loop;
    2. check the column `id` of `vmstat 1 3`, and the column `r`;
    3. start one more `yes`; what changes in `r` and in the `%CPU` of each `yes`?
    4. stop all of them with one command.

    <details className="reveal">
    <summary>Hint</summary>

    `for i in $(seq "$(nproc)"); do ...; done` (lab 08); `man pkill`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    1. `for i in $(seq "$(nproc)"); do yes > /dev/null & done`.
    2. `id` near `0`, `r` about `nproc`.
    3. `r` is `nproc + 1`; in `top`, the `yes` share the CPUs: each one a bit under `100.0`.
    4. `pkill yes` (or `kill $(jobs -p)`).

    </details>

**The report**

32. **The hardware report**: A colleague wants to know what computer you have. Write `~/lab11/hwreport.sh`, a script
    that prints, one per line: the ISA, the model of the processor, the number of CPUs, the total RAM, each disk (name,
    size, SSD or HDD) and the GPU.
    <small>→ [Where the Data Comes From](#where-the-data-comes-from) · [Shell Scripts](/docs/labs/08#shell-scripts)</small>

    1. write the script, with one command for each line;
    2. run it, and compare each line with the commands of the First Steps.

    <details className="reveal">
    <summary>Hint</summary>

    `lscpu` and `sed -n 's/^Model name: *//p'`; `free -h | awk ...`; `lsblk -d -n -o NAME,SIZE,ROTA`;
    `lspci | grep -E 'VGA|Display|3D' | cut -d: -f3`.

    </details>

    <details className="reveal">
    <summary>Check</summary>

    2. Such as:

       ```
       ISA: x86_64
       Processor: 13th Gen Intel(R) Core(TM) i5-13400
       CPUs: 16
       RAM: 31Gi
       Disk: nvme0n1 476.9G SSD
       GPU: Intel Corporation Raptor Lake-S GT1 [UHD Graphics 730] (rev 04)
       ```

       `shellcheck hwreport.sh` prints nothing.

    </details>

**Clean up**

33. **Clean up**: Remove everything that the lab created.

    1. stop every `yes` that still runs;
    2. delete `~/lab11`;
    3. if you installed them only for this lab, remove `nvtop` and the emulators of exercise 15.

    <details className="reveal">
    <summary>Check</summary>

    1. `pkill yes`; `pgrep yes` prints nothing.
    2. `rm -r ~/lab11`.
    3. `sudo dnf remove nvtop qemu-user-static-aarch64 qemu-user-static-riscv` (Ubuntu:
       `sudo apt remove nvtop qemu-user-static`); `ls /proc/sys/fs/binfmt_misc` has no `qemu-*` left.

    </details>

### 📝 Challenges {/* #challenges */}

These exercises are like the ones at the exam: each one gives a **result** to reach, not the steps, and ends with the
**Check** that will grade it. Several need [Link Speed](#link-speed). They all start from this setup; then each
challenge creates its own files, with commands that you can run again to start over:

```bash
id bob &> /dev/null || sudo useradd -m -s /bin/bash bob
sudo mkdir -p /srv/exam
sudo chown student: /srv/exam
```

At the end, clean up:

```bash
sudo pkill -u bob yes
sudo rm -rf /srv/exam
```

34. **Sort the programs**: Move each program of `/srv/exam/bin` into a directory named after its ISA:
    `/srv/exam/bin/x86-64`, `/srv/exam/bin/aarch64` or `/srv/exam/bin/riscv`. Their names do not tell the ISA.

    ```bash
    rm -rf /srv/exam/bin && mkdir /srv/exam/bin && cd /srv/exam/bin
    python3 << 'END'
    import random, struct
    random.seed(11)
    for i in range(12):
        machine = random.choice((0x3E, 0xB7, 0xF3))
        head = b"\x7fELF\x02\x01\x01" + bytes(9) + struct.pack("<HHIQQQIHHHHHH", 2, machine, 1, 0x400078, 64, 0, 0, 64, 56, 1, 0, 0, 0)
        open(f"prog{i:02}", "wb").write(head + bytes(64))
    END
    ```

    <details className="reveal">
    <summary>Check</summary>

    `ls /srv/exam/bin` lists only `aarch64`, `riscv` and `x86-64`; `file /srv/exam/bin/x86-64/*` says `x86-64` for its
    2 files, `file /srv/exam/bin/aarch64/*` says `ARM aarch64` for its 4 files, `file /srv/exam/bin/riscv/*` says
    `UCB RISC-V` for its 6 files. Any loop over `file` that does it is correct, such as:

    ```bash
    for f in prog*; do
        case "$(file -b "$f")" in
            *x86-64*) d=x86-64 ;; *aarch64*) d=aarch64 ;; *RISC-V*) d=riscv ;;
        esac
        mkdir -p "$d" && mv "$f" "$d/"
    done
    ```

    </details>

35. **Count the cores**: Write `/srv/exam/cores.sh`, which prints three numbers on one line: the CPUs, the cores and
    the threads per core, such as `16 8 2`. Use only `/proc` and `/sys`, or `lscpu -p`: not the summary of `lscpu`.

    <details className="reveal">
    <summary>Check</summary>

    `bash /srv/exam/cores.sh` prints the same three numbers as
    `lscpu | grep -E '^(CPU\(s\)|Core\(s\) per socket|Thread\(s\) per core)'` (on a computer with one socket); the
    second number is the count of the different `CORE` values of `lscpu -p=CORE,SOCKET`; the first divided by the
    second is the third.

    </details>

36. **Bits and bytes**: On paper, compute the shortest time to move a 6 GB file over each link, then the speed of each
    link in MB/s. Round to one decimal.

    | Link                          | MB/s | Seconds for 6 GB |
    | ----------------------------- | ---- | ---------------- |
    | USB 2.0 (`480M`)              |      |                  |
    | USB 3.2 Gen 2 (`10000M`)      |      |                  |
    | USB 3.2 Gen 2x2 (`20000M/x2`) |      |                  |
    | gigabit Ethernet              |      |                  |
    | PCIe 3.0 x4                   |      |                  |
    | PCIe 4.0 x4                   |      |                  |

    <details className="reveal">
    <summary>Check</summary>

    | Link                          | MB/s | Seconds for 6 GB |
    | ----------------------------- | ---- | ---------------- |
    | USB 2.0 (`480M`)              | 60   | 100.0            |
    | USB 3.2 Gen 2 (`10000M`)      | 1250 | 4.8              |
    | USB 3.2 Gen 2x2 (`20000M/x2`) | 2500 | 2.4              |
    | gigabit Ethernet              | 125  | 48.0             |
    | PCIe 3.0 x4                   | 4000 | 1.5              |
    | PCIe 4.0 x4                   | 8000 | 0.8              |

    The PCIe rows accept the exact values too (985 and 1969 MB/s per lane: 3940 and 7877 MB/s, 1.5 and 0.8 s).

    </details>

37. **Read the tree**: Answer from this output of `lspci -tv`, on paper: which device is the SSD, on which bus is it,
    which buses wait for devices plugged in later, and which devices are inside the chip of the processor?

    ```
    -[0000:00]-+-00.0  Intel Corporation Core Ultra Processors (Series 3) PTL-H12Xe
               +-02.0  Intel Corporation Panther Lake [Arc B390]
               +-06.0-[01]----00.0  Sandisk Corp WD_BLACK SN7100/WD PC SN7100S M.2 2280 NVMe SSD (DRAM-less)
               +-07.0-[02-2b]--
               +-07.1-[2c-55]--
               +-0b.0  Intel Corporation Core Ultra Processors (Series 3) NPU
               +-14.3  Intel Corporation Core Ultra Processors (Series 3) CNVi Wi-Fi
               \-1f.5  Intel Corporation Core Ultra Processors (Series 3) SPI (flash) Controller
    ```

    <details className="reveal">
    <summary>Check</summary>

    | Question                | Answer                                                                  |
    | ----------------------- | ----------------------------------------------------------------------- |
    | the SSD                 | the WD_BLACK SN7100, address `01:00.0`                                  |
    | its bus                 | `01`, behind the root port `00:06.0`                                    |
    | buses for later devices | `02` - `2b` (behind `07.0`) and `2c` - `55` (behind `07.1`): empty      |
    | inside the chip         | everything on bus `00`: the GPU, the NPU, the Wi-Fi, the SPI controller |

    </details>

38. **The disk list**: Write `/srv/exam/disks.sh`, which prints one line per **whole** disk (no partitions, no `zram`,
    no `loop`): its name, its size in bytes and `SSD` or `HDD`, such as `nvme0n1 512110190592 SSD`.

    <details className="reveal">
    <summary>Check</summary>

    `bash /srv/exam/disks.sh` prints, for every line of `lsblk -d -b -n -o NAME,SIZE,ROTA` that does not start with
    `zram` or `loop`, the name, the same size, and `SSD` when `ROTA` is `0`, `HDD` when it is `1`. A solution:
    `lsblk -d -b -n -o NAME,SIZE,ROTA | awk '$1 !~ /^(zram|loop)/ {print $1, $2, ($3 ? "HDD" : "SSD")}'`.

    </details>

39. **Available memory**: Write `/srv/exam/mem.sh`, which prints the percent of the RAM that is **available**, as an
    integer, such as `87`. Read only `/proc/meminfo`.

    <details className="reveal">
    <summary>Check</summary>

    The number is `MemAvailable * 100 / MemTotal` from `/proc/meminfo`, within 1 of
    `free | awk '/^Mem/ {print int($7 * 100 / $2)}'` run at the same time. A solution:
    `awk '/^MemTotal/ {t = $2} /^MemAvailable/ {a = $2} END {print int(a * 100 / t)}' /proc/meminfo`.

    </details>

40. **The hog**: Something makes the computer slow. Find the process that uses the most CPU, the user that runs it and
    its command, write them to `/srv/exam/hog.txt` as `<PID> <USER> <COMMAND>`, then stop it.

    ```bash
    sudo pkill -u bob yes
    sudo -u bob bash -c 'nohup yes > /dev/null 2>&1 &'
    ```

    <details className="reveal">
    <summary>Check</summary>

    `/srv/exam/hog.txt` holds the PID that `pgrep -u bob yes` printed before the kill, `bob` and `yes`; now
    `pgrep -u bob yes` prints nothing. The PID can be found with `top`, or with
    `ps -eo pid,user,comm --sort=-%cpu | head -2`; stopping it needs `sudo kill <PID>`.

    </details>

41. **The driver of the network**: Write `/srv/exam/netdrv.sh`, which prints the name of the card of the default route,
    its PCIe address and its driver, such as `enp0s3 0000:00:03.0 e1000`. Use only `ip route` and `/sys`.

    <details className="reveal">
    <summary>Check</summary>

    The three values match `ip route | awk '/^default/ {print $5; exit}'`,
    `basename "$(readlink -f /sys/class/net/<IF>/device)"` and `lspci -k -s <ADDR>` (`Kernel driver in use:`). A Wi-Fi
    card is correct too (`iwlwifi`).

    </details>

## Wrap-up Questions

Use the **last 5 minutes** of the lab to answer these questions together with your colleagues and the teaching
assistant. There are no wrong answers for the last two.

1. Where do `lscpu`, `free` and `lspci` take their data from? Who wrote it there?
2. What is an **ISA**? Why did `./hello-arm` fail with `Exec format error` on your computer?
3. What is the difference between a **core** and a **CPU** in `nproc`? How do you see whether a processor has SMT?
4. Why is `available` more important than `free` in `free -h`?
5. How do you tell, with one command, whether a disk is an SSD or a hard disk, and how it is connected?
6. How do you find the driver of a PCIe device? What happens to a device with no driver?
7. Why does `dd` need `oflag=direct` to measure a disk? What did it measure without it?
8. A program uses `100.0` `%CPU` in `top`, but the system is 75% idle. How is that possible?
9. Which part of your computer surprised you today?
10. Which inspection command will you use first, the next time a computer feels slow?

## Extra

1. **More details in one command**: `inxi -F` (`sudo dnf install inxi`) prints a readable summary of all the hardware.
   <small>→ `man inxi`</small>
2. **Temperatures and disk health**: `sensors` (`lm_sensors`) prints the temperatures and the fans;
   `sudo smartctl -a /dev/nvme0` (`smartmontools`) the health of a disk.
   <small>→ `man sensors`, `man smartctl`</small>
3. **A real disk benchmark**: `fio` measures random and sequential reads and writes, as the makers do.
   <small>→ `man fio`</small>
4. **Inside the processor**: `perf stat ls` counts the instructions, the cycles and the cache misses of a program.
   <small>→ `man perf-stat`</small>
5. **The network between two computers**: `iperf3 -s` on one, `iperf3 -c <IP>` on the other, measures the real speed
   of the network. <small>→ `man iperf3`</small>
