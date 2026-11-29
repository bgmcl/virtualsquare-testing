import pytest
from helpers.commands import exit_code
from helpers.files import create_directories


@pytest.mark.parametrize("options", ["-s -o rw+", "-o rw+"])
def test_fuse_fat_basic(virtual_shell, tmp_path, options):

    # 1. Prepare the disk image and mount point
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")

    # 2. Create a 10 MB virtual disk image
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    # 3. Format the FAT disk image
    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.vfat {disk_image}"
    ) == 0

    # 4. Load the FUSE module
    assert exit_code(
        virtual_shell, "vu_insmod fuse"
    ) == 0

    # 5. Mount the disk image
    assert exit_code(
        virtual_shell,
        f"fusefatfs {options} {disk_image} {mount_point}"
    ) == 0

    try:
        # 6. Write a file
        assert exit_code(
            virtual_shell,
            f"echo hello > {mount_point}/hello.txt"
        ) == 0

        # 7. Verify the content
        assert exit_code(
            virtual_shell,
            f"grep -Fxq hello {mount_point}/hello.txt"
        ) == 0

    finally:
        # 8. Unmount the filesystem
        assert exit_code(
            virtual_shell,
            f"vuumount {mount_point}"
        ) == 0

def test_vufuse_fat_read_only(virtual_shell, tmp_path):

    # 1. Prepare the disk image and mount point
    disk_image = tmp_path / "disk_image.img"
    mount_point = tmp_path / "mount_point"

    create_directories(tmp_path, "mount_point")
    host_marker = mount_point / "host_marker"
    host_marker.write_text("original directory")

    # 2. Create and format the FAT disk image
    assert exit_code(
        virtual_shell,
        f"truncate -s 10M {disk_image}"
    ) == 0

    assert exit_code(
        virtual_shell,
        f"/usr/sbin/mkfs.vfat {disk_image}"
    ) == 0

    # 3. Load the vufuse module
    assert exit_code(
        virtual_shell, "vu_insmod vufuse"
    ) == 0

    # 4. Mount the disk image read-only
    assert exit_code(
        virtual_shell,
        f"vumount -t vufusefatfs -o ro {disk_image} {mount_point}"
    ) == 0

    try:
        # 5. The filesystem must be readable
        assert exit_code(
            virtual_shell,
            f"test ! -e {host_marker}"
        ) == 0, "VUFUSE FAT mount is not active"


        assert exit_code(
            virtual_shell,
            f"ls {mount_point}"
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
