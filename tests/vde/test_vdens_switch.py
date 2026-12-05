import time
from helpers.commands import exit_code


def test_vdens_switch(spawn_process, tmp_path):

    directory = tmp_path / "mysw"

    # Linux: vde_plug null:// switch:///tmp/.../mysw
    switch = spawn_process(
        "vde_plug",
        ["null://", f"switch://{directory}"]
    )
    time.sleep(1)

    assert switch.isalive()

    # Linux: vdens vde:///tmp/.../mysw bash --noprofile --norc
    comando = [f"vde://{directory}", "bash", "--noprofile", "--norc"]

    # Linux: vdens vde://<directory> bash --noprofile --norc
    shell1 = spawn_process("vdens", comando)
    shell1.expect(r"[$#] ")

    # Linux: vdens vde://<directory> bash --noprofile --norc
    shell2 = spawn_process("vdens", comando)
    shell2.expect(r"[$#] ")

    # Linux (shell 1): ip addr add 10.0.0.10/24 dev vde0
    assert exit_code(shell1, "ip addr add 10.0.0.10/24 dev vde0") == 0

    # Linux (shell 1): ip link set vde0 up
    assert exit_code(shell1, "ip link set vde0 up") == 0

    # Linux (shell 2): ip addr add 10.0.0.11/24 dev vde0
    assert exit_code(shell2, "ip addr add 10.0.0.11/24 dev vde0") == 0

    # Linux (shell 2): ip link set vde0 up
    assert exit_code(shell2, "ip link set vde0 up") == 0

    # Linux (shell 1): ping -c 3 10.0.0.11
    assert exit_code(shell1, "ping -c 3 10.0.0.11") == 0

    # Linux (shell 2): ping -c 3 10.0.0.10
    assert exit_code(shell2, "ping -c 3 10.0.0.10") == 0
