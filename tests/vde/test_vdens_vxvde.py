from helpers.commands import exit_code


def test_vdens_vxvde(spawn_process):

    # Linux: vdens vxvde://234.0.0.1 bash --noprofile --norc
    comando = ["vxvde://234.0.0.1", "bash", "--noprofile", "--norc"]

    # Linux: vdens vxvde://234.0.0.1 bash --noprofile --norc
    shell1 = spawn_process("vdens", comando)
    shell1.expect(r"[$#] ")

    # Linux: vdens vxvde://234.0.0.1 bash --noprofile --norc
    shell2 = spawn_process("vdens", comando)
    shell2.expect(r"[$#] ")

    # Linux (shell 1): ip addr add 10.0.0.1/24 dev vde0
    assert exit_code(shell1, "ip addr add 10.0.0.1/24 dev vde0") == 0

    # Linux (shell 1): ip link set vde0 up
    assert exit_code(shell1, "ip link set vde0 up") == 0

    # Linux (shell 2): ip addr add 10.0.0.2/24 dev vde0
    assert exit_code(shell2, "ip addr add 10.0.0.2/24 dev vde0") == 0

    # Linux (shell 2): ip link set vde0 up
    assert exit_code(shell2, "ip link set vde0 up") == 0

    # Linux (shell 1): ping -c 3 10.0.0.2
    assert exit_code(shell1, "ping -c 3 10.0.0.2") == 0

    # Linux (shell 2): ping -c 3 10.0.0.1
    assert exit_code(shell2, "ping -c 3 10.0.0.1") == 0
