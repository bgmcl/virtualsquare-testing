#include <stdio.h>
#include <sys/socket.h>
#include <ioth.h>

int main(void)
{
    /* Create a network stack without a VDE interface. */
    struct ioth *stack = ioth_newstack("vdestack", NULL);

    if (stack == NULL) {
        perror("ioth_newstack");
        return 1;
    }

    printf("Stack IoTh created\n");

    /* Create a TCP socket in the selected stack. */
    int fd = ioth_msocket(stack, AF_INET, SOCK_STREAM, 0);

    if (fd < 0) {
        perror("ioth_msocket");
        ioth_delstack(stack);
        return 1;
    }

    printf("IoTh socket created\n");

    /* Close the socket before deleting the stack. */
    if (ioth_close(fd) < 0) {
        perror("ioth_close");
        return 1;
    }

    if (ioth_delstack(stack) < 0) {
        perror("ioth_delstack");
        return 1;
    }

    printf("IoTh resources released\n");
    return 0;
}
