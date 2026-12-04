/*
 * delwin WINDOWID: send WM_DELETE_WINDOW to a top-level X window, as a
 * window manager close button does. Use it to test how a program handles
 * a window manager close without a window manager in the loop.
 *
 * Build in the guest (paths for the Cub'X X11R6 libraries in a build VM):
 *   gcc -O -I/usr/local/cubx-build/X11R6/include delwin.c \
 *       -L/usr/local/cubx-build/X11R6/lib -lX11 -o delwin
 * Use:
 *   xwininfo -name "Color Palette"    (read the "Window id:" value)
 *   DISPLAY=localhost:0 ./delwin 0x400069
 */
#include <X11/Xlib.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    Display *d;
    XEvent e;

    if (argc < 2) {
        fprintf(stderr, "usage: delwin WINDOWID\n");
        return 1;
    }
    d = XOpenDisplay(NULL);
    if (!d) {
        fprintf(stderr, "delwin: cannot open display\n");
        return 1;
    }
    e.xclient.type = ClientMessage;
    e.xclient.window = strtoul(argv[1], NULL, 0);
    e.xclient.message_type = XInternAtom(d, "WM_PROTOCOLS", False);
    e.xclient.format = 32;
    e.xclient.data.l[0] = XInternAtom(d, "WM_DELETE_WINDOW", False);
    e.xclient.data.l[1] = CurrentTime;
    XSendEvent(d, e.xclient.window, False, NoEventMask, &e);
    XSync(d, False);
    return 0;
}
