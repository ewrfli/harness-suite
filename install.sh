#!/usr/bin/env bash
set -euo pipefail
probe='import sys; sys.exit(not ((3, 6) <= sys.version_info < (4,)))'
for runner in python3 python py python3.{15..6}; do
  command -v "$runner" >/dev/null 2>&1 || continue
  command_line=("$runner")
  if [[ $runner == py ]]; then command_line+=(-3); fi
  if "${command_line[@]}" -I -B -c "$probe" >/dev/null 2>&1; then
    export HARNESS_PYTHON="${command_line[*]}"
    exec "${command_line[@]}" -B "$(dirname "$0")/install.py" "$@"
  fi
done
echo 'Python 3.6+ required. Install Python 3 from https://www.python.org/downloads/ and add it to PATH. Reopen the terminal and retry.' >&2
exit 2
