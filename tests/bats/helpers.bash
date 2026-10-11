# A T1 esetek közös előkészítése: a keret forrásának másolata (a telepítő a saját
# mappájába írja a `history` fájlt — a valódi repóba nem írhat teszt), és egy üres
# célprojekt.

setup() {
  REPO="$(cd "${BATS_TEST_DIRNAME}/../.." && pwd)"
  SRC="${BATS_TEST_TMPDIR}/src"
  PROJ="${BATS_TEST_TMPDIR}/proj"
  mkdir -p "${SRC}" "${PROJ}"
  tar -C "${REPO}" --exclude='__pycache__' -cf - prompts docs install.sh install.ps1 | tar -C "${SRC}" -xf -
  INSTALL="${SRC}/install.sh"
  export NO_COLOR=1
}

# A kimenet tartalmazza-e a szöveget (a színkódok nélkül).
assert_output_has() {
  local plain
  plain="$(printf '%s' "$output" | sed 's/\x1b\[[0-9;]*m//g')"
  if [[ "$plain" != *"$1"* ]]; then
    echo "a kimenetből hiányzik: $1" >&2
    echo "--- kimenet:" >&2
    echo "$plain" | tail -40 >&2
    return 1
  fi
}

assert_status() {
  if [[ "$status" -ne "$1" ]]; then
    echo "kilépési kód: $status (várt: $1)" >&2
    printf '%s\n' "$output" | sed 's/\x1b\[[0-9;]*m//g' | tail -40 >&2
    return 1
  fi
}

# Egy nem interaktív telepítés (a kapcsolók után a célprojekt).
install_ok() {
  run "$INSTALL" "$@" --path "$PROJ"
  assert_status 0
}
