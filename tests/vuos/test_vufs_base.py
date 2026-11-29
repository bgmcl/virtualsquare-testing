from helpers.commands import exit_code


# TEST 1 - FILE EXISTENCE
def test_vufs_file_visibility(virtual_shell):

    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    assert exit_code(
        virtual_shell, "test -f /unreal/etc/passwd"
    ) == 0


# TEST 2 - NESTED VUFS MOUNT
def test_vufs_nested_mount(virtual_shell):

    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    assert exit_code(
        virtual_shell,
        "test -f /unreal/etc/passwd"
    ) == 0

    assert exit_code(
        virtual_shell,
        "test -f /unreal/unreal/etc/passwd"
    ) == 0

    assert exit_code(
        virtual_shell,
        "test ! -e /unreal/unreal/unreal/etc/passwd"
    ) == 0


# TEST 3 - FILE CONTENT COMPARISON
def test_vufs_matching_content(virtual_shell):

    assert exit_code(
        virtual_shell, "vu_insmod vufs"
    ) == 0

    assert exit_code(
        virtual_shell, "vumount -t vufs / /unreal"
    ) == 0

    assert exit_code(
        virtual_shell,
        "cmp -s /etc/passwd /unreal/etc/passwd"
    ) == 0
