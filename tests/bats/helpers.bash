# A T1 esetek közös előkészítése: a keret forrásának másolata (a telepítő a saját
# mappájába írja a `history` fájlt — a valódi repóba nem írhat teszt), és egy üres
# célprojekt.

setup() {
  REPO="$(cd "${BATS_TEST_DIRNAME}/../.." && pwd)"
  SRC="${BATS_TEST_TMPDIR}/src"
  PROJ="${BATS_TEST_TMPDIR}/proj"
  mkdir -p "${SRC}" "${PROJ}"
  tar -C "${REPO}" --exclude='__pycache__' -cf - prompts docs install.sh install.ps1 install-plugin.sh install-plugin.ps1 VERSION .gitattributes | tar -C "${SRC}" -xf -
  INSTALL_LOG="${BATS_TEST_TMPDIR}/install-output.log"
  INSTALL="$(guarded_installer install.sh)"
  # Az `install-plugin.sh` (`tests/bats/install-plugin.bats`) ugyanígy, ugyanazzal az őrrel.
  PLUGIN="$(guarded_installer install-plugin.sh)"
  export NO_COLOR=1
  # A gépen lévő telepítések listája (`history`) alapból ki: csak a listát mérő esetek kapcsolják be
  # (`ALESPEC_NO_HISTORY=` a hívás előtt) — a forrásmásolat fájljába.
  export ALESPEC_NO_HISTORY=1
}

# Egy telepítő (`install.sh`, `install-plugin.sh`) a forrásmásolatból, az őrrel csomagolva; a
# csomagoló útját írja ki.
# A bash 3.2-es futás (`tests/Containerfile.bash32`): a `bats` maga a kép bash 5-ével
# fut (a bash 3.2 a nem ASCII tesztneveket nem kezeli), a telepítőt viszont a
# megadott shell futtatja — a macOS gyári bash-ével azonos 3.2.
# Az őr: a telepítő minden futásának teljes kimenete (stdout és stderr) a naplóba is
# kerül, a `teardown` magyar ékezetes betűt keres benne — a telepítő felülete angol. A
# csomagoló csak bash-beépítettet használ (a T1-062 szűk `PATH`-szal futtatja), az
# értelmező útja abszolút; a kilépő kódot és a bemenetet változatlanul továbbadja.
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

# Egy nem az `$INSTALL`-on futó telepítő kimenete (pl. egy `git archive`-ból bontott
# forrásé) az őr naplójába.
guard_output() {
  printf '%s\n' "$1" >> "${INSTALL_LOG}"
}

# Az őr: a telepítő kimenetében nem állhat magyar ékezetes betű (a színkódok nélkül).
teardown() {
  [[ -f "${INSTALL_LOG}" ]] || return 0
  python3 - "${INSTALL_LOG}" <<'PY'
import re, sys
lines = (re.sub(r"\x1b\[[0-9;]*m", "", l).rstrip("\n")
         for l in open(sys.argv[1], encoding="utf-8", errors="replace"))
hits = [(n, l) for n, l in enumerate(lines, 1) if re.search("[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]", l)]
for n, l in hits[:5]:
    print(f"magyar szöveg a telepítő kimenetében ({n}. sor): {l}", file=sys.stderr)
sys.exit(1 if hits else 0)
PY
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
