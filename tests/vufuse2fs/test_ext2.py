
from helpers.commands import exit_code
from helpers.files import create_directories


def test_fuse_ext2_basic(virtual_shell, tmp_path):

    # 1. Prepare the disk image and mount directory
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # 2. Create a 10 MB virtual disk image
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    # 3. Format the EXT2 disk image
    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.ext2 -F {disk_image}"
    ) == 0

    # 4. Load the FUSE module
    assert exit_code(
        virtual_shell, "vu_insmod fuse"
    ) == 0

    # 5. Mount the filesystem
    assert exit_code(
        virtual_shell,
        f"fuse2fs -s -o fakeroot {disk_image} {mount_point}"
    ) == 0

    try:
        # 6. Write a file in the virtual filesystem
        assert exit_code(
            virtual_shell,
            f"echo hello > {mount_point}/hello.txt"
        ) == 0

        # 7. Verify the file content
        assert exit_code(
            virtual_shell,
            f"grep -Fxq hello {mount_point}/hello.txt"
        ) == 0

    finally:
        # 8. Unmount even if an assertion fails
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0

def test_fuse_ext2_copy_file(virtual_shell, tmp_path):

    # 1. Prepare the disk image, file, and mount point
    disk_image = tmp_path / "disk_image.img"
    original_file = tmp_path / "original.bin"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # 2. Create and format the EXT2 disk image
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.ext2 -F {disk_image}"
    ) == 0

    # 3. Load FUSE and mount the disk image
    assert exit_code(
        virtual_shell, "vu_insmod fuse"
    ) == 0

    assert exit_code(
        virtual_shell,
        f"fuse2fs -s -o fakeroot {disk_image} {mount_point}"
    ) == 0

    try:
        # 4. Create an approximately 2 MB file
        assert exit_code(
            virtual_shell,
            f"dd if=/dev/urandom of={original_file} "
            "bs=1024 count=2000 status=none"
        ) == 0

        # 5. Copy the file to the EXT2 filesystem
        assert exit_code(
            virtual_shell,
            f"cp {original_file} {mount_point}/copy.bin"
        ) == 0

        # 6. Verify that both files are identical
        assert exit_code(
            virtual_shell,
            f"cmp -s {original_file} {mount_point}/copy.bin"
        ) == 0

    finally:
        # 7. Unmount the filesystem
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0

def test_vufuse_ext2_read_only(virtual_shell, tmp_path):

    # 1. Prepare the disk image and mount point
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # 2. Create and format the EXT2 disk image
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.ext2 -F -q {disk_image}"
    ) == 0

    # 3. Load the vufuse module
    assert exit_code(
        virtual_shell, "vu_insmod vufuse"
    ) == 0

    # 4. Mount EXT2 read-only
    assert exit_code(
        virtual_shell,
        f"vumount -t vufuse2fs -o ro {disk_image} {mount_point}"
    ) == 0

    try:
        # 5. Verify that the disk image is accessible
        assert exit_code(
            virtual_shell,
            f"test -d {mount_point}/lost+found"
        ) == 0

        # 6. File creation must fail
        assert exit_code(
            virtual_shell,
            f"touch {mount_point}/test.txt"
        ) != 0

        # 7. The file must not have been created
        assert exit_code(
            virtual_shell,
            f"test ! -e {mount_point}/test.txt"
        ) == 0

    finally:
        # 8. Unmount the filesystem
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0
