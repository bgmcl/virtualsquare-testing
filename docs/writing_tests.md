
# Writing VirtualSquare Tests

This guide explains how to add integration tests to the
VirtualSquare testing suite.

## 1. Start from a real example

Choose a feature from the official VirtualSquare tutorials:

https://wiki.virtualsquare.org/

First, identify:
- The original Linux commands.
- The expected behavior.
- What must be checked to determine whether the test passes.

A test should verify actual behavior, not just that a
program starts.

## 2. Create the test file

Place the file in the corresponding component directory:

- tests/vuos/     VUOS, VUFS and UNREAL
- tests/fusefatfs/ FAT filesystem
- tests/vufuse2fs/ EXT2 filesystem
- tests/ioth/     IoTh C examples and pytest wrappers
- tests/vde/      Virtual Distributed Ethernet

File names must start with `test_`.

Test function names must also start with `test_`.

## 3. Use the existing fixtures

Shared fixtures are defined in `tests/conftest.py`.

### spawn_process

Use `spawn_process` to launch external programs.

Example:

```python
switch = spawn_process("vde_switch", ["-s", "/tmp/switch"])
```

The fixture uses Pexpect, registers each process and
closes the processes after the test.

It can be called several times within the same test.

### virtual_shell

Use `virtual_shell` to execute commands inside UMVU.

Example:

```python
from helpers.commands import exit_code

def test_example(virtual_shell):
    assert exit_code(virtual_shell, "pwd") == 0
```

### tmp_path

Use `tmp_path` for temporary test files and directories.

Each test receives its own temporary directory.

Avoid modifying real system files unless the operation
is safely virtualized.

### run_ioth

The local fixture in `tests/ioth/conftest.py` returns a function. Pass the C source stem, without the extension. GCC builds the executable in tmp_path and links with -lioth. Compilation has a 30-second timeout and execution has a 10-second timeout. The helper checks both exit codes and returns stripped stdout.

```python
def test_ioth_udp(run_ioth):
    # Linux: gcc -Wall -Wextra -o /tmp/ioth_udp tests/ioth/ioth_udp.c -lioth
    # Linux: timeout 10 /tmp/ioth_udp
    assert run_ioth("ioth_udp") == "UDP communication successful"
```

Compare the bytes in C before reporting success. Check cleanup errors. For shell tests, use run_command when both status and output matter. A failing command can otherwise look like a missing module. For mounts, place a marker underneath the mount and verify that it disappears inside VUOS and remains visible on the host.

## 4. Example: testing a VDE switch

The Linux command is:

```bash
vde_switch -s /tmp/switch
```

The equivalent automated test is:

```python
import time

def test_vde_switch(spawn_process, tmp_path):
    directory = tmp_path / "switch"

    # Linux: vde_switch -s /tmp/.../switch
    switch = spawn_process(
        "vde_switch", ["-s", str(directory)]
    )

    time.sleep(1)

    assert switch.isalive()
    assert (directory / "ctl").is_socket()
```

The test checks that:
1. The switch process starts.
2. The switch remains running.
3. Its control socket is created.

For more reliable synchronization, prefer waiting for
a specific condition rather than using a fixed sleep.

## 5. Working with multiple processes

Call `spawn_process` more than once:

```python
switch = spawn_process("vde_switch", [...])
plug1 = spawn_process("vde_plug", [...])
plug2 = spawn_process("vde_plug", [...])
```

All processes belong to the same test and are managed
by the same fixture.

Use Pexpect methods such as `sendline()` and `expect()`
when interacting with terminal-based programs.

## 6. Write meaningful assertions

A good test checks the result of an operation.

Examples:

```python
assert switch.isalive()
assert socket_path.is_socket()
assert exit_code(virtual_shell, "test -f /tmp/file") == 0
```

For networking tests, verify successful communication.
For filesystem tests, check file contents, metadata
or the difference between real and virtual views.

Do not report success only because a command was started.

## 7. Cleanup

Use the shared fixtures whenever possible.

`spawn_process` automatically closes registered processes.

`tmp_path` keeps test files separate from the project.

If a test creates additional resources, such as mounts,
unmount or release them even when an assertion fails.
Use `try/finally` when necessary.

## 8. Running tests

From the repository root:

```bash
make
```

Run the tests of one component:

```bash
make -C tests/vuos
make -C tests/fusefatfs
make -C tests/vufuse2fs
make -C tests/vde
./run_tests.sh tests/ioth
```

Run one test file:

```bash
./run_tests.sh tests/vde/test_switch.py
```

Run one specific test function:

```bash
./run_tests.sh tests/vde/test_switch.py::test_vde_switch
```

## 9. Debugging failures

Pytest reports PASS or FAIL for each test.

When a test fails:
1. Identify the failed assertion.
2. Examine the executed Linux command.
3. Check its output and exit status.
4. Verify that required VirtualSquare modules are installed.
5. Run the failing test individually.

A passing test on one machine does not automatically
guarantee that dependencies are available on another.

## 10. Before committing

Check that:
- The test follows a real VirtualSquare feature.
- Original Linux commands appear in comments.
- Assertions verify meaningful behavior.
- Temporary resources are cleaned up.
- The test passes individually.
- The complete suite passes with `make`.
