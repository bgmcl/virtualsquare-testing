import os
import pytest
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_virtual_deletion(virtual_shell, tmp_path):

    # Run this test as a non-root user
    if os.geteuid() == 0:
        pytest.skip("Run without sudo")

    # Prepare directories A and B
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"

    # Create the original file in B
    original_file = original_directory / "test.txt"
    original_file.write_text("ORIGINAL")

    # Prevent deletion of the real file
    original_directory.chmod(0o555)

    try:
        # Load the VUFS module
        # Linux: vu_insmod vufs
        assert exit_code(
            virtual_shell, "vu_insmod vufs"
        ) == 0

        # Enable MINCOW
        # Linux: vumount -t vufs -o mincow <copy_directory> <original_directory>
        command = f"vumount -t vufs -o mincow {copy_directory} {original_directory}"
        assert exit_code(virtual_shell, command) == 0

        # Delete the file inside UMVU
        # Linux: rm -f <original_file>
        command = f"rm -f {original_file}"
        assert exit_code(virtual_shell, command) == 0

        # The file must no longer be visible inside UMVU
        # Linux: test ! -e <original_file>
        command = f"test ! -e {original_file}"
        assert exit_code(virtual_shell, command) == 0

        # The file must still exist outside UMVU
        assert original_file.read_text() == "ORIGINAL"

    finally:
        # Restore directory permissions
        original_directory.chmod(0o755)
