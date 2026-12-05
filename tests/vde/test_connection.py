import time


def test_vde_connection(spawn_process, tmp_path):

    directory = tmp_path / "switch"

    # Linux: vde_switch -s /tmp/.../switch
    switch = spawn_process("vde_switch", ["-s", str(directory)])
    time.sleep(1)

    # Linux: vde_plug -D testplug vde:///tmp/.../switch
    plug = spawn_process(
        "vde_plug", ["-D", "testplug", f"vde://{directory}"]
    )
    time.sleep(1)

    assert switch.isalive()
    assert plug.isalive()

    # Linux (VDE switch console): port/print
    switch.sendline("port/print")
    switch.expect("testplug")
