# Install OPENSTEP 4.2 (Intel) for openstep-qemu-env

This guide takes you from nothing to a booted OPENSTEP 4.2 guest that the scripts in this repository can control.
The end state has these parts:

- OPENSTEP 4.2 with Developer Tools and User Patch 4.
- The virtio guest agent, so `./guest` works.
- A PCnet network on QEMU user networking.
- The VMWareFB display and the VMTablet pointer.

Read "Status of this guide" first.

## Status of this guide

The authors tested everything after "Install OPENSTEP" on a copy of an existing OPENSTEP 4.2 installation.
The authors did not install OPENSTEP from media under the patched QEMU.
Section 3 therefore uses the upstream documents and your own care.
A step that no source confirms has the label **Not verified**.

## 1. What you need

Do not use pirated images. Use your own media and your own licence.

| Item | Where to get it |
|---|---|
| OPENSTEP 4.2 Intel installation media (User CD or Developer CD) and a licence | Your own copy. This repository has none. |
| OPENSTEP 4.2 Developer CD (for DeveloperTools and DeveloperLibs) | Your own copy. |
| OPENSTEP 4.2 Intel driver floppy image (for the installer) | Your own copy. |
| OPENSTEP 4.2 User Patch 4 (`OS42MachUserPatch4.pkg`, the Y2K fix) | Your own archive. **Not verified:** the authors know no public download that they can link. |
| Patched QEMU | [ostrich/openstep-qemu](https://github.com/ostrich/openstep-qemu) releases. Tested: 11.1.1, macOS arm64. |
| Guest driver packages | [ostrich/openstep-drivers](https://github.com/ostrich/openstep-drivers) release 2026.10.30. |
| Python 3 and `gh` on the Mac | `python3` for the guest clients, `gh` for the downloads below. |

The authors used these driver packages: `OpenStepVirtioServices-0.1`, `VMWareFB-0.1` and `VMTablet-0.2`.
They skipped these packages:

- `KernelMappingFix`: its notes say the fault shows only under KVM. This setup uses TCG.
- `VirtioBlk`, `VirtioNet`, `VirtioRNG`, `TCPBuffers`, `EIDE 4.03 bus-master`: not needed.

## 2. Prepare the Mac

1. Clone this repository and change into it.
2. Download the patched QEMU. The `master-build` release holds the builds:
   ```sh
   mkdir openstep-qemu && cd openstep-qemu
   gh release download master-build -R ostrich/openstep-qemu -p '*macos-arm64.tar.gz'
   tar -xzf openstep-qemu-*-macos-arm64.tar.gz
   cd ..
   ```
3. If the archive name differs from `openstep-qemu-11.1.1-44cbe18-macos-arm64`, set `OPENSTEP_QEMU` to the new directory.
   Other host systems: use the matching archive, or build from source with the upstream `build/*.sh` scripts.
4. Download the driver packages and check them:
   ```sh
   mkdir drivers && cd drivers
   gh release download 2026.10.30 -R ostrich/openstep-drivers \
     -p 'OpenStepVirtioServices-*' -p 'VMWareFB-*' -p 'VMTablet-*' -p SHA256SUMS
   shasum -a 256 -c SHA256SUMS --ignore-missing
   ```
5. Make a CD image that holds the packages. The guest reads it as the `DRIVERS` volume:
   ```sh
   mkdir isoroot && cp *.tar.gz isoroot/
   hdiutil makehybrid -iso -joliet -default-volume-name DRIVERS -o drivers.iso isoroot
   cd ..
   ```

## 3. Install OPENSTEP

Everything in this section is **Not verified** on the patched QEMU in this repository.
The facts come from upstream documents and from the traps that the authors found.

### 3.1 Traps

- Stock QEMU hangs on EIDE with "interrupt timeout". The cause is a PIC cascade bug. Use the patched QEMU for every boot, also for the installer.
- OPENSTEP uses at most 512 MB of RAM. With 768 MB or 1024 MB, the kernel still reports 512 MB. Use `-m 512`.
- Use `-cpu pentium`. The model `pentium3` gives no speed-up. The guest assembler rejects `cmov`.
- QEMU runs with TCG only on Apple Silicon. Expect a slow install.
- Never add PS2Mouse next to VMTablet. The pointer then jumps and clicks by itself.
- Never capture the mouse with Ctrl+Option+G once VMTablet works. See "Display and pointer" for the time before VMTablet.

### 3.2 Create the disk

1. Make a raw disk image. OPENSTEP 4.2 handles about 2 GB well. The tested image had 2 GB:
   ```sh
   openstep-qemu/openstep-qemu-*/bin/qemu-img create -f raw openstep42.img 2G
   ```
2. Keep the file name `openstep42.img`, or set `OPENSTEP_DISK`.

### 3.3 Boot the installer

1. Start QEMU with the patched firmware, the empty disk on IDE index 0 and your User CD on IDE index 2.
   Attach your OPENSTEP 4.2 installation floppy as drive A. Boot from the floppy.
   Use the options in `run-patched.sh`. Append the floppy options, which QEMU reads after the defaults:
   ```sh
   OPENSTEP_CD=/path/to/Openstep-4.2-Intel-User.iso ./run-patched.sh -fda /path/to/installation-floppy.img -boot order=a
   ```
2. When the installer asks for the driver disk, insert your 4.2 driver floppy image.
   The upstream [driver floppy guide](https://github.com/ostrich/openstep-drivers/blob/main/docs/driver-floppy.md) describes the controller menus for a virtio disk.
3. Select the EIDE controller. Use the single-controller entry, not the dual (Primary/Secondary) entry.
   This choice follows the upstream guide for the IDE hard-disk prompt.
4. Follow the installer prompts. Write down the root password that you set, if the installer asks for one.
5. When the base copy ends, remove the floppy and reboot from the disk. Run `./run-patched.sh` without the floppy options.
6. The guest shows the Workspace in about 90 s.

The first boot uses the VGA fallback: 640x480, black and white. This is expected.

If the installer stops with an EIDE "interrupt timeout", the QEMU build is not the patched one.

## 4. After the install

Do these steps in order. The first four need the Workspace and the mouse.
After step 4.4, you can do most work through `./guest`.

Use the Terminal in the guest. In the guest, run these commands as root:

```
su
```

The tested disk accepted an empty root password. On your own install, use the root password of that install.

Start every package install from the root Terminal:

```
/NextAdmin/Installer.app/Installer /PATH/TO/PACKAGE.pkg &
```

The Installer window opens. Click Install, then press Return to confirm each prompt. A package can take several minutes.

### 4.1 Developer Tools

1. Boot with the Developer CD as the CD. The guest mounts it as `/OPENSTEP_4.2_DEVELOPER`:
   ```sh
   OPENSTEP_CD=/path/to/Openstep-4.2-Intel-Developer.iso ./run-patched.sh
   ```
2. Install `DeveloperTools.pkg` from `/OPENSTEP_4.2_DEVELOPER/NextCD/Packages/`.
3. Install `DeveloperLibs.pkg` from the same directory.
4. Open a new Terminal and run `rehash`.
5. Check the compiler:
   ```
   echo 'int main(void){return 0;}' > h.c; cc -o h h.c && ./h; cc -v |& tail -1
   ```
   The last line must show `cc-744.13` (gcc 2.7.2.1).

### 4.2 User Patch 4

1. Copy `OS42MachUserPatch4.pkg` into the guest. For example, put it on a CD image and mount it.
2. Install it with the Installer as root.
3. Install it after DeveloperLibs. DeveloperLibs can replace patched files, so run Patch 4 again if you install the libraries later.
4. Reboot.

The installer warns when a patch receipt already exists. Continue to overwrite.

### 4.3 Back up the disk

1. Halt the guest from the Terminal (`sync; halt`). Wait for "It's safe to turn off the computer".
2. Quit QEMU.
3. Copy the disk: `cp -c openstep42.img openstep42.devtools.img` (APFS clone).

Make backups only while the VM is stopped. Make one backup before each driver change.

### 4.4 Guest agent (what `./guest` needs)

The guest agent and the PTY service run over virtio-serial.
`run-patched.sh` already adds the virtio-serial device and the two sockets `qga.sock` and `pty.sock`.

1. Boot the guest with `OPENSTEP_CD` unset. The CD at `/DRIVERS` holds the packages.
2. In the root Terminal, unpack the packages into a directory that survives the session. `/tmp` is cleared at reboot:
   ```
   mkdir /private/tmp/drv; cd /private/tmp/drv
   foreach f (/DRIVERS/*.gz)
   gnutar -xzf $f
   end
   ```
3. Install `OpenStepVirtioServices-0.1/VirtioConsole.pkg` with the Installer. Install it first.
4. Install `OpenStepVirtioServices-0.1/OpenStepVirtioServices.pkg` second.
5. Enable the driver and the services:
   ```
   cd /private/tmp/drv/OpenStepVirtioServices-0.1
   sh scripts/configure-guest.sh enable 2
   cp /usr/local/etc/openstep-services.conf.example /usr/local/etc/openstep-services.conf
   chmod 600 /usr/local/etc/openstep-services.conf
   /usr/local/libexec/configure-service-boot.sh enable
   ```
   The script `configure-guest.sh` saves the first `System.config` backup. The boot script saves the first `rc.local` backup.
   Run `enable 2` again after every reinstall of the driver.
6. The default `openstep-services.conf` sets `OPENSTEP_GUEST_AGENT=YES`, `OPENSTEP_PTY=YES` and `OPENSTEP_PTY_SHELL=/bin/csh`.
7. Reboot from the Terminal (`sync; reboot`). Wait about 2 minutes.
8. On the Mac, check the agent:
   ```sh
   python3 host/agent-client.py --socket qga.sock guest-info
   ./guest 'date'
   ```
9. Check the services in the guest: `/usr/local/sbin/openstep-services status`.

The agent accepts one client at a time. Run one `./guest` command at once.
Halt and reboot the guest with `./guest halt` and `./guest reboot`.
Do not run `/usr/etc/halt` or `/usr/etc/reboot` through `./guest`. They stop the console.

### 4.5 Clock and time zone

The tested disk started in April 1997 until Patch 4 was active. Set the clock from the Mac:

```sh
./guest "date $(date +%y%m%d%H%M.%S)"
```

To change the time zone, replace the link in the guest. This example sets US/Central:

```sh
./guest 'cd /etc/zoneinfo && rm localtime && ln -s US/Central localtime'
```

Run the `date` command again after you change the zone.
The clock held over reboots that were minutes apart. **Not verified:** a long power-off.

### 4.6 Network

QEMU user networking gives the guest 10.0.2.15. The Mac is 10.0.2.2. The DNS server is 10.0.2.3.
The authors used the AMD PCnet driver (`AMDPCnet32NetworkDriver`) and a fixed address.
`run-patched.sh` already adds `-device pcnet` and the port forwards 2223 (guest 22) and 2323 (guest 23).

Do these steps through `./guest`. Back up each file first, as the commands do.

1. Set the PCnet PCI location. The authors used `Dev:3 Func:0 Bus:0` with the device order in `run-patched.sh`:
   ```sh
   ./guest 'cd /private/Devices/AMDPCnet32NetworkDriver.config && sed "s/^\"Location\" = \"\";/\"Location\" = \"Dev:3 Func:0 Bus:0\";/" AMD_PCI.table > Instance0.table && grep Location Instance0.table'
   ```
   **Not verified:** the location on a different QEMU command line. The VMware display uses `Dev:2`.
2. Add the driver to `Active Drivers` in `/usr/Devices/System.config/Instance0.table`.
   Copy the file first. Add `AMDPCnet32NetworkDriver` to the list. Keep the other names.
3. Set the host values in `/etc/hostconfig`:
   ```sh
   ./guest 'cp -p /etc/hostconfig /etc/hostconfig.orig && sed -e "s/^HOSTNAME=.*/HOSTNAME=openstep/" -e "s/^INETADDR=.*/INETADDR=10.0.2.15/" -e "s/^ROUTER=.*/ROUTER=10.0.2.2/" -e "s/^IPNETMASK=.*/IPNETMASK=255.255.255.0/" -e "s/^IPBROADCAST=.*/IPBROADCAST=10.0.2.255/" /etc/hostconfig.orig > /etc/hostconfig'
   ./guest 'echo "nameserver 10.0.2.3" > /etc/resolv.conf'
   ```
4. Stop the NetInfo "searching for parent server" alert at boot. Save the domain first, then remove the property:
   ```sh
   ./guest 'nidump -r / . > /private/netinfo-local.before && niutil -destroyprop . /machines/broadcasthost serves'
   ```
5. Reboot with `./guest reboot`.
6. Check: `./guest '/usr/etc/ifconfig en0'`.
7. Test TCP with a program. `ping` to 10.0.2.2 hangs, because user networking drops ICMP. The repository has `src/tcptest.c` for this.

**Not verified:** these steps on a disk that you installed yourself.
The authors ran them on a disk whose `/etc/hostconfig` and NetInfo data came from the original image.

### 4.7 Display and pointer

The display driver is VMWareFB. The pointer driver is VMTablet.
`run-patched.sh` uses `-vga none -device vmware-svga,vgamem_mb=32` and `-machine ...,vmport=on`.

Install both packages as in step 4.4 (`VMWareFB-0.1/VMWareFB.pkg`, `VMTablet-0.2/VMTablet.pkg`).
Then follow the package READMEs in the Configure application, with these corrections from the authors' tests:

1. Back up `/usr/Devices/System.config/Instance0.table`. To roll back, copy it back and reboot.
2. Until VMTablet works, you have only PS2Mouse. QEMU does not pass absolute positions to PS2Mouse.
   Click in the QEMU window to capture the mouse. Release it with Ctrl+Option+G.
   At normal speed the PS/2 data becomes corrupt. Move the mouse slowly and check each move.
3. The stock VMTablet 0.2 finds the screen size only through the device `Display0`.
   On the VGA fallback, the device is `VGADisplay0`, so the stock driver drops every event.
   Apply `patches/VMTablet-0.2-VGADisplay0.patch` and build the driver in the guest (see the README, "VMTablet patch").
   The patched driver works with the VGA fallback and with VMWareFB.
4. Select VMTablet in Configure (mouse icon). Remove PS2Mouse. Keep one VMTablet. Save. Reboot.
   The boot log line "initPointer: Can't find active pointer device" is expected and harmless.
5. Select the VMware display in Configure (Display icon, Add, Show All Installed Drivers, "VMware Display Adapter"). Choose 1600x1200. Save.
6. Configure can write two instances, `Instance0.table` (stale) and `Instance1.table`, and then it reports resource conflicts.
   Keep one instance. Set `"Instance" = "0"` in the file that has the `Location` line, and remove the other file.
7. Add this line to `/usr/Devices/VMWareFB.config/Instance0.table`:
   ```
   "Server Name" = "VMWareFB";
   ```
   Without this line, the driver loader refuses the driver and writes no message to the log.
   If Configure writes the table again, add the line again.
8. Reboot with `./guest reboot`. The display must show 1600x1200 in 32-bit colour.
9. After the reboot, do not capture the mouse. The Mac pointer must move in and out of the QEMU window.

Configure exits at once when you start it through `./guest`, because the agent stops its child processes.
Start Configure from the Terminal in the guest: `/NextAdmin/Configure.app/Configure &`.

**Not verified:** the order "VMWareFB first, then VMTablet". With VMWareFB active, the stock VMTablet should find `Display0` and need no patch.
The authors installed VMTablet first, on the VGA fallback.

### 4.8 Final checks

1. Back up the stopped disk again.
2. Run `./guest 'cc -v |& tail -1'`, `./guest date` and `./guest '/usr/etc/ifconfig en0'`.
3. Run `./vm.py shot check` and look at the screenshot. The desktop must show 1600x1200.
4. Make the stopped disk the read-only base for build VMs, if you plan to use them (README, "Build VMs").

## 5. Quick trap list

| Trap | Action |
|---|---|
| Stock QEMU hangs on EIDE | Use the patched QEMU. |
| RAM above 512 MB | No gain. Use 512. |
| PS2Mouse and VMTablet together | Remove PS2Mouse. |
| Mouse capture with VMTablet | Do not capture. |
| `mkdir -p`, `grep -q`, `cut`, `printf`, `uname` in the guest | Missing or different. `mkdir -p` makes a directory named `-p`. Use plain `mkdir`, `egrep`, `echo` and `hostinfo`. |
| `grep` with `\|` in the guest | Silently matches nothing. Use `egrep 'a\|b'`. |
| `/tmp` in the guest | Cleared at reboot. Use `/private/tmp` for files that must stay across a reboot. |
| `halt` and `reboot` through `./guest` | Use `./guest halt` and `./guest reboot`. |
| Two `./guest` commands at once | The agent takes one client. Wait and retry. |

## 6. Next step

Provision the guest with the packages, shell setup, sshd, clipboard sync and Claude Code that the other repositories provide.
Run `./provision` from the [openstep-dev](https://github.com/cunderw/openstep-dev) repository, with the guest running.
The openstep-dev README, section "Provision a guest (one command)", tells you how.

## Not verified, summary

- Install from media under the patched QEMU (section 3, all steps), including the disk size, the installer boot options and the controller menu.
- A public download for User Patch 4.
- The PCnet `Location` value on a QEMU command line that differs from `run-patched.sh`.
- Network steps on a fresh install (`/etc/hostconfig` and NetInfo contents).
- A long power-off and the guest clock.
- The order "VMWareFB first, then VMTablet".
- Root password handling on a fresh install (the tested disk had an empty root password).
