
import time


def test_vde_switch(spawn_process, tmp_path):

    # Choose where the switch will create its socket
    switch_directory = tmp_path / "switch"

    # Start the VDE switch
    # Linux: vde_switch -s /tmp/.../switch
    switch = spawn_process(
        "vde_switch", ["-s", str(switch_directory)]
    )

    # Give the switch time to start
    time.sleep(1)

    # Check that the switch is running
    assert switch.isalive()

    # Check that the socket was created
    assert (switch_directory / "ctl").is_socket()
