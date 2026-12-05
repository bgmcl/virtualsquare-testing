
from helpers.commands import exit_code
from helpers.files import create_directories


def test_fuse_ext2_basic(virtual_shell, tmp_path):

    # Prepare the disk image and mount directory
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # Create a 10 MB virtual disk image
    # Linux: truncate -s 10M <disk_image>
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    # Format the EXT2 disk image
    # Linux: /usr/sbin/mkfs.ext2 -F <disk_image>
    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.ext2 -F {disk_image}"
    ) == 0

    # Load the FUSE module
    # Linux: vu_insmod fuse
    assert exit_code(
        virtual_shell, "vu_insmod fuse"
    ) == 0

    # Mount the filesystem
    # Linux: fuse2fs -s -o fakeroot <disk_image> <mount_point>
    assert exit_code(
        virtual_shell,
        f"fuse2fs -s -o fakeroot {disk_image} {mount_point}"
    ) == 0

    try:
        # Write a file in the virtual filesystem
        # Linux: echo hello > <mount_point>/hello.txt
        assert exit_code(
            virtual_shell,
            f"echo hello > {mount_point}/hello.txt"
        ) == 0

        # Verify the file content
        # Linux: grep -Fxq hello <mount_point>/hello.txt
        assert exit_code(
            virtual_shell,
            f"grep -Fxq hello {mount_point}/hello.txt"
        ) == 0

    finally:
        # Unmount even if an assertion fails
        # Linux: vuumount <mount_point>
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0

def test_fuse_ext2_copy_file(virtual_shell, tmp_path):

    # Prepare the disk image, file, and mount point
    disk_image = tmp_path / "disk_image.img"
    original_file = tmp_path / "original.bin"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # Create and format the EXT2 disk image
    # Linux: truncate -s 10M <disk_image>
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    # Linux: /usr/sbin/mkfs.ext2 -F <disk_image>
    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.ext2 -F {disk_image}"
    ) == 0

    # Load FUSE and mount the disk image
    # Linux: vu_insmod fuse
    assert exit_code(
        virtual_shell, "vu_insmod fuse"
    ) == 0

    # Linux: fuse2fs -s -o fakeroot <disk_image> <mount_point>
    assert exit_code(
        virtual_shell,
        f"fuse2fs -s -o fakeroot {disk_image} {mount_point}"
    ) == 0

    try:
        # Create an approximately 2 MB file
        # Linux: dd if=/dev/urandom of=<original_file> bs=1024 count=2000 status=none
        assert exit_code(
            virtual_shell,
            f"dd if=/dev/urandom of={original_file} "
            "bs=1024 count=2000 status=none"
        ) == 0

        # Copy the file to the EXT2 filesystem
        # Linux: cp <original_file> <mount_point>/copy.bin
        assert exit_code(
            virtual_shell,
            f"cp {original_file} {mount_point}/copy.bin"
        ) == 0

        # Verify that both files are identical
        # Linux: cmp -s <original_file> <mount_point>/copy.bin
        assert exit_code(
            virtual_shell,
            f"cmp -s {original_file} {mount_point}/copy.bin"
        ) == 0

    finally:
        # Unmount the filesystem
        # Linux: vuumount <mount_point>
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0

def test_vufuse_ext2_read_only(virtual_shell, tmp_path):

    # Prepare the disk image and mount point
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # Create and format the EXT2 disk image
    # Linux: truncate -s 10M <disk_image>
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    # Linux: /usr/sbin/mkfs.ext2 -F -q <disk_image>
    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.ext2 -F -q {disk_image}"
    ) == 0

    # Load the vufuse module
    # Linux: vu_insmod vufuse
    assert exit_code(
        virtual_shell, "vu_insmod vufuse"
    ) == 0

    # Mount EXT2 read-only
    # Linux: vumount -t vufuse2fs -o ro <disk_image> <mount_point>
    assert exit_code(
        virtual_shell,
        f"vumount -t vufuse2fs -o ro {disk_image} {mount_point}"
    ) == 0

    try:
        # Verify that the disk image is accessible
        # Linux: test -d <mount_point>/lost+found
        assert exit_code(
            virtual_shell,
            f"test -d {mount_point}/lost+found"
        ) == 0

        # File creation must fail
        # Linux: touch <mount_point>/test.txt
        assert exit_code(
            virtual_shell,
            f"touch {mount_point}/test.txt"
        ) != 0

        # The file must not have been created
        # Linux: test ! -e <mount_point>/test.txt
        assert exit_code(
            virtual_shell,
            f"test ! -e {mount_point}/test.txt"
        ) == 0

    finally:
        # Unmount the filesystem
        # Linux: vuumount <mount_point>
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0
