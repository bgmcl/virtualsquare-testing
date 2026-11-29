"""Small filesystem helpers used by the integration tests."""


def create_directories(base_directory, *names):
    """Create the specified immediate subdirectories under base_directory."""
    for name in names:
        (base_directory / name).mkdir()
