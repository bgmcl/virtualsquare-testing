import time


def test_two_plugs(spawn_process, tmp_path):

    directory = tmp_path / "switch"

    # Linux: vde_switch -s /tmp/.../switch
    switch = spawn_process("vde_switch", ["-s", str(directory)])
    time.sleep(1)

    indirizzo = f"vde://{directory}"

    # Linux: vde_plug -D plug1 vde:///tmp/.../switch
    plug1 = spawn_process("vde_plug", ["-D", "plug1", indirizzo])

    # Linux: vde_plug -D plug2 vde:///tmp/.../switch
    plug2 = spawn_process("vde_plug", ["-D", "plug2", indirizzo])
    time.sleep(1)

    assert switch.isalive()
    assert plug1.isalive()
    assert plug2.isalive()

    # Linux (switch console): port/print
    switch.sendline("port/print")
    switch.expect("plug1")
    switch.expect("plug2")
