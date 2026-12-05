
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_bind(virtual_shell, tmp_path):

    # Prepare two test directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # Create a file in each directory
    (source_directory / "source.txt").write_text("HELLO")
    (target_directory / "original.txt").write_text("ORIGINAL")

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Mount the source over the target
    # Linux: vumount -t vufs -o bind <source_directory> <target_directory>
    command = f"vumount -t vufs -o bind {source_directory} {target_directory}"

    assert exit_code(virtual_shell, command) == 0

    # The source file must be visible
    # Linux: test -f <target_directory>/source.txt
    command = f"test -f {target_directory}/source.txt"

    assert exit_code(virtual_shell, command) == 0

    # The original file must be hidden
    # Linux: test ! -e <target_directory>/original.txt
    command = f"test ! -e {target_directory}/original.txt"

    assert exit_code(virtual_shell, command) == 0

    # The original file must still exist outside UMVU
    assert (target_directory / "original.txt").read_text() == "ORIGINAL"


def test_vufs_bind_write(virtual_shell, tmp_path):

    # Prepare both directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # Create an original file in B
    original_file = target_directory / "original.txt"
    original_file.write_text("ORIGINAL")

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Enable bind mode
    # Linux: vumount -t vufs -o bind <source_directory> <target_directory>
    command = f"vumount -t vufs -o bind {source_directory} {target_directory}"

    assert exit_code(virtual_shell, command) == 0

    # Create a new file through B
    # Linux: printf 'NEW' > <target_directory>/new.txt
    command = f"printf 'NEW' > {target_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # The new file must be visible inside UMVU
    # Linux: test -f <target_directory>/new.txt
    command = f"test -f {target_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # The new file must be stored in A outside UMVU
    created_file = source_directory / "new.txt"

    assert created_file.read_text() == "NEW"

    # B must not physically contain the new file
    assert not (target_directory / "new.txt").exists()

    # The original file in B must remain intact
    assert original_file.read_text() == "ORIGINAL"
