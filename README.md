# VirtualSquare – Automated Integration Tests

Automated integration and regression tests for [VirtualSquare](https://wiki.virtualsquare.org/), based on the official tutorials and example scripts provided by Prof. Renzo Davoli.

The suite uses **Python**, **pytest** and **Pexpect** to run real VirtualSquare commands and verify their behavior. The reference environment is **Debian Sid/unstable (amd64)**.

## Requirements

Install the test dependencies from Debian packages:

```bash
sudo apt update
sudo apt install git make python3 python3-pytest python3-pexpect \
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
./run_tests.sh tests/vuos                  # VUFS and UNREAL
./run_tests.sh tests/fusefatfs             # FAT
./run_tests.sh tests/vufuse2fs             # EXT2
./run_tests.sh tests/vde                   # VDE
./run_tests.sh tests/vde/test_vdens_vlan.py # One test file
```

`make` calls `run_tests.sh`, which runs pytest using `/usr/bin/python3`.

## Test coverage

| Component | Tests | Main functionality |
| --- | ---: | --- |
| VUFS | 17 | Bind, merge, COW, MINCOW, exceptions, metadata, deletion |
| UNREAL | 1 | Nested virtual paths |
| FAT | 3 | Filesystem integration and read-only virtual mounts |
| EXT2 | 3 | Filesystem integration and read-only virtual mounts |
| VDE | 11 | Switches, plugs, Ethernet transfer, VX-VDE, SLIRP, namespaces and VLANs |
| **Total** | **35** | |

See the [test matrix](docs/test_matrix.md) for individual test modules and assertions.

## Project structure

- `tests/vuos/`, `tests/fusefatfs/`, `tests/vufuse2fs/`, `tests/vde/`: tests grouped by component.
- `tests/conftest.py`: shared Pexpect fixtures (`spawn_process`, `virtual_shell`) and process cleanup.
- `helpers/commands.py`, `helpers/files.py`: command execution and test-data helpers.
- `run_tests.sh`, `Makefile`, `pytest.ini`: test execution and configuration.
- `docs/`: test inventory and Debian Sid compatibility notes.

Tests use temporary directories where appropriate. The `spawn_process` fixture closes the processes it manages after each test.

## Validation and limitations

- **2026-11-29:** 24 tests passed (VUFS, UNREAL, FAT and EXT2).
- **2026-12-04:** **34 tests passed** with `make` on Debian Sid, including 10 VDE tests. A subsequent check found no residual test-user `vdens`, `vde_plug`, `vde_switch` or `umvu` processes.
- These results apply to the **locally adjusted** Debian Sid installation described in the [VUFUSE notes](docs/debian-sid-vufuse.md), not necessarily to an unmodified Sid installation.
- SLIRP/DNS tests require working network access; VX-VDE requires suitable local networking/multicast support.
- The `cmd://` test uses a local `vde_plug slirp://` command.
- The SSHLIRP test verifies SSH transport to localhost, DHCP and TCP communication. Communication between separate machines has not been tested.
- **2026-12-11:** 35 tests passed using `make` on Debian Sid with SSHLIRP configured.
- Without `SSHLIRP_SSH_KEY`: 34 passed, 1 skipped.
- SSHLIRP requires passwordless SSH to localhost and verifies DHCP and TCP communication.

## References

- [Official VirtualSquare tutorials](https://wiki.virtualsquare.org/)
- [Test matrix](docs/test_matrix.md)
- [Debian Sid VUFUSE compatibility notes](docs/debian-sid-vufuse.md)
