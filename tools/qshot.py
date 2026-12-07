#!/usr/bin/env python3
"""qshot.py VM FILE.png : QMP screendump of a VM ("-" = user VM). Read-only."""
import socket, json, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = root if sys.argv[1] == "-" else os.path.join(root, "vms", sys.argv[1])
s = socket.socket(socket.AF_UNIX); s.connect(base + "/qmp.sock"); f = s.makefile('rw'); f.readline()
def c(x, a=None):
    m = {"execute": x}
    if a: m["arguments"] = a
    f.write(json.dumps(m) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r: return r
c("qmp_capabilities"); print(c("screendump", {"filename": os.path.abspath(sys.argv[2]), "format": "png"}))
