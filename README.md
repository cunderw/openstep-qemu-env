# openstep-qemu-env

Scripts that run OPENSTEP 4.2 (Intel) in QEMU on a Mac and control the guest from the Mac.

## Sibling repositories

| Repository | Content |
|---|---|
| [openstep-qemu-env](https://github.com/cunderw/openstep-qemu-env) | This repository. |
| [openstep-xtools](https://github.com/cunderw/openstep-xtools) | Cross toolchain (clang on the Mac, assembler and linker in the guest). |
| [openstep-claude](https://github.com/cunderw/openstep-claude) | Claude Code on OPENSTEP. |
| [openstep-dotfiles](https://github.com/cunderw/openstep-dotfiles) | bash setup and a cron job runner for the guest. |
| [openstep-clipsync](https://github.com/cunderw/openstep-clipsync) | Shared clipboard for the Mac and the guest. |

For the OPENSTEP install, driver setup and guest agent setup, read [docs/INSTALL.md](docs/INSTALL.md).

## What you supply

This repository contains no disk images, ISOs, floppy images, ROMs or QEMU binaries. Get them yourself:

| Item | Source |
|---|---|
| OPENSTEP 4.2 installation media and a licence | Your own copy. |
| Patched QEMU | [ostrich/openstep-qemu](https://github.com/ostrich/openstep-qemu) release (tested: 11.1.1, macOS arm64). Stock QEMU hangs on the EIDE "interrupt timeout". |
| Guest drivers (virtio services, VMWareFB, VMTablet and others) | [ostrich/openstep-drivers](https://github.com/ostrich/openstep-drivers) release 2026.10.30. |
| Terminal with xterm emulation, 256 colours and box drawing (optional) | [StepTTY](https://github.com/jadenekotenshi/StepTTY) 0.4.0. |
| Unix packages (bash, OpenSSH and others) built in the guest | [turbolent/openstep-pkg](https://github.com/turbolent/openstep-pkg). |

Fixes for this setup go to the fork https://github.com/cunderw/openstep-pkg.

## Layout

| Path | Content |
|---|---|
| `run-patched.sh` | Starts the VM on the patched QEMU: VMware SVGA display, VMTablet pointer, virtio serial, PCnet network. Also starts and stops `clipsyncd`. |
| `run.sh` | Starts the VM on stock QEMU with the installation ISO (VGA display). |
| `guest` | Runs commands in the guest and copies files through the virtio guest agent. `-vm NAME` selects a build VM. |
| `vm/` | Build VM scripts: `new`, `start`, `wait`, `stop`, `list`, `export`, `import` (see "Build VMs"). |
| `host/` | Guest agent clients `agent-client.py` and `pty-client.py` from OpenStepVirtioServices 0.1 (MIT, see `host/README.md`). |
| `vm.py` | Screenshots and keyboard and mouse input through the QEMU monitor. |
| `absmove.py` | Absolute pointer move and click through QMP. |
| `patches/VMTablet-0.2-VGADisplay0.patch` | Patch for the VMTablet 0.2 driver (see below). |
| `patches/VMWareFB-0.1-direct-refresh.patch` | Patch for the VMWareFB 0.1 WindowServer adapter (see below). |
| `src/` | Small C test programs for the guest compiler: `bench.c`, `memtest.c`, `tcptest.c`. |
| `tools/ptyrun.py` | Runs a command on a 100x30 pseudo-terminal on the Mac, sends keys and prints the screen. |
| `tools/runt.sh` | Runs a command in the guest with a time limit. |
| `tools/mouse.py` | Mouse moves, clicks and drags in the user VM (`-`) or a build VM, through QMP. |
| `tools/mousebench.py`, `tools/cursorlag.py` | Pointer test runs; `cursorlag.py` measures how late a painted pointer appears (with `WIN=`, in the QEMU window). |
| `tools/qshot.py` | QMP screendump of the user VM or a build VM. |
| `tools/csample.m`, `tools/vmwarefb-refresh.m` | Guest programs: log the VMWareFB cursor counters; show or set the VMWareFB refresh policy. |
| `tools/delwin.c` | Guest X client: sends WM_DELETE_WINDOW to one window, as a window manager close does. |

## Setup

1. Put a 2 GB raw disk image with OPENSTEP 4.2 installed at `openstep42.img` in this directory, or set `OPENSTEP_DISK`.
   The tested image was a copy of an existing installation. An installation from the media with these scripts is not tested.
2. Unpack the openstep-qemu release into `openstep-qemu/`, or set `OPENSTEP_QEMU`.
3. Download the driver packages (`*.pkg.I.tar.gz`) into `drivers/`. Make a CD image from them:
   ```sh
   cd drivers && mkdir isoroot && cp *.tar.gz isoroot/ && \
     hdiutil makehybrid -iso -joliet -default-volume-name DRIVERS -o drivers.iso isoroot
   ```
4. Install the drivers in the guest as their READMEs tell you.

## Settings

| Variable | Default | Used by |
|---|---|---|
| `OPENSTEP_QEMU` | `openstep-qemu/openstep-qemu-11.1.1-44cbe18-macos-arm64` (a release directory; for `run-patched.sh` a path to an executable file replaces the QEMU binary) | `run-patched.sh`, `vm/` |
| `OPENSTEP_QEMU_BIN` | (none) | `run-patched.sh` (QEMU binary, for tests) |
| `OPENSTEP_CLIPSYNC` | 1 | `run-patched.sh` (0: do not start `clipsyncd`) |
| `OPENSTEP_CLIPSYNCD` | `clipsync/mac/clipsyncd`, else `../openstep-clipsync/mac/clipsyncd` | `run-patched.sh` |
| `OPENSTEP_DISK` | `openstep42.img` | `run-patched.sh`, `run.sh` |
| `OPENSTEP_DISK2` | `openstep42-data.img` | `run-patched.sh` (second raw disk on IDE index 1, guest `hd1`; attached only if the file exists. Keep each OPENSTEP file system under 2 GiB.) |
| `OPENSTEP_CD` | `drivers/drivers.iso` (`run-patched.sh`, `vm/start`), `../Openstep-4.2-Intel-Developer.iso` (`run.sh`) | `run-patched.sh`, `vm/start`, `run.sh` |
| `OPENSTEP_MEM` | 512 (MB) | `run-patched.sh`, `vm/start` |
| `OPENSTEP_CPU` | `pentium` | `run-patched.sh`, `vm/start` |
| `OPENSTEP_VIRTIO_HOST` | `host` in this repository | `guest` |
| `GUEST_TIMEOUT` | 300 (s) | `guest` |
| `VMW`, `VMH` | 640, 480 | `absmove.py` (screen size) |
| `VMSHOTS` | `shots/` | `vm.py` |
| `OPENSTEP_BASE` | `openstep42-base.img` | `vm/new` (base image of the build VMs) |
| `OPENSTEP_VM` | (none) | `guest` (build VM name, same as `-vm`) |
| `OPENSTEP_DISPLAY` | `none` | `vm/start` |
| `OPENSTEP_SOUND` | `0` (no audio output) | `vm/start`. Set `1` to play the guest SB16 sound on the Mac through CoreAudio. `run-patched.sh` always uses CoreAudio. |

## Start and stop

- Start: `./run-patched.sh`. The QEMU window opens. The guest boots to the Workspace in about 90 s.
  It also starts the clipboard sync helper and stops it when QEMU exits
  (see [openstep-clipsync](https://github.com/cunderw/openstep-clipsync)).
- Stop: `./guest halt`. Wait for "It's safe to turn off the computer". Then close the QEMU window.
- Reboot: `./guest reboot`.

Do not run `/usr/etc/halt` or `/usr/etc/reboot` through `./guest`. They stop the console. Use the commands above.

## Control from the Mac

| Command | Result |
|---|---|
| `./guest 'cmd'` | Runs `cmd` with `/bin/sh` as root in the guest. Output up to 16 KiB. |
| `./guest put LOCAL /GUEST` | Copies a file into the guest. Give `LOCAL` as an absolute path. |
| `./guest get /GUEST LOCAL` | Copies a file out of the guest. Give `LOCAL` as an absolute path. |
| `./guest shell` | Interactive root csh. Ctrl-] disconnects. |
| `./vm.py shot NAME` | Screenshot to `shots/NAME.png`. |
| `./vm.py type 'text\n'`, `./vm.py key alt-q` | Keyboard input. Left Alt is the Command key. |
| `./absmove.py X Y [click\|dbl]` | Absolute pointer move and click through `qmp.sock`. |

The guest agent accepts one client at a time. Do not run two `guest` commands at the same time.
The guest agent stops background child processes when a command ends.
For long jobs, use the cron runner from [openstep-dotfiles](https://github.com/cunderw/openstep-dotfiles).

## SSH

The guest can run OpenSSH 7.9p1, built with [openstep-pkg](https://github.com/cunderw/openstep-pkg).
To set up the guest side, use [openstep-dotfiles](https://github.com/cunderw/openstep-dotfiles) `sshd/setup.sh`.

- Connect from the Mac: `ssh -p 2223 me@127.0.0.1`.
- `run-patched.sh` forwards Mac port 2223 to guest port 22, on 127.0.0.1 only. Other computers cannot connect.
- Use key login. sshd rejects empty passwords. Put your public key (`~/.ssh/id_rsa.pub`) into `HOME/.ssh/authorized_keys` in the guest.
- sshd checks the modes of the home directory. Keep it at mode 755. With mode 777, sshd refuses the key ("bad ownership or modes").
- `/etc/rc.local` starts sshd at boot after `sshd -t` passes. To start it by hand: `./guest '/usr/local/sbin/sshd'`. sshd stays alive after the agent call ends.
- The privilege separation user and group `sshd` (uid and gid 67) are in NetInfo. Their home is `/var/empty`.
- `SetEnv PATH=...` in `/usr/local/etc/sshd_config` sets PATH for every session. A command without a tty then finds `/usr/local/bin` and `/usr/ucb/head`.
- sshd writes no log lines on OPENSTEP. To debug, stop sshd and run `/usr/local/sbin/sshd -d -e`. It serves one connection.
- OPENSTEP has no `uname`. Use `hostinfo`.

## Build VMs

Build VMs are extra QEMU VMs for long builds. Your main VM (`openstep42.img`) stays free for use and testing.

### Base image

- Every build VM is a qcow2 overlay on a raw base image: `openstep42-base.img`, or the file in `OPENSTEP_BASE`.
- Make the base a stopped-VM copy of your disk, then make it read-only (`chmod a-w`). `vm/new` refuses a writable base.
- Do not change, move or make the base writable later. A change to the base corrupts every overlay.
- To use a newer base, create new build VMs. Do not change the path in old overlays.

### Commands

| Command | Result |
|---|---|
| `vm/new NAME` | Creates `vms/NAME/disk.qcow2` and gives the VM an index N. |
| `vm/start NAME` | Starts the VM headless in the background. QEMU writes `vms/NAME/pid` and `vms/NAME/qemu.log`. |
| `vm/wait NAME [SECONDS]` | Polls every 15 s until the guest agent answers, then sets the guest clock. |
| `vm/stop NAME` | Halts the guest through its agent, waits 30 s, then quits QEMU. |
| `vm/list` | Shows each VM, its state, pid, ports and overlay size. |
| `./guest -vm NAME 'cmd'` | Runs a command in the build VM. `OPENSTEP_VM=NAME ./guest ...` does the same. |
| `./vm.py -vm NAME shot\|type\|key ...` | Takes a screenshot or sends keys to the build VM through its `qemu-monitor.sock`. |
| `vm/export NAME /PATH... > out.tar` | Makes a tar of guest paths in the build VM and writes it to stdout. |
| `vm/import out.tar` | Unpacks the tar under `/` in the main VM, as root. `vm/import -vm NAME out.tar` uses a build VM. |

Example:

```
vm/new build1 && vm/start build1 && vm/wait build1
./guest -vm build1 'cd /usr/local/openstep-pkg && ...'
vm/export build1 /usr/local/bin/foo /usr/local/lib/foo >| foo.tar
vm/import foo.tar
vm/stop build1
```

### Details

- Names use only `a-z`, `0-9` and `-`.
- VM N uses ssh port 2200+10N and telnet port 2300+10N on 127.0.0.1. `build1` uses 2210 and 2310.
- All state of a VM is in `vms/NAME/`: disk, index, pid, log and sockets. Git ignores `vms/`.
- The guest hardware is the same as in `run-patched.sh`. Only the host side changes: no display, no audio, other disk, sockets and ports.
- `OPENSTEP_DISPLAY=cocoa vm/start NAME` opens a window. Use it only to debug a boot.
- A build VM boots to the guest agent in about 30 s.
- A build VM logs in the desktop user `me` (Workspace runs), also with `-display none`. `vm.py -vm NAME shot` works.
- An app started with `nxlaunch` drew its window as the key window, but keys from `vm.py -vm NAME key` reached it only after a mouse click in the window (seen on 2026-12-03). Check that a test key arrives before a key test.
- `openstep42-base.img` (2026-12-02) has no `vim`, `less`, `nano`, `top` or `ncurses`, and its `/etc/termcap` has no `xterm-256color` entry.
- The machine has `acpi=off`. QEMU does not stop after a guest halt, so `vm/stop` quits QEMU itself.
- `vm/stop` stops only the process with `-name OPENSTEP-NAME` from the pidfile. It never touches the main VM.
- `vm/import` keeps a record in `/private/vmimport/STAMP/` in the target VM:
  `files.txt` (all files in the tar), `existing.txt` (files it overwrote) and `backup.tar` (their old copies).
  To undo an import, run `cd / && tar xpf /private/vmimport/STAMP/backup.tar`. New files stay; remove them with `files.txt`.
- Guest root has umask 077. Files that a build writes can have mode 600. Check modes after an import.
- OPENSTEP `tar` has no `-z`, and `mkdir` has no `-p`.
- One idle build VM uses about 3 to 10% of one Mac core and 0.7 to 1.5 GB of RAM.
- To delete a VM, run `vm/stop NAME`, then remove `vms/NAME/`.

## Tested configuration

- Developer Tools and DeveloperLibs installed. `cc` is NeXT cc-744.13 (gcc 2.7.2.1).
- User Patch 4 (Y2K) installed. Set the clock from the Mac: `./guest "date $(date +%y%m%d%H%M.%S)"`.
- RAM 512 MB. OPENSTEP uses at most 512 MB: with 768 MB or 1024 MB the kernel still reports 512 MB.
- CPU model `pentium`. `pentium3` boots but gives no measurable speed-up, because QEMU translates every instruction in software.
- Network: AMD PCnet driver, static 10.0.2.15/24, gateway and Mac at 10.0.2.2, DNS 10.0.2.3 (QEMU user networking).
  Host port 127.0.0.1:2323 forwards to guest telnet (port 23). Host port 127.0.0.1:2223 forwards to guest port 22.
- Virtio services: guest agent and PTY over virtio serial (`qga.sock`, `pty.sock`).

## Display and pointer

- Display: VMWareFB, 1600x1200, 32-bit colour. Change the mode in Configure (Display icon, Select...).
- Pointer: VMTablet (absolute) only. The Mac mouse moves in and out of the QEMU window without capture.
  Do not add PS2Mouse again: together with VMTablet it makes the pointer jump and click by itself.
  The boot log line "initPointer: Can't find active pointer device" is expected and harmless.
- Do not capture the mouse with Ctrl+Option+G. The PS/2 mouse data becomes corrupt at normal mouse speed.
- VMWareFB needs `"Server Name" = "VMWareFB";` in `/usr/Devices/VMWareFB.config/Instance0.table`.
  Without it the driver loader refuses the driver and writes no message to the log. If Configure writes the table again, add the line again.
- Before you change drivers, copy `/usr/Devices/System.config/Instance0.table`. To roll back, copy it back and reboot.
- Set `VMW=1600 VMH=1200` for `absmove.py` in the 1600x1200 mode.
- The guest `grep` does not support `\|`. Use `egrep 'a|b'`.

## VMTablet patch

The stock VMTablet 0.2 driver finds the screen size only through a device named `Display0`.
On the VGA fallback that device is `VGADisplay0`, so the stock driver dropped every event.
`patches/VMTablet-0.2-VGADisplay0.patch` makes the driver also try `VGADisplay0`.

The VMTablet 0.2 release has no licence file. The openstep-drivers file `docs/licenses.md` says that VMTablet has no licence declaration
and that no reuse licence is granted. This repository therefore ships only the patch, not the changed source.

```sh
cd VMTablet-0.2            # from the openstep-drivers release
shasum -a 256 VMTablet-source/VMTablet.m
# expected: 601fe89e058d39e32433dd928b64034a5cefa1c041181dcf163e77e9d822a148
patch -p1 < /path/to/openstep-qemu-env/patches/VMTablet-0.2-VGADisplay0.patch
```

Then build the driver in the guest with Developer Tools: `cd VMTablet-source; make`.

## VMWareFB patch

Cub'X-Window draws into the framebuffer directly (libInterceptor, NXDirectBitmap). These writes do not pass
through the WindowServer adapter, so VMWareFB reports no damage for them. The QEMU window then shows X drawing,
and the X pointer, only at the safety full update every 800 ms.
`patches/VMWareFB-0.1-direct-refresh.patch` hooks `MPDeviceAccessTokens` in the adapter. This driver call
occurs when a client gets direct framebuffer access. From that call until the next boot, the adapter asks the
kernel driver for a full update every 33 ms (the same as `vmwarefb-refresh 33 full`).

```sh
cd VMWareFB-0.1            # from the openstep-drivers release
shasum -a 256 VMWareFB-source/psdriver/VMWareFB_psdrvr.c
# expected: c627e22f54862878b7046beb7e41179d86796dfe961f9a453fe68c7b6797c9b1
patch -p1 < /path/to/openstep-qemu-env/patches/VMWareFB-0.1-direct-refresh.patch
```

Then build in the guest: `cd VMWareFB-source; make VMWareFB_psdrvr`. Install only the adapter
(`/usr/lib/NextStep/Displays/VMWareFB_psdrvr`), and keep a copy of the old file. Restart the computer:
the WindowServer loads the adapter at start. Do not reinstall the full VMWareFB package for this, because
it also replaces `Instance0.table`.

## Licence

MIT for the scripts and programs in this repository. See `LICENSE`.
The files in `host/` are MIT, Copyright (c) 2026 Virtio for OPENSTEP contributors. See `host/LICENSE-MIT.txt`.
