# VirtualSquare test matrix

**62 cases on 2026-12-23** · 42 VUOS, 11 VDE, 3 IoTh, 3 FAT and 3 EXT2. Counts include parametrized cases.

| Repository group | Test module | Tests | Coverage |
| --- | --- | ---: | --- |
| `vuos` | `test_vufs_base.py` | 3 | File visibility, nested mount, content comparison |
| `vuos` | `test_vufs_bind.py` | 2 | Bind and write redirection |
| `vuos` | `test_vufs_merge.py` | 2 | Merge, write and source-file precedence |
| `vuos` | `test_vufs_cow.py` | 2 | Copy-on-write modification and creation |
| `vuos` | `test_vufs_mincow.py` | 3 | MINCOW writable/unwritable paths and system-file overlay |
| `vuos` | `test_vufs_except.py` | 2 | Single and repeated exceptions |
| `vuos` | `test_vufs_metadata.py` | 2 | Virtual chown and chmod |
| `vuos` | `test_vufs_deletion.py` | 1 | Virtual deletion |
| `vuos` | `test_unreal.py` | 1 | Nested UNREAL paths |
| `vufuse2fs` | `test_ext2.py` | 3 | EXT2 I/O, file copy, VUFUSE read-only access |
| `fusefatfs` | `test_fat.py` | 3 | FAT single/multithread mode and read-only access |
| `vde` | `test_switch.py` | 1 | Virtual switch startup |
| `vde` | `test_connection.py` | 1 | VDE connection |
| `vde` | `test_two_plugs.py` | 1 | Two VDE plugs |
| `vde` | `test_transfer.py` | 1 | Raw Ethernet frame transfer between plugs |
| `vde` | `test_vdens_vxvde.py` | 1 | Two VX-VDE namespaces, addresses and bidirectional ping |
| `vde` | `test_vdens_slirp.py` | 1 | SLIRP, DHCP and DNS over UDP/TCP |
| `vde` | `test_vdens_cmd.py` | 1 | Local `cmd://vde_plug slirp://` connection and DHCP |
| `vde` | `test_vdens_sshlirp.py` | 1 | SSH transport over localhost, DHCP, IP configuration and TCP data exchange |
| `vde` | `test_vdens_switch.py` | 1 | Two namespaces communicating through a VDE switch |
| `vde` | `test_vdens_vlan.py` | 1 | Communication between two namespaces on VLAN 4 |
| `vde` | `test_vlan_isolation.py` | 1 | No communication between VLAN 4 and VLAN 5 |
| `vuos` | `test_unrealuidgid.py` | 4 | Virtual UID, GID, username and caller identity |
| `vuos` | `test_vudevramdisk.py` | 4 | Block device, data, removal and host isolation |
| `vuos` | `test_ramdisk_ext2.py` | 1 | Host marker and file persistence across EXT2 remount |
| `vuos` | `test_tracer.py` | 7 | Default and -S modes, fork, exec and three exit codes |
| `vuos` | `test_path_resolution.py` | 4 | Direct path, dot, parent and symbolic link |
| `vuos` | `test_mount_priority.py` | 1 | Two mounts on one path and restoration after each unmount |
| `vuos` | `test_file_descriptors.py` | 2 | Shared offsets after dup and fork |
| `vuos` | `test_service.py` | 1 | Load, list, remove and reload vudev |
| `ioth` | `test_ioth_stack.py` | 1 | Create a stack and TCP socket, then release both |
| `ioth` | `test_ioth_udp.py` | 1 | Compare a loopback UDP datagram byte for byte |
| `ioth` | `test_ioth_isolation.py` | 1 | Two stacks bind the same UDP address and receive distinct messages |
| **Total** | | **62** | |

## Debian Sid reference environment

- Debian Sid/unstable (amd64).
- Python 3.14.10, pytest 9.1.1, Pexpect 4.9.
- VUOS 0.9.4-1+b1, purelibc 1.0.10-1+b1.
- VDEplug4 4.0.1-5.1+b2, vdens 0.3-1+b1.
- `libvdeplug-slirp`, `libvdeplug-vlan`, `vde-switch`, `udhcpc` and Linux networking utilities installed.
- VUFUSE central module locally rebuilt and EXT2 extension compiled/installed separately; see [Debian Sid compatibility guide](debian-sid-vufuse.md).

## Validation history

- 2026-12-23 on Debian Sid with GCC, libioth-dev, nlinline-dev and libvdestack0 — **62 passed** with SSHLIRP, **61 passed and 1 skipped** without the key.

- Initial Sid setup: 13 passed, 11 failed (original 24-test suite).
- After installing FUSE dependencies: 22 passed, 2 failed.
- After the VUFUSE workaround (2026-11-29): **24 passed**.
- Full suite before VDE expansion (2026-12-02): **24 passed**.
- Full suite after VDE expansion (2026-12-04): **34 passed**, launched with `make`.
- A subsequent process check on 2026-12-04 found no remaining `vdens`, `vde_plug`, `vde_switch` or `umvu` processes for the test user.
- Full suite with SSHLIRP configured (2026-12-11): **35 passed** using `make`.
- Full suite without SSHLIRP configuration (2026-12-11): **34 passed, 1 skipped** using `make`.
- VDE suite with SSHLIRP configured (2026-12-11): **11 passed** using `make -C tests/vde`.
- Process checks after the SSHLIRP test found no remaining `vdens`, `vde_plug` or SSHLIRP-specific SSH processes.

## Interpretation and limitations

- The passing runs were obtained on the **documented, locally modified** Debian Sid installation, not an untouched Debian Sid system.
- The VDE SLIRP DNS test requires accessible DNS/network services. Failures can be environmental rather than regressions in VirtualSquare.
- `test_vdens_cmd.py` checks the **local** `cmd://` plugin with `vde_plug slirp://`; it does not exercise the tutorial's remote SSH scenario.
- VLAN coverage includes both a positive same-VLAN connectivity test and a negative cross-VLAN isolation test.
- The `spawn_process` fixture performs cleanup of its managed child processes; tests using detached daemons or external resources may need explicit cleanup.
- The SSHLIRP test is optional. It requires passwordless SSH access to localhost and the `SSHLIRP_SSH_KEY` environment variable.
- Without `SSHLIRP_SSH_KEY`, the SSHLIRP test is skipped while the remaining 61 tests run normally.

## Sources

- [VirtualSquare official tutorials](https://wiki.virtualsquare.org/)
- [VDE namespaces tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_ns.md)
- [VDE SLIRP tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_slirp.md)
- [VDE VX-VDE tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_vxvde.md)
- [VDE nesting and VLAN tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_nesting.md)

## Coverage of example scripts

The following table maps the reference examples to the automated tests.
The mapping is based on the corresponding functionality; it is not
a line-by-line verification of the original scripts.

| Reference example | Automated tests | Verified behavior |
| --- | --- | --- |
| `unrealtest.py` | `test_unreal.py` | Nested UNREAL path visibility and depth limits |
| `unreal_vufs_test.py` | `test_vufs_base.py` | VUFS mounting, nested paths and file content |
| `vu_fuse2fs.py` | `test_ext2.py` | EXT2 mounting, writing and reading |
| `vu_fuse2fs2k.py` | `test_ext2.py` | Copying and comparing an approximately 2 MB file |
| `vu_fusefat.py` | `test_fat.py` | FAT mounting and file operations |
| `vu_fusefatx.py` | `test_fat.py` | FAT testing with a second execution configuration |
| `vdens+vxvde.py` | `test_vdens_vxvde.py` | Communication between two VX-VDE namespaces |
| `vdens+slirp.py` | `test_vdens_slirp.py` | SLIRP networking, DHCP and DNS |
| `vdens+sshlirp.py` | `test_vdens_cmd.py`, `test_vdens_sshlirp.py` | Local cmd:// connection; SSH to localhost; DHCP, IP configuration and TCP data exchange |

### Coverage assessment

The suite verifies the main behaviors represented by the reference
examples and extends them with additional regression checks.

In particular, VUFS tests verify filesystem isolation, metadata
changes and preservation of original files. VDE tests include
Ethernet frame transfer, connectivity and VLAN isolation.

The SSHLIRP test verifies SSH transport using a localhost connection
on Debian Sid. Communication between two separate physical or virtual
machines has not been tested.
Additional VirtualSquare tutorials are possible future extensions,
not a requirement for complete coverage of the selected examples.
