# Debian Sid: VUFUSE compatibility notes

## Purpose and results

These notes document a **local workaround** needed to run the VirtualSquare FAT
and EXT2 tests on Debian Sid (unstable, amd64). They describe changes to the
test environment, **not to the Python tests**.

| Validation date | Result | Coverage |
| --- | --- | --- |
| 2026-11-29 | **24 passed** | VUFS, UNREAL, FAT, EXT2 |
| 2026-12-04 | **34 passed** | Previous tests plus 10 VDE tests |

Reference environment: Python 3.14.10, pytest 9.1.1, VUOS
`0.9.4-1+b1` (source `0.9.4-1`), `libfuse3-4` `3.18.3-1` and
purelibc `1.0.10-1+b1`. See the project README for the full test dependencies.

## Problem

Two read-only filesystem tests initially failed. Mounting a FAT image in `umvu`
reported:

```text
Fuse module vs vufuse support version mismatch
vumount: Bad address
```

The packaged `vufuse.so` checked a `struct fuse_operations` size of **336 bytes**
(`0x150`), while the installed FUSE headers produced **344 bytes** (`0x158`).
Rebuilding `vufuse.so` against those headers resolved the mismatch. The EXT2
module `vufuse2fs.so` also had to be built separately because it was not
installed by the Debian packages. The FAT module itself did not need rebuilding.

## Reproduce the workaround

> **Warning:** The steps below replace `vufuse.so`, a file owned by the Debian
> `vuos-modules` package. Use a disposable VM, keep the backup, and check package
> versions: Debian Sid changes frequently. This is not an upstream fix.

### 1. Prepare the build environment

Install the test dependencies from the README and the required build tools:

```bash
sudo apt update
sudo apt install git cmake build-essential pkg-config \
    libfuse3-dev libext2fs-dev uuid-dev libblkid-dev comerr-dev \
    libpurelibc-dev
```

Enable a `deb-src` source for Sid **if one is not already configured**:

```bash
sudo tee /etc/apt/sources.list.d/sid-src.sources >/dev/null <<'SRC'
Types: deb-src
URIs: http://deb.debian.org/debian
Suites: sid
Components: main
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
SRC
sudo apt update
```

### 2. Rebuild and install `vufuse.so`

These paths apply to VUOS source version **0.9.4-1**. Confirm that `apt source`
retrieves the matching source version before building.

```bash
cd ~
sudo apt build-dep vuos
apt source vuos
cmake -S ~/vuos-0.9.4 -B ~/vuos-0.9.4/build
cmake --build ~/vuos-0.9.4/build --target vufuse -j2

# Back up the original packaged module before replacing it.
sudo cp -an /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so.backup
sudo install -m 755 ~/vuos-0.9.4/build/vufuse/vufuse.so \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so
```

Ensure the backup is of the **original Debian module**, not an earlier local
replacement. An optional architecture-dependent diagnostic is:

```bash
objdump -d -M intel ~/vuos-0.9.4/build/vufuse/vufuse.so \
    | grep -E 'cmp.*0x1(50|58)'
```

On the validated machine, the rebuilt binary compared against `0x158`.

### 3. Build and install `vufuse2fs.so`

```bash
cd ~
git clone https://github.com/virtualsquare/vufuse2fs.git
git -C ~/vufuse2fs checkout 2a86abca5f1a3f87efaaac5cf3187058f7d0fa97
cmake -S ~/vufuse2fs -B ~/vufuse2fs/build
cmake --build ~/vufuse2fs/build -j2
sudo install -m 755 ~/vufuse2fs/build/vufuse2fs.so \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse2fs.so
```

**Revision note:** On 2026-12-04 the local repository was at the commit above,
with no tracked source changes, and its built `.so` was byte-identical to the
installed file (SHA-256:
`f728f05e8699395a1651dd8c7bfeabbb54da44ad63dd7c28f42329c7c3813c64`).
The commit was **not recorded at build time** on 2026-11-29; it is a reference
revision, not a proven historical build revision. `vufuse2fs.so` is not managed
by `dpkg` on the validated system.

## Validate

Check the affected tests before running the full suite. The 2026-12-23 reference run passed all 62 cases with SSHLIRP configured. See the [README](../README.md) for all dependencies.

```bash
./run_tests.sh tests/fusefatfs tests/vufuse2fs tests/vuos/test_ramdisk_ext2.py
```

Start **new** `umvu` processes after replacing the modules. From the project root:

```bash
cd ~/virtualsquare-testing
make
```

The extended suite produced **34 passed** on 2026-12-04. This result applies to
the locally adjusted Debian Sid environment, not necessarily to a fresh Sid
installation.

## Rollback

Exit all `umvu` sessions before restoring the original packaged module:

```bash
sudo cp -a /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so.backup \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so
```

If needed, remove the separately installed EXT2 module **only after confirming**
that it is still unmanaged (`dpkg -S` should find no owning package):

```bash
dpkg -S /usr/lib/x86_64-linux-gnu/vu/modules/vufuse2fs.so
sudo rm /usr/lib/x86_64-linux-gnu/vu/modules/vufuse2fs.so
```

## References

- [VirtualSquare VUOS](https://github.com/virtualsquare/vuos)
- [VirtualSquare vufuse2fs](https://github.com/virtualsquare/vufuse2fs)
- [Debian Sid `vuos-modules`](https://packages.debian.org/sid/vuos-modules)
