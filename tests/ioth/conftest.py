"""Shared fixtures for IoTh tests."""

import subprocess
from pathlib import Path

import pytest


@pytest.fixture
def run_ioth(tmp_path):
    """Compile and run an IoTh C program."""

    def run(name):
        # Locate the C source file.
        source = Path(__file__).with_name(name + ".c")

        # Create the executable in a temporary directory.
        executable = tmp_path / name

        # Compile the C program.
        # Linux: gcc -Wall -Wextra -o /tmp/program program.c -lioth
        subprocess.run(
            ["gcc", "-Wall", "-Wextra", "-o", executable, source, "-lioth"],
            check=True,
            timeout=30,
        )

        # Execute the compiled program.
        # Linux: timeout 10 /tmp/program
        result = subprocess.run(
            [executable],
            stdout=subprocess.PIPE,
            text=True,
            check=True,
            timeout=10,
        )

        # Return the program output.
        return result.stdout.strip()

    return run