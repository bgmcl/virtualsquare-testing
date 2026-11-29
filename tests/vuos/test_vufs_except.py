
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_bind_except(virtual_shell, tmp_path):

    # 1. Create the two test directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # 2. Create the spool subdirectory in both directories
    create_directories(source_directory, "spool")
    create_directories(target_directory, "spool")


    # 3. Prepare test files
    (source_directory / "virtual.txt").write_text("VIRTUAL")

    (target_directory / "hidden.txt").write_text("HIDDEN")

    real_file = target_directory / "spool" / "real.txt"
    real_file.write_text("REAL")

    # 4. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 5. Mount bind mode with the spool exception
    command = (
        f"vumount -t vufs -o bind,except=/spool "
        f"{source_directory} {target_directory}"
    )

    assert exit_code(virtual_shell, command) == 0

    # 6. The file from A must be visible in B
    command = f"test -f {target_directory}/virtual.txt"

    assert exit_code(virtual_shell, command) == 0

    # 7. The original file in B must be hidden
    command = f"test ! -e {target_directory}/hidden.txt"

    assert exit_code(virtual_shell, command) == 0

    # 8. The file in the excluded subdirectory must remain visible
    command = f"test -f {target_directory}/spool/real.txt"

    assert exit_code(virtual_shell, command) == 0

    # 9. The original files remain unchanged outside UMVU
    assert real_file.read_text() == "REAL"

    assert (
        target_directory / "hidden.txt"
    ).read_text() == "HIDDEN"


def test_vufs_bind_two_exceptions(virtual_shell, tmp_path):

    # 1. Create source and target directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # 2. Create spool and proc in both directories
    for name in ("spool", "proc"):
        create_directories(source_directory, name)
        create_directories(target_directory, name)

        # File present only in the source directory
        (source_directory / name / "virtual.txt").write_text(
            "VIRTUAL"
        )

        # File present only in the real target directory
        (target_directory / name / "real.txt").write_text(
            "REAL"
        )

    # 3. Create files outside the exceptions
    (source_directory / "source.txt").write_text("ORIGINE")
    (target_directory / "hidden.txt").write_text("REAL")

    # 4. Load the VUFS module
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # 5. Mount bind mode with two exceptions
    command = (
        f"vumount -t vufs -o bind,except=/spool,except=/proc "
        f"{source_directory} {target_directory}"
    )

    assert exit_code(virtual_shell, command) == 0

    # 6. Verify bind works outside the exceptions
    assert exit_code(
        virtual_shell,
        f"test -f {target_directory}/source.txt"
    ) == 0

    assert exit_code(
        virtual_shell,
        f"test ! -e {target_directory}/hidden.txt"
    ) == 0

    # 7. Both exceptions must be effective
    for name in ("spool", "proc"):

        # The real file must remain visible
        assert exit_code(
            virtual_shell,
            f"test -f {target_directory}/{name}/real.txt"
        ) == 0

        # The file from the source directory must not appear
        assert exit_code(
            virtual_shell,
            f"test ! -e {target_directory}/{name}/virtual.txt"
        ) == 0

    # 8. The real files remain unchanged outside UMVU
    for name in ("spool", "proc"):
        assert (
            target_directory / name / "real.txt"
        ).read_text() == "REAL"

    assert (
        target_directory / "hidden.txt"
    ).read_text() == "REAL"
