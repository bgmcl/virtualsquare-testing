"""Test isolation between two IoTh network stacks."""


def test_ioth_isolation(run_ioth):
    """Verify independent UDP communication on the same address and port."""

    # Linux: gcc -Wall -Wextra -o /tmp/ioth_isolation ioth_isolation.c -lioth
    # Linux: timeout 10 /tmp/ioth_isolation
    output = run_ioth("ioth_isolation")

    assert output == "Stack isolation successful"