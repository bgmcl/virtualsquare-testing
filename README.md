# VirtualSquare – Automated Integration Tests

Automated integration and regression tests for [VirtualSquare](https://wiki.virtualsquare.org/), based on the official tutorials and example scripts provided by Prof. Renzo Davoli.

The suite uses **Python**, **pytest** and **Pexpect** to run real VirtualSquare commands and verify their behavior. The reference environment is **Debian Sid/unstable (amd64)**.

**62 cases · Debian Sid amd64 · 2026-12-23.** The reference run passed all 62 cases with SSHLIRP configured. The standard run passed 61 and skipped the optional SSHLIRP case.

## Requirements

Install the test dependencies from Debian packages:

```bash
sudo apt update
sudo apt install git make gcc libc6-dev libioth-dev nlinline-dev libvdestack0 python3 python3-pytest python3-pexpect \
    vuos vuos-umvu vuos-cmds vuos-modules \
    fusefat fuse2fs vuos-mod-vufusefatfs dosfstools e2fsprogs \
    vdeplug vde-switch vdens libvdeplug-slirp libvdeplug-vlan \
    udhcpc iproute2 iputils-ping bind9-host
```

Run the tests as an **ordinary user**, without `sudo`. No `pip` installation or Python virtual environment is required.

**FAT/EXT2 compatibility:** On the reference Sid machine, `vufuse.so` had to be rebuilt against the installed FUSE headers, and `vufuse2fs.so` was installed separately. See [Debian Sid VUFUSE notes](docs/debian-sid-vufuse.md) before attempting the complete suite on a fresh machine. The workaround may not be needed with different package versions.

## Running the tests

From the project root:

```bash
make                                       # All tests
./run_tests.sh tests/vuos                  # VUOS, tracer and virtual devices
./run_tests.sh tests/ioth                  # Compile and run IoTh examples
./run_tests.sh tests/fusefatfs             # FAT
./run_tests.sh tests/vufuse2fs             # EXT2
./run_tests.sh tests/vde                   # VDE
./run_tests.sh tests/vde/test_vdens_vlan.py # One test file
```

`make` calls `run_tests.sh`, which runs pytest using `/usr/bin/python3`.

### Optional SSHLIRP test

Use an existing test key authorized for passwordless SSH to 127.0.0.1. The SSH client and a running local SSH server are required. Keep keys outside the repository. Replace the example path with your key path.

```bash
env -u SSHLIRP_SSH_KEY make
SSHLIRP_SSH_KEY="$HOME/.ssh/id_ed25519_virtualsquare" make
./run_tests.sh -rs tests/vde/test_vdens_sshlirp.py
```

The last command shows skip reasons. Set the variable for that command too when diagnosing a configured key. The test defaults to the current account and accepts SSHLIRP_SSH_USER. Check that the summary reports 62 passes when testing the full configuration.

## Test inventory

| Directory | Cases | Behavior |
| --- | ---: | --- |
| tests/vuos | 42 | VUFS, UNREAL, identity, tracer, RAM disks, paths, descriptors and services |
| tests/vde | 11 | Ethernet, namespaces, VLANs, SLIRP and optional SSHLIRP |
| tests/ioth | 3 | TCP socket creation, UDP delivery and stack isolation |
| tests/fusefatfs | 3 | FAT access and read-only mounts |
| tests/vufuse2fs | 3 | EXT2 access, file copy and read-only mounts |
| **Total** | **62** | Includes parametrized cases |

See the [test matrix](docs/test_matrix.md) and [contributor guide](docs/writing_tests.md).

## Project structure

- `tests/vuos/`, `tests/fusefatfs/`, `tests/vufuse2fs/`, `tests/vde/`: tests grouped by component.
- `tests/ioth/conftest.py` compiles the C examples with GCC and links them with libioth. Temporary directories must allow execution.
- `tests/conftest.py`: shared Pexpect fixtures (`spawn_process`, `virtual_shell`) and process cleanup.
- `helpers/commands.py`, `helpers/files.py`: command execution and test-data helpers.
- `run_tests.sh`, `Makefile`, `pytest.ini`: test execution and configuration.
- `docs/`: test inventory and Debian Sid compatibility notes.

Tests use temporary directories where appropriate. The `spawn_process` fixture closes the processes it manages after each test.

## Validation and limitations

The reference machine used Python 3.14.10, pytest 9.1.1 and VUOS 0.9.4 with the local FUSE adjustments described above. These results describe observed behavior on that machine. They do not measure internal source coverage.

- VUOS 0.9.4 accepts `-N` for `--norc` even though its help lists `-n`.
- Use a dedicated test environment with no existing `/dev/ramdisk`. The basic RAM disk tests use that name inside VUOS.
- SLIRP requires working DNS and network access. VX-VDE uses multicast.
- SSHLIRP checks localhost SSH, DHCP and TCP. Cross-machine SSH was not tested.

## References

- [Official VirtualSquare tutorials](https://wiki.virtualsquare.org/)
- [Test matrix](docs/test_matrix.md)
- [Debian Sid VUFUSE compatibility notes](docs/debian-sid-vufuse.md)
