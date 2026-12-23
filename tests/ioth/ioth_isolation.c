/*
 * Test isolation between two IoTh network stacks.
 *
 * Linux commands:
 *   gcc -Wall -Wextra -o /tmp/ioth_isolation tests/ioth/ioth_isolation.c -lioth
 *   timeout 10 /tmp/ioth_isolation
 */

#include <stdio.h>
#include <string.h>
#include <arpa/inet.h>
#include <net/if.h>
#include <sys/ioctl.h>
#include <ioth.h>

/* Create a UDP receiver and enable loopback. */
int create_receiver(struct ioth *stack, struct sockaddr_in *address)
{
    int fd = ioth_msocket(stack, AF_INET, SOCK_DGRAM, 0);

    if (fd < 0)
        return -1;

    /* Linux equivalent: ip link set lo up */
    struct ifreq interface = {0};
    strcpy(interface.ifr_name, "lo");

    if (ioth_ioctl(fd, SIOCGIFFLAGS, &interface) < 0)
        return -1;

    interface.ifr_flags |= IFF_UP;

    if (ioth_ioctl(fd, SIOCSIFFLAGS, &interface) < 0)
        return -1;

    /* Bind the same address and port in each stack. */
    if (ioth_bind(fd, (struct sockaddr *)address,
                  sizeof(*address)) < 0)
        return -1;

    return fd;
}

int main(void)
{
    /* Create two independent network stacks. */
    struct ioth *stackA = ioth_newstack("vdestack", NULL);
    struct ioth *stackB = ioth_newstack("vdestack", NULL);

    if (stackA == NULL || stackB == NULL) {
        perror("ioth_newstack");
        return 1;
    }

    /* Use the same IP address and port in both stacks. */
    struct sockaddr_in address = {0};

    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(12345);

    /* Create the receivers. */
    int receiverA = create_receiver(stackA, &address);
    int receiverB = create_receiver(stackB, &address);

    if (receiverA < 0 || receiverB < 0) {
        perror("create_receiver");
        return 1;
    }

    /* Create the senders. */
    int senderA = ioth_msocket(stackA, AF_INET, SOCK_DGRAM, 0);
    int senderB = ioth_msocket(stackB, AF_INET, SOCK_DGRAM, 0);

    if (senderA < 0 || senderB < 0) {
        perror("ioth_msocket");
        return 1;
    }

    /* Send different messages to the same IP address and port. */
    char messageA[] = "HELLO-A";
    char messageB[] = "HELLO-B";

    if (ioth_sendto(senderA, messageA, sizeof(messageA), 0,
                    (struct sockaddr *)&address,
                    sizeof(address)) < 0) {
        perror("send A");
        return 1;
    }

    if (ioth_sendto(senderB, messageB, sizeof(messageB), 0,
                    (struct sockaddr *)&address,
                    sizeof(address)) < 0) {
        perror("send B");
        return 1;
    }

    /* Receive messages from both stacks. */
    char bufferA[128];
    char bufferB[128];

    ssize_t nA = ioth_recvfrom(receiverA, bufferA,
                               sizeof(bufferA), 0, NULL, NULL);

    ssize_t nB = ioth_recvfrom(receiverB, bufferB,
                               sizeof(bufferB), 0, NULL, NULL);

    /* Verify that each stack receives its own message. */
    if (nA != (ssize_t)sizeof(messageA) ||
        nB != (ssize_t)sizeof(messageB) ||
        memcmp(bufferA, messageA, sizeof(messageA)) != 0 ||
        memcmp(bufferB, messageB, sizeof(messageB)) != 0) {
        fprintf(stderr, "Stack isolation failed\n");
        return 1;
    }

    /* Close all sockets and release both network stacks. */
    int errors = 0;

    if (ioth_close(senderA) < 0)
        errors++;

    if (ioth_close(senderB) < 0)
        errors++;

    if (ioth_close(receiverA) < 0)
        errors++;

    if (ioth_close(receiverB) < 0)
        errors++;

    if (ioth_delstack(stackA) < 0)
        errors++;

    if (ioth_delstack(stackB) < 0)
        errors++;

    /* Verify successful resource cleanup. */
    if (errors > 0) {
        fprintf(stderr, "Resource cleanup failed\n");
        return 1;
    }

    printf("Stack isolation successful\n");

    return 0;
}