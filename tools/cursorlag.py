#!/usr/bin/env python3
"""cursorlag.py VM X1 X2 Y N MS OUTDIR : measure how far a pointer that the guest
PAINTS (for example the Cub'X X cursor) lags behind the commanded position.
Parks the pointer at PARK (default 1595,644), takes a reference image, then sends N
absolute moves, one every MS ms, from X1 to X2 on row Y. It takes images during the
moves and for 3 s after them. For each image it prints the time and the box of pixels
that differ from the reference near the row. Then it parks the pointer again.
Images: QMP screendump (guest video RAM) by default. With WIN=<host window id> it uses
`screencapture -l` of the QEMU window, which shows what the user SEES (TOP = title bar
height, default 28). A screendump never shows the hardware cursor; a host capture
does. Over Cub'X windows the WindowServer cursor is hidden, so both show only the
painted pointer.
Pointer input only: no buttons, no keys. VM "-" = user VM."""
import socket, json, sys, time, os
from PIL import Image, ImageChops
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vm, x1, x2, y, n, ms, out = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
px, py = map(int, os.environ.get("PARK", "1595,644").split(","))
base = root if vm == "-" else os.path.join(root, "vms", vm)
os.makedirs(out, exist_ok=True)
s = socket.socket(socket.AF_UNIX); s.connect(base + "/qmp.sock"); f = s.makefile('rw')
import threading
LOCK = threading.Lock()
def cmd(c, a=None):
  with LOCK:
    m = {"execute": c}
    if a: m["arguments"] = a
    f.write(json.dumps(m) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); cmd("qmp_capabilities")
W, H = 1600, 1200
def mv(x, y):
    cmd("input-send-event", {"events": [
        {"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / (W - 1))}},
        {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / (H - 1))}}]})
box = (x1 - 40, y - 40, x2 + 40, y + 40)
WIN = os.environ.get("WIN")   # host window id: capture what the QEMU window SHOWS
TOP = int(os.environ.get("TOP", "28"))   # title bar height of the host window
import subprocess
def dump(name):
    if WIN:
        p = os.path.join(out, name + ".png")
        subprocess.run(["screencapture", "-x", "-o", "-l" + WIN, p], check=True)
        im = Image.open(p).convert("RGB"); im.crop((0, TOP, im.size[0], im.size[1])).save(p); return p
    p = os.path.join(out, name + ".ppm"); cmd("screendump", {"filename": p}); return p
mv(px, py); time.sleep(1.5)
ref = Image.open(dump("ref")).convert("RGB").crop(box)
shots = []
import threading
t0 = time.time(); tend = None
def mover():
    global tend
    for i in range(n):
        d = t0 + i * ms / 1000 - time.time()
        if d > 0: time.sleep(d)
        mv(x1 + (x2 - x1) * (i + 1) // n, y)
    tend = time.time()
th = threading.Thread(target=mover); th.start()
while True:
    ts = time.time()
    p = dump("d%03d" % len(shots)); shots.append(((ts + time.time()) / 2 - t0, p))
    if tend and time.time() > tend + 3: break
    time.sleep(0.02)
th.join()
print("moves %d every %d ms, last move at %.0f ms" % (n, ms, (tend - t0) * 1000))
for t, p in shots:
    d = ImageChops.difference(Image.open(p).convert("RGB").crop(box), ref).getbbox()
    pos = None if not d else (d[0] + box[0], d[1] + box[1], d[2] + box[0], d[3] + box[1])
    want = x1 + (x2 - x1) * min(n, max(0, int(t * 1000 / ms) + 1)) // n
    print("%6.0f ms commanded x %4d  painted bbox %s" % (t * 1000, want, pos))
mv(px, py)
