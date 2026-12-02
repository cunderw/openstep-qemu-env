#!/bin/sh
# OPENSTEP 4.2 Intel on ostrich/openstep-qemu (patched). VMWareFB display (VMware SVGA), VMTablet pointer.
# Sockets: ./qemu-monitor.sock (HMP), ./qga.sock (guest agent), ./pty.sock (guest shell)
# CD: set OPENSTEP_CD to an ISO path (default: drivers ISO)
# OPENSTEP_QEMU: unpacked ostrich/openstep-qemu release. OPENSTEP_DISK: disk image (default: openstep42.img).
cd "$(dirname "$0")"
root="${OPENSTEP_QEMU:-openstep-qemu/openstep-qemu-11.1.1-44cbe18-macos-arm64}"
exec "$root/bin/qemu-system-i386" -L "$root/share/qemu" -bios "$root/share/qemu/bios-256k.bin" \
 -name OPENSTEP-4.2 \
 -machine pc,acpi=off,hpet=off,usb=off,vmport=on -accel tcg -cpu "${OPENSTEP_CPU:-pentium}" -smp 1 -m "${OPENSTEP_MEM:-512}" \
 -drive file="${OPENSTEP_DISK:-openstep42.img}",format=raw,if=ide,index=0 -boot order=c \
 -drive file="${OPENSTEP_CD:-drivers/drivers.iso}",format=raw,if=ide,index=2,media=cdrom \
 -device virtio-serial-pci-transitional,id=vserial,addr=9,max_ports=3,vectors=0 \
 -chardev socket,id=qga,path=qga.sock,server=on,wait=off \
 -device virtserialport,bus=vserial.0,nr=1,chardev=qga,name=org.qemu.guest_agent.0 \
 -chardev socket,id=pty,path=pty.sock,server=on,wait=off \
 -device virtserialport,bus=vserial.0,nr=2,chardev=pty,name=org.openstep.pty \
 -vga none -device vmware-svga,vgamem_mb=32 -display cocoa \
 -netdev user,id=net0,hostfwd=tcp:127.0.0.1:2223-:22,hostfwd=tcp:127.0.0.1:2323-:23 -device pcnet,netdev=net0,romfile= \
 -audiodev coreaudio,id=audio0 -device sb16,audiodev=audio0 \
 -monitor unix:qemu-monitor.sock,server,nowait \
 -qmp unix:qmp.sock,server,nowait \
 "$@"
