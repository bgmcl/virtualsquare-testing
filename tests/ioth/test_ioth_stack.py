"""Test IoTh stack creation."""


def test_ioth_stack(run_ioth):
    """Verify stack creation, socket creation and cleanup."""

    # Linux: gcc -Wall -Wextra -o /tmp/ioth_stack ioth_stack.c -lioth
    # Linux: timeout 10 /tmp/ioth_stack
    output = run_ioth("ioth_stack")

    assert output.splitlines() == [
        "Stack IoTh created",
        "IoTh socket created",
        "IoTh resources released",
    ]