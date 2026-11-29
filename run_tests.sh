#!/usr/bin/env bash
# Run VirtualSquare tests with the Debian-packaged Python interpreter.
set -euo pipefail
cd "$(dirname "$0")"

printf '%s\n' '==================================' ' VirtualSquare - Automated Tests' '=================================='
if [ "$#" -eq 0 ]; then
    set -- tests/
fi
exec /usr/bin/python3 -m pytest -v "$@"
