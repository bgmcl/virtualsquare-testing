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

## Debian Sid baseline

- OS: Debian Sid/unstable, kernel 7.3.6+deb14-amd64.
- VUOS: 0.9.4-1+b1; Python: 3.14.10; pytest: 9.1.1.
- Full suite before FUSE dependencies: **13 passed, 11 failed**.
- Re-run of six FUSE tests after package installation: **4 passed, 2 failed**.
- Full regression after refactoring: **not yet run**.

## Issues requiring follow-up

1. `vufuse2fs.so` is absent from the observed installation.
2. VUFUSE FAT `ro` does not prevent file creation in the current test. Verify
   successful mount activation and check for writes to the underlying directory.
3. Second-level paths in UNREAL and repeated VUFS mounts fail on Sid.
4. Selected MINCOW operations involving `/etc/protocols` cause UMVU to exit.
5. Future networking tests need explicit cleanup of VDE switches, sockets,
   subprocesses and other resources outside `tmp_path`.

Historical Trixie outcomes (including the purelibc 1.0.10 run) are separate
from the Sid validation results and must not be presented as Sid passes.
