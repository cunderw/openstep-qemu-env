/* csample MS SECS: log VMWareFB cursor position and stats when they change. Read-only. */
#import <driverkit/IODeviceMaster.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <sys/time.h>
#include <libc.h>
int main(int argc,char **argv)
{
    id master=[IODeviceMaster new];
    unsigned object,count,p[3],s[6],lp[3]={9999,9999,9},ls[6]={0,0,0,0,0,0},n,iters;
    IOString name,kind; struct timeval t0,t;
    int ms=argc>1?atoi(argv[1]):5, secs=argc>2?atoi(argv[2]):20;
    for(object=0;object<256;object++) {
        if([master lookUpByObjectNumber:object deviceKind:&kind deviceName:&name]!=IO_R_SUCCESS) continue;
        if(!strcmp(name,"Display0")) break;
    }
    gettimeofday(&t0,0);
    printf("start %ld.%06ld\n",(long)t0.tv_sec,(long)t0.tv_usec);
    for(iters=0;;iters++) {
        double e;
        gettimeofday(&t,0); e=(t.tv_sec-t0.tv_sec)*1000.0+(t.tv_usec-t0.tv_usec)/1000.0;
        if(e>secs*1000.0) break;
        count=3; [master getIntValues:p forParameter:"VMWareCursorPosition" objectNumber:object count:&count];
        count=6; [master getIntValues:s forParameter:"VMWareCursorStats" objectNumber:object count:&count];
        if(memcmp(p,lp,sizeof p) || s[0]!=ls[0] || s[1]!=ls[1] || s[2]!=ls[2] || s[5]!=ls[5]) {
            printf("%9.1f pos %u,%u vis %u hw %u frame %u defs %u moves %u elig %x rpc %u\n",e,p[0],p[1],p[2],s[0],s[1],s[2],s[3],s[4],s[5]);
            memcpy(lp,p,sizeof p); memcpy(ls,s,sizeof s);
        }
        if(ms>0) usleep(ms*1000);
    }
    printf("end iters %u\n",iters);
    fflush(stdout);
    [master free]; return 0;
}
