/* memtest MB: allocate and touch MB megabytes in 1 MB blocks. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc, char **argv)
{
    int n = argc > 1 ? atoi(argv[1]) : 300, i;
    for (i = 0; i < n; i++) {
        char *p = malloc(1 << 20);
        if (!p) { printf("malloc failed at %d MB\n", i); return 1; }
        memset(p, i, 1 << 20);
    }
    printf("touched %d MB\n", n);
    return 0;
}
