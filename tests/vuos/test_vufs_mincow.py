from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_mincow_allowed_write(virtual_shell, tmp_path):

    # 1. Create directories A and B
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"

    # 2. Create a writable original file
    original_file = original_directory / "message.txt"
    original_file.write_text("ORIGINAL")

    # 3. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 4. Enable MINCOW
    command = f"vumount -t vufs -o mincow {copy_directory} {original_directory}"

    assert exit_code(virtual_shell, command) == 0

    # 5. Modify the file inside UMVU
    command = f"printf 'MODIFIED' > {original_file}"

    assert exit_code(virtual_shell, command) == 0

    # 6. Verify that B was modified
    assert original_file.read_text() == "MODIFIED"

    # 7. Verify that A contains no copy
    copy_file = copy_directory / "message.txt"

    assert not copy_file.exists()


def test_vufs_mincow_unwritable_directory(virtual_shell, tmp_path):

    # Prepare test directories
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"

    # Prevent file creation in directory B
    original_directory.chmod(0o555)

    try:
        # Load the VUFS module
        assert exit_code(
            virtual_shell, "vu_insmod vufs"
        ) == 0

        # Enable MINCOW
        command = f"vumount -t vufs -o mincow {copy_directory} {original_directory}"

        assert exit_code(virtual_shell, command) == 0

        # Try to create a file inside UMVU
        command = f"printf 'NEW' > {original_directory}/new.txt"

        assert exit_code(virtual_shell, command) == 0

        # Verify that the file was created in A
        copy_file = copy_directory / "new.txt"
        assert copy_file.read_text() == "NEW"

        # Verify that directory B has not changed
        original_file = original_directory / "new.txt"
        assert not original_file.exists()

    finally:
        # Restore permissions for cleanup
        original_directory.chmod(0o755)


import os
import pytest


def test_vufs_mincow_system_file(virtual_shell, tmp_path):

    # 1. Select the system file to check
    real_file = "/etc/protocols"

    # Do not run the test if the original file
    # could be modified directly
    if os.geteuid() == 0 or os.access(real_file, os.W_OK):
        pytest.skip("The real file is writable: unsafe test")

    # 2. Save the original content
    with open(real_file, "rb") as file:
        original_content = file.read()

    # 3. Create the directory for virtual copies
    create_directories(tmp_path, "copies")
    copy_directory = tmp_path / "copies"


    # 4. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 5. Mount the filesystem in MINCOW mode
    command = (
        "vumount -t vufs "
        f"-o mincow,except=/tmp,except=/proc {copy_directory} /"
    )

    assert exit_code(virtual_shell, command) == 0

    # 6. Append a line to the virtualized file
    command = (
        "printf '\\n# VUFS_MINCOW_TEST\\n' >> /etc/protocols"
    )

    assert exit_code(virtual_shell, command) == 0

    # 7. The change must be visible inside UMVU
    command = "grep -Fq '# VUFS_MINCOW_TEST' /etc/protocols"

    assert exit_code(virtual_shell, command) == 0

    # 8. The real file must remain unchanged outside UMVU
    with open(real_file, "rb") as file:
        assert file.read() == original_content

    # 9. The modified copy must be stored in directory A
    copy_file = copy_directory / "etc" / "protocols"

    assert copy_file.is_file()
    assert b"# VUFS_MINCOW_TEST" in copy_file.read_bytes()
