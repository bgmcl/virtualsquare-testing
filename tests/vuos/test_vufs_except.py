
from helpers.commands import exit_code
from helpers.files import create_directories


def test_vufs_bind_except(virtual_shell, tmp_path):

    # Create the two test directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # Create the spool subdirectory in both directories
    create_directories(source_directory, "spool")
    create_directories(target_directory, "spool")


    # Prepare test files
    (source_directory / "virtual.txt").write_text("VIRTUAL")

    (target_directory / "hidden.txt").write_text("HIDDEN")

    real_file = target_directory / "spool" / "real.txt"
    real_file.write_text("REAL")

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Mount bind mode with the spool exception
    # Linux: vumount -t vufs -o bind,except=/spool <source_directory> <target_directory>
    command = (
        f"vumount -t vufs -o bind,except=/spool "
        f"{source_directory} {target_directory}"
    )

    assert exit_code(virtual_shell, command) == 0

    # The file from A must be visible in B
    # Linux: test -f <target_directory>/virtual.txt
    command = f"test -f {target_directory}/virtual.txt"

    assert exit_code(virtual_shell, command) == 0

    # The original file in B must be hidden
    # Linux: test ! -e <target_directory>/hidden.txt
    command = f"test ! -e {target_directory}/hidden.txt"

    assert exit_code(virtual_shell, command) == 0

    # The file in the excluded subdirectory must remain visible
    # Linux: test -f <target_directory>/spool/real.txt
    command = f"test -f {target_directory}/spool/real.txt"

    assert exit_code(virtual_shell, command) == 0

    # The original files remain unchanged outside UMVU
    assert real_file.read_text() == "REAL"

    assert (
        target_directory / "hidden.txt"
    ).read_text() == "HIDDEN"


def test_vufs_bind_two_exceptions(virtual_shell, tmp_path):

    # Create source and target directories
    create_directories(tmp_path, "source", "target")

    source_directory = tmp_path / "source"
    target_directory = tmp_path / "target"

    # Create spool and proc in both directories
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

    # Create files outside the exceptions
    (source_directory / "source.txt").write_text("ORIGINE")
    (target_directory / "hidden.txt").write_text("REAL")

    # Load the VUFS module
    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Mount bind mode with two exceptions
    # Linux: vumount -t vufs -o bind,except=/spool,except=/proc <source_directory> <target_directory>
    command = (
        f"vumount -t vufs -o bind,except=/spool,except=/proc "
        f"{source_directory} {target_directory}"
    )

    assert exit_code(virtual_shell, command) == 0

    # Verify bind works outside the exceptions
    # Linux: test -f <target_directory>/source.txt
    assert exit_code(
        virtual_shell,
        f"test -f {target_directory}/source.txt"
    ) == 0

    # Linux: test ! -e <target_directory>/hidden.txt
    assert exit_code(
        virtual_shell,
        f"test ! -e {target_directory}/hidden.txt"
    ) == 0

    # Both exceptions must be effective
    for name in ("spool", "proc"):

        # The real file must remain visible
        # Linux: test -f <target_directory>/<name>/real.txt
        assert exit_code(
            virtual_shell,
            f"test -f {target_directory}/{name}/real.txt"
        ) == 0

        # The file from the source directory must not appear
        # Linux: test ! -e <target_directory>/<name>/virtual.txt
        assert exit_code(
            virtual_shell,
            f"test ! -e {target_directory}/{name}/virtual.txt"
        ) == 0

    # The real files remain unchanged outside UMVU
    for name in ("spool", "proc"):
        assert (
            target_directory / name / "real.txt"
        ).read_text() == "REAL"

    assert (
        target_directory / "hidden.txt"
    ).read_text() == "REAL"
