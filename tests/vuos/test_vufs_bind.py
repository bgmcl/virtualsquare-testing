
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_bind(virtual_shell, tmp_path):

    # 1. Prepare two test directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # 2. Create a file in each directory
    (source_directory / "source.txt").write_text("HELLO")
    (target_directory / "original.txt").write_text("ORIGINAL")

    # 3. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 4. Mount the source over the target
    command = f"vumount -t vufs -o bind {source_directory} {target_directory}"

    assert exit_code(virtual_shell, command) == 0

    # 5. The source file must be visible
    command = f"test -f {target_directory}/source.txt"

    assert exit_code(virtual_shell, command) == 0

    # 6. The original file must be hidden
    command = f"test ! -e {target_directory}/original.txt"

    assert exit_code(virtual_shell, command) == 0

    # 7. The original file must still exist outside UMVU
    assert (target_directory / "original.txt").read_text() == "ORIGINAL"


def test_vufs_bind_write(virtual_shell, tmp_path):

    # 1. Prepare both directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # 2. Create an original file in B
    original_file = target_directory / "original.txt"
    original_file.write_text("ORIGINAL")

    # 3. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 4. Enable bind mode
    command = f"vumount -t vufs -o bind {source_directory} {target_directory}"

    assert exit_code(virtual_shell, command) == 0

    # 5. Create a new file through B
    command = f"printf 'NEW' > {target_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # 6. The new file must be visible inside UMVU
    command = f"test -f {target_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # 7. The new file must be stored in A outside UMVU
    created_file = source_directory / "new.txt"

    assert created_file.read_text() == "NEW"

    # 8. B must not physically contain the new file
    assert not (target_directory / "new.txt").exists()

    # 9. The original file in B must remain intact
    assert original_file.read_text() == "ORIGINAL"
