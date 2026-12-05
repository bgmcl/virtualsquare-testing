from helpers.commands import exit_code


# File existence
def test_vufs_file_visibility(virtual_shell):

    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Linux: vumount -t vufs / /unreal
    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    # Linux: test -f /unreal/etc/passwd
    assert exit_code(
        virtual_shell, "test -f /unreal/etc/passwd"
    ) == 0


# Nested vufs mount
def test_vufs_nested_mount(virtual_shell):

    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Linux: vumount -t vufs / /unreal
    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    # Linux: vumount -t vufs / /unreal
    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    # Linux: test -f /unreal/etc/passwd
    assert exit_code(
        virtual_shell,
        "test -f /unreal/etc/passwd"
    ) == 0

    # Linux: test -f /unreal/unreal/etc/passwd
    assert exit_code(
        virtual_shell,
        "test -f /unreal/unreal/etc/passwd"
    ) == 0

    # Linux: test ! -e /unreal/unreal/unreal/etc/passwd
    assert exit_code(
        virtual_shell,
        "test ! -e /unreal/unreal/unreal/etc/passwd"
    ) == 0


# File content comparison
def test_vufs_matching_content(virtual_shell):

    # Linux: vu_insmod vufs
    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    # Linux: vumount -t vufs / /unreal
    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    # Linux: cmp -s /etc/passwd /unreal/etc/passwd
    assert exit_code(
        virtual_shell,
        "cmp -s /etc/passwd /unreal/etc/passwd"
    ) == 0
