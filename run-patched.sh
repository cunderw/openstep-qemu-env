#!/bin/sh
# OPENSTEP 4.2 Intel on ostrich/openstep-qemu (patched). VMWareFB display (VMware SVGA), VMTablet pointer.
# Sockets: ./qemu-monitor.sock (HMP), ./qga.sock (guest agent), ./pty.sock (guest shell)
# CD: set OPENSTEP_CD to an ISO path (default: drivers ISO)
# Clipboard: starts clipsyncd (openstep-clipsync) if it and its token exist, and stops it when QEMU exits.
#   OPENSTEP_CLIPSYNC=0 disables it. OPENSTEP_CLIPSYNCD: path of clipsyncd
#   (default: clipsync/mac/clipsyncd, else ../openstep-clipsync/mac/clipsyncd).
# OPENSTEP_QEMU: unpacked ostrich/openstep-qemu release directory. A path to an executable file
#   instead replaces the QEMU binary (for tests), as does OPENSTEP_QEMU_BIN.
# OPENSTEP_DISK: disk image (default: openstep42.img).
# OPENSTEP_DISK2: second disk on IDE index 1 (default: openstep42-data.img; attached only if the file exists).
cd "$(dirname "$0")"
root=openstep-qemu/openstep-qemu-11.1.1-44cbe18-macos-arm64
qemu=
if [ -n "$OPENSTEP_QEMU" ]; then
    if [ -d "$OPENSTEP_QEMU" ]; then root=$OPENSTEP_QEMU; else qemu=$OPENSTEP_QEMU; fi
fi
qemu="${OPENSTEP_QEMU_BIN:-${qemu:-$root/bin/qemu-system-i386}}"

# Start clipsyncd unless it is missing, disabled, or something already listens on its port.
clip_pid=
clip_bin=${OPENSTEP_CLIPSYNCD:-clipsync/mac/clipsyncd}
[ -n "$OPENSTEP_CLIPSYNCD" ] || [ -x "$clip_bin" ] || clip_bin=../openstep-clipsync/mac/clipsyncd
clip_token="$HOME/Library/Application Support/clipsync/token"
if [ "${OPENSTEP_CLIPSYNC:-1}" != 0 ] && [ -x "$clip_bin" ] && [ -f "$clip_token" ]; then
    if /usr/sbin/lsof -nP -iTCP:7071 -sTCP:LISTEN >/dev/null 2>&1; then
        echo "clipsync: port 7071 is in use; clipsyncd not started" >&2
    else
        "$clip_bin" 2>>"${TMPDIR:-/tmp}/clipsyncd.log" </dev/null &
        clip_pid=$!
    fi
fi

# Second disk (primary slave). The guest sees it as hd1.
disk2=${OPENSTEP_DISK2:-openstep42-data.img}
[ -f "$disk2" ] && set -- -drive "file=$disk2,format=raw,if=ide,index=1" "$@"

qemu_pid=
cleanup() {
    [ -n "$clip_pid" ] && kill "$clip_pid" 2>/dev/null
    clip_pid=
}
stop() {
    [ -n "$qemu_pid" ] && kill -TERM "$qemu_pid" 2>/dev/null && wait "$qemu_pid"
    exit "$1"
}
trap cleanup EXIT
trap 'stop 130' INT
trap 'stop 143' TERM

# QEMU runs as a child, so the EXIT trap can stop clipsyncd. Keep the terminal as its stdin.
exec 3<&0
"$qemu" -L "$root/share/qemu" -bios "$root/share/qemu/bios-256k.bin" \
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
 "$@" <&3 3<&- &
qemu_pid=$!
exec 3<&-
wait "$qemu_pid"
status=$?
qemu_pid=
exit "$status"
