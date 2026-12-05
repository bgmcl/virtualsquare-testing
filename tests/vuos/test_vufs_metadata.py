import os
import pytest
from pathlib import Path
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_virtual_chown(virtual_shell, tmp_path):

    # Do not run this test as root
    if os.geteuid() == 0:
        pytest.skip("Run this test without sudo")

    # Select a root-owned system file
    original_file = Path("/etc/protocols")

    if not original_file.is_file():
        pytest.skip("File /etc/protocols is unavailable")

    assert original_file.stat().st_uid == 0

    # Prepare the directory for virtual changes
    create_directories(tmp_path, "copies")
    copy_directory = tmp_path / "copies"

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Virtualize /etc only
    # Linux: vumount -t vufs -o mincow <copy_directory> /etc
    command = f"vumount -t vufs -o mincow {copy_directory} /etc"
    assert exit_code(virtual_shell, command) == 0

    # Change the owner virtually
    current_uid = os.getuid()
    # Linux: chown <current_uid> /etc/protocols
    command = f"chown {current_uid} /etc/protocols"
    assert exit_code(virtual_shell, command) == 0

    # The owner must be the current user inside UMVU
    # Linux: test "$(stat -c %u /etc/protocols)" -eq <current_uid>
    command = f'test "$(stat -c %u /etc/protocols)" -eq {current_uid}'
    assert exit_code(virtual_shell, command) == 0

    # The owner must remain root outside UMVU
    assert original_file.stat().st_uid == 0


def test_vufs_virtual_chmod(virtual_shell, tmp_path):

    # Ensure this test does not run as root
    if os.geteuid() == 0:
        pytest.skip("Run without sudo")

    # Locate the original file
    original_file = Path("/etc/protocols")

    if not original_file.is_file():
        pytest.skip("File is unavailable")

    # The file must be owned by root
    assert original_file.stat().st_uid == 0

    # Store the real file permissions
    original_permissions = original_file.stat().st_mode & 0o777

    if original_permissions == 0o600:
        pytest.skip("The file already has 600 permissions")

    # Prepare the copy directory
    create_directories(tmp_path, "copies")
    copy_directory = tmp_path / "copies"

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Enable MINCOW on /etc
    # Linux: vumount -t vufs -o mincow <copy_directory> /etc
    command = f"vumount -t vufs -o mincow {copy_directory} /etc"
    assert exit_code(virtual_shell, command) == 0

    # Change the permissions virtually
    # Linux: chmod 600 /etc/protocols
    assert exit_code(
        virtual_shell, "chmod 600 /etc/protocols"
    ) == 0

    # Permissions must be 600 inside UMVU
    # Linux: test "$(stat -c %a /etc/protocols)" = 600
    command = 'test "$(stat -c %a /etc/protocols)" = 600'
    assert exit_code(virtual_shell, command) == 0

    # Permissions must remain unchanged outside UMVU
    assert (original_file.stat().st_mode & 0o777) == original_permissions
