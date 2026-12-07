/* vmwarefb-refresh: show or set the VMWareFB display refresh policy (OPENSTEP 4.2).
 *   vmwarefb-refresh              print interval and mode (mode measured over 0.5 s)
 *   vmwarefb-refresh MS full      full-screen update every MS ms (1-1000)
 *   vmwarefb-refresh MS damage    update only reported damage; full update every 50 ticks
 * The setting lives in the running driver only. A reboot restores "16 damage".
 * Why: Cub'X paints its X pointer through a WindowServer driver call that VMWareFB
 * does not report as damage, so in damage mode the QEMU window shows the X pointer
 * only every 800 ms. "33 full" shows it every 33 ms.
 * Build: cc vmwarefb-refresh.m -o vmwarefb-refresh -lDriver
 */
#import <driverkit/IODeviceMaster.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <libc.h>
static int stats(id master,unsigned object,unsigned *v)
{
    unsigned count=5;
    return [master getIntValues:v forParameter:"VMWareRefreshStats" objectNumber:object count:&count];
}
int main(int argc,char **argv)
{
    id master=[IODeviceMaster new];
    unsigned object,a[5],b[5],args[2];
    IOString name,kind;
    IOReturn r;
    if(!master) return 1;
    for(object=0;object<256;object++) {
        if([master lookUpByObjectNumber:object deviceKind:&kind deviceName:&name]!=IO_R_SUCCESS) continue;
        if(!strcmp(name,"Display0")) break;
    }
    if(object==256) {fprintf(stderr,"vmwarefb-refresh: no Display0\n");return 1;}
    if(argc==1) {
        if(stats(master,object,a)) {fprintf(stderr,"vmwarefb-refresh: not a VMWareFB display\n");return 1;}
        usleep(500000);
        if(stats(master,object,b)) return 1;
        printf("interval %u ms, mode %s (%u polls, %u full updates in 0.5 s)\n",b[4],
            b[3]-a[3]>=(b[0]-a[0]+1)/2 ? "full" : "damage",b[0]-a[0],b[3]-a[3]);
        return 0;
    }
    if(argc!=3 || (strcmp(argv[2],"full") && strcmp(argv[2],"damage")) ||
       atoi(argv[1])<1 || atoi(argv[1])>1000) {
        fprintf(stderr,"usage: vmwarefb-refresh [MS full|damage]\n");return 2;
    }
    args[0]=atoi(argv[1]);args[1]=!strcmp(argv[2],"damage");
    r=[master setIntValues:args forParameter:"VMWareRefreshConfig" objectNumber:object count:2];
    if(r) {fprintf(stderr,"vmwarefb-refresh: driver refused (%d)\n",r);return 1;}
    return 0;
}
