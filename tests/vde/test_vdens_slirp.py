from helpers.commands import exit_code


def test_vdens_slirp_dhcp(spawn_process):

    # Linux: vdens -R 10.0.2.3 slirp:// bash --noprofile --norc
    shell = spawn_process(
        "vdens",
        ["-R", "10.0.2.3", "slirp://",
         "bash", "--noprofile", "--norc"],
        timeout=20
    )
    shell.expect(r"[$#] ")

    # Linux: ip link set vde0 up
    assert exit_code(shell, "ip link set vde0 up") == 0

    # Linux: /usr/sbin/udhcpc -i vde0 -n -q
    assert exit_code(shell, "/usr/sbin/udhcpc -i vde0 -n -q") == 0

    # Linux: ip -4 addr show dev vde0
    assert exit_code(
        shell,
        "ip -4 addr show dev vde0 | grep -q 'inet '"
    ) == 0

    # Linux: host www.google.com
    assert exit_code(shell, "host www.google.com") == 0

    # Linux: host -T www.google.com
    assert exit_code(shell, "host -T www.google.com") == 0
