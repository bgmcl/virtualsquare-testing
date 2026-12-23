"""Functional tests for the VUOS virtual RAM disk.

Original Linux commands:
    umvu bash --noprofile --norc
    vu_insmod vudev
    vumount -t vudevramdisk -o size=16M none /dev/ramdisk
    ls -l /dev/ramdisk
    vuumount /dev/ramdisk
"""

import subprocess
from helpers.commands import exit_code

def run_in_vuos(commands):
    """Run Linux commands inside a VUOS session."""

    result = subprocess.run(
        ["umvu", "bash", "--noprofile", "--norc", "-c", commands],
        capture_output=True,
        text=True,
        timeout=30,
    )

    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def test_ramdisk_creation():
    """Verify that VUOS creates a virtual block device.

    Linux commands:
        vu_insmod vudev
        vumount -t vudevramdisk -o size=16M none /dev/ramdisk
        test -b /dev/ramdisk
    """

    commands = """
set -e
vu_insmod vudev
trap 'vuumount /dev/ramdisk 2>/dev/null || true' EXIT
vumount -t vudevramdisk -o size=16M none /dev/ramdisk
test -b /dev/ramdisk
"""

    run_in_vuos(commands)


def test_ramdisk_read_write():
    """Verify that data written to the RAM disk can be read back.

    Linux commands:
        printf 'VUOS-RAMDISK-OK\\n' |
            dd of=/dev/ramdisk bs=512 conv=sync status=none
        dd if=/dev/ramdisk bs=16 count=1 status=none
    """

    commands = """
set -e
vu_insmod vudev
trap 'vuumount /dev/ramdisk 2>/dev/null || true' EXIT
vumount -t vudevramdisk -o size=16M none /dev/ramdisk

printf 'VUOS-RAMDISK-OK\\n' |
    dd of=/dev/ramdisk bs=512 conv=sync status=none

dd if=/dev/ramdisk bs=16 count=1 status=none
"""

    assert run_in_vuos(commands) == "VUOS-RAMDISK-OK"


def test_ramdisk_unmount():
    """Verify that the virtual device disappears after unmounting.

    Linux commands:
        vumount -t vudevramdisk -o size=16M none /dev/ramdisk
        vuumount /dev/ramdisk
        test ! -e /dev/ramdisk
    """

    commands = """
set -e
vu_insmod vudev
trap 'vuumount /dev/ramdisk 2>/dev/null || true' EXIT
vumount -t vudevramdisk -o size=16M none /dev/ramdisk

test -b /dev/ramdisk
vuumount /dev/ramdisk
test ! -e /dev/ramdisk
"""

    run_in_vuos(commands)

def test_ramdisk_isolation(virtual_shell, tmp_path):
    """Verify that the virtual RAM disk is invisible to the host."""

    disk = tmp_path / "ramdisk"

    # Verify that the device does not exist on the host.
    assert not disk.exists()

    # Linux: vu_insmod vudev
    assert exit_code(virtual_shell, "vu_insmod vudev") == 0

    # Linux: vumount -t vudevramdisk -o size=16M none <disk>
    command = f'vumount -t vudevramdisk -o size=16M none "{disk}"'
    assert exit_code(virtual_shell, command) == 0

    # Verify that the block device exists inside VUOS.
    # Linux: test -b <disk>
    assert exit_code(virtual_shell, f'test -b "{disk}"') == 0

    # Verify that the same device is invisible to the host.
    assert not disk.exists()

    # Linux: vuumount <disk>
    assert exit_code(virtual_shell, f'vuumount "{disk}"') == 0