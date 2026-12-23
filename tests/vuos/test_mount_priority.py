"""Test overlapping VUFS bind mounts."""

from helpers.commands import exit_code
from helpers.files import create_directories


def test_mount_priority(virtual_shell, tmp_path):
    """Verify mount priority and restoration after unmount."""

    # Linux: mkdir source1 source2 target
    create_directories(tmp_path, "source1", "source2", "target")

    source1 = tmp_path / "source1"
    source2 = tmp_path / "source2"
    target = tmp_path / "target"

    # Create files with different contents.
    # Linux: echo -n FIRST > source1/file.txt
    # Linux: echo -n SECOND > source2/file.txt
    # Linux: echo -n ORIGINAL > target/file.txt
    (source1 / "file.txt").write_text("FIRST")
    (source2 / "file.txt").write_text("SECOND")
    (target / "file.txt").write_text("ORIGINAL")

    # Linux: vu_insmod vufs
    assert exit_code(virtual_shell, "vu_insmod vufs") == 0

    # Linux: vumount -t vufs -o bind source1 target
    command = f'vumount -t vufs -o bind "{source1}" "{target}"'
    assert exit_code(virtual_shell, command) == 0

    # Linux: test "$(cat target/file.txt)" = FIRST
    command = f'test "$(cat "{target}/file.txt")" = FIRST'
    assert exit_code(virtual_shell, command) == 0

    # Linux: vumount -t vufs -o bind source2 target
    command = f'vumount -t vufs -o bind "{source2}" "{target}"'
    assert exit_code(virtual_shell, command) == 0

    # Linux: test "$(cat target/file.txt)" = SECOND
    command = f'test "$(cat "{target}/file.txt")" = SECOND'
    assert exit_code(virtual_shell, command) == 0

    # Remove the second mount.
    # Linux: vuumount target
    assert exit_code(virtual_shell, f'vuumount "{target}"') == 0

    # Verify that the first mount is visible again.
    # Linux: test "$(cat target/file.txt)" = FIRST
    command = f'test "$(cat "{target}/file.txt")" = FIRST'
    assert exit_code(virtual_shell, command) == 0

    # Remove the first mount.
    # Linux: vuumount target
    assert exit_code(virtual_shell, f'vuumount "{target}"') == 0

    # Verify that the original file is visible again.
    # Linux: test "$(cat target/file.txt)" = ORIGINAL
    command = f'test "$(cat "{target}/file.txt")" = ORIGINAL'
    assert exit_code(virtual_shell, command) == 0

    # Verify that the host file is unchanged.
    assert (target / "file.txt").read_text() == "ORIGINAL"