# Debian Sid: VUFUSE compatibility and test environment

## Scope

This note documents the Debian Sid (unstable, amd64) environment used to validate the
VirtualSquare automated test suite on **2026-11-29**. It records a reproducible
workaround for a VUFUSE binary compatibility issue seen on that machine. It is an
environment setup note, **not a change to the Python tests**.

## Validated result

```text
python3 -m pytest tests/ -v
24 passed
```

The 24 tests include VUFS, UNREAL, FAT and EXT2 functionality. All tests passed
after the environment changes described below.

### Relevant versions observed

| Component | Version |
| --- | --- |
| Debian | Sid/unstable, amd64 |
| Python | 3.14.10 |
| pytest | 9.1.1 |
| FUSE userspace library (`libfuse3-4`) | 3.18.3-1 |
| VUOS binary packages (`vuos`, `vuos-modules`, `vuos-umvu`, `libvumod0`) | 0.9.4-1+b1 |
| VUOS source package | 0.9.4-1 |
| `vuos-mod-vufusefatfs` | 0.4+dfsg-1 |
| `libpurelibc1`, `libpurelibc-dev` | 1.0.10-1+b1 |

Debian Sid is a rolling distribution. Package versions and the need for this
workaround may change; verify against the installed versions before applying it.

## Symptoms and diagnosis

The FAT and EXT2 read-only tests initially failed, although the other 22 tests
passed. A manual FAT mount, using a valid formatted image inside `umvu`, reported:

```text
Fuse module vs vufuse support version mismatch
vumount: Bad address
```

The EXT2 mount initially failed because `vufuse2fs.so` was not installed. After
building and installing it, the EXT2 mount showed the **same version mismatch**.

The installed Debian `vufuse.so` contained a comparison against `0x150` (336
bytes). A small C program compiled against the installed FUSE headers reported
`sizeof(struct fuse_operations) == 344` bytes, for both `FUSE_USE_VERSION=35`
and `314`. After rebuilding VUOS 0.9.4 on the current system, its `vufuse.so`
contained a comparison against `0x158` (344 bytes).

These observations, together with the successful retests, strongly indicate a
binary interface mismatch between the installed VUFUSE module and the FUSE
operations structures used by the filesystem modules. Changing only
`FUSE_USE_VERSION` from `35` to `314` does **not** solve the size mismatch:
with these headers both sizes were 344 bytes.

## Reproducing the environment workaround

> **Caution:** These commands replace a file managed by the Debian
> `vuos-modules` package. Use a disposable VM or a dedicated test system.
> Keep the original module backup. Future package upgrades may overwrite the
> replacement. This is a locally validated workaround, not an upstream fix.

### 1. Install build dependencies

Install the runtime/test tools and the development dependencies needed for the
workaround (some may already be installed):

```bash
sudo apt update
sudo apt install python3 python3-pytest python3-pexpect \
    vuos vuos-umvu vuos-cmds vuos-modules \
    vuos-mod-vufusefatfs fusefat fuse2fs \
    dosfstools e2fsprogs libpurelibc1 libpurelibc-dev \
    git cmake build-essential pkg-config \
    libfuse3-dev libext2fs-dev uuid-dev libblkid-dev comerr-dev
```

Enable `deb-src` for Debian Sid if it is not already enabled. One option is:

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

Do not create a duplicate `deb-src` entry if an equivalent one is already active.

### 2. Rebuild the VUFUSE module from the Debian source package

Use the source package corresponding to the installed VUOS binary package. The
following commands reproduced the fix for VUOS source **0.9.4-1**:

```bash
cd ~
sudo apt build-dep vuos
apt source vuos
cmake -S ~/vuos-0.9.4 -B ~/vuos-0.9.4/build
cmake --build ~/vuos-0.9.4/build --target vufuse -j2
```

Before replacing anything, inspect the rebuilt module on this **amd64** system:

```bash
objdump -d -M intel ~/vuos-0.9.4/build/vufuse/vufuse.so \
    | grep -E 'cmp.*0x1(50|58)'
```

The observed new comparison was `cmp r12,0x158` (344 bytes); the original Debian
binary used `cmp r12,0x150` (336 bytes). This is an architecture/compiler-
dependent diagnostic, not a general validation script.

Back up the original module and install the newly compiled one:

```bash
sudo cp -an /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so.backup
sudo install -m 755 ~/vuos-0.9.4/build/vufuse/vufuse.so \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so
```

The `cp -an` command avoids overwriting an existing backup. Make sure that the
backup was created from the original Debian file before replacing the module.

### 3. Build and install the VUFUSE EXT2 module

The ordinary `fuse2fs` program does **not** supply `vufuse2fs.so`. This module
was not present on the test machine and was built separately:

```bash
cd ~
git clone https://github.com/virtualsquare/vufuse2fs.git
cmake -S ~/vufuse2fs -B ~/vufuse2fs/build
cmake --build ~/vufuse2fs/build -j2
sudo install -m 755 ~/vufuse2fs/build/vufuse2fs.so \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse2fs.so
```

For **strict reproducibility**, record and pin the upstream commit used for the
module before repeating this installation:

```bash
git -C ~/vufuse2fs rev-parse HEAD
```

The exact upstream commit used on 2026-11-29 was not captured in the original
troubleshooting session, so it must not be presented as a pinned revision.
The manually installed `vufuse2fs.so` is not tracked by `dpkg`.

### 4. Validate on a fresh VUOS shell

A *new* `umvu` session is necessary to load the replaced `vufuse.so`. For
example, prepare an EXT2 image **outside** the virtual shell:

```bash
WORKDIR=$(mktemp -d /tmp/vufuse-ext2-XXXXXX)
truncate -s 10M "$WORKDIR/disk_image.img"
/usr/sbin/mkfs.ext2 -F -q "$WORKDIR/disk_image.img"
mkdir "$WORKDIR/mount_point"
echo "$WORKDIR"
```

Use the printed absolute path in the new shell:

```bash
umvu bash --noprofile --norc
vu_insmod vufuse
vumount -t vufuse2fs -o ro /tmp/vufuse-ext2-XXXXXX/disk_image.img \
    /tmp/vufuse-ext2-XXXXXX/mount_point
# Replace XXXXXX with the actual directory name printed above.
# Verify the command result immediately, before executing another command:
echo "$?"
ls -la /tmp/vufuse-ext2-XXXXXX/mount_point
exit
```

Successful behavior: the mount command returns `0` and the virtual mount point
shows `lost+found`. The FAT read-only test also passed with the rebuilt central
`vufuse.so`; no FAT-module rebuild was required in this session.

Finally run the full suite from the project root:

```bash
cd ~/virtualsquare-testing
python3 -m pytest tests/ -v
```

Expected result on the validated environment: **24 passed**.

## Rollback

Exit all `umvu` sessions first. Restore the original VUFUSE module from its
backup if it was created as described above:

```bash
sudo cp -a /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so.backup \
    /usr/lib/x86_64-linux-gnu/vu/modules/vufuse.so
```

If the EXT2 module was manually installed by these steps and no packaged copy
exists, remove that *specific* manually added file if necessary:

```bash
sudo rm /usr/lib/x86_64-linux-gnu/vu/modules/vufuse2fs.so
```

Do not remove the file if it has since become managed by a Debian package.
Check with `dpkg -S /usr/lib/x86_64-linux-gnu/vu/modules/vufuse2fs.so` first.

## Project implications

- Keep the original Python tests unchanged: they correctly detected the broken
  virtual mount behavior.
- Treat the 24 passing tests as results from the **documented, locally rebuilt**
  environment, not evidence that an unmodified Sid installation will pass.
- Prefer an upstream or Debian-packaged compatibility fix for long-term use.
- Record package versions and the `vufuse2fs` source commit when reproducing or
  reporting this result elsewhere.

### References

- [VirtualSquare VUOS source](https://github.com/virtualsquare/vuos)
- [VirtualSquare VUFUSE EXT2 source](https://github.com/virtualsquare/vufuse2fs)
- [Debian Sid `vuos-modules` package](https://packages.debian.org/sid/vuos-modules)
- [Debian APT source repository configuration](https://wiki.debian.org/SourcesList)
