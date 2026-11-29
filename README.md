# VirtualSquare Automated Integration Tests

Regression tests for VirtualSquare functionality based on the official
[VirtualSquare tutorials](https://wiki.virtualsquare.org/) and example scripts
provided by Prof. Renzo Davoli. The test runner uses `pytest` and `pexpect`.

## Supported environment

**Debian Sid/unstable (amd64)** is the reference testing environment. Use the
packages distributed by Debian; do not require pip, a Python virtual
environment, or Python package version pins.

```sh
sudo apt update
sudo apt install git python3-pytest python3-pexpect vuos \
    fuse2fs dosfstools fusefat vuos-mod-vufusefatfs
```

The FAT VUOS module is provided by the separately packaged
`vuos-mod-vufusefatfs` package. The EXT2 VUOS extension (`vufuse2fs.so`)
is **not** included in the observed Sid installation and must be obtained
separately before its read-only integration test can succeed. Do not confuse
`fuse2fs` (the command) with `vufuse2fs` (the VUOS extension).

## Run the tests

```sh
./run_tests.sh
./run_tests.sh tests/vuos
/usr/bin/python3 -m pytest -v tests/vufuse2fs
/usr/bin/python3 -m pytest -v tests/fusefatfs
```

The runner always uses `/usr/bin/python3`, even if an unrelated virtual
environment happens to be activated. The tests must run as an ordinary user,
not as root.

## Directory layout

- `tests/vuos/`: VUFS and UNREAL functionality of the VUOS repository.
- `tests/vufuse2fs/`: EXT2 integration (including the FUSE2fs executable).
- `tests/fusefatfs/`: FAT integration tests.
- `tests/conftest.py`: shared `spawn_process` and `virtual_shell` fixtures.
- `helpers/commands.py`: `run_command` (status and output) and `exit_code`.
- `helpers/files.py`: filesystem test-data helpers.
- `pytest.ini`: automatic cleanup of pytest `tmp_path` directories.
- `docs/test_matrix.md`: test inventory and observed environment results.

`spawn_process` can start multiple processes in a single test, and cleans
them up at test teardown. New network tests should create temporary switch
sockets inside `tmp_path` and explicitly clean up any detached daemons or
external resources they start.

## Coverage and validation status

The repository contains **24 tests**: 17 VUFS, 1 UNREAL, 3 EXT2, and 3 FAT.
Do not confuse test coverage with test success on a particular environment.

- Historical Debian 13/Trixie results recorded before the migration include
  a reported 24-pass run when `purelibc 1.0.10` was selected via
  `LD_LIBRARY_PATH`. That is **not** a result obtained on Sid.
- On Debian Sid with VUOS 0.9.4-1+b1, Python 3.14.10 and pytest 9.1.1, the
  baseline full run was **13 passed, 11 failed** before installing the
  missing FUSE utilities. Following package installation, a targeted FUSE
  run was **4 passed, 2 failed**. The complete 24-test suite has **not**
  yet been rerun with those dependencies installed.
- Known issues include unavailable `vufuse2fs.so`, failing read-only FAT
  behavior, failing nested UNREAL/VUFS paths, and unexpected UMVU termination
  in selected MINCOW tests affecting `/etc/protocols`. These are observations,
  not yet established upstream software bugs.

See `docs/test_matrix.md` for the precise inventory and known blockers.

## Development workflow

Translate and group tests without weakening their assertions or marking
failures as passing. Run each repository-specific test set after editing it,
then rerun the full suite. Commit the verified changes separately.

## Debian Sid compatibility (VUFUSE)

The suite was validated on **Debian Sid/unstable (amd64)** on 2026-11-29:
**24/24 tests passed**. This result required a local rebuild of `vufuse.so`
against the installed FUSE headers and a separately built `vufuse2fs.so`.
See [the Debian Sid compatibility and reproduction notes](docs/debian-sid-vufuse.md)
for the observed ABI mismatch, build instructions, validation and rollback.

**Important:** The passing result describes the modified test environment;
it must not be assumed to apply to an unmodified Debian Sid installation.
