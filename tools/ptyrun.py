#!/usr/bin/env python3
"""ptyrun.py SECONDS [--keys 'k1|k2' --gap S] -- CMD...: run CMD on a 100x30 pty, send keys, print final screen (raw)."""
import os, pty, sys, time, select, struct, fcntl, termios, re
args = sys.argv[1:]
secs = float(args.pop(0)); keys = []; gap = 3.0
while args and args[0] != "--":
    a = args.pop(0)
    if a == "--keys": keys = [k.encode().decode("unicode_escape") for k in args.pop(0).split("|")]
    elif a == "--gap": gap = float(args.pop(0))
args.pop(0)
pid, fd = pty.fork()
if pid == 0:
    os.execvp(args[0], args)
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 100, 0, 0))
out = b""; t0 = time.time(); ki = 0; next_key = t0 + gap
while time.time() - t0 < secs:
    r, _, _ = select.select([fd], [], [], 0.1)
    if r:
        try: d = os.read(fd, 65536)
        except OSError: break
        if not d: break
        out += d
    if ki < len(keys) and time.time() >= next_key:
        os.write(fd, keys[ki].encode()); ki += 1; next_key = time.time() + gap
try: os.kill(pid, 9)
except: pass
sys.stdout.write(out.decode("utf-8", "replace"))
