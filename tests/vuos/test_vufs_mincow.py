from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_mincow_allowed_write(virtual_shell, tmp_path):

    # Create directories A and B
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"

    # Create a writable original file
    original_file = original_directory / "message.txt"
    original_file.write_text("ORIGINAL")

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Enable MINCOW
    # Linux: vumount -t vufs -o mincow <copy_directory> <original_directory>
    command = f"vumount -t vufs -o mincow {copy_directory} {original_directory}"

    assert exit_code(virtual_shell, command) == 0

    # Modify the file inside UMVU
    # Linux: printf 'MODIFIED' > <original_file>
    command = f"printf 'MODIFIED' > {original_file}"

    assert exit_code(virtual_shell, command) == 0

    # Verify that B was modified
    assert original_file.read_text() == "MODIFIED"

    # Verify that A contains no copy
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
        # Linux: vu_insmod vufs
        assert exit_code(
            virtual_shell, "vu_insmod vufs"
        ) == 0

        # Enable MINCOW
        # Linux: vumount -t vufs -o mincow <copy_directory> <original_directory>
        command = f"vumount -t vufs -o mincow {copy_directory} {original_directory}"

        assert exit_code(virtual_shell, command) == 0

        # Try to create a file inside UMVU
        # Linux: printf 'NEW' > <original_directory>/new.txt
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

    # Select the system file to check
    real_file = "/etc/protocols"

    # Do not run the test if the original file
    # could be modified directly
    if os.geteuid() == 0 or os.access(real_file, os.W_OK):
        pytest.skip("The real file is writable: unsafe test")

    # Save the original content
    with open(real_file, "rb") as file:
        original_content = file.read()

    # Create the directory for virtual copies
    create_directories(tmp_path, "copies")
    copy_directory = tmp_path / "copies"


    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Mount the filesystem in MINCOW mode
    # Linux: vumount -t vufs -o mincow,except=/tmp,except=/proc <copy_directory> /
    command = (
        "vumount -t vufs "
        f"-o mincow,except=/tmp,except=/proc {copy_directory} /"
    )

    assert exit_code(virtual_shell, command) == 0

    # Append a line to the virtualized file
    # Linux: printf '\n# VUFS_MINCOW_TEST\n' >> /etc/protocols
    command = (
        "printf '\\n# VUFS_MINCOW_TEST\\n' >> /etc/protocols"
    )

    assert exit_code(virtual_shell, command) == 0

    # The change must be visible inside UMVU
    # Linux: grep -Fq '# VUFS_MINCOW_TEST' /etc/protocols
    command = "grep -Fq '# VUFS_MINCOW_TEST' /etc/protocols"

    assert exit_code(virtual_shell, command) == 0

    # The real file must remain unchanged outside UMVU
    with open(real_file, "rb") as file:
        assert file.read() == original_content

    # The modified copy must be stored in directory A
    copy_file = copy_directory / "etc" / "protocols"

    assert copy_file.is_file()
    assert b"# VUFS_MINCOW_TEST" in copy_file.read_bytes()
