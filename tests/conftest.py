"""Shared pytest fixtures for VirtualSquare integration tests."""

import os
import signal

import pexpect
import pytest


@pytest.fixture
def spawn_process():
    """Factory for one or more processes, with per-test cleanup.

    Pexpect starts each process in a pseudoterminal session. When the
    process owns its process group, terminate the whole group to avoid
    leaving child processes behind. External detached daemons still need
    test-specific teardown.
    """
    processes = []

    def spawn(command, args=None, **options):
        settings = {"encoding": "utf-8", "echo": False, "timeout": 10}
        settings.update(options)
        process = pexpect.spawn(command, args or [], **settings)
        processes.append(process)
        return process

    try:
        yield spawn
    finally:
        for process in reversed(processes):
            try:
                if process.isalive():
                    # Only signal a process group if it belongs to this child.
                    try:
                        if os.getpgid(process.pid) == process.pid:
                            os.killpg(process.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
            finally:
                process.close(force=True)


@pytest.fixture
def virtual_shell(spawn_process):
    """Create one interactive UMVU shell using the process factory."""
    shell = spawn_process("umvu", ["bash", "--noprofile", "--norc"])
    shell.expect(r"[$#] ")
    return shell
