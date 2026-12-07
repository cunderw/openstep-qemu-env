#!/usr/bin/env python3
"""mousebench.py VM X1 X2 Y N MS : move the pointer only (no buttons) back and forth
between X1 and X2 on row Y, one absolute event every MS ms, N events. Then print the
host send span. VM is a build VM name or "-" for the user VM. Screen 1600x1200."""
import socket, json, sys, time, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vm, x1, x2, y, n, ms = sys.argv[1], *map(int, sys.argv[2:7])
base = root if vm == "-" else os.path.join(root, "vms", vm)
s = socket.socket(socket.AF_UNIX); s.connect(base + "/qmp.sock"); f = s.makefile('rw')
def cmd(c, a=None):
    m = {"execute": c}
    if a: m["arguments"] = a
    f.write(json.dumps(m) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); cmd("qmp_capabilities")
W, H = 1600, 1200
t0 = time.time()
span = x2 - x1
for i in range(n):
    k = i % (2 * 20); k = k if k <= 20 else 40 - k      # triangle wave, 20 steps per leg
    x = x1 + span * k // 20
    cmd("input-send-event", {"events": [
        {"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / (W - 1))}},
        {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / (H - 1))}}]})
    d = t0 + (i + 1) * ms / 1000 - time.time()
    if d > 0: time.sleep(d)
print("sent %d events in %.3f s, last x %d" % (n, time.time() - t0, x))
