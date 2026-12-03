#!/usr/bin/env python3
"""Drive the OPENSTEP QEMU VM through its HMP monitor socket.

Usage:
  vm.py shot NAME                 screendump to $VMSHOTS/NAME.png
  vm.py type 'text'               type text (\\n = Return)
  vm.py key KEY [KEY ...]         send QEMU key names, e.g. ret, ctrl-c, meta_l-q
  vm.py home                      push the pointer into the top-left corner
  vm.py goto X Y                  absolute pointer position (screen pixels)
  vm.py move DX DY                relative mouse move
  vm.py click [left|right] [N]    click N times
  vm.py raw 'hmp command'
  vm.py -vm NAME CMD ...          use build VM vms/NAME (its qemu-monitor.sock) instead of the user's VM
"""
import os, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SOCK = os.path.join(HERE, "qemu-monitor.sock")
STEP = int(os.environ.get("VMSTEP", "4"))
SHOTS = os.environ.get("VMSHOTS", os.path.join(HERE, "shots"))

KEYMAP = {
    " ": "spc", "\n": "ret", "\t": "tab", "-": "minus", "=": "equal",
    "[": "bracket_left", "]": "bracket_right", ";": "semicolon",
    "'": "apostrophe", "`": "grave_accent", "\\": "backslash", ",": "comma",
    ".": "dot", "/": "slash",
}
SHIFTED = {
    "_": "minus", "+": "equal", "{": "bracket_left", "}": "bracket_right",
    ":": "semicolon", '"': "apostrophe", "~": "grave_accent", "|": "backslash",
    "<": "comma", ">": "dot", "?": "slash", "!": "1", "@": "2", "#": "3",
    "$": "4", "%": "5", "^": "6", "&": "7", "*": "8", "(": "9", ")": "0",
}


def hmp(*cmds):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.connect(SOCK)
    s.settimeout(0.3)
    try:
        s.recv(4096)
    except socket.timeout:
        pass
    for c in cmds:
        s.sendall((c + "\n").encode())
        time.sleep(0.04)
    time.sleep(0.1)
    s.close()


def keyname(ch):
    if ch in KEYMAP:
        return KEYMAP[ch]
    if ch in SHIFTED:
        return "shift-" + SHIFTED[ch]
    if ch.isupper():
        return "shift-" + ch.lower()
    return ch


def main(argv):
    global SOCK
    if len(argv) > 2 and argv[1] == "-vm":
        d = os.path.join(HERE, "vms", argv[2])
        if not os.path.isfile(os.path.join(d, "index")):
            sys.exit(f"vm.py: no build VM '{argv[2]}'")
        SOCK = os.path.join(d, "qemu-monitor.sock")
        argv = argv[:1] + argv[3:]
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd, args = argv[1], argv[2:]
    if cmd == "shot":
        os.makedirs(SHOTS, exist_ok=True)
        ppm = os.path.join(SHOTS, args[0] + ".ppm")
        png = os.path.join(SHOTS, args[0] + ".png")
        hmp(f"screendump {ppm}")
        time.sleep(0.3)
        subprocess.run(["sips", "-s", "format", "png", ppm, "--out", png],
                       stdout=subprocess.DEVNULL, check=True)
        os.remove(ppm)
        print(png)
    elif cmd == "type":
        text = args[0].encode().decode("unicode_escape")
        hmp(*[f"sendkey {keyname(c)}" for c in text])
    elif cmd == "key":
        hmp(*[f"sendkey {k}" for k in args])
    elif cmd == "home":
        hmp(*["mouse_move -100 -100"] * 15)
    elif cmd == "goto":
        # Pointer moves at about half the requested distance with small steps.
        dx, dy = int(args[0]) * 2, int(args[1]) * 2
        hmp(*["mouse_move -100 -100"] * 15)
        time.sleep(1.0)
        steps = []
        while dx or dy:
            sx = min(STEP, dx); sy = min(STEP, dy)
            steps.append(f"mouse_move {sx} {sy}"); dx -= sx; dy -= sy
        hmp(*steps)
    elif cmd == "move":
        dx, dy = int(args[0]), int(args[1])
        steps = []
        while dx or dy:
            sx = max(-STEP, min(STEP, dx)); sy = max(-STEP, min(STEP, dy))
            steps.append(f"mouse_move {sx} {sy}"); dx -= sx; dy -= sy
        hmp(*steps)
    elif cmd == "click":
        btn = {"left": 1, "right": 2}[args[0] if args else "left"]
        n = int(args[1]) if len(args) > 1 else 1
        seq = []
        for _ in range(n):
            seq += [f"mouse_button {btn}", "mouse_button 0"]
        hmp(*seq)
    elif cmd == "raw":
        hmp(args[0])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
