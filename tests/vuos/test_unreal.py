"""Check nested UNREAL path virtualization (depends on working purelibc nesting)."""

from helpers.commands import exit_code


def test_unreal_two_levels(virtual_shell):

    # 1. Load the UNREAL module
    assert exit_code(
        virtual_shell, "vu_insmod unreal"
    ) == 0

    # 2. Verify the first virtualized level
    assert exit_code(
        virtual_shell,
        "test -f /unreal/etc/passwd"
    ) == 0

    # 3. Verify the second virtualized level
    assert exit_code(
        virtual_shell,
        "test -f /unreal/unreal/etc/passwd"
    ) == 0

    # 4. The third level must not exist
    assert exit_code(
        virtual_shell,
        "test ! -e /unreal/unreal/unreal/etc/passwd"
    ) == 0
