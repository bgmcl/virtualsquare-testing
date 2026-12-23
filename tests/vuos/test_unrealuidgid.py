"""Functional tests for VUOS unrealuidgid and vusu.

The unrealuidgid module virtualizes user and group identities.

Original Linux commands:
    umvu bash --noprofile --norc
    vu_insmod unrealuidgid
    vusu -c "id -u"
    vusu -c "id -g"
    vusu -c "whoami"
"""

import os
import subprocess

import pytest


def run_vusu(command):
    """Run a Linux command with virtual root identity inside VUOS."""

    # Start VUOS, load unrealuidgid, and execute the requested command.
    # Linux example:
    #   umvu bash --noprofile --norc
    #   vu_insmod unrealuidgid
    #   vusu -c "id -u"

    result = subprocess.run(
        [
            "umvu",
            "bash",
            "--noprofile",
            "--norc",
            "-c",
            f'vu_insmod unrealuidgid && vusu -c "{command}"',
        ],
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )

    return result.stdout.strip()


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("id -u", "0"),
        ("id -g", "0"),
        ("whoami", "root"),
    ],
)
def test_unrealuidgid_virtual_identity(command, expected):
    """Verify the virtual user and group identities.

    Original Linux commands:
        vusu -c "id -u"    # Expected: 0
        vusu -c "id -g"    # Expected: 0
        vusu -c "whoami"   # Expected: root
    """

    assert run_vusu(command) == expected


def test_unrealuidgid_host_unchanged():
    """Verify that the calling Python process keeps its real identity.

    Original Linux commands:
        id -u
        id -g
        umvu bash -c 'vu_insmod unrealuidgid && vusu -c "id -u"'
        id -u
        id -g

    The host user identity must remain unchanged.
    """

    original_uid = os.getuid()
    original_gid = os.getgid()

    # The test must run as an unprivileged user.
    assert original_uid != 0

    # VUOS reports virtual root identity.
    assert run_vusu("id -u") == "0"

    # The calling Python process retains its original identity.
    assert os.getuid() == original_uid
    assert os.getgid() == original_gid
