import pytest
from helpers.commands import exit_code
from helpers.files import create_directories


@pytest.mark.parametrize("options", ["-s -o rw+", "-o rw+"])
def test_fuse_fat_basic(virtual_shell, tmp_path, options):

    # Prepare the disk image and mount point
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # Create a 10 MB virtual disk image
    # Linux: truncate -s 10M <disk_image>
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    # Format the FAT disk image
    # Linux: /usr/sbin/mkfs.vfat <disk_image>
    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.vfat {disk_image}"
    ) == 0

    # Load the FUSE module
    # Linux: vu_insmod fuse
    assert exit_code(
        virtual_shell, "vu_insmod fuse"
    ) == 0

    # Mount the disk image
    # Linux: fusefatfs <options> <disk_image> <mount_point>
    assert exit_code(
        virtual_shell,
        f"fusefatfs {options} {disk_image} {mount_point}"
    ) == 0

    try:
        # Write a file
        # Linux: echo hello > <mount_point>/hello.txt
        assert exit_code(
            virtual_shell,
            f"echo hello > {mount_point}/hello.txt"
        ) == 0

        # Verify the content
        # Linux: grep -Fxq hello <mount_point>/hello.txt
        assert exit_code(
            virtual_shell,
            f"grep -Fxq hello {mount_point}/hello.txt"
        ) == 0

    finally:
        # Unmount the filesystem
        # Linux: vuumount <mount_point>
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0

def test_vufuse_fat_read_only(virtual_shell, tmp_path):

    # Prepare the disk image and mount point
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")
    host_marker = mount_point / "host_marker"
    host_marker.write_text("original directory")

    # Create and format the FAT disk image
    # Linux: truncate -s 10M <disk_image>
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    # Linux: /usr/sbin/mkfs.vfat <disk_image>
    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.vfat {disk_image}"
    ) == 0

    # Load the vufuse module
    # Linux: vu_insmod vufuse
    assert exit_code(
        virtual_shell, "vu_insmod vufuse"
    ) == 0

    # Mount the disk image read-only
    # Linux: vumount -t vufusefatfs -o ro <disk_image> <mount_point>
    assert exit_code(
        virtual_shell,
        f"vumount -t vufusefatfs -o ro {disk_image} {mount_point}"
    ) == 0

    try:
        # The filesystem must be readable
        # Linux: test ! -e <host_marker>
        assert exit_code(
            virtual_shell,
            f"test ! -e {host_marker}"
        ) == 0, "VUFUSE FAT mount is not active"


        # Linux: ls <mount_point>
        assert exit_code(
            virtual_shell,
            f"ls {mount_point}"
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
