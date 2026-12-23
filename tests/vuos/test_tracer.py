"""Functional tests for VUOS tracer configurations."""

import subprocess

import pytest

# Run the same test twice: once with the default configuration
# and once with the seccomp optimization disabled (-S).
@pytest.mark.parametrize(
    "options",
    [
        pytest.param([], id="default"),
        pytest.param(["-S"], id="without_seccomp"),
    ],
)
def test_tracer_virtual_uid(options):
    """Verify virtual UID with both tracer configurations."""

    # VUOS 0.9.4 accepts -N although its help incorrectly reports -n.
    # Linux: umvu -N bash -c 'vu_insmod unrealuidgid && vusu -c "id -u"'
    # Linux: umvu -N -S bash -c 'vu_insmod unrealuidgid && vusu -c "id -u"'

    result = subprocess.run(
        [
            "umvu",
            "-N",
            # Unpack the options list into individual command-line arguments.
            # [] adds no arguments, while ["-S"] adds the -S option.
            *options,
            "bash",
            "-c",
            'vu_insmod unrealuidgid && vusu -c "id -u"',
        ],
        stdout=subprocess.PIPE,
        text=True,
        check=True,
        timeout=15,
    )

    assert result.stdout.strip() == "0"

def test_tracer_exec_inheritance():
    """Verify that the virtual UID is preserved across exec()."""

    # Linux: umvu -N bash
    # Linux: vu_insmod unrealuidgid
    # Linux: vusu -c "python3 -"

    script = """
import os

# Check the virtual UID before exec().
print(os.geteuid(), flush=True)

# Replace the Python process image with the Linux id command.
# Linux: exec id -u
os.execlp("id", "id", "-u")
"""

    result = subprocess.run(
        [
            "umvu",
            "-N",
            "bash",
            "-c",
            'vu_insmod unrealuidgid && vusu -c "python3 -"',
        ],
        input=script,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
        timeout=15,
    )

    # Verify the virtual UID before and after exec().
    assert result.stdout.splitlines() == ["0", "0"]

# Run the same test with different exit codes.
@pytest.mark.parametrize("exit_code", [0, 1, 42])
def test_tracer_exit_code(exit_code):
    """Verify that umvu preserves the program exit code."""

    # Linux: umvu -N bash -c 'exit 42'
    # Linux: echo $?

    result = subprocess.run(
        [
            "umvu",
            "-N",
            "bash",
            "-c",
            f"exit {exit_code}",
        ],
        timeout=15,
    )

    # Verify that umvu returns the original exit code.
    assert result.returncode == exit_code

def test_tracer_fork_inheritance():
    """Verify that a child process inherits the virtual UID."""

    # Linux: umvu -N bash
    # Linux: vu_insmod unrealuidgid
    # Linux: vusu -c "python3 -"

    script = """
import os

# Check the parent virtual UID.
print("parent", os.geteuid(), flush=True)

# Create a child process.
pid = os.fork()

if pid == 0:
    # Check the child virtual UID.
    print("child", os.geteuid(), flush=True)
    os._exit(0)

# Wait for the child process to terminate.
_, status = os.waitpid(pid, 0)
raise SystemExit(os.waitstatus_to_exitcode(status))
"""

    result = subprocess.run(
        [
            "umvu",
            "-N",
            "bash",
            "-c",
            'vu_insmod unrealuidgid && vusu -c "python3 -"',
        ],
        input=script,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
        timeout=15,
    )

    assert result.stdout.splitlines() == [
        "parent 0",
        "child 0",
    ]