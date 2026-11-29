
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_cow_modify(virtual_shell, tmp_path):

    # 1. Prepare test directories
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"


    # 2. Create the original file
    original_file = original_directory / "message.txt"
    original_file.write_text("ORIGINAL")

    # 3. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 4. Enable COW mode
    command = f"vumount -t vufs -o cow {copy_directory} {original_directory}"

    assert exit_code(virtual_shell, command) == 0

    # 5. Modify the file through UMVU
    command = f"printf 'MODIFIED' > {original_file}"

    assert exit_code(virtual_shell, command) == 0

    # 6. Observe the modified content inside UMVU
    command = f"grep -qx MODIFIED {original_file}"

    assert exit_code(virtual_shell, command) == 0

    # 7. The original must remain unchanged outside UMVU
    assert original_file.read_text() == "ORIGINAL"

    # 8. The copy must contain the change
    copy_file = copy_directory / "message.txt"

    assert copy_file.read_text() == "MODIFIED"


def test_vufs_cow_create(virtual_shell, tmp_path):

    # 1. Prepare test directories
    create_directories(tmp_path, "copies", "originals")

    copy_directory = tmp_path / "copies"
    original_directory = tmp_path / "originals"

    # 2. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 3. Enable COW
    command = f"vumount -t vufs -o cow {copy_directory} {original_directory}"

    assert exit_code(virtual_shell, command) == 0

    # 4. Create a file inside UMVU
    command = f"printf 'NEW' > {original_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # 5. Verify that the file is visible inside UMVU
    command = f"test -f {original_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # 6. Verify where the file was stored
    copy_file = copy_directory / "new.txt"
    original_file = original_directory / "new.txt"

    assert copy_file.read_text() == "NEW"
    assert not original_file.exists()
