#!/usr/bin/env python3
"""absmove.py X Y [click]: absolute pointer move (640x480 screen) through QMP."""
import socket,json,sys,time,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H=int(os.environ.get("VMW","640")),int(os.environ.get("VMH","480"))
s=socket.socket(socket.AF_UNIX);s.connect("qmp.sock");f=s.makefile('rw')
def cmd(c,a=None):
    m={"execute":c}
    if a: m["arguments"]=a
    f.write(json.dumps(m)+"\n");f.flush()
    while True:
        r=json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline();cmd("qmp_capabilities")
x,y=int(int(sys.argv[1])*32767/(W-1)),int(int(sys.argv[2])*32767/(H-1))
for dx in (0,1,0):
    cmd("input-send-event",{"events":[{"type":"abs","data":{"axis":"x","value":x+dx}},{"type":"abs","data":{"axis":"y","value":y}}]});time.sleep(0.05)
for c in sys.argv[3:]:
    n=2 if c=="dbl" else 1
    for _ in range(n):
        cmd("input-send-event",{"events":[{"type":"btn","data":{"down":True,"button":"left"}}]});time.sleep(0.08)
        cmd("input-send-event",{"events":[{"type":"btn","data":{"down":False,"button":"left"}}]});time.sleep(0.08)
