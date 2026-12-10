# Shared setup of the T1 cases: a copy of the framework source (the installer writes the `history`
# file into its own folder — a test may not write into the real repo), and an empty
# target project.

setup() {
  REPO="$(cd "${BATS_TEST_DIRNAME}/../.." && pwd)"
  SRC="${BATS_TEST_TMPDIR}/src"
  PROJ="${BATS_TEST_TMPDIR}/proj"
  mkdir -p "${SRC}" "${PROJ}"
  tar -C "${REPO}" --exclude='__pycache__' -cf - prompts docs install.sh install.ps1 install-plugin.sh install-plugin.ps1 VERSION .gitattributes | tar -C "${SRC}" -xf -
  INSTALL_LOG="${BATS_TEST_TMPDIR}/install-output.log"
  INSTALL="$(guarded_installer install.sh)"
  # `install-plugin.sh` (`tests/bats/install-plugin.bats`) the same way, with the same guard.
  PLUGIN="$(guarded_installer install-plugin.sh)"
  export NO_COLOR=1
  # The list of installations on the machine (`history`) is off by default: only the cases measuring the list turn it on
  # (`ALESPEC_NO_HISTORY=` before the call) — into the file of the source copy.
  export ALESPEC_NO_HISTORY=1
}

# An installer (`install.sh`, `install-plugin.sh`) from the source copy, wrapped with the guard; prints
# the path of the wrapper.
# The bash 3.2 run (`tests/Containerfile.bash32`): `bats` itself runs with the image's bash 5
# (bash 3.2 does not handle non-ASCII test names), but the installer is run by the
# given shell — 3.2, the same as the stock macOS bash.
# The guard: the full output (stdout and stderr) of every installer run also goes into the log,
# `teardown` looks for Hungarian accented letters in it — the installer's interface is English. The
# wrapper only uses bash builtins (T1-062 runs it with a narrow `PATH`), the
# interpreter path is absolute; it passes the exit code and the input through unchanged.
guarded_installer() {
  local script="$1" inner="${SRC}/$1" base="${1%.sh}" bash_abs
  if [[ -n "${ALESPEC_TEST_BASH:-}" ]]; then
    inner="${BATS_TEST_TMPDIR}/${base}-under-test.sh"
    printf '#!/bin/sh\nexec "%s" "%s" "$@"\n' "${ALESPEC_TEST_BASH}" "${SRC}/${script}" > "${inner}"
    chmod +x "${inner}"
  fi
  bash_abs="$(command -v bash)"
  local out="${BATS_TEST_TMPDIR}/${base}-guarded.sh"
  printf '#!%s\n"%s" "$@" 2>&1 | { while IFS= read -r l || [[ -n "$l" ]]; do printf '"'"'%%s\\n'"'"' "$l"; printf '"'"'%%s\\n'"'"' "$l" >> "%s"; done; }\nexit "${PIPESTATUS[0]}"\n' \
    "${bash_abs}" "${inner}" "${INSTALL_LOG}" > "${out}"
  chmod +x "${out}"
  printf '%s' "${out}"
}

# The output of an installer not run through `$INSTALL` (e.g. one from a source unpacked from `git archive`)
# into the guard's log.
guard_output() {
  printf '%s\n' "$1" >> "${INSTALL_LOG}"
}

# The guard: the installer output may not contain a Hungarian accented letter (without the colour codes).
teardown() {
  [[ -f "${INSTALL_LOG}" ]] || return 0
  python3 - "${INSTALL_LOG}" <<'PY'
import re, sys
lines = (re.sub(r"\x1b\[[0-9;]*m", "", l).rstrip("\n")
         for l in open(sys.argv[1], encoding="utf-8", errors="replace"))
hits = [(n, l) for n, l in enumerate(lines, 1) if re.search("[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]", l)]
for n, l in hits[:5]:
    print(f"Hungarian text in the installer output (line {n}): {l}", file=sys.stderr)
sys.exit(1 if hits else 0)
PY
}

# Whether the output contains the text (without the colour codes).
assert_output_has() {
  local plain
  plain="$(printf '%s' "$output" | sed 's/\x1b\[[0-9;]*m//g')"
  if [[ "$plain" != *"$1"* ]]; then
    echo "missing from the output: $1" >&2
    echo "--- output:" >&2
    echo "$plain" | tail -40 >&2
    return 1
  fi
}

assert_status() {
  if [[ "$status" -ne "$1" ]]; then
    echo "exit code: $status (expected: $1)" >&2
    printf '%s\n' "$output" | sed 's/\x1b\[[0-9;]*m//g' | tail -40 >&2
    return 1
  fi
}

# A non-interactive install (the target project after the switches).
install_ok() {
  run "$INSTALL" "$@" --path "$PROJ"
  assert_status 0
}
