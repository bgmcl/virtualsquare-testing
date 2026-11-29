import os
import pytest
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_virtual_deletion(virtual_shell, tmp_path):

    # Run this test as a non-root user
    if os.geteuid() == 0:
        pytest.skip("Run without sudo")

    # 1. Prepare directories A and B
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"

    # 2. Create the original file in B
    original_file = original_directory / "test.txt"
    original_file.write_text("ORIGINAL")

    # 3. Prevent deletion of the real file
    original_directory.chmod(0o555)

    try:
        # 4. Load the VUFS module
        assert exit_code(
            virtual_shell, "vu_insmod vufs"
        ) == 0

        # 5. Enable MINCOW
        command = f"vumount -t vufs -o mincow {copy_directory} {original_directory}"
        assert exit_code(virtual_shell, command) == 0

        # 6. Delete the file inside UMVU
        command = f"rm -f {original_file}"
        assert exit_code(virtual_shell, command) == 0

        # 7. The file must no longer be visible inside UMVU
        command = f"test ! -e {original_file}"
        assert exit_code(virtual_shell, command) == 0

        # 8. The file must still exist outside UMVU
        assert original_file.read_text() == "ORIGINAL"

    finally:
        # Restore directory permissions
        original_directory.chmod(0o755)
