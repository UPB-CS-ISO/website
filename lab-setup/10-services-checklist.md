# Lab 10 (Services): checklist for the lab room

The First Steps of lab 10 change the lab computers (a service in `/etc/systemd/system/`, a NetworkManager connection,
a restart of NetworkManager). Rehearse them **before** the students arrive. Everything below is for the lab admin and
the teaching assistants.

## 1. One day before (admin, on every lab computer)

- [ ] **Packages and image**: `podman`, `bind-utils` and the image `lab09` are still there from lab 09
  (`sudo podman images` lists `localhost/lab09`); `busctl`, `systemd-analyze` and `nmcli` come with Fedora.
- [ ] The `student` account can run `sudo`, and is in the group `wheel` (it reads the whole journal without `sudo`).
- [ ] No leftovers of a test: `systemctl list-unit-files 'hello*'` lists nothing, `nmcli connection show` has no
  `lab10`, `sudo podman ps -a` has no `pc1`.

## 2. One day before (admin, on one lab computer, as `student`)

Each line names the exercise that needs it.

- [ ] **Restart of NetworkManager** (exercise 12): with a `ping 8.8.8.8` running in another terminal, run
  `sudo systemctl restart NetworkManager` three times. The ping must not stop for more than a second, and
  `ip -br address show <IF>` must keep the address. If the card loses its address, tell the TAs: exercise 12 must
  skip that step.
- [ ] **The same, from several computers at once**: ask 4 - 5 colleagues to restart NetworkManager at the same moment;
  the network of the room must keep working.
- [ ] **The dummy card** (exercise 12): the first command creates the card `lab10` at once, and after the last one the
  card has only `192.168.10.50/24`:

  ```bash
  sudo nmcli connection add type dummy ifname lab10 con-name lab10 ipv4.method manual ipv4.addresses 192.168.10.50/24
  sudo ip address add 192.168.10.99/24 dev lab10
  sudo nmcli connection up lab10
  ip -br address show lab10
  sudo nmcli connection delete lab10
  ```
- [ ] **The container** (exercise 11): `pc1` with `--cap-add NET_ADMIN` can flush its address, set
  `10.88.0.50/16` and the gateway `10.88.0.1`, ping `8.8.8.8`, and use the DNS server of the room in
  `/etc/resolv.conf`; then `sudo podman rm -f -t 0 pc1`.
- [ ] **A service from the template** (exercise 7): the Check file of exercise 7 starts, `systemd-analyze verify`
  prints nothing about it, and `systemctl status hello` shows the drop-in `10-timeout-abort.conf`.

## 3. Compare the outputs of the lab with the computer

The lab text was written without a Fedora 43 computer. Run the examples once, and correct the lab where the screen
differs:

- [ ] `systemctl status`: the line `Invocation:`, and the drop-in
  `/usr/lib/systemd/system/service.d/10-timeout-abort.conf`;
- [ ] `systemctl enable`: the quotes in `Created symlink '...' → '...'`;
- [ ] `nmcli -f NAME,DEVICE,FILENAME connection show`: the name and the file of the connection of the card;
- [ ] `busctl list`: the columns; `hostnamectl` makes `org.freedesktop.hostname1` get a process, which stops about 30
  seconds later;
- [ ] `journalctl -u NetworkManager -b -g <IF>`: the lines quoted in exercise 10.

Write down the real values of the room for the TAs:

| Value                             | Example in the lab   | This room |
| --------------------------------- | -------------------- | --------- |
| card                              | `enp3s0`             |           |
| connection of the card            | `Wired connection 1` |           |
| DNS server (`resolvectl dns`)     | `10.41.1.1`          |           |
| is `sshd` enabled?                | `disabled`           |           |
| how you log in (`tty` of `login`) | Sway on `tty2`       |           |
