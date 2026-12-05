import time
from helpers.commands import exit_code


def test_vlan_isolation(spawn_process, tmp_path):

    directory = tmp_path / "mysw"

    # Linux: vde_plug null:// switch:///tmp/.../mysw
    switch = spawn_process(
        "vde_plug", ["null://", f"switch://{directory}"]
    )
    time.sleep(1)

    assert switch.isalive()

    # Linux: vdens 'vlan://4{vde:///tmp/.../mysw}' bash --noprofile --norc
    shell1 = spawn_process(
        "vdens",
        [f"vlan://4{{vde://{directory}}}",
         "bash", "--noprofile", "--norc"]
    )
    shell1.expect(r"[$#] ")

    # Linux: vdens 'vlan://5{vde:///tmp/.../mysw}' bash --noprofile --norc
    shell2 = spawn_process(
        "vdens",
        [f"vlan://5{{vde://{directory}}}",
         "bash", "--noprofile", "--norc"]
    )
    shell2.expect(r"[$#] ")

    # Linux (shell 1): ip addr add 10.0.0.40/24 dev vde0
    assert exit_code(shell1, "ip addr add 10.0.0.40/24 dev vde0") == 0
    # Linux: ip link set vde0 up
    assert exit_code(shell1, "ip link set vde0 up") == 0

    # Linux (shell 2): ip addr add 10.0.0.51/24 dev vde0
    assert exit_code(shell2, "ip addr add 10.0.0.51/24 dev vde0") == 0
    # Linux: ip link set vde0 up
    assert exit_code(shell2, "ip link set vde0 up") == 0

    # Linux (shell 1): ping -c 2 -W 1 10.0.0.51
    assert exit_code(shell1, "ping -c 2 -W 1 10.0.0.51") == 1
