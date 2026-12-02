# Shared settings for the build-VM scripts in vm/. Source it; do not run it.
# All state for VM NAME lives in vms/NAME/ (disk.qcow2, index, pid, log, sockets).
TOP=$(cd "$(dirname "$0")/.." && pwd)
cd "$TOP" || exit 1
# OPENSTEP_QEMU: unpacked ostrich/openstep-qemu release (the same default as run-patched.sh).
# OPENSTEP_BASE: read-only raw base image for the overlays (default: openstep42-base.img).
QROOT="${OPENSTEP_QEMU:-openstep-qemu/openstep-qemu-11.1.1-44cbe18-macos-arm64}"
BASE="${OPENSTEP_BASE:-$TOP/openstep42-base.img}"

die() { echo "$(basename "$0"): $*" >&2; exit 1; }

# need_name NAME: check the name and set V (state dir), N (index), SSH, TELNET.
need_name() {
  [ -n "$1" ] || die "VM name missing"
  case "$1" in *[!a-z0-9-]*) die "bad VM name '$1' (use a-z 0-9 -)";; esac
  NAME=$1; V=vms/$NAME
  [ -d "$V" ] || die "no VM '$NAME' (create it with vm/new $NAME)"
  N=$(cat "$V/index"); SSH=$((2200 + 10 * N)); TELNET=$((2300 + 10 * N))
}

# vm_pid: print the QEMU pid of VM $NAME if it runs, else nothing.
# The process must carry "-name OPENSTEP-$NAME", so a stale pidfile never hits another process.
vm_pid() {
  [ -f "$V/pid" ] || return 1
  p=$(cat "$V/pid")
  ps -o command= -p "$p" 2>/dev/null | grep -q -- "-name OPENSTEP-$NAME " && echo "$p"
}

# wait1: one 15 s pause (perl select, no chained sleeps).
wait1() { perl -e 'select(undef,undef,undef,15)'; }

# agent_up: true if the guest agent of $NAME answers a ping.
agent_up() { ./guest -vm "$NAME" ping >/dev/null 2>&1; }
