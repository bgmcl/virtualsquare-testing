"""Check nested UNREAL path virtualization (depends on working purelibc nesting)."""

from helpers.commands import exit_code


def test_unreal_two_levels(virtual_shell):

    # Load the UNREAL module
    # Linux: vu_insmod unreal
    assert exit_code(
        virtual_shell, "vu_insmod unreal"
    ) == 0

    # Verify the first virtualized level
    # Linux: test -f /unreal/etc/passwd
    assert exit_code(
        virtual_shell,
        "test -f /unreal/etc/passwd"
    ) == 0

    # Verify the second virtualized level
    # Linux: test -f /unreal/unreal/etc/passwd
    assert exit_code(
        virtual_shell,
        "test -f /unreal/unreal/etc/passwd"
    ) == 0

    # The third level must not exist
    # Linux: test ! -e /unreal/unreal/unreal/etc/passwd
    assert exit_code(
        virtual_shell,
        "test ! -e /unreal/unreal/unreal/etc/passwd"
    ) == 0
