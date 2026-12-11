
"""Optional SSHLIRP integration test on Debian Sid."""

import getpass
import os
import shlex
import shutil
import subprocess
from pathlib import Path
import signal
import pytest
from helpers.commands import exit_code, run_command
import re
import socketserver
import threading

def check_prerequisites():
    """Check that the environment can run the SSHLIRP test."""

    # Linux: command -v ssh
    # Linux: command -v vdens
    # Linux: command -v vde_plug
    for program in ("ssh", "vdens", "vde_plug"):
        if shutil.which(program) is None:
            pytest.skip(f"Missing program: {program}")

    # Linux: test -f /usr/sbin/udhcpc
    if not Path("/usr/sbin/udhcpc").is_file():
        pytest.skip("Missing program: udhcpc")

    # Read the SSH private key path from the environment
    # Linux: echo "$SSHLIRP_SSH_KEY"
    key_path = os.environ.get("SSHLIRP_SSH_KEY")

    if not key_path:
        pytest.skip("SSHLIRP_SSH_KEY is not configured")

    ssh_key = Path(key_path).expanduser()

    # Linux: test -f <ssh_key>
    if not ssh_key.is_file():
        pytest.skip(f"SSH key not found: {ssh_key}")

    return ssh_key


def check_ssh_connection(ssh_key):
    """Check passwordless SSH access to localhost."""

    username = os.environ.get(
        "SSHLIRP_SSH_USER", getpass.getuser()
    )

    # Linux: ssh -F none -T \
    #   -i <ssh_key> \
    #   -o IdentitiesOnly=yes \
    #   -o BatchMode=yes \
    #   -o ConnectTimeout=5 \
    #   -o StrictHostKeyChecking=yes \
    #   <username>@127.0.0.1 'echo SSH_OK'

    command = [
        "ssh",
        "-F", "none",
        "-T",
        "-i", str(ssh_key),
        "-o", "IdentitiesOnly=yes",
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=5",
        "-o", "StrictHostKeyChecking=yes",
        f"{username}@127.0.0.1",
        "echo SSH_OK",
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except subprocess.TimeoutExpired:
        pytest.skip("SSH localhost connection timed out")

    if result.returncode != 0 or result.stdout.strip() != "SSH_OK":
        pytest.skip(
            f"SSH localhost is not configured: {result.stderr.strip()}"
        )


def start_ssh_slirp(ssh_key, switch_path, log_path):
    """Start a VDE switch connected to SLIRP through SSH."""

    username = os.environ.get(
        "SSHLIRP_SSH_USER", getpass.getuser()
    )

    # Linux: ssh -F none -T \
    #   -i <ssh_key> \
    #   -o IdentitiesOnly=yes \
    #   -o BatchMode=yes \
    #   -o ConnectTimeout=5 \
    #   -o StrictHostKeyChecking=yes \
    #   <username>@127.0.0.1 vde_plug slirp://

    ssh_command = [
        "ssh",
        "-F", "none",
        "-T",
        "-i", str(ssh_key),
        "-o", "IdentitiesOnly=yes",
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=5",
        "-o", "StrictHostKeyChecking=yes",
        f"{username}@127.0.0.1",
        "vde_plug", "slirp://",
    ]

    # Linux: vde_plug 'switch://<switch_path>' \
    #   'cmd://ssh ... <username>@127.0.0.1 vde_plug slirp://'

    vde_command = [
        "vde_plug",
        f"switch://{switch_path}",
        "cmd://" + shlex.join(ssh_command),
    ]

    # Linux: vde_plug ... > <log_path> 2>&1 &
    # Start the connection in a separate process session
    with open(log_path, "w") as log_file:
        process = subprocess.Popen(
            vde_command,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )

    return process


@pytest.fixture
def ssh_slirp_connection(tmp_path):
    """Start SSHLIRP and clean up its processes after the test."""

    # Check the environment before starting any processes
    ssh_key = check_prerequisites()
    check_ssh_connection(ssh_key)

    # Create unique paths for this test
    switch_path = tmp_path / "vde-switch"
    log_path = tmp_path / "sshlirp.log"

    # Linux: vde_plug 'switch://<switch_path>' \
    #   'cmd://ssh ... <username>@127.0.0.1 vde_plug slirp://'
    process = start_ssh_slirp(ssh_key, switch_path, log_path)

    try:
        # Provide the switch path to the test
        yield str(switch_path)

    finally:
        # Linux: kill -TERM -- -<process_group_id>
        # Terminate the process group even if the test fails
        if process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            # Linux: kill -KILL -- -<process_group_id>
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()


class TCPHandler(socketserver.BaseRequestHandler):
    """Reply to a test message received over TCP."""

    def handle(self):
        self.request.settimeout(5)

        with self.request.makefile("rb") as stream:
            message = stream.readline()

        if message == b"SSHLIRP_PING\n":
            self.request.sendall(b"SSHLIRP_PONG\n")



@pytest.fixture
def tcp_server():
    """Provide a TCP server started after the VDE namespace."""

    # Linux equivalent: open a TCP listening socket on 127.0.0.1
    server = socketserver.TCPServer(
        ("127.0.0.1", 0), TCPHandler
    )

    thread = None

    def start_server():
        """Start the TCP server in a separate thread."""
        nonlocal thread

        thread = threading.Thread(
            target=server.serve_forever,
            daemon=True,
        )
        thread.start()

        return server.server_address[1]

    try:
        yield start_server

    finally:
        # Stop the TCP server if it was started
        if thread is not None:
            server.shutdown()
            thread.join()

        server.server_close()


def test_vdens_sshlirp(ssh_slirp_connection, spawn_process, tcp_server):
    """Verify that a VDE namespace connects to SSHLIRP."""

    # Linux: vdens 'vde://<switch_path>' bash --noprofile --norc
    shell = spawn_process(
        "vdens",
        [
            f"vde://{ssh_slirp_connection}",
            "bash",
            "--noprofile",
            "--norc",
        ],
        timeout=20,
    )

    # Wait for the interactive shell to start
    shell.expect(r"[$#] ")

    # Start the TCP server after Pexpect has created the namespace
    tcp_port = tcp_server()

    # Linux: ip link show vde0
    # Verify that the virtual interface exists
    assert exit_code(shell, "ip link show vde0") == 0

    # Linux: ip link set vde0 up
    # Activate the virtual interface
    assert exit_code(shell, "ip link set vde0 up") == 0

    # Linux: ip link show vde0 | grep -q LOWER_UP
    # Verify that the virtual link is operational
    assert exit_code(
        shell,
        "ip link show vde0 | grep -q LOWER_UP"
    ) == 0

    
    # Linux: /usr/sbin/udhcpc -i vde0 -n -q -t 3 -T 3 -s /bin/true
    # Request a DHCP lease without modifying IP or DNS settings
    status, output = run_command(
        shell,
        "/usr/sbin/udhcpc -i vde0 -n -q -t 3 -T 3 -s /bin/true"
    )

    assert status == 0, f"DHCP request failed: {output}"

    # Extract the assigned IP address and DHCP server address
    match = re.search(
        r"lease of (\d{1,3}(?:\.\d{1,3}){3}) "
        r"obtained from (\d{1,3}(?:\.\d{1,3}){3})",
        output
    )

    assert match is not None, f"DHCP lease not found: {output}"

    assigned_ip = match.group(1)
    dhcp_server = match.group(2)


    # Linux: ip addr add <assigned_ip>/24 dev vde0
    # Configure the IP address obtained from DHCP
    assert exit_code(
        shell,
        f"ip addr add {assigned_ip}/24 dev vde0"
    ) == 0

    # Linux: ip -4 addr show dev vde0
    # Verify that the address is configured
    assert exit_code(
        shell,
        f"ip -4 addr show dev vde0 | grep -Fq 'inet {assigned_ip}/24'"
    ) == 0

    # Linux: ip route add default via 10.0.2.2 dev vde0
    # Configure the default SLIRP gateway
    gateway = "10.0.2.2"

    assert exit_code(
        shell,
        f"ip route add default via {gateway} dev vde0"
    ) == 0

    # Linux: ip route show default
    # Verify the default route
    assert exit_code(
        shell,
        f"ip route show default | grep -Fq 'default via {gateway} dev vde0'"
    ) == 0


    # Linux: timeout 8 bash -c \
    #   'exec 3<>/dev/tcp/10.0.2.2/<port>; \
    #    echo SSHLIRP_PING >&3; \
    #    read -r reply <&3; \
    #    test "$reply" = SSHLIRP_PONG'

    tcp_command = (
        "timeout 8 bash -c '"
        f"exec 3<>/dev/tcp/10.0.2.2/{tcp_port}; "
        "echo SSHLIRP_PING >&3; "
        "read -r reply <&3; "
        'test "$reply" = SSHLIRP_PONG'
        "'"
    )

    assert exit_code(shell, tcp_command) == 0

