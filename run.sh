#!/bin/sh
# OPENSTEP 4.2 (Intel) in stock QEMU. Monitor socket: ./qemu-monitor.sock
# OPENSTEP_DISK: disk image (default: openstep42.img). OPENSTEP_CD: installation ISO.
cd "$(dirname "$0")"
exec qemu-system-i386 \
  -name OPENSTEP-4.2 \
  -machine pc -cpu pentium -m 256 \
  -drive file="${OPENSTEP_DISK:-openstep42.img}",format=raw,if=ide,index=0,media=disk \
  -drive file="${OPENSTEP_CD:-../Openstep-4.2-Intel-Developer.iso}",format=raw,if=ide,index=2,media=cdrom \
  -vga std -display cocoa \
  -rtc base=localtime \
  -monitor unix:qemu-monitor.sock,server,nowait \
  "$@"
