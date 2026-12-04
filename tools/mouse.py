#!/usr/bin/env python3
"""mouse.py VM OP... : pointer input to a VM through its QMP socket.

VM is a build VM name (vms/VM/qmp.sock), or "-" for the user VM (./qmp.sock).
The screen is 1600x1200. X and Y are screen pixels.

OPs (run in order):
  m:X,Y                     move the pointer
  c:X,Y   rc:X,Y            move, then click the left or right button
  d / u   rd / ru   md / mu press or release the left, right or middle button
  drag:X1,Y1,X2,Y2[,STEPS]  left-button drag with STEPS moves (default 10)
  w:SECS                    wait

Example: tools/mouse.py gimp c:891,568 w:2 drag:100,100,300,200,12
Each move goes to X, X+1, then X again, because some X servers drop a
pointer event that does not change the position.
"""
import socket, json, sys, time, os
if len(sys.argv) < 2:
    sys.exit(__doc__)
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = root if sys.argv[1] == "-" else os.path.join(root, "vms", sys.argv[1])
W, H = 1600, 1200
s = socket.socket(socket.AF_UNIX); s.connect(base + "/qmp.sock"); f = s.makefile('rw')
def cmd(c, a=None):
    m = {"execute": c}
    if a: m["arguments"] = a
    f.write(json.dumps(m) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); cmd("qmp_capabilities")
def mv(x, y):
    X, Y = int(x * 32767 / (W - 1)), int(y * 32767 / (H - 1))
    for dx in (0, 1, 0):
        cmd("input-send-event", {"events": [{"type": "abs", "data": {"axis": "x", "value": X + dx}},
                                            {"type": "abs", "data": {"axis": "y", "value": Y}}]})
        time.sleep(0.03)
def btn(b, down):
    cmd("input-send-event", {"events": [{"type": "btn", "data": {"down": down, "button": b}}]}); time.sleep(0.1)
for op in sys.argv[2:]:
    k, _, v = op.partition(":")
    n = [float(t) for t in v.split(",")] if v else []
    if k == "m": mv(n[0], n[1])
    elif k == "d": btn("left", True)
    elif k == "u": btn("left", False)
    elif k == "rd": btn("right", True)
    elif k == "ru": btn("right", False)
    elif k == "md": btn("middle", True)
    elif k == "mu": btn("middle", False)
    elif k == "c": mv(n[0], n[1]); btn("left", True); btn("left", False)
    elif k == "rc": mv(n[0], n[1]); btn("right", True); btn("right", False)
    elif k == "w": time.sleep(n[0])
    elif k == "drag":
        st = int(n[4]) if len(n) > 4 else 10
        mv(n[0], n[1]); btn("left", True)
        for i in range(1, st + 1):
            mv(n[0] + (n[2] - n[0]) * i / st, n[1] + (n[3] - n[1]) * i / st); time.sleep(0.1)
        btn("left", False)
    else: sys.exit("bad op " + op)
