
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_merge(virtual_shell, tmp_path):

    # 1. Create the two test directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # 2. Create files in both directories
    (source_directory / "a.txt").write_text("FILE A")
    (target_directory / "b.txt").write_text("FILE B")

    # Two files with the same name but different contents
    (source_directory / "shared.txt").write_text("VERSION A")
    (target_directory / "shared.txt").write_text("VERSION B")

    # 3. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 4. Mount in merge mode
    command = f"vumount -t vufs -o merge {source_directory} {target_directory}"

    assert exit_code(virtual_shell, command) == 0

    # 5. Both files must be visible
    assert exit_code(
        virtual_shell,
        f"test -f {target_directory}/a.txt"
    ) == 0

    assert exit_code(
        virtual_shell,
        f"test -f {target_directory}/b.txt"
    ) == 0

    # 6. The source file wins in a name conflict
    assert exit_code(
        virtual_shell,
        f"cmp -s {source_directory}/shared.txt {target_directory}/shared.txt"
    ) == 0

    # 7. The original file remains unchanged outside UMVU
    assert (target_directory / "shared.txt").read_text() == "VERSION B"


def test_vufs_merge_write(virtual_shell, tmp_path):

    # 1. Create the two test directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # 2. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 3. Mount in merge mode
    command = f"vumount -t vufs -o merge {source_directory} {target_directory}"

    assert exit_code(virtual_shell, command) == 0

    # 4. Create a file in the virtual target directory
    command = f"printf 'NEW' > {target_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # 5. Verify that the file is visible inside UMVU
    command = f"test -f {target_directory}/new.txt"

    assert exit_code(virtual_shell, command) == 0

    # 6. Check the physical file location outside UMVU
    assert (target_directory / "new.txt").read_text() == "NEW"

    assert not (source_directory / "new.txt").exists()
