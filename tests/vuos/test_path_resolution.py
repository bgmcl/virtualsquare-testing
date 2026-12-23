"""Test path resolution within a VUFS bind mount."""

import pytest

from helpers.commands import exit_code
from helpers.files import create_directories


# Run the same test using four equivalent file paths.
@pytest.mark.parametrize("path", [
    "file.txt",
    "./file.txt",
    "subdir/../file.txt",
    "link.txt",
])
def test_path_resolution(virtual_shell, tmp_path, path):
    """Verify that different paths access the same virtual file."""

    # Linux: mkdir source target
    create_directories(tmp_path, "source", "target")

    source = tmp_path / "source"
    target = tmp_path / "target"

    # Linux: echo -n VIRTUAL > source/file.txt
    # Linux: echo -n ORIGINAL > target/file.txt
    (source / "file.txt").write_text("VIRTUAL")
    (target / "file.txt").write_text("ORIGINAL")

    # Linux: mkdir source/subdir
    (source / "subdir").mkdir()

    # Linux: ln -s file.txt source/link.txt
    (source / "link.txt").symlink_to("file.txt")

    # Linux: vu_insmod vufs
    assert exit_code(virtual_shell, "vu_insmod vufs") == 0

    # Linux: vumount -t vufs -o bind source target
    command = f'vumount -t vufs -o bind "{source}" "{target}"'
    assert exit_code(virtual_shell, command) == 0

    # Linux: test "$(cat target/file.txt)" = "VIRTUAL"
    command = f'test "$(cat "{target}/{path}")" = "VIRTUAL"'
    assert exit_code(virtual_shell, command) == 0

    # Verify that the original host file is unchanged.
    assert (target / "file.txt").read_text() == "ORIGINAL"