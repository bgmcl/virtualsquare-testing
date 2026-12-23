"""Integration test for VUOS RAM disk and EXT2."""

from helpers.commands import exit_code


def test_ramdisk_ext2_integration(virtual_shell, tmp_path):
    """Verify EXT2 mounting and file persistence on a virtual RAM disk."""

    # Linux: mkdir mountpoint
    mountpoint = tmp_path / "mountpoint"
    mountpoint.mkdir()

    # Create a marker in the original host directory.
    # Linux: touch mountpoint/host_marker
    marker = mountpoint / "host_marker"
    marker.touch()

    # Load the virtual device and filesystem modules.
    # Linux: vu_insmod vudev
    # Linux: vu_insmod vufuse
    assert exit_code(virtual_shell, "vu_insmod vudev") == 0
    assert exit_code(virtual_shell, "vu_insmod vufuse") == 0

    # Create a virtual RAM disk at a unique temporary path.
    disk = tmp_path / "ramdisk"

    # Linux: vumount -t vudevramdisk -o size=16M none <disk>
    command = f'vumount -t vudevramdisk -o size=16M none "{disk}"'
    assert exit_code(virtual_shell, command) == 0

    # Verify that the virtual block device exists.
    # Linux: test -b <disk>
    assert exit_code(virtual_shell, f'test -b "{disk}"') == 0

    # Create an EXT2 filesystem owned by the current user.
    # Linux: mkfs.ext2 -F -E root_owner=$(id -u):$(id -g) <disk>
    command = f'/usr/sbin/mkfs.ext2 -F -E root_owner=$(id -u):$(id -g) "{disk}"'
    assert exit_code(virtual_shell, command) == 0

    # Mount the EXT2 filesystem.
    # Linux: vumount -t vufuse2fs -o rw+ <disk> <mountpoint>
    mount = f'vumount -t vufuse2fs -o rw+ "{disk}" "{mountpoint}"'
    assert exit_code(virtual_shell, mount) == 0

    # Verify that the original host marker is hidden.
    # Linux: test ! -e mountpoint/host_marker
    assert exit_code(virtual_shell, f'test ! -e "{marker}"') == 0

    # Write a file into the virtual filesystem.
    # Linux: echo VIRTUAL > mountpoint/prova.txt
    file = mountpoint / "prova.txt"
    command = f'echo VIRTUAL > "{file}"'
    assert exit_code(virtual_shell, command) == 0

    # Unmount the EXT2 filesystem.
    # Linux: vuumount <mountpoint>
    assert exit_code(virtual_shell, f'vuumount "{mountpoint}"') == 0

    # Verify that the original directory is visible again.
    assert exit_code(virtual_shell, f'test -f "{marker}"') == 0
    assert exit_code(virtual_shell, f'test ! -e "{file}"') == 0

    # Remount the same EXT2 filesystem.
    assert exit_code(virtual_shell, mount) == 0

    # Verify that the file content has been preserved.
    # Linux: test "$(cat mountpoint/prova.txt)" = VIRTUAL
    command = f'test "$(cat "{file}")" = VIRTUAL'
    assert exit_code(virtual_shell, command) == 0

    # Verify that the host directory is unchanged.
    assert marker.exists()
    assert not file.exists()

    # Release the virtual resources.
    # Linux: vuumount <mountpoint>
    # Linux: vuumount <disk>
    assert exit_code(virtual_shell, f'vuumount "{mountpoint}"') == 0
    assert exit_code(virtual_shell, f'vuumount "{disk}"') == 0