#!/usr/bin/env bats
# T1 — the branches of `install-plugin.sh` (L30-D9, D12, D17; E4, E5h, E5g, E12). Above every case
# a `# @case` line says what it covers (`T0/completeness` counts from it for the
# switches and error messages of `install-plugin.sh`): switches= the switches · errors= the
# fixed start of the error message (several separated by `|`). The case ID matches its T1′ (Pester,
# `tests/pester/install-plugin.Tests.ps1`) pair. The installer output is English (the
# guard is in `helpers.bash`).

load helpers

# Install the framework into the target project (a prerequisite of the plugin installer).
framework() {
  local p
  for p in "$@"; do
    install_ok --platform "$p" --prompt-lang en --project-lang en
  done
}

# The number of a factory plugin in the list (the name order of `prompts/plugins/`).
pnum() {
  LC_ALL=C ls "$SRC/prompts/plugins" | grep -nx "$1" | cut -d: -f1
}

# A fake factory plugin into the source copy (`tests/bats/fake_plugin.py`).
fake() {
  python3 "$REPO/tests/bats/fake_plugin.py" "$SRC" "$@"
}

# The version of a factory plugin from the `plugin.json` of the source copy.
pver() {
  sed -n 's/.*"version": "\([0-9.]*\)".*/\1/p' "$SRC/prompts/plugins/$1/plugin.json"
}

reg_plugins() {
  python3 -c 'import json,sys; print(",".join(sorted(json.load(open(sys.argv[1]))["plugins"])))' "$PROJ/$1"
}

# @case T1-201 switches=--help,-h
@test "T1-201 --help / -h: English help (modes, switches, examples, ./alespec plugin setup)" {
  run "$PLUGIN" --help
  assert_status 0
  assert_output_has "Usage:"
  assert_output_has "--list"
  assert_output_has "--uninstall <name>"
  assert_output_has "--path <dir>"
  assert_output_has "interactive"
  assert_output_has "Examples:"
  assert_output_has "./alespec plugin setup <code>"
  assert_output_has "no --from"
  run "$PLUGIN" -h
  assert_status 0
  assert_output_has "Usage:"
}

# @case T1-202 switches=--list,--path
@test "T1-202 --list: every factory plugin, the base three installed, the rest empty" {
  framework claude
  run "$PLUGIN" --list --path "$PROJ"
  assert_status 0
  for d in "$SRC"/prompts/plugins/*/; do
    assert_output_has "$(basename "$d")"
  done
  for p in sonar-local mcp agent; do
    printf '%s\n' "$output" | grep -E "^ +[0-9]+ +$p +[a-z]+ +([0-9.]+) +installed \(\1, up to date\)$"
  done
  printf '%s\n' "$output" | grep -E "^ +[0-9]+ +semgrep +command +[0-9.]+$"
  [[ "$output" != *"[ ]"* ]]
  # it wrote nothing, not even the history
  [ ! -e "$SRC/history" ]
  # the .alespec-plugins/ folder only holds the README of the framework installer
  [ "$(ls -A "$PROJ/.alespec-plugins")" = "README.md" ]
}

# @case T1-203 switches=--list
@test "T1-203 --list: marks per platform; a newer source version is \"available\"" {
  framework claude codex
  run "$PLUGIN" --list --path "$PROJ"
  assert_status 0
  assert_output_has "Installed platforms: claude, codex"
  v=$(pver mcp)
  va=$(pver agent)
  assert_output_has "installed: claude, codex ($v, up to date)"
  sed -i "s/\"version\": \"$v\"/\"version\": \"9.9.9\"/" "$SRC/prompts/plugins/mcp/plugin.json"
  rm -rf "$PROJ/.codex/scripts/plugins/agent"
  run "$PLUGIN" --list --path "$PROJ"
  assert_status 0
  assert_output_has "installed: claude, codex ($v, 9.9.9 available)"
  assert_output_has "installed: claude ($va, up to date); not on: codex"
}

# @case T1-204 switches=--path errors="The target folder does not exist"
@test "T1-204 <name>… --path: onto every platform, code only, in the registry; ./alespec plugin setup at the end" {
  framework claude codex
  run "$PLUGIN" semgrep webhook --path "$PROJ"
  assert_status 0
  assert_output_has "semgrep $(pver semgrep) installed (code only) into: claude, codex"
  assert_output_has "webhook $(pver webhook) installed (code only) into: claude, codex"
  assert_output_has "./alespec plugin setup <code>"
  assert_output_has "No agent restart needed"
  for d in .claude/scripts .codex/scripts; do
    [ -f "$PROJ/$d/plugins/semgrep/run.py" ]
    [ -f "$PROJ/$d/plugins/webhook/plugin.json" ]
  done
  [ "$(reg_plugins .claude/alespec-install.json)" = "agent,mcp,semgrep,sonar-local,webhook" ]
  [ "$(reg_plugins .codex/alespec-install.json)" = "agent,mcp,semgrep,sonar-local,webhook" ]
  grep -q '".claude/scripts/plugins/semgrep/run.py"' "$PROJ/.claude/alespec-install.json"
  # the instance is not created by the installer: the folder only holds the framework README
  [ "$(ls -A "$PROJ/.alespec-plugins")" = "README.md" ]
  run "$PLUGIN" --list --path "$PROJ/nincs"
  assert_status 1
  assert_output_has "The target folder does not exist"
}

# @case T1-205 switches=--uninstall errors="Not installed in"
@test "T1-205 --uninstall: the code is removed, the instances stay and are listed" {
  framework claude codex
  mkdir -p "$PROJ/.alespec-plugins/01-sonar-local" "$PROJ/.alespec-plugins/02-mcp"
  printf '{"plugin": "sonar-local", "enabled": true}\n' > "$PROJ/.alespec-plugins/01-sonar-local/config.json"
  printf '{"plugin": "mcp", "enabled": true}\n' > "$PROJ/.alespec-plugins/02-mcp/config.json"
  run "$PLUGIN" --uninstall sonar-local --path "$PROJ"
  assert_status 0
  assert_output_has "sonar-local removed (code) from: claude, codex"
  assert_output_has "Kept instances of sonar-local (they belong to the project): 01-sonar-local"
  [ ! -e "$PROJ/.claude/scripts/plugins/sonar-local" ]
  [ ! -e "$PROJ/.codex/scripts/plugins/sonar-local" ]
  [ -f "$PROJ/.alespec-plugins/01-sonar-local/config.json" ]
  [ "$(reg_plugins .claude/alespec-install.json)" = "agent,mcp" ]
  run grep -c 'plugins/sonar-local/' "$PROJ/.claude/alespec-install.json"
  [ "$output" = "0" ]
  run "$PLUGIN" --uninstall sonar-local --path "$PROJ"
  assert_status 1
  assert_output_has "Not installed in"
}

# @case T1-206 switches=--from errors="There is no --from"
@test "T1-206 --from: no other source → error, without writing" {
  framework claude
  run "$PLUGIN" --from /tmp/x semgrep --path "$PROJ"
  assert_status 2
  assert_output_has "There is no --from"
  [ ! -e "$PROJ/.claude/scripts/plugins/semgrep" ]
}

# @case T1-207 errors="Unknown plugin|Unknown option:|--path needs a folder.|--uninstall needs a plugin name.|Give either plugin names to install, --uninstall or --list, not several of them."
@test "T1-207 unknown plugin, unknown switch, missing value, mixed mode → error" {
  framework claude
  run "$PLUGIN" nope --path "$PROJ"
  assert_status 1
  assert_output_has "Unknown plugin: nope"
  run "$PLUGIN" --bogus
  assert_status 2
  assert_output_has "Unknown option: --bogus"
  run "$PLUGIN" --list --path
  assert_status 2
  assert_output_has "--path needs a folder."
  run "$PLUGIN" --uninstall
  assert_status 2
  assert_output_has "--uninstall needs a plugin name."
  run "$PLUGIN" semgrep --uninstall mcp --path "$PROJ"
  assert_status 2
  assert_output_has "Give either plugin names to install, --uninstall or --list, not several of them."
  run "$PLUGIN" --list semgrep --path "$PROJ"
  assert_status 2
  assert_output_has "Give either plugin names to install"
}

# @case T1-208 errors="No ale-spec installation in|No target folder: give --path"
@test "T1-208 without an installed framework: run install.sh first; without a target folder: --path" {
  run "$PLUGIN" --list --path "$PROJ"
  assert_status 3
  assert_output_has "No ale-spec installation in"
  assert_output_has "run install.sh first"
  run "$PLUGIN" semgrep --path "$PROJ"
  assert_status 3
  assert_output_has "run install.sh first"
  rm -f "$SRC/history"
  run "$PLUGIN" --list
  assert_status 2
  assert_output_has "No target folder: give --path"
  # interactively too: stops after the folder
  run bash -c "printf '%s\n' '$PROJ' | '$PLUGIN'"
  assert_status 3
  assert_output_has "run install.sh first"
}

# @case T1-209 errors="The plugin"
@test "T1-209 check and self-test: internal import, old contract, bad answer rejected; an environmental FAIL_FATAL installs with a warning" {
  framework claude
  fake fk-import internal-import
  fake fk-old old-contract
  fake fk-bad bad-answer
  fake fk-env env-fatal
  run "$PLUGIN" fk-import --path "$PROJ"
  assert_status 2
  assert_output_has "The plugin fk-import was rejected"
  assert_output_has "internal framework module: \`lang_keys\`"
  assert_output_has "Nothing was installed."
  run "$PLUGIN" fk-old --path "$PROJ"
  assert_status 2
  assert_output_has "built for contract \`0\`"
  run "$PLUGIN" fk-bad --path "$PROJ"
  assert_status 2
  assert_output_has "invalid answer"
  # one bad one in the row → nothing is installed (not even the good one)
  run "$PLUGIN" semgrep fk-bad --path "$PROJ"
  assert_status 2
  [ ! -e "$PROJ/.claude/scripts/plugins/semgrep" ]
  [ ! -e "$PROJ/.claude/scripts/plugins/fk-bad" ]
  run "$PLUGIN" fk-env --path "$PROJ"
  assert_status 0
  assert_output_has "fk-env 1.0.0 installed (code only)"
  assert_output_has "install podman or use sonar-remote"
  [ -f "$PROJ/.claude/scripts/plugins/fk-env/run.py" ]
}

# @case T1-210 errors="is up to date — nothing to install or update."
@test "T1-210 interactive: the history folder, two marker columns (Install, Update), an up-to-date one cannot be ticked, onto every platform; history back" {
  framework claude codex
  printf '# h\nLAST_PROJECT_PATH=%s\nLAST_PLATFORM=claude\n' "$PROJ" > "$SRC/history"
  run bash -c "printf '%s\n' '' $(pnum mcp) $(pnum semgrep) $(pnum webhook) $(pnum webhook) '' y | ALESPEC_NO_HISTORY= '$PLUGIN'"
  assert_status 0
  assert_output_has "Last installation location: $PROJ"
  assert_output_has "Install Update"
  assert_output_has "up to date"
  assert_output_has "mcp is up to date — nothing to install or update."
  assert_output_has "[x]"
  assert_output_has "Install (code only): semgrep"
  assert_output_has "semgrep $(pver semgrep) installed (code only) into: claude, codex"
  assert_output_has "./alespec plugin setup <code>"
  [ -f "$PROJ/.codex/scripts/plugins/semgrep/plugin.json" ]
  [ ! -e "$PROJ/.claude/scripts/plugins/webhook" ]
  grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  grep -q "^LAST=$PROJ\$" "$SRC/history"
}

# @case T1-211 errors="No input — cancelled.|Unknown choice:"
@test "T1-211 interactive: a = all, q = quit without writing; unknown answer; end of input" {
  framework claude
  rm -f "$SRC/history"
  run bash -c "printf '%s\n' '$PROJ' a x q | ALESPEC_NO_HISTORY= '$PLUGIN'"
  assert_status 0
  assert_output_has "Unknown choice: x"
  assert_output_has "Cancelled"
  [ ! -e "$PROJ/.claude/scripts/plugins/semgrep" ]
  run bash -c "printf '%s\n' '$PROJ' a '' y | ALESPEC_NO_HISTORY= '$PLUGIN'"
  assert_status 0
  for d in "$SRC"/prompts/plugins/*/; do
    [ -f "$PROJ/.claude/scripts/plugins/$(basename "$d")/plugin.json" ]
  done
  grep -q "^LAST=$PROJ\$" "$SRC/history"
  run bash -c "printf '' | ALESPEC_NO_HISTORY= '$PLUGIN'"
  assert_status 1
  assert_output_has "No input — cancelled."
}

# @case T1-212
@test "T1-212 reinstalling the framework: the installed plugins stay and are updated, the removed one does not come back" {
  framework claude
  run "$PLUGIN" semgrep --path "$PROJ"
  assert_status 0
  run "$PLUGIN" --uninstall sonar-local --path "$PROJ"
  assert_status 0
  sed -i "s/\"version\": \"$(pver semgrep)\"/\"version\": \"9.9.9\"/" "$SRC/prompts/plugins/semgrep/plugin.json"
  install_ok --platform claude --prompt-lang en --project-lang en --force
  [ "$(reg_plugins .claude/alespec-install.json)" = "agent,mcp,semgrep" ]
  grep -q '"version": "9.9.9"' "$PROJ/.claude/scripts/plugins/semgrep/plugin.json"
  python3 -c 'import json,sys; assert json.load(open(sys.argv[1]))["plugins"]["semgrep"] == "9.9.9"' "$PROJ/.claude/alespec-install.json"
  [ ! -e "$PROJ/.claude/scripts/plugins/sonar-local" ]
}

# @case T1-213 errors="Python was not found on the system! The framework needs at least Python 3.9 (python3)."
@test "T1-213 without Python → stops" {
  mkdir -p "$BATS_TEST_TMPDIR/empty"
  ln -sf "$(command -v bash)" "$BATS_TEST_TMPDIR/empty/bash"
  for t in dirname cat sed grep tr mkdir uname printf; do
    p="$(command -v "$t" 2>/dev/null)" && ln -sf "$p" "$BATS_TEST_TMPDIR/empty/$t"
  done
  run env PATH="$BATS_TEST_TMPDIR/empty" "$PLUGIN" --list --path "$PROJ"
  assert_status 1
  assert_output_has "Python was not found on the system!"
}
