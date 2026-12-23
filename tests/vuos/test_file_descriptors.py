"""Test file descriptor duplication within VUOS."""

import subprocess


def test_file_descriptor_dup(tmp_path):
    """Verify that duplicated file descriptors share the file offset."""

    # Linux: mkdir source target
    source = tmp_path / "source"
    target = tmp_path / "target"

    source.mkdir()
    target.mkdir()

    # Linux: echo -n ABCDEFGHIJ > source/file.txt
    # Linux: echo -n ORIGINAL > target/file.txt
    (source / "file.txt").write_text("ABCDEFGHIJ")
    (target / "file.txt").write_text("ORIGINAL")

    script = """
import os
import sys

# Open the virtual file.
fd1 = os.open(sys.argv[1], os.O_RDONLY)

# Duplicate the file descriptor.
fd2 = os.dup(fd1)

# Read three bytes from the first descriptor.
print(os.read(fd1, 3).decode())

# Continue reading from the duplicated descriptor.
print(os.read(fd2, 3).decode())

# Close the original descriptor.
os.close(fd1)

# Verify that the duplicated descriptor is still valid.
print(os.read(fd2, 4).decode())

os.close(fd2)
"""

    # Linux: umvu -N bash
    # Linux: vu_insmod vufs
    # Linux: vumount -t vufs -o bind source target
    # Linux: python3 - target/file.txt

    result = subprocess.run(
        [
            "umvu",
            "-N",
            "bash",
            "-c",
            'vu_insmod vufs && '
            'vumount -t vufs -o bind "$1" "$2" && '
            'python3 - "$2/file.txt"',
            "bash",
            source,
            target,
        ],
        input=script,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
        timeout=15,
    )

    # Verify the shared file offset.
    assert result.stdout.splitlines() == ["ABC", "DEF", "GHIJ"]

    # Verify that the original host file is unchanged.
    assert (target / "file.txt").read_text() == "ORIGINAL"

def test_file_descriptor_fork(tmp_path):
    """Verify that parent and child share the inherited file offset."""

    # Linux: mkdir source target
    source = tmp_path / "source"
    target = tmp_path / "target"

    source.mkdir()
    target.mkdir()

    # Linux: echo -n ABCDEFGHIJ > source/file.txt
    # Linux: echo -n ORIGINAL > target/file.txt
    (source / "file.txt").write_text("ABCDEFGHIJ")
    (target / "file.txt").write_text("ORIGINAL")

    script = """
import os
import sys

# Open the virtual file.
fd = os.open(sys.argv[1], os.O_RDONLY)

# Parent reads the first three bytes.
print(os.read(fd, 3).decode(), flush=True)

# Create a child process.
pid = os.fork()

if pid == 0:
    # Child reads from the inherited descriptor.
    print(os.read(fd, 3).decode(), flush=True)
    os.close(fd)
    os._exit(0)

# Wait for the child to finish.
_, status = os.waitpid(pid, 0)

if status != 0:
    raise SystemExit(1)

# Parent continues reading from the shared offset.
print(os.read(fd, 4).decode())

os.close(fd)
"""

    # Linux: umvu -N bash
    # Linux: vu_insmod vufs
    # Linux: vumount -t vufs -o bind source target
    # Linux: python3 - target/file.txt

    result = subprocess.run(
        [
            "umvu",
            "-N",
            "bash",
            "-c",
            'vu_insmod vufs && '
            'vumount -t vufs -o bind "$1" "$2" && '
            'python3 - "$2/file.txt"',
            "bash",
            source,
            target,
        ],
        input=script,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
        timeout=15,
    )

    # Verify the shared offset between parent and child.
    assert result.stdout.splitlines() == ["ABC", "DEF", "GHIJ"]

    # Verify that the host file is unchanged.
    assert (target / "file.txt").read_text() == "ORIGINAL"