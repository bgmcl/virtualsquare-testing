# VirtualSquare test matrix

| Repository group | Test module | Tests | Coverage |
|---|---|---:|---|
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
| **Total** | | **24** | |

## Debian Sid validation

Reference environment:
- Debian Sid/unstable (amd64).
- Python 3.14.10; pytest 9.1.1.
- VUOS 0.9.4-1+b1; purelibc 1.0.10-1+b1.
- Python dependencies provided by Debian packages.

## Validation history

- Initial Sid setup: 13 passed, 11 failed.
- After installing FUSE dependencies: 22 passed, 2 failed.
- After the VUFUSE workaround (2026-11-29): 24 passed.
- Latest full run (2026-12-02): **24 passed**.

## Compatibility notes

The successful runs required a locally rebuilt vufuse.so
and a separately built vufuse2fs.so module.

These changes are not Debian-packaged fixes.
See docs/debian-sid-vufuse.md for reproduction details.

## Future work

- Extend testing to VDE and IoTh.
- Investigate an upstream VUFUSE compatibility fix.
