"""Test UDP communication within an IoTh stack."""


def test_ioth_udp(run_ioth):
    """Verify UDP communication between two IoTh sockets."""

    # Linux: gcc -Wall -Wextra -o /tmp/ioth_udp ioth_udp.c -lioth
    # Linux: timeout 10 /tmp/ioth_udp
    output = run_ioth("ioth_udp")

    assert output == "UDP communication successful"