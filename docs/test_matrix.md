# VirtualSquare test matrix

The test suite includes **34 integration tests** across VUOS/VUFS, UNREAL, VUFUSE FAT/EXT2 and VDE. This inventory reflects the Debian Sid test environment validated on **2026-12-04**.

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
| `vde` | `test_vdens_switch.py` | 1 | Two namespaces communicating through a VDE switch |
| `vde` | `test_vdens_vlan.py` | 1 | Communication between two namespaces on VLAN 4 |
| `vde` | `test_vlan_isolation.py` | 1 | No communication between VLAN 4 and VLAN 5 |
| **Total** | | **34** | |

## Debian Sid reference environment

- Debian Sid/unstable (amd64).
- Python 3.14.10, pytest 9.1.1, Pexpect 4.9.
- VUOS 0.9.4-1+b1, purelibc 1.0.10-1+b1.
- VDEplug4 4.0.1-5.1+b2, vdens 0.3-1+b1.
- `libvdeplug-slirp`, `libvdeplug-vlan`, `vde-switch`, `udhcpc` and Linux networking utilities installed.
- VUFUSE central module locally rebuilt and EXT2 extension compiled/installed separately; see [Debian Sid compatibility guide](debian-sid-vufuse.md).

## Validation history

- Initial Sid setup: 13 passed, 11 failed (original 24-test suite).
- After installing FUSE dependencies: 22 passed, 2 failed.
- After the VUFUSE workaround (2026-11-29): **24 passed**.
- Full suite before VDE expansion (2026-12-02): **24 passed**.
- Full suite after VDE expansion (2026-12-04): **34 passed**, launched with `make`.
- A subsequent process check on 2026-12-04 found no remaining `vdens`, `vde_plug`, `vde_switch` or `umvu` processes for the test user.

## Interpretation and limitations

- The passing runs were obtained on the **documented, locally modified** Debian Sid installation, not an untouched Debian Sid system.
- The VDE SLIRP DNS test requires accessible DNS/network services. Failures can be environmental rather than regressions in VirtualSquare.
- `test_vdens_cmd.py` checks the **local** `cmd://` plugin with `vde_plug slirp://`; it does not exercise the tutorial's remote SSH scenario.
- VLAN coverage includes both a positive same-VLAN connectivity test and a negative cross-VLAN isolation test.
- The `spawn_process` fixture performs cleanup of its managed child processes; tests using detached daemons or external resources may need explicit cleanup.

## Sources

- [VirtualSquare official tutorials](https://wiki.virtualsquare.org/)
- [VDE namespaces tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_ns.md)
- [VDE SLIRP tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_slirp.md)
- [VDE VX-VDE tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_vxvde.md)
- [VDE nesting and VLAN tutorial](https://github.com/virtualsquare/virtualsquare.github.io/blob/master/tutorials/vde_nesting.md)
