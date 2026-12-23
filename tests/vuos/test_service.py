"""Test the lifecycle of VUOS modules."""

from helpers.commands import exit_code, run_command


def test_service_lifecycle(virtual_shell):
    """Verify module loading, removal and reloading."""

    # Linux: vu_lsmod
    status, output = run_command(virtual_shell, "vu_lsmod")
    assert status == 0
    assert "vudev:" not in output

    # Linux: vu_insmod vudev
    assert exit_code(virtual_shell, "vu_insmod vudev") == 0

    # Verify that the module is loaded.
    status, output = run_command(virtual_shell, "vu_lsmod")
    assert status == 0
    assert "vudev:" in output

    # Linux: vu_rmmod vudev
    assert exit_code(virtual_shell, "vu_rmmod vudev") == 0

    # Verify that the module has been removed.
    status, output = run_command(virtual_shell, "vu_lsmod")
    assert status == 0
    assert "vudev:" not in output

    # Reload the module.
    # Linux: vu_insmod vudev
    assert exit_code(virtual_shell, "vu_insmod vudev") == 0

    # Verify that the module is available again.
    status, output = run_command(virtual_shell, "vu_lsmod")
    assert status == 0
    assert "vudev:" in output

    # Linux: vu_rmmod vudev
    assert exit_code(virtual_shell, "vu_rmmod vudev") == 0