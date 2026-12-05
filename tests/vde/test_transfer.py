
import time
import tty


def test_vde_transfer(spawn_process, tmp_path):

    directory = tmp_path / "switch"

    # Linux: vde_switch -s /tmp/.../switch
    switch = spawn_process("vde_switch", ["-s", str(directory)])
    time.sleep(1)

    indirizzo = f"vde://{directory}"

    # Linux: vde_plug vde:///tmp/.../switch
    plug1 = spawn_process("vde_plug", [indirizzo], encoding=None)
    # Linux: vde_plug vde://<directory>
    plug2 = spawn_process("vde_plug", [indirizzo], encoding=None)

    # Enable binary communication through Pexpect
    tty.setraw(plug1.child_fd)
    tty.setraw(plug2.child_fd)

    time.sleep(0.5)

    # Create an Ethernet broadcast frame
    frame = (
        b"\xff" * 6
        + b"\x02\x00\x00\x00\x00\x01"
        + b"\x88\xb5"
        + b"Hello VDE".ljust(46, b"\x00")
    )

    # VDE stream: 2-byte length followed by the Ethernet frame
    packet = len(frame).to_bytes(2, "big") + frame

    # Send from plug1 and verify reception on plug2
    plug1.send(packet)
    plug2.expect_exact(packet, timeout=5)
