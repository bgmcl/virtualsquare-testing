"""Run commands inside interactive Pexpect sessions."""

import uuid

import pexpect


def run_command(shell, command):
    """Return (exit_code, output) for a command run in the interactive shell.

    The unique completion marker prevents unrelated output from being treated
    as the exit status. A missing marker is reported as an error.
    """
    marker = f"VS_EXIT_{uuid.uuid4().hex}"
    shell.sendline(f"{command}; printf '\\n{marker}:%s\\n' \"$?\"")

    try:
        shell.expect(rf"{marker}:(\d+)\r?\n")
        status = int(shell.match.group(1))
        output = shell.before.strip()
        shell.expect(r"[$#] ")
    except (pexpect.EOF, pexpect.TIMEOUT) as error:
        raise RuntimeError(
            f"Command did not complete: {command}\n"
            f"Last output: {shell.before}"
        ) from error

    return status, output


def exit_code(shell, command):
    """Return only a command's exit status for simple assertions."""
    status, _ = run_command(shell, command)
    return status
