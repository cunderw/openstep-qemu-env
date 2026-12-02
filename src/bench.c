/* bench: integer + memory loop, prints elapsed seconds. */
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
int main(void)
{
    struct timeval a, b;
    unsigned int h = 2166136261U, i, j;
    unsigned char *buf = malloc(1 << 20);
    gettimeofday(&a, 0);
    for (j = 0; j < 40; j++)
        for (i = 0; i < (1 << 20); i++) {
            buf[i] = (unsigned char)(h >> 7);
            h = (h ^ buf[(i * 7) & 0xfffff]) * 16777619U;
        }
    gettimeofday(&b, 0);
    printf("%u %.3f\n", h, (b.tv_sec - a.tv_sec) + (b.tv_usec - a.tv_usec) / 1e6);
    return 0;
}
