
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_cow_modify(virtual_shell, tmp_path):

    # Prepare test directories
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"


    # Create the original file
    original_file = original_directory / "message.txt"
    original_file.write_text("ORIGINAL")

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Enable COW mode
    # Linux: vumount -t vufs -o cow <copy_directory> <original_directory>
    command = f"vumount -t vufs -o cow {copy_directory} {original_directory}"

    assert exit_code(virtual_shell, command) == 0

    # Modify the file through UMVU
    # Linux: printf 'MODIFIED' > <original_file>
    command = f"printf 'MODIFIED' > {original_file}"

    assert exit_code(virtual_shell, command) == 0

    # Observe the modified content inside UMVU
    # Linux: grep -qx MODIFIED <original_file>
    command = f"grep -qx MODIFIED {original_file}"

    assert exit_code(virtual_shell, command) == 0

    # The original must remain unchanged outside UMVU
    assert original_file.read_text() == "ORIGINAL"

    # The copy must contain the change
    copy_file = copy_directory / "message.txt"

    assert copy_file.read_text() == "MODIFIED"


def test_vufs_cow_create(virtual_shell, tmp_path):

    # Prepare test directories
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Enable COW
    # Linux: vumount -t vufs -o cow <copy_directory> <original_directory>
    command = f"vumount -t vufs -o cow {copy_directory} {original_directory}"

    assert exit_code(virtual_shell, command) == 0

    # Create a file inside UMVU
    # Linux: printf 'NEW' > <original_directory>/new.txt
    command = f"printf 'NEW' > {original_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # Verify that the file is visible inside UMVU
    # Linux: test -f <original_directory>/new.txt
    command = f"test -f {original_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # Verify where the file was stored
    copy_file = copy_directory / "new.txt"
    original_file = original_directory / "new.txt"

    assert copy_file.read_text() == "NEW"
    assert not original_file.exists()
