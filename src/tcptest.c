/* tcptest: connect to HOST PORT, send a line, print the reply.
 * Builds with OPENSTEP 4.2 cc (gcc 2.7.2.1): cc -o tcptest tcptest.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>

int main(int argc, char **argv)
{
    struct sockaddr_in sa;
    char buf[512];
    int fd, n;
    const char *msg = "hello from OPENSTEP\n";

    if (argc != 3) {
        fprintf(stderr, "usage: %s HOST-IP PORT\n", argv[0]);
        return 2;
    }
    memset(&sa, 0, sizeof(sa));
    sa.sin_family = AF_INET;
    sa.sin_port = htons(atoi(argv[2]));
    sa.sin_addr.s_addr = inet_addr(argv[1]);

    fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) { perror("socket"); return 1; }
    if (connect(fd, (struct sockaddr *)&sa, sizeof(sa)) < 0) { perror("connect"); return 1; }
    write(fd, msg, strlen(msg));
    n = read(fd, buf, sizeof(buf) - 1);
    if (n < 0) { perror("read"); return 1; }
    buf[n] = 0;
    printf("reply: %s", buf);
    close(fd);
    return 0;
}
