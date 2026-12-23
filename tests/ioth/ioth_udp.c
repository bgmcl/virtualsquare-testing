/*
 * Test UDP communication within an IoTh stack.
 *
 * Linux commands:
 *   gcc -Wall -Wextra -o /tmp/ioth_udp tests/ioth/ioth_udp.c -lioth
 *   timeout 10 /tmp/ioth_udp
 */

#include <stdio.h>
#include <string.h>
#include <arpa/inet.h>
#include <net/if.h>
#include <sys/ioctl.h>
#include <ioth.h>

int main(void)
{
    /* Create the virtual network stack. */
    struct ioth *stack = ioth_newstack("vdestack", NULL);

    if (stack == NULL) {
        perror("ioth_newstack");
        return 1;
    }

    /* Create two UDP sockets. */
    int sender = ioth_msocket(stack, AF_INET, SOCK_DGRAM, 0);
    int receiver = ioth_msocket(stack, AF_INET, SOCK_DGRAM, 0);

    if (sender < 0 || receiver < 0) {
        perror("ioth_msocket");
        return 1;
    }

    /* Enable the loopback interface.
     * Linux equivalent: ip link set lo up
     */
    struct ifreq interface = {0};
    strcpy(interface.ifr_name, "lo");

    if (ioth_ioctl(receiver, SIOCGIFFLAGS, &interface) < 0) {
        perror("loopback flags");
        return 1;
    }

    if (!(interface.ifr_flags & IFF_UP)) {
        interface.ifr_flags |= IFF_UP;

        if (ioth_ioctl(receiver, SIOCSIFFLAGS, &interface) < 0) {
            perror("loopback up");
            return 1;
        }
    }

    /* Configure the receiver address and port. */
    struct sockaddr_in address = {0};

    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(12345);

    if (ioth_bind(receiver, (struct sockaddr *)&address,
                  sizeof(address)) < 0) {
        perror("ioth_bind");
        return 1;
    }

    /* Send a UDP message. */
    char message[] = "IOTH-UDP-OK";

    if (ioth_sendto(sender, message, sizeof(message), 0,
                    (struct sockaddr *)&address,
                    sizeof(address)) < 0) {
        perror("ioth_sendto");
        return 1;
    }

    /* Receive the UDP message. */
    char buffer[128];

    ssize_t n = ioth_recvfrom(receiver, buffer, sizeof(buffer),
                              0, NULL, NULL);

    /* Verify the received data. */
    if (n != (ssize_t)sizeof(message) ||
        memcmp(buffer, message, sizeof(message)) != 0) {
        fprintf(stderr, "UDP communication failed\n");
        return 1;
    }

    /* Close both sockets and release the network stack. */
    int errors = 0;

    if (ioth_close(sender) < 0)
        errors++;

    if (ioth_close(receiver) < 0)
        errors++;

    if (ioth_delstack(stack) < 0)
        errors++;

    /* Verify successful resource cleanup. */
    if (errors > 0) {
        fprintf(stderr, "Resource cleanup failed\n");
        return 1;
    }

    printf("UDP communication successful\n");

    return 0;
}