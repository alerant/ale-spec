#!/usr/bin/env bats
# T1 — az `install.sh` ágai. Minden eset fölött egy `# @case` sor mondja meg, mit fed le
# (a `T0/completeness` ebből számol): switches= kapcsolók · errors= a hibaüzenet állandó
# eleje (`|`-vel több) · platforms= · ci=. Az eset-azonosító a T1′ (Pester) párjával egyezik.

load helpers

# ── --platform ───────────────────────────────────────────────────────────────

# @case T1-001 switches=--platform,--path,--prompt-lang,--project-lang platforms=claude
@test "T1-001 --platform claude: telepít, a fa a helyén" {
  install_ok --platform claude --prompt-lang en --project-lang hu
  [ -f "$PROJ/.claude/skills/as-07-validate/SKILL.md" ]
  [ -f "$PROJ/.claude/agents/as-reviewer.md" ]
  [ -f "$PROJ/.claude/scripts/lang-keys.json" ]
  [ ! -d "$PROJ/.ci" ]
}

# @case T1-002 switches=--platform errors="--platform is missing its value."
@test "T1-002 --platform érték nélkül → exit 2" {
  run "$INSTALL" --platform
  assert_status 2
  assert_output_has "--platform is missing its value."
}

# @case T1-003 switches=--platform errors="Unknown platform:"
@test "T1-003 --platform ismeretlen → exit 2" {
  run "$INSTALL" --platform nope --path "$PROJ"
  assert_status 2
  assert_output_has "Unknown platform: 'nope'"
}

# @case T1-004 switches=--platform platforms=codex
@test "T1-004 --platform codex" {
  install_ok --platform codex
  [ -f "$PROJ/.codex/agents/as-reviewer.toml" ]
  [ -f "$PROJ/.agents/skills/as-07-validate/SKILL.md" ]
}

# @case T1-005 switches=--platform platforms=antigravity
@test "T1-005 --platform antigravity" {
  install_ok --platform antigravity
  [ -f "$PROJ/.agents/agents/as-reviewer/agent.md" ]
}

# @case T1-006 switches=--platform platforms=cursor
@test "T1-006 --platform cursor" {
  install_ok --platform cursor
  [ -f "$PROJ/.cursor/agents/as-reviewer.md" ]
}

# @case T1-007 switches=--platform platforms=copilot
@test "T1-007 --platform copilot" {
  install_ok --platform copilot
  [ -f "$PROJ/.github/agents/as-reviewer.agent.md" ]
  [ -f "$PROJ/.github/skills/as-07-validate/SKILL.md" ]
}

# @case T1-008 switches=--platform errors="The legacy Antigravity option (deprecated) can only be installed with --force." platforms=antigravity-legacy
@test "T1-008 --platform antigravity-legacy --force nélkül → exit 2" {
  run "$INSTALL" --platform antigravity-legacy --path "$PROJ"
  assert_status 2
  assert_output_has "The legacy Antigravity option (deprecated) can only be installed with --force."
  [ ! -d "$PROJ/.agents" ]
}

# @case T1-009 switches=--platform,--force platforms=antigravity-legacy
@test "T1-009 --platform antigravity-legacy --force → agent.json" {
  install_ok --platform antigravity-legacy --force
  [ -f "$PROJ/.agents/agents/as-reviewer/agent.json" ]
}

# ── a nyelvek ────────────────────────────────────────────────────────────────

# @case T1-010 switches=--prompt-lang,--project-lang
@test "T1-010 --prompt-lang hu --project-lang en: a skill magyar, a szótár angol" {
  install_ok --platform claude --prompt-lang hu --project-lang en
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
  grep -q 'Ciklus' "$PROJ/.claude/skills/as-cycle-status/SKILL.md"
}

# @case T1-011 switches=--prompt-lang errors="--prompt-lang is missing its value."
@test "T1-011 --prompt-lang érték nélkül → exit 2" {
  run "$INSTALL" --prompt-lang
  assert_status 2
  assert_output_has "--prompt-lang is missing its value."
}

# @case T1-012 switches=--prompt-lang errors="The value of --prompt-lang can only be 'hu' or 'en'"
@test "T1-012 --prompt-lang de → exit 2" {
  run "$INSTALL" --prompt-lang de --platform claude --path "$PROJ"
  assert_status 2
  assert_output_has "The value of --prompt-lang can only be 'hu' or 'en' (got: 'de')."
}

# @case T1-013 switches=--project-lang errors="--project-lang is missing its value."
@test "T1-013 --project-lang érték nélkül → exit 2" {
  run "$INSTALL" --project-lang
  assert_status 2
  assert_output_has "--project-lang is missing its value."
}

# @case T1-014 switches=--project-lang errors="The value of --project-lang can only be 'hu' or 'en'"
@test "T1-014 --project-lang fr → exit 2" {
  run "$INSTALL" --project-lang fr --platform claude --path "$PROJ"
  assert_status 2
  assert_output_has "The value of --project-lang can only be 'hu' or 'en' (got: 'fr')."
}

# @case T1-015 switches=--platform,--path
@test "T1-015 nem interaktív alapértelmezés: prompt en, projekt en, izolált" {
  install_ok --platform claude
  # a záró üzenet: minden ágenst újra kell indítani a célprojektben
  assert_output_has "RESTART EVERY AGENT in the target project."
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
  [ ! -d "$PROJ/.ci" ]
}

# ── --path és --force ────────────────────────────────────────────────────────

# @case T1-016 switches=--path errors="--path is missing its value."
@test "T1-016 --path érték nélkül → exit 2" {
  run "$INSTALL" --platform claude --path
  assert_status 2
  assert_output_has "--path is missing its value."
}

# @case T1-017 switches=--path errors="The given target project does not exist:"
@test "T1-017 --path nem létező mappa → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ/nincs-ilyen"
  assert_status 2
  assert_output_has "The given target project does not exist:"
}

# @case T1-018 switches=--force errors="Locally modified framework files: not overwritten in non-interactive mode." platforms=copilot
@test "T1-018 helyben módosított keretfájl: --force nélkül megáll, a fájl nevével, érintetlen" {
  install_ok --platform claude
  # a változatlan fa újratelepítése nem kérdez és nem áll meg
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Locally modified framework files: not overwritten in non-interactive mode."
  assert_output_has ".claude/skills/as-version/SKILL.md"
  grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
  # a megosztott keretfájl (a Claude nyilvántartásában) módosítva: a Copilot első telepítése is megáll
  echo "saját" > "$PROJ/.alespec-secrets/README.md"
  run "$INSTALL" --platform copilot --path "$PROJ"
  assert_status 1
  assert_output_has ".alespec-secrets/README.md"
  [ ! -e "$PROJ/.github/alespec-install.json" ]
}

# @case T1-019 switches=--force
@test "T1-019 helyben módosított keretfájl --force-szal: felülírja, a napló kiírja" {
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  install_ok --platform claude --force
  assert_output_has "Overwritten (locally modified framework file): .claude/skills/as-version/SKILL.md"
  ! grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
}

# ── a ciklusvég üzemmódja és a CI-ágens ──────────────────────────────────────

# @case T1-020 switches=--sdd-mode,--ci-agent ci=claude-code
@test "T1-020 --sdd-mode centralized --ci-agent claude-code → .ci/ bedrótozva" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  grep -q '^CI_AGENT="claude-code"' "$PROJ/.ci/ci-run-skill.sh"
  [ -x "$PROJ/.ci/ci-run-review-merge.sh" ]
  [ -f "$PROJ/.ci/ci-status.sh" ]
}

# @case T1-021 switches=--sdd-mode errors="--sdd-mode is missing its value."
@test "T1-021 --sdd-mode érték nélkül → exit 2" {
  run "$INSTALL" --sdd-mode
  assert_status 2
  assert_output_has "--sdd-mode is missing its value."
}

# @case T1-022 switches=--sdd-mode errors="Unknown SDD mode:"
@test "T1-022 --sdd-mode ismeretlen → exit 2" {
  run "$INSTALL" --sdd-mode hybrid --platform claude --path "$PROJ"
  assert_status 2
  assert_output_has "Unknown SDD mode: 'hybrid'"
}

# @case T1-023 switches=--sdd-mode errors="With --sdd-mode centralized, --ci-agent is required"
@test "T1-023 centralized --ci-agent nélkül → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized
  assert_status 2
  assert_output_has "With --sdd-mode centralized, --ci-agent is required"
}

# @case T1-024 switches=--ci-agent errors="--ci-agent is missing its value."
@test "T1-024 --ci-agent érték nélkül → exit 2" {
  run "$INSTALL" --ci-agent
  assert_status 2
  assert_output_has "--ci-agent is missing its value."
}

# @case T1-025 switches=--ci-agent errors="Unknown CI agent:"
@test "T1-025 --ci-agent ismeretlen → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent gemini
  assert_status 2
  assert_output_has "Unknown CI agent: 'gemini'"
}

# @case T1-026 switches=--ci-agent errors="--ci-agent only makes sense with --sdd-mode centralized."
@test "T1-026 --ci-agent izolált módban → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --ci-agent cursor
  assert_status 2
  assert_output_has "--ci-agent only makes sense with --sdd-mode centralized."
}

# @case T1-027 switches=--ci-agent ci=cursor
@test "T1-027 --ci-agent cursor" {
  install_ok --platform cursor --sdd-mode centralized --ci-agent cursor
  grep -q '^CI_AGENT="cursor"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-028 switches=--ci-agent ci=copilot
@test "T1-028 --ci-agent copilot" {
  install_ok --platform copilot --sdd-mode centralized --ci-agent copilot
  grep -q '^CI_AGENT="copilot"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-029 switches=--ci-agent,--ci-agent-permissions ci=antigravity
@test "T1-029 --ci-agent antigravity: az engedély-mód alapból rules" {
  install_ok --platform antigravity --sdd-mode centralized --ci-agent antigravity
  grep -q '^CI_AGENT="antigravity"' "$PROJ/.ci/ci-run-skill.sh"
  grep -q '^CI_AGENT_PERMISSIONS="rules"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-030 switches=--ci-agent,--ci-agent-command ci=command
@test "T1-030 --ci-agent command sablonnal" {
  install_ok --platform claude --sdd-mode centralized --ci-agent command \
    --ci-agent-command 'mytool run {prompt}'
  grep -q '^CI_AGENT="command"' "$PROJ/.ci/ci-run-skill.sh"
  grep -q 'mytool run {prompt}' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-031 switches=--ci-agent-command errors="--ci-agent-command is missing its value."
@test "T1-031 --ci-agent-command érték nélkül → exit 2" {
  run "$INSTALL" --ci-agent-command
  assert_status 2
  assert_output_has "--ci-agent-command is missing its value."
}

# @case T1-032 switches=--ci-agent-command errors="With --ci-agent command, --ci-agent-command is required"
@test "T1-032 --ci-agent command sablon nélkül → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent command
  assert_status 2
  assert_output_has "With --ci-agent command, --ci-agent-command is required (with the {prompt} placeholder)."
}

# @case T1-033 switches=--ci-agent-command errors="An error occurred while copying the files!"
@test "T1-033 --ci-agent-command {prompt} nélkül → a telepítő megáll" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent command \
    --ci-agent-command 'mytool run'
  assert_status 1
  assert_output_has "has no \`{prompt}\` placeholder"
  assert_output_has "An error occurred while copying the files!"
}

# @case T1-034 switches=--ci-agent-permissions ci=antigravity
@test "T1-034 --ci-agent-permissions skip" {
  install_ok --platform antigravity --sdd-mode centralized --ci-agent antigravity \
    --ci-agent-permissions skip
  grep -q '^CI_AGENT_PERMISSIONS="skip"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-035 switches=--ci-agent-permissions errors="--ci-agent-permissions is missing its value."
@test "T1-035 --ci-agent-permissions érték nélkül → exit 2" {
  run "$INSTALL" --ci-agent-permissions
  assert_status 2
  assert_output_has "--ci-agent-permissions is missing its value."
}

# @case T1-036 switches=--ci-agent-permissions errors="Unknown --ci-agent-permissions:"
@test "T1-036 --ci-agent-permissions ismeretlen → exit 2" {
  run "$INSTALL" --ci-agent-permissions all
  assert_status 2
  assert_output_has "Unknown --ci-agent-permissions: 'all'"
}

# @case T1-037 switches=--ci-agent-permissions errors="--ci-agent-permissions only makes sense with --ci-agent antigravity."
@test "T1-037 --ci-agent-permissions nem antigravity ágon → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent claude-code \
    --ci-agent-permissions skip
  assert_status 2
  assert_output_has "--ci-agent-permissions only makes sense with --ci-agent antigravity."
}

# @case T1-038 switches=--ci-agent-permissions errors="--ci-agent-permissions only makes sense with --sdd-mode centralized --ci-agent antigravity."
@test "T1-038 --ci-agent-permissions izolált módban → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --ci-agent-permissions rules
  assert_status 2
  assert_output_has "--ci-agent-permissions only makes sense with --sdd-mode centralized --ci-agent antigravity."
}

# ── a dokumentáció-linkek ────────────────────────────────────────────────────

# @case T1-039 switches=--docs-base-url
@test "T1-039 --docs-base-url: a linkek az új alapra mutatnak" {
  install_ok --platform claude --docs-base-url https://git.example.org/team
  grep -rq 'https://git.example.org/team/ale-spec/' "$PROJ/.claude/skills"
}

# @case T1-040 switches=--docs-base-url errors="--docs-base-url is missing its value."
@test "T1-040 --docs-base-url érték nélkül → exit 2" {
  run "$INSTALL" --docs-base-url
  assert_status 2
  assert_output_has "--docs-base-url is missing its value."
}

# @case T1-041 switches=--docs-url-template
@test "T1-041 --docs-url-template: a teljes link-sablon" {
  install_ok --platform claude \
    --docs-url-template 'https://gitlab.example/x/ale-spec/-/blob/{ref}/docs/{lang}/{page}.md#{anchor}'
  grep -rq 'https://gitlab.example/x/ale-spec/-/blob/' "$PROJ/.claude/skills"
}

# @case T1-042 switches=--docs-url-template errors="--docs-url-template is missing its value."
@test "T1-042 --docs-url-template érték nélkül → exit 2" {
  run "$INSTALL" --docs-url-template
  assert_status 2
  assert_output_has "--docs-url-template is missing its value."
}

# @case T1-043 switches=--docs-url-template errors="An error occurred while copying the files!"
@test "T1-043 --docs-url-template ismeretlen helyőrzővel → a telepítő megáll" {
  run "$INSTALL" --platform claude --path "$PROJ" --docs-url-template 'https://x/{nope}/{page}'
  assert_status 1
  assert_output_has "contains an unknown placeholder: {nope}"
}

# ── súgó és ismeretlen kapcsoló ──────────────────────────────────────────────

# @case T1-044 switches=-h
@test "T1-044 -h → a súgó, exit 0" {
  run "$INSTALL" -h
  assert_status 0
  assert_output_has "AleSpec installer"
  assert_output_has "--ci-agent-permissions"
}

# @case T1-045 errors="Unknown option:"
@test "T1-045 ismeretlen kapcsoló → exit 2 és a súgó" {
  run "$INSTALL" --nincs-ilyen
  assert_status 2
  assert_output_has "Unknown option: '--nincs-ilyen'"
  assert_output_has "Options:"
}

# ── interaktív menük (a válaszok a standard bemenetről) ──────────────────────

# @case T1-050 platforms=claude
@test "T1-050 interaktív út: mappa, Claude Code, alapértelmezett nyelvek, izolált; history" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | ALESPEC_NO_HISTORY= '$INSTALL'"
  assert_status 0
  assert_output_has "Installation complete!"
  [ -f "$PROJ/.claude/skills/as-07-validate/SKILL.md" ]
  grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  grep -q "^LAST=$PROJ\$" "$SRC/history"
}

# @case T1-118 platforms=claude
@test "T1-118 interaktív: a célmappa git-tárolójából felismert szolgáltató: DETECTED, és az Enter ezt választja" {
  git -C "$PROJ" init -q
  git -C "$PROJ" remote add origin "git@github.com:acme/shop.git"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "GitHub DETECTED"
  [[ "$output" != *"GitLab DETECTED"* ]]
  assert_output_has "Enter: [default: GitHub — detected]"
  assert_output_has "Git provider: GitHub"
  # remote nélküli tároló: Local — a felismert érték az Enteren a korábbi telepítés értéke (GitHub) elé kerül
  git -C "$PROJ" remote remove origin
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_output_has "Local (no PR) DETECTED"
  assert_output_has "Git provider: Local (no PR)"
}

# @case T1-120 switches=--ci-agent errors="--ci-agent-command only makes sense with --ci-agent command"
@test "T1-120 --ci-agent none mellett --ci-agent-command → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent none \
    --ci-agent-command 'x {prompt}'
  assert_status 2
  assert_output_has "--ci-agent-command only makes sense with --ci-agent command"
}

# @case T1-122 switches=--training-mode platforms=claude
@test "T1-122 --training-mode interaktívan: központosított → a CI-ágens nem választható, szabály alapú" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 1 2 1 2 | '$INSTALL' --training-mode"
  assert_status 0
  assert_output_has "not in training mode"
  assert_output_has "In training mode ale-spec does not run on CI — choose 2 (rule-based)."
  assert_output_has "Cycle end: centralized · rule-based"
  grep -qx 'CI_AGENT="none"' "$PROJ/.ci/README.md"
  grep -q '"training_mode": true' "$PROJ/.claude/alespec-install.json"
}

# @case T1-121 platforms=claude
@test "T1-121 interaktív: központosított → szabály alapú (L35-D14): a .ci/-ben csak a README, CI_AGENT=\"none\"" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 1 2 2 | '$INSTALL'"
  assert_status 0
  assert_output_has "Will ale-spec run on CI?"
  assert_output_has "Cycle end: centralized · rule-based"
  [[ -f "$PROJ/.ci/README.md" && ! -e "$PROJ/.ci/ci-run-skill.sh" ]]
  grep -qx 'CI_AGENT="none"' "$PROJ/.ci/README.md"
}

# @case T1-119 platforms=claude
@test "T1-119 interaktív: a célmappában már telepített platform sora: Already installed (<verzió>)" {
  install_ok --platform claude
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Claude Code Already installed ("
  [[ "$output" != *"Cursor Already installed"* ]]
  [[ "$output" != *"Codex CLI Already installed"* ]]
}

# @case T1-051 errors="The folder does not exist:"
@test "T1-051 interaktív: nem létező, majd létező mappa" {
  run bash -c "printf '%s\n' '$PROJ/nincs' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "The folder does not exist: $PROJ/nincs"
}

# @case T1-052 errors="You cannot install AleSpec into itself!"
@test "T1-052 interaktív: a keret saját mappája célként" {
  run bash -c "printf '%s\n' '$SRC' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "You cannot install AleSpec into itself!"
}

# @case T1-053
@test "T1-053 history: Enter = a legutóbbi hely; a megszűnt hely jelezve" {
  printf 'LAST_PROJECT_PATH=%s\n' "$PROJ" > "$SRC/history"
  run bash -c "printf '%s\n' '' 4 '' '' '' '' | ALESPEC_NO_HISTORY= '$INSTALL'"
  assert_status 0
  assert_output_has "Last installation location: $PROJ"
  [ -d "$PROJ/.claude/skills" ]
  printf 'LAST_PROJECT_PATH=%s\n' "$PROJ/torolve" > "$SRC/history"
  rm -rf "$PROJ/.claude"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | ALESPEC_NO_HISTORY= '$INSTALL'"
  assert_status 0
  assert_output_has "The last installation location no longer exists"
}

# @case T1-054
@test "T1-054 interaktív: a Gemini CLI még nincs kész → exit 0, telepítés nélkül" {
  run bash -c "printf '%s\n' '$PROJ' 3 | '$INSTALL'"
  assert_status 0
  assert_output_has "Not implemented yet."
  [ -z "$(ls -A "$PROJ")" ]
}

# @case T1-055 platforms=antigravity-legacy
@test "T1-055 interaktív: a régi Antigravity-sor megerősítéssel; elutasítás után más platform" {
  run bash -c "printf '%s\n' '$PROJ' 2 n 9 2 y '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Please choose a number from 1 to 7."
  [ -f "$PROJ/.agents/agents/as-reviewer/agent.json" ]
}

# @case T1-056
@test "T1-056 interaktív: magyar prompt, angol projekt (érvénytelen válasz után)" {
  run bash -c "printf '%s\n' '$PROJ' 4 x 2 1 '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Please choose 1 or 2."
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
}

# @case T1-057 ci=antigravity
@test "T1-057 interaktív: központosított, antigravity, skip engedély" {
  run bash -c "printf '%s\n' '$PROJ' 1 '' '' '' 2 1 4 2 | '$INSTALL'"
  assert_status 0
  grep -q '^CI_AGENT="antigravity"' "$PROJ/.ci/ci-run-skill.sh"
  grep -q '^CI_AGENT_PERMISSIONS="skip"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-058 ci=command
@test "T1-058 interaktív: command ág, a sablon {prompt} nélkül nem fogadható el" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' 2 1 7 5 'tool run' 'tool run {prompt}' | '$INSTALL'"
  assert_status 0
  assert_output_has "Please choose from 1 to 5."
  assert_output_has "The template must contain the {prompt} placeholder."
  grep -q 'tool run {prompt}' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-059 errors="Installation aborted."
@test "T1-059 interaktív, helyben módosított keretfájl: megtartás, megszakítás, felülírás" {
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' k | '$INSTALL'"
  assert_status 0
  assert_output_has "Kept (locally modified framework file): .claude/skills/as-version/SKILL.md"
  grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' a | '$INSTALL'"
  assert_status 1
  assert_output_has "Installation aborted."
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' o | '$INSTALL'"
  assert_status 0
  ! grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
}

# @case T1-060 errors="Stopping in non-interactive mode. Pass --force if you overwrite on purpose.|Installation aborted." platforms=codex,antigravity
@test "T1-060 Codex ↔ Antigravity kizárás: nem interaktívan megáll, --force-szal folytat, interaktívan kérdez" {
  install_ok --platform antigravity
  run "$INSTALL" --platform codex --path "$PROJ"
  assert_status 1
  assert_output_has "Stopping in non-interactive mode. Pass --force if you overwrite on purpose."
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' '' '' n | '$INSTALL'"
  assert_status 1
  assert_output_has "Installation aborted."
  install_ok --platform codex --force
  [ -f "$PROJ/.codex/agents/as-reviewer.toml" ]
}

# @case T1-061 errors="Installation aborted. Delete or rename the .codex file, then run again." platforms=codex
@test "T1-061 .codex fájl (nem mappa): elutasítás → megáll; jóváhagyás → mappa lesz" {
  touch "$PROJ/.codex"
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' '' n | '$INSTALL'"
  assert_status 1
  assert_output_has "Delete or rename the .codex file, then run again."
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' '' y | '$INSTALL'"
  assert_status 0
  [ -d "$PROJ/.codex/agents" ]
}

# @case T1-062 errors="Python is too old or cannot be run|Python was not found on the system! The framework needs at least Python 3.9 (python3)."
@test "T1-062 Python nélkül (vagy nem futtatható Pythonnal) → a telepítő megáll" {
  mkdir -p "$BATS_TEST_TMPDIR/bin"
  printf '#!/bin/sh\nexit 127\n' > "$BATS_TEST_TMPDIR/bin/python3"
  chmod +x "$BATS_TEST_TMPDIR/bin/python3"
  run env PATH="$BATS_TEST_TMPDIR/bin:$PATH" "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Python is too old or cannot be run"
  mkdir -p "$BATS_TEST_TMPDIR/empty"
  ln -sf "$(command -v bash)" "$BATS_TEST_TMPDIR/empty/bash"
  for t in dirname cat sed grep tr mkdir uname printf; do
    p="$(command -v "$t" 2>/dev/null)" && ln -sf "$p" "$BATS_TEST_TMPDIR/empty/$t"
  done
  run env PATH="$BATS_TEST_TMPDIR/empty" "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Python was not found on the system!"
}

# @case T1-063 errors="Python is too old or cannot be run"
@test "T1-063 a 3.8-as Python elutasítva, a minimum megnevezve" {
  mkdir -p "$BATS_TEST_TMPDIR/bin"
  printf '#!/bin/sh\necho 3.8\nexit 1\n' > "$BATS_TEST_TMPDIR/bin/python3"
  chmod +x "$BATS_TEST_TMPDIR/bin/python3"
  run env PATH="$BATS_TEST_TMPDIR/bin:$PATH" "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "python3: 3.8"
  assert_output_has "at least Python 3.9"
}

# A narrow `PATH` for the installer's prerequisite check: Python and the installer's basic tools, in place of
# `git` (if asked) a fake old one; no agent, provider, container or export command.
prereq_path() {
  local bin="$BATS_TEST_TMPDIR/prereq-bin" t p
  mkdir -p "$bin"
  for t in python3 bash dirname cat sed grep tr mkdir uname printf find cp rm ls chmod head tail sort mktemp date wc env basename readlink tar awk cut; do
    p="$(type -P "$t" 2>/dev/null)" && ln -sf "$p" "$bin/$t"
  done
  if [[ "${1:-}" == "old-git" ]]; then
    printf '#!/bin/sh\necho "git version 2.20.1"\n' > "$bin/git"
    chmod +x "$bin/git"
  fi
  printf '%s' "$bin"
}

# @case T1-129 errors="Prerequisite too old|Prerequisite missing|Optional tool missing" platforms=copilot
@test "T1-129 prerequisites: old git, missing agent, provider, container and export commands → warnings, the install runs" {
  run env PATH="$(prereq_path old-git)" "$INSTALL" --platform copilot --git-provider github --path "$PROJ"
  assert_status 0
  assert_output_has "Prerequisite too old — git 2.20.1 (minimum 2.23)"
  assert_output_has "Prerequisite missing — podman or docker: not found"
  assert_output_has "Optional tool missing — pandoc: not found"
  assert_output_has "Prerequisite missing — copilot: not found"
  assert_output_has "Install: npm install -g @github/copilot"
  assert_output_has "Prerequisite missing — gh: not found"
  assert_output_has "Installation complete!"
}

# @case T1-130 errors="Prerequisite missing" platforms=claude
@test "T1-130 prerequisites: without git the install warns about the No-VCS mode, and runs" {
  run env PATH="$(prereq_path)" "$INSTALL" --platform claude --path "$PROJ"
  assert_status 0
  assert_output_has "Prerequisite missing — git: not found (minimum 2.23)"
  assert_output_has "No-VCS mode"
  assert_output_has "Prerequisite missing — claude: not found"
  assert_output_has "Installation complete!"
}

# @case T1-064 platforms=claude
@test "T1-064 a működő Python választva, a telepített fában a hívás-előtagja" {
  install_ok --platform claude
  grep -rq 'python3 .claude/scripts/' "$PROJ/.claude/skills"
}

# ── a CI-belépők (tokenköltség nélkül) ───────────────────────────────────────

# @case T1-070 ci=claude-code
@test "T1-070 ci-status.sh: szolgáltató nélkül → exit 2, megnevezve" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  cd "$PROJ"
  run env -u GITHUB_ACTIONS -u TF_BUILD -u GH_TOKEN -u GITHUB_TOKEN PATH=/usr/bin:/bin bash .ci/ci-status.sh --query
  assert_status 2
  assert_output_has "AS_PROVIDER=github|gitlab|azure"
}

# @case T1-071 ci=claude-code
@test "T1-071 ci-status.sh: GitHub token nélkül → exit 2" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  cd "$PROJ"
  run env -u GH_TOKEN -u GITHUB_TOKEN AS_PROVIDER=github bash .ci/ci-status.sh success --sha deadbeef
  assert_status 2
  assert_output_has "GH_TOKEN"
}

# @case T1-072 ci=claude-code
@test "T1-072 ci-status.sh: ismeretlen argumentum → exit 2" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  cd "$PROJ"
  run bash .ci/ci-status.sh --nincs
  assert_status 2
}

# @case T1-073 ci=command
@test "T1-073 ci-run-skill.sh: a lezárt kérdés nem állít meg, a futás alatt írt igen" {
  install_ok --platform claude --sdd-mode centralized --ci-agent command \
    --ci-agent-command 'true {prompt}'
  cd "$PROJ"
  mkdir -p specs/cycle-01-x "${BATS_TEST_TMPDIR}/bin"
  printf '%s\n' '- [x] Q01 — lezárva → (a)' > specs/cycle-01-x/doc-sync-questions.md
  printf '%s\n' '#!/bin/sh' 'echo OPEN' > "${BATS_TEST_TMPDIR}/bin/gh"
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 0
  # a `conventions.md` `CI agent command` mezője felülbírálja a bedrótozott sablont
  printf '%s\n' '## Review and merge' '' '- **CI agent command:** printf "%s\n" "Kérdés: melyik?" >> specs/cycle-01-x/create-pr-questions.md; true {prompt}' > conventions.md
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 2
  assert_output_has "create-pr-questions.md"
}

# @case T1-074
@test "T1-074 write-scope-check.py: a validálás verzió-bélyege nem írás a hatókörön kívül" {
  install_ok --platform claude
  cd "$PROJ"
  mkdir -p specs/cycle-01-x/test-report/pr-validate/round-01
  printf 'x\n' > specs/cycle-01-x/spec.md
  git init -q -b main && git add -A && git -c user.name=t -c user.email=t@t commit -q -m init
  run python3 .claude/scripts/write-scope-check.py specs/cycle-01-x --snapshot "${BATS_TEST_TMPDIR}/snap.json"
  assert_status 0
  printf 'pr-validate: ale-spec v0 (snapshot)\n' > specs/cycle-01-x/ale-spec.version
  printf 'ok\n' > specs/cycle-01-x/test-report/pr-validate/round-01/code-review.md
  run python3 .claude/scripts/write-scope-check.py specs/cycle-01-x --compare "${BATS_TEST_TMPDIR}/snap.json" \
    --round-dir specs/cycle-01-x/test-report/pr-validate/round-01
  assert_status 0
  printf 'y\n' > specs/cycle-01-x/other.md
  run python3 .claude/scripts/write-scope-check.py specs/cycle-01-x --compare "${BATS_TEST_TMPDIR}/snap.json" \
    --round-dir specs/cycle-01-x/test-report/pr-validate/round-01
  assert_status 1
  assert_output_has "other.md"
}

# @case T1-075 ci=command
@test "T1-075 ci-run-skill.sh: a command-sablon {prompt}-ja egyetlen szóként jut az ágenshez" {
  install_ok --platform claude --sdd-mode centralized --ci-agent command \
    --ci-agent-command "printf '%s\n' {prompt} > prompt.txt"
  cd "$PROJ"
  mkdir -p specs/cycle-01-x "${BATS_TEST_TMPDIR}/bin"
  printf '%s\n' '#!/bin/sh' 'echo OPEN' > "${BATS_TEST_TMPDIR}/bin/gh"
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 0
  [ "$(cat prompt.txt)" = "/as-create-pr input: @specs/cycle-01-x" ]
  # a már idézőjelek közé írt helyőrző ugyanígy (a `conventions.md` felülbírálja a sablont)
  printf '%s\n' '## Review and merge' '' "- **CI agent command:** printf '%s\n' \"{prompt}\" > prompt.txt" > conventions.md
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 0
  [ "$(cat prompt.txt)" = "/as-create-pr input: @specs/cycle-01-x" ]
}

# ── a git nélküli forrás verziója ────────────────────────────────────────────

# @case T1-080
@test "T1-080 git nélküli forrás: a VERSION-ből, kitöltetlenül unknown" {
  install_ok --platform claude
  grep -q '"version": "unknown"' "$PROJ/.claude/alespec-install.json"
  ( cd "$SRC" && git init -q && git add -A && git -c user.name=t -c user.email=t@t commit -qm x \
      && git -c user.name=t -c user.email=t@t tag -a v9.9.9 -m v9.9.9 )
  ARCH="${BATS_TEST_TMPDIR}/arch"
  mkdir -p "$ARCH"
  ( cd "$SRC" && git archive HEAD ) | tar -C "$ARCH" -xf -
  [ "$(cat "$ARCH/VERSION")" = "v9.9.9" ]
  run "$ARCH/install.sh" --platform claude --path "$PROJ" --force
  guard_output "$output"
  assert_status 0
  grep -q '"version": "v9.9.9"' "$PROJ/.claude/alespec-install.json"
}

# ── a fájllista: módosítás, takarítás, eltávolítás, ütközés, több platform ──────

# A platform nyilvántartásának egy mezője (Python, JSON-útvonallal).
reg() {
  python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(eval("d"+sys.argv[2]))' "$PROJ/$1" "$2"
}

# @case T1-081 ci=claude-code
@test "T1-081 a nyilvántartás fájllistája: minden keretfájl helyes sha256-tal; a projekt- és a közös fájl nincs benne" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  run python3 - "$PROJ" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
d = json.loads((root / ".claude/alespec-install.json").read_text())
assert d["schema"] == 2, d.get("schema")
files = d["files"]
for rel, h in files.items():
    assert hashlib.sha256((root / rel).read_bytes()).hexdigest() == h, rel
on_disk = {p.relative_to(root).as_posix() for p in (root / ".claude").rglob("*") if p.is_file()}
missing = on_disk - set(files) - {".claude/alespec-install.json", ".claude/settings.json"}
assert not missing, missing
for rel in (".alespec-secrets/README.md", ".alespec-env/README.md", ".ci/ci-run-skill.sh"):
    assert rel in files, rel
for rel in (".alespec-hooks/sandbox.sh", ".claude/settings.json", ".gitignore"):
    assert rel not in files, rel
print("ok")
PY
  assert_status 0
}

# @case T1-082 ci=claude-code platforms=copilot
@test "T1-082 a forrásból megszűnt keretfájl: törlődik; módosítva marad; a másik platformé nem törlődik" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  install_ok --platform copilot --sdd-mode centralized --ci-agent claude-code
  echo "# saját" >> "$PROJ/.claude/scripts/round-log.py"
  rm "$SRC/prompts/scripts/round-log.py" "$SRC/prompts/scripts/dod-check.py" "$SRC/prompts/ci/ci-status.sh"
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  assert_output_has "Removed (framework file no longer in the source): .claude/scripts/dod-check.py"
  assert_output_has "Orphaned, locally modified framework file"
  [ ! -e "$PROJ/.claude/scripts/dod-check.py" ]
  [ -f "$PROJ/.claude/scripts/round-log.py" ]
  # a .ci/ci-status.sh a Copilot nyilvántartásában is áll: marad, csak a Claude listájából kerül ki
  [ -f "$PROJ/.ci/ci-status.sh" ]
  [ "$(reg .claude/alespec-install.json "['files'].get('.ci/ci-status.sh')")" = "None" ]
  [ "$(reg .github/alespec-install.json "['files'].get('.ci/ci-status.sh') is not None")" = "True" ]
}

# @case T1-083 switches=--uninstall ci=claude-code platforms=copilot errors="Nothing to remove"
@test "T1-083 --uninstall: a változatlan keretfájl törlődik; a módosított, a megosztott és a projekt fájljai maradnak" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  install_ok --platform copilot --sdd-mode centralized --ci-agent claude-code
  echo "saját" >> "$PROJ/.claude/skills/as-version/SKILL.md"
  echo "titok" > "$PROJ/.alespec-secrets/token"
  [ -f "$PROJ/.alespec-requests/README.md" ]
  grep -qx '.alespec-requests/\*' "$PROJ/.gitignore"
  grep -qx '!.alespec-requests/README.md' "$PROJ/.gitignore"
  echo "kérés" > "$PROJ/.alespec-requests/conventions-01.md"
  run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 0
  assert_output_has "Kept — locally modified framework file"
  [ ! -e "$PROJ/.claude/alespec-install.json" ]
  [ ! -e "$PROJ/.claude/skills/as-07-validate" ]
  [ -f "$PROJ/.claude/skills/as-version/SKILL.md" ]
  [ -f "$PROJ/.alespec-secrets/README.md" ]
  [ -f "$PROJ/.ci/ci-run-skill.sh" ]
  run "$INSTALL" --uninstall --platform copilot --path "$PROJ"
  assert_status 0
  [ ! -e "$PROJ/.github" ]
  [ ! -e "$PROJ/.alespec-secrets/README.md" ]
  [ ! -e "$PROJ/.ci" ]
  [ -f "$PROJ/.alespec-secrets/token" ]
  [ -f "$PROJ/.alespec-hooks/sandbox.sh" ]
  [ ! -e "$PROJ/.alespec-requests/README.md" ]
  [ -f "$PROJ/.alespec-requests/conventions-01.md" ]
  grep -qx '.alespec-secrets/\*' "$PROJ/.gitignore"
  grep -q 'Read(./.alespec-secrets/\*\*)' "$PROJ/.claude/settings.json"
  run "$INSTALL" --uninstall --platform copilot --path "$PROJ"
  assert_status 1
  assert_output_has "Nothing to remove"
}

# @case T1-084 errors="Conflicting files: the framework does not overwrite files of the project, not even with --force."
@test "T1-084 ütköző projektfájl a keret helyén: nem interaktívan megáll, --force-szal is; interaktívan kihagyható" {
  # a projekt saját, előtag nélküli `reviewer.md`-je nem ütközik a keret `as-reviewer.md`-jével
  mkdir -p "$PROJ/.claude/agents"
  echo "saját" > "$PROJ/.claude/agents/reviewer.md"
  install_ok --platform claude
  grep -qx "saját" "$PROJ/.claude/agents/reviewer.md"
  rm -rf "$PROJ/.claude"
  mkdir -p "$PROJ/.claude/agents"
  echo "saját" > "$PROJ/.claude/agents/as-reviewer.md"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Conflicting files: the framework does not overwrite files of the project, not even with --force."
  assert_output_has ".claude/agents/as-reviewer.md"
  run "$INSTALL" --platform claude --path "$PROJ" --force
  assert_status 1
  [ ! -e "$PROJ/.claude/alespec-install.json" ]
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' a | '$INSTALL'"
  assert_status 1
  assert_output_has "Installation aborted."
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' s | '$INSTALL'"
  assert_status 0
  assert_output_has "Skipped (files of the project"
  grep -qx "saját" "$PROJ/.claude/agents/as-reviewer.md"
  [ "$(reg .claude/alespec-install.json "['files'].get('.claude/agents/as-reviewer.md')")" = "None" ]
}

# @case T1-085 ci=claude-code errors="Old installation (no file list): delete the framework folders listed above, then install again."
@test "T1-085 régi, fájllista nélküli telepítés: megáll a teendővel, semmit nem ír (centralizált --force mellett is)" {
  install_ok --platform claude
  python3 - "$PROJ/.claude/alespec-install.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); d.pop("schema"); d.pop("files")
json.dump(d, open(sys.argv[1], "w"))
PY
  before="$(cd "$PROJ" && find . -type f -exec sha256sum {} + | sort)"
  run "$INSTALL" --platform claude --path "$PROJ" --force --sdd-mode centralized --ci-agent claude-code
  assert_status 1
  assert_output_has "Old installation (no file list): delete the framework folders listed above, then install again."
  assert_output_has ".claude/skills"
  assert_output_has "If these folders also hold skills or agents of the project, save them first."
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 1
  assert_output_has "Old installation"
  [ "$(cd "$PROJ" && find . -type f -exec sha256sum {} + | sort)" = "$before" ]
  # az ütköző projektfájl a centralizált --force-os újratelepítést is megállítja
  rm -rf "$PROJ/.claude"
  mkdir -p "$PROJ/.claude/agents"
  echo "saját" > "$PROJ/.claude/agents/as-reviewer.md"
  run "$INSTALL" --platform claude --path "$PROJ" --force --sdd-mode centralized --ci-agent claude-code
  assert_status 1
  assert_output_has "Conflicting files"
}

# @case T1-086 ci=claude-code,cursor platforms=claude,antigravity,copilot,codex
@test "T1-086 több platform egy projektben: egymás után ütközés nélkül; a megosztott keretfájl hash-e mindenhol azonos" {
  # a régi telepítés keret-mappáinak törlése után megmaradt README-k nem állítják meg
  mkdir -p "$PROJ/.alespec-secrets"
  echo "régi README" > "$PROJ/.alespec-secrets/README.md"
  for p in claude antigravity copilot; do
    run "$INSTALL" --platform "$p" --path "$PROJ" --sdd-mode centralized --ci-agent claude-code
    assert_status 0
  done
  for d in .claude .agents .github; do
    run python3 "$PROJ/$d/scripts/alespec-version.py" --verify
    assert_status 0
  done
  for f in .alespec-secrets/README.md .ci/ci-run-skill.sh; do
    a="$(reg .claude/alespec-install.json "['files']['$f']")"
    [ "$a" = "$(reg .agents/alespec-install.json "['files']['$f']")" ]
    [ "$a" = "$(reg .github/alespec-install.json "['files']['$f']")" ]
  done
  # egy eltérő CI-ágens felülírja a megosztott belépőt, naplósorral, és mindenhol az új hash áll
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent cursor
  assert_status 0
  assert_output_has "Shared framework file with new content (also updated in the registries of the other platforms): .ci/ci-run-skill.sh"
  new="$(sha256sum "$PROJ/.ci/ci-run-skill.sh" | cut -d' ' -f1)"
  [ "$(reg .agents/alespec-install.json "['files']['.ci/ci-run-skill.sh']")" = "$new" ]
  [ "$(reg .github/alespec-install.json "['files']['.ci/ci-run-skill.sh']")" = "$new" ]
  # Codex az Antigravity után (a kizárás --force-szal átlépve): a közös .agents/skills/ utak
  # kikerülnek az Antigravity listájából, és nála hiányzóként állnak
  run "$INSTALL" --platform codex --path "$PROJ" --force --sdd-mode centralized --ci-agent cursor
  assert_status 0
  [ "$(reg .agents/alespec-install.json "['files'].get('.agents/skills/as-version/SKILL.md')")" = "None" ]
  [ "$(reg .agents/alespec-install.json "['displaced'].count('.agents/skills/as-version/SKILL.md')")" = "1" ]
  run python3 "$PROJ/.agents/scripts/alespec-version.py" --verify
  assert_status 1
  assert_output_has "missing (overwritten by the installation of another platform): .agents/skills/as-version/SKILL.md"
  # és fordítva: Antigravity a Codex után — a Codex listájából kerülnek ki; az Antigravity
  # eltávolítása után a Codex újratelepítése visszahozza a skilljeit
  run "$INSTALL" --platform antigravity --path "$PROJ" --force --sdd-mode centralized --ci-agent cursor
  assert_status 0
  [ "$(reg .codex/alespec-install.json "['displaced'].count('.agents/skills/as-version/SKILL.md')")" = "1" ]
  run "$INSTALL" --uninstall --platform antigravity --path "$PROJ"
  assert_status 0
  [ ! -e "$PROJ/.agents/skills/as-version/SKILL.md" ]
  run "$INSTALL" --platform codex --path "$PROJ" --sdd-mode centralized --ci-agent cursor
  assert_status 0
  [ -f "$PROJ/.agents/skills/as-version/SKILL.md" ]
  [ "$(reg .codex/alespec-install.json "['files'].get('.agents/skills/as-version/SKILL.md') is not None")" = "True" ]
}

# @case T1-087 switches=--uninstall errors="Uninstall aborted.|Old installation (no file list): delete the framework folders listed above by hand.|An error occurred during the uninstall!"
@test "T1-087 --uninstall interaktívan: lista, kérdés; régi telepítésen és helper-hibánál megáll" {
  install_ok --platform claude
  run bash -c "printf '%s\n' '$PROJ' 4 n | '$INSTALL' --uninstall"
  assert_status 1
  assert_output_has "To be deleted (unchanged framework file)"
  assert_output_has "Uninstall aborted."
  [ -f "$PROJ/.claude/alespec-install.json" ]
  # a helper hibája (pl. jogosultság) nem marad csendben
  mkdir -p "$BATS_TEST_TMPDIR/bin"
  printf '#!/bin/sh\ncase " $* " in *" --uninstall "*) case " $* " in *" --plan "*) ;; *) exit 1 ;; esac ;; esac\nexec %s "$@"\n' "$(command -v python3)" > "$BATS_TEST_TMPDIR/bin/python3"
  chmod +x "$BATS_TEST_TMPDIR/bin/python3"
  run env PATH="$BATS_TEST_TMPDIR/bin:$PATH" "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "An error occurred during the uninstall!"
  run bash -c "printf '%s\n' '$PROJ' 4 y | '$INSTALL' --uninstall"
  assert_status 0
  assert_output_has "Uninstall complete."
  [ ! -e "$PROJ/.claude/alespec-install.json" ]
  install_ok --platform claude
  python3 -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d.pop("schema"); json.dump(d,open(p,"w"))' "$PROJ/.claude/alespec-install.json"
  run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Old installation (no file list): delete the framework folders listed above by hand."
  assert_output_has "If these folders also hold skills or agents of the project, save them first."
}

# @case T1-088
@test "T1-088 a forrás címe (source_url) hitelesítő adat nélkül kerül a nyilvántartásba" {
  ( cd "$SRC" && git init -q && git remote add origin "https://u:t0ken@example.invalid/x/ale-spec.git" )
  install_ok --platform claude
  [ "$(reg .claude/alespec-install.json "['source_url']")" = "https://example.invalid/x/ale-spec.git" ]
  ! grep -q "t0ken" "$PROJ/.claude/alespec-install.json"
}

# ── a Copilot munkamenet-beállítása: .github/copilot/settings.json ───────────────

# A settings.json egy kulcsa, és a nyilvántartás jelzőjének állapota.
csv() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get(sys.argv[2]))' "$PROJ/.github/copilot/settings.json" "$1"; }
csmark() { python3 -c 'import json,sys; print((json.load(open(sys.argv[1])).get("copilot_settings") or {}).get(sys.argv[2], {}).get("state"))' "$PROJ/.github/alespec-install.json" "$1"; }
cs_seed() { mkdir -p "$PROJ/.github/copilot"; printf '%s\n' "$1" > "$PROJ/.github/copilot/settings.json"; }

# @case T1-089 switches=--force platforms=copilot
@test "T1-089 Copilot: a reasoning-effort, a settings.json két kulcsa (a többi megmarad), a phase-effort.json; nem interaktívan --force nélkül megtart, jelöletlenül" {
  cs_seed '{"theme":"dark"}'
  install_ok --platform copilot
  grep -q '^reasoning-effort: ' "$PROJ/.github/agents/as-analyzer.agent.md"
  ! grep -q '^effort: ' "$PROJ/.github/agents/as-analyzer.agent.md"
  grep -q '^model: Claude Sonnet 5.5' "$PROJ/.github/agents/as-analyzer.agent.md"
  [ "$(csv model)" = "claude-haiku-5.5" ] && [ "$(csv effortLevel)" = "medium" ] && [ "$(csv theme)" = "dark" ]
  [ "$(csmark model)" = "framework" ]
  grep -q '"model": "claude-haiku-5.5"' "$PROJ/.github/scripts/phase-effort.json"
  cs_seed '{"model":"gpt-x","effortLevel":"medium","theme":"dark"}'
  run "$INSTALL" --platform copilot --path "$PROJ"
  assert_status 0
  assert_output_has "Different Copilot model: kept"
  [ "$(csv model)" = "gpt-x" ]
  [ "$(csmark model)" = "framework" ]
  run "$INSTALL" --platform copilot --path "$PROJ" --force
  assert_status 0
  [ "$(csv model)" = "claude-haiku-5.5" ]
}

# @case T1-090 switches=--on-copilot-settings,--force platforms=copilot
@test "T1-090 Copilot: --on-copilot-settings keep → tartós (project), a --force sem írja felül; a project és a nem project kulcs együtt --force-szal; overwrite mindkettőt" {
  install_ok --platform copilot
  cs_seed '{"model":"gpt-x","effortLevel":"medium"}'
  install_ok --platform copilot --on-copilot-settings keep
  [ "$(csmark model)" = "project" ] && [ "$(csv model)" = "gpt-x" ]
  cs_seed '{"model":"gpt-x","effortLevel":"low"}'
  run "$INSTALL" --platform copilot --path "$PROJ" --force
  assert_status 0
  assert_output_has "the project kept it earlier"
  [ "$(csv model)" = "gpt-x" ] && [ "$(csv effortLevel)" = "medium" ]
  run "$INSTALL" --platform copilot --path "$PROJ" --force --on-copilot-settings keep
  assert_status 0
  [ "$(csv model)" = "gpt-x" ]
  install_ok --platform copilot --on-copilot-settings overwrite
  [ "$(csv model)" = "claude-haiku-5.5" ] && [ "$(csmark model)" = "framework" ]
}

# @case T1-091 platforms=copilot
@test "T1-091 Copilot: a keret értéke két telepítés között változik → csendes frissítés; az --uninstall csak a keret értékét veszi ki, a kiürült fájlt törli" {
  install_ok --platform copilot
  python3 - "$PROJ" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1]); reg = p / ".github/alespec-install.json"; cs = p / ".github/copilot/settings.json"
d = json.loads(reg.read_text()); d["copilot_settings"]["model"]["value"] = "claude-old"; reg.write_text(json.dumps(d))
s = json.loads(cs.read_text()); s["model"] = "claude-old"; cs.write_text(json.dumps(s))
PY
  run "$INSTALL" --platform copilot --path "$PROJ"
  assert_status 0
  [ "$(csv model)" = "claude-haiku-5.5" ]
  run "$INSTALL" --uninstall --platform copilot --path "$PROJ"
  assert_status 0
  [ ! -e "$PROJ/.github/copilot/settings.json" ]
  install_ok --platform copilot
  cs_seed '{"model":"gpt-x","effortLevel":"medium"}'
  install_ok --platform copilot --on-copilot-settings keep
  run "$INSTALL" --uninstall --platform copilot --path "$PROJ"
  assert_status 0
  [ "$(csv model)" = "gpt-x" ] && [ "$(csv effortLevel)" = "None" ]
}

# @case T1-092 errors="Installation aborted." platforms=copilot
@test "T1-092 Copilot interaktívan: eltérő modell → kérdés; k = megtartás (project), o = felülírás" {
  install_ok --platform copilot
  cs_seed '{"model":"gpt-x","effortLevel":"medium"}'
  run bash -c "printf '%s\n' '$PROJ' 6 '' '' '' '' k | '$INSTALL'"
  assert_status 0
  [ "$(csv model)" = "gpt-x" ] && [ "$(csmark model)" = "project" ]
  run bash -c "printf '%s\n' '$PROJ' 6 '' '' '' '' o | '$INSTALL'"
  assert_status 0
  [ "$(csv model)" = "claude-haiku-5.5" ]
  cs_seed '{"model":"gpt-x","effortLevel":"medium"}'
  run bash -c "printf '%s\n' '$PROJ' 6 '' '' '' '' x | '$INSTALL'"
  assert_status 1
  assert_output_has "Installation aborted."
}

# @case T1-093 switches=--on-copilot-settings errors="--on-copilot-settings is missing its value.|Unknown --on-copilot-settings value"
@test "T1-093 --on-copilot-settings: hiányzó és ismeretlen érték" {
  run "$INSTALL" --platform copilot --path "$PROJ" --on-copilot-settings
  assert_status 2
  assert_output_has "--on-copilot-settings is missing its value."
  run "$INSTALL" --platform copilot --path "$PROJ" --on-copilot-settings maybe
  assert_status 2
  assert_output_has "Unknown --on-copilot-settings value"
}

# ── a nyilvántartás nélküli régi telepítés és az életút platformonként ───────────

# A projekt fájljainak hash-e a nyilvántartások nélkül (az `installed_at` minden telepítéskor változik).
tree_hash() { (cd "$PROJ" && find . -path ./.git -prune -o -type f ! -name alespec-install.json -exec sha256sum {} + | sort); }

# @case T1-094 switches=--uninstall errors="Old installation (no file list): delete the framework folders listed above, then install again.|Old installation (no file list): delete the framework folders listed above by hand.|Nothing to remove:" platforms=claude,codex,antigravity,copilot
@test "T1-094 nyilvántartás nélküli régi telepítés: legalább 5 keretfájl → régi telepítés; küszöb alatt ütközés; közös mappa; Copilot fájlmintája" {
  # (a) a mai telepítés, a nyilvántartás törölve → a telepítés régi telepítésnek látja, semmit nem ír
  install_ok --platform claude
  rm "$PROJ/.claude/alespec-install.json"
  before="$(tree_hash)"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "the platform has no registry, but its framework folders hold"
  assert_output_has "If these folders also hold skills or agents of the project, save them first."
  assert_output_has "Old installation (no file list): delete the framework folders listed above, then install again."
  assert_output_has ".claude/skills"
  # (b) az eltávolítás is: régi telepítés, nem „nincs telepítés”; semmit nem töröl
  run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "If these folders also hold skills or agents of the project"
  assert_output_has "Old installation (no file list): delete the framework folders listed above by hand."
  [ "$(tree_hash)" = "$before" ]
  # (c) négy saját, keret-nevű fájl nyilvántartás nélkül: a küszöb alatt ütköző fájlok
  rm -rf "$PROJ"/.claude "$PROJ"/.ci "$PROJ"/.alespec-*
  mkdir -p "$PROJ/.claude/agents" "$PROJ/.claude/scripts"
  for f in agents/as-reviewer.md agents/as-researcher.md scripts/phase-commit.py scripts/cycle-status.py; do
    echo "saját" > "$PROJ/.claude/$f"
  done
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Conflicting files"
  run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Nothing to remove:"
  # (d) régi codex (nyilvántartás nélkül) egy mai antigravity mellett: a közös .agents/skills
  # nincs a törlendők között, egy sor megnevezi
  rm -rf "$PROJ"/.claude "$PROJ"/.alespec-*
  OTHER="$BATS_TEST_TMPDIR/other"
  mkdir -p "$OTHER"
  run "$INSTALL" --platform codex --path "$OTHER"
  assert_status 0
  install_ok --platform antigravity
  cp -r "$OTHER/.codex" "$PROJ/.codex"
  rm "$PROJ/.codex/alespec-install.json"
  # a --force csak a telepítő közös-mappa kizárását lépi át (T1-086); a régi telepítést nem
  run "$INSTALL" --platform codex --path "$PROJ" --force
  assert_status 1
  assert_output_has "${PROJ}/.agents/skills also belongs to another installed platform (antigravity) — do not delete it."
  assert_output_has "- ${PROJ}/.codex/agents"
  ! printf '%s' "$output" | grep -q -- "- ${PROJ}/.agents/skills$"
  # (e) Copilot nyilvántartás nélkül: a keret instruction-fájljai fájlmintaként, a saját nem
  rm -rf "$PROJ"/.codex "$PROJ"/.agents "$PROJ"/.alespec-*
  rm -rf "$OTHER"; mkdir -p "$OTHER"
  run "$INSTALL" --platform copilot --path "$OTHER"
  assert_status 0
  mkdir -p "$PROJ/.github/scripts" "$PROJ/.github/instructions"
  for f in phase-commit.py cycle-status.py lang_keys.py doc_parsers.py alespec-version.py; do
    cp "$OTHER/.github/scripts/$f" "$PROJ/.github/scripts/$f"
  done
  for n in x y; do
    printf -- '---\ndescription: "alespec — régi skill"\n---\n' > "$PROJ/.github/instructions/as-$n.instructions.md"
  done
  echo "a projekt saját szabálya" > "$PROJ/.github/instructions/sajat.instructions.md"
  run "$INSTALL" --platform copilot --path "$PROJ"
  assert_status 1
  assert_output_has "- ${PROJ}/.github/instructions/as-*.instructions.md"
  assert_output_has "- ${PROJ}/.github/scripts"
  ! printf '%s' "$output" | grep -q "sajat.instructions.md"
}

# A platform scripts-mappája a teszt projektjében.
scripts_dir() { case "$1" in claude) echo .claude ;; codex) echo .codex ;; antigravity*) echo .agents ;; cursor) echo .cursor ;; copilot) echo .github ;; esac; }

# @case T1-095 switches=--uninstall,--force platforms=claude,codex,antigravity,antigravity-legacy,cursor,copilot
@test "T1-095 az életút minden platformon: üres telepítés, változatlan újratelepítés, eltávolítás meglévő és nem létező telepítésről, nyilvántartás nélküli régi telepítés" {
  for p in claude codex antigravity antigravity-legacy cursor copilot; do
    rm -rf "$PROJ"; mkdir -p "$PROJ/specs"; echo "saját" > "$PROJ/specs/notes.md"
    force=(); [ "$p" = "antigravity-legacy" ] && force=(--force)
    d="$(scripts_dir "$p")"
    # 1. üres projektbe
    run "$INSTALL" --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 0
    [ "$(reg "$d/alespec-install.json" "['schema']")" = "2" ]
    run python3 "$PROJ/$d/scripts/alespec-version.py" --verify
    assert_status 0
    # 2. változatlan újratelepítés: kérdés, módosított és ütköző fájl nélkül, a fa és a lista azonos
    before="$(tree_hash)"
    files="$(reg "$d/alespec-install.json" "['files']")"
    run "$INSTALL" --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 0
    ! printf '%s' "$output" | grep -q "Locally modified\|Conflicting files\|Overwritten"
    [ "$(tree_hash)" = "$before" ]
    [ "$(reg "$d/alespec-install.json" "['files']")" = "$files" ]
    # 3. eltávolítás: a lista minden fájlja és a nyilvántartás eltűnt, a projekt fájljai maradtak
    cp "$PROJ/$d/alespec-install.json" "$BATS_TEST_TMPDIR/reg-$p.json"
    run "$INSTALL" --uninstall --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 0
    [ ! -e "$PROJ/$d/alespec-install.json" ]
    run python3 -c 'import json,os,sys; left=[f for f in json.load(open(sys.argv[1]))["files"] if os.path.lexists(os.path.join(sys.argv[2], f))]; print("maradt:", left); sys.exit(1 if left else 0)' "$BATS_TEST_TMPDIR/reg-$p.json" "$PROJ"
    assert_status 0
    grep -qx "saját" "$PROJ/specs/notes.md"
    # 4. eltávolítás, ahol nincs telepítés: a 3. után, és egy érintetlen üres projektben
    before="$(tree_hash)"
    run "$INSTALL" --uninstall --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 1
    assert_output_has "Nothing to remove:"
    [ "$(tree_hash)" = "$before" ]
    EMPTY="$BATS_TEST_TMPDIR/empty-$p"; mkdir -p "$EMPTY"
    run "$INSTALL" --uninstall --platform "$p" --path "$EMPTY" "${force[@]}"
    assert_status 1
    assert_output_has "Nothing to remove:"
    [ -z "$(ls -A "$EMPTY")" ]
    # 5. nyilvántartás nélküli régi telepítés: a telepítés és az eltávolítás is megáll, semmit nem ír
    run "$INSTALL" --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 0
    rm "$PROJ/$d/alespec-install.json"
    before="$(tree_hash)"
    run "$INSTALL" --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 1
    assert_output_has "Old installation (no file list): delete the framework folders listed above, then install again."
    assert_output_has "If these folders also hold skills or agents of the project"
    run "$INSTALL" --uninstall --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 1
    assert_output_has "Old installation (no file list): delete the framework folders listed above by hand."
    [ "$(tree_hash)" = "$before" ]
  done
}

# @case T1-097 switches=--force platforms=claude
@test "T1-097 .gitignore: a .alespec-docs/ gitignore-olt, egyszer — újratelepítés után sem kétszer" {
  install_ok --platform claude
  [ -d "$PROJ/.alespec-docs" ]
  [ "$(grep -cx '.alespec-docs/\*' "$PROJ/.gitignore")" = "1" ]
  run "$INSTALL" --platform claude --path "$PROJ" --force
  assert_status 0
  [ "$(grep -cx '.alespec-docs/\*' "$PROJ/.gitignore")" = "1" ]
}

# @case T1-098
@test "T1-098 interaktív: a régi magyar válaszbetűk is elfogadva (t = megtartás, i = igen)" {
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' t | '$INSTALL'"
  assert_status 0
  assert_output_has "Kept (locally modified framework file): .claude/skills/as-version/SKILL.md"
  grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
  run bash -c "printf '%s\n' '$PROJ' 4 i | '$INSTALL' --uninstall"
  assert_status 0
  assert_output_has "Uninstall complete."
  [ ! -e "$PROJ/.claude/alespec-install.json" ]
}

# @case T1-096 switches=--path,--uninstall platforms=claude,codex
@test "T1-096 history: a --path-os telepítés is a listára kerül, legutóbbiként; ALESPEC_NO_HISTORY=1 mellett nem; az --uninstall az utolsó ágens után leveszi" {
  rm -f "$SRC/history"
  install_ok --platform claude
  [ ! -e "$SRC/history" ]
  printf 'LAST_PROJECT_PATH=/valahol/mashol\nLAST_PLATFORM=codex\n' > "$SRC/history"
  ALESPEC_NO_HISTORY= run "$INSTALL" --platform claude --path "$PROJ" --force
  assert_status 0
  grep -q '^PROJECT=/valahol/mashol$' "$SRC/history"
  grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  grep -q "^LAST=$PROJ\$" "$SRC/history"
  ! grep -q '^LAST_PROJECT_PATH=' "$SRC/history"
  ALESPEC_NO_HISTORY= run "$INSTALL" --platform codex --path "$PROJ"
  assert_status 0
  # az első eltávolítás után marad ágens: a lista marad; az utolsó után lekerül
  ALESPEC_NO_HISTORY= run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 0
  grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  ALESPEC_NO_HISTORY= run "$INSTALL" --uninstall --platform codex --path "$PROJ"
  assert_status 0
  ! grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  grep -q '^LAST=/valahol/mashol$' "$SRC/history"
}

# ── a gépen lévő telepítések: a nyitó kérdés, a 2-es fa, a 3-as választás, --update-all ──

# Két telepített projekt a listán (a `PROJ` claude, gyakorló módban; a `PROJ2` cursor, hu/hu).
two_projects() {
  PROJ2="${BATS_TEST_TMPDIR}/proj2"
  mkdir -p "${PROJ2}"
  ALESPEC_NO_HISTORY= run "$INSTALL" --platform claude --path "$PROJ" --training-mode
  assert_status 0
  ALESPEC_NO_HISTORY= run "$INSTALL" --platform cursor --path "$PROJ2" --prompt-lang hu --project-lang hu
  assert_status 0
}

# A menü a leütésekkel (átirányított bemenet: `ALESPEC_KEYS_FROM_STDIN=1`).
menu() {
  run bash -c "printf '$1' | ALESPEC_NO_HISTORY= ALESPEC_KEYS_FROM_STDIN=1 '$INSTALL'"
}

# @case T1-124 platforms=claude
@test "T1-124 nyitó kérdés: üres listánál nincs; csak törölt útvonalnál egyszer kiírja, és nincs kérdés" {
  rm -f "$SRC/history"
  menu "$PROJ\n4\n\n\n\n\n"
  assert_status 0
  [[ "$output" != *"Step 0"* ]]
  printf 'PROJECT=%s\nLAST=%s\n' "$PROJ/torolve" "$PROJ/torolve" > "$SRC/history"
  menu "q\n"
  assert_output_has "$PROJ/torolve: -> deleted"
  [[ "$output" != *"Step 0"* ]]
  ! grep -q torolve "$SRC/history"
}

# @case T1-125 platforms=claude,cursor errors="No input — cancelled."
@test "T1-125 a 2-es fa: ↑/↓, szóköz, Enter; Esc és b vissza; q kilép; üres pipával nem indul; csak a kipipált frissül" {
  two_projects
  menu '2\nb2\n\0332\nq'
  assert_status 0
  assert_output_has "Step 0: ale-spec is already installed on this machine"
  assert_output_has "update the existing installations in bulk (settings unchanged)"
  assert_output_has "Every agent in every folder keeps its ale-spec installation settings. To change them, choose option 3 in the previous menu."
  assert_output_has "Esc or b = back to the previous menu, q = quit."
  assert_output_has "[x] all"
  assert_output_has "claude: "
  assert_output_has "training mode"
  assert_output_has "project: hu"
  assert_output_has "Cancelled — nothing was installed."
  [ "$(printf '%s' "$output" | grep -c 'Step 0:')" -eq 3 ]
  # az all pipája le, Enter: nincs mit indítani; le a PROJ2 ágensére, pipa, Enter
  menu '2\n \n\033[B\033[B\033[B\033[B \n'
  assert_status 0
  assert_output_has "Nothing is ticked."
  assert_output_has "1 updated, 0 skipped"
  assert_output_has "$PROJ2 · cursor"
  [[ "$output" != *"$PROJ · claude"* ]]
  run bash -c "printf '' | ALESPEC_NO_HISTORY= ALESPEC_KEYS_FROM_STDIN=1 '$INSTALL'"
  assert_status 1
  assert_output_has "No input — cancelled."
}

# @case T1-126 platforms=cursor
@test "T1-126 a 3-as pont: az ágens beállításai az alapértékek, útvonal-kérdés nélkül; a „megadom az útvonalat” sor üres kérdéssel" {
  two_projects
  menu '3\n\033[B\033[B\033[B\n\n\n\n\n'
  assert_status 0
  assert_output_has "Target project: $PROJ2 · platform: cursor"
  assert_output_has "Hungarian [default]"
  [[ "$output" != *"Step 1: Project folder"* ]]
  grep -q '"prompt_lang": "hu"' "$PROJ2/.cursor/alespec-install.json"
  grep -q '"project_lang": "hu"' "$PROJ2/.cursor/alespec-install.json"
  menu '3\n\033[A\nq\n'
  assert_output_has "not on the list — I'll enter the project path"
  assert_output_has "Step 1: Project folder"
  [[ "$output" != *"Last installation location"* ]]
}

# @case T1-127 switches=--update-all,--path platforms=claude,cursor
@test "T1-127 --update-all: mindenki a saját beállításaival (a gyakorló mód marad); ütközés kimarad, összesít; --path csak azt a projektet" {
  two_projects
  printf '# helyben\n' >> "$PROJ2/.cursor/agents/$(ls "$PROJ2/.cursor/agents" | head -1)"
  ALESPEC_NO_HISTORY= run "$INSTALL" --update-all
  assert_status 1
  assert_output_has "1 updated, 1 skipped"
  assert_output_has "$PROJ2 · cursor: conflict — run option 3"
  grep -q '"training_mode": true' "$PROJ/.claude/alespec-install.json"
  ALESPEC_NO_HISTORY= run "$INSTALL" --update-all --path "$PROJ"
  assert_status 0
  assert_output_has "1 updated, 0 skipped"
  [[ "$output" != *"$PROJ2"* ]]
}

# @case T1-128 switches=--update-all errors="--update-all keeps the settings of every installation"
@test "T1-128 --update-all más telepítési kapcsolóval: megáll" {
  run "$INSTALL" --update-all --platform claude
  assert_status 2
  assert_output_has "--update-all keeps the settings of every installation: it can only be combined with --path."
  run "$INSTALL" --update-all --training-mode
  assert_status 2
}

# ── a git-szolgáltató: kapcsoló, nyilvántartás, öröklés, a .ci/ bedrótozása ────

# A projekt minden fájljának hash-e, a nyilvántartásokkal együtt (a „semmi nem íródott” próbához).
full_hash() { (cd "$PROJ" && find . -path ./.git -prune -o -type f -exec sha256sum {} + | sort); }

# A helper csak olvasó lekérdezése (`PROVIDER inherited=… ci=… ci_agent=…`).
provider_query() { python3 "$SRC/prompts/scripts/install-helper.py" --print-git-provider "$PROJ" "$1"; }

# @case T1-099 switches=--git-provider errors="--git-provider is missing its value.|Azure DevOps is not implemented yet.|Unknown git provider:" platforms=claude
@test "T1-099 --git-provider: minden érték a nyilvántartásba; azure, ismeretlen és hiányzó érték → exit 2" {
  for v in github gitlab bitbucket-cloud bitbucket-server local; do
    install_ok --platform claude --force --git-provider "$v"
    [ "$(reg .claude/alespec-install.json "['git_provider']")" = "$v" ]
  done
  rm -rf "$PROJ"/.claude "$PROJ"/.alespec-*
  run "$INSTALL" --platform claude --path "$PROJ" --git-provider azure
  assert_status 2
  assert_output_has "Azure DevOps is not implemented yet."
  run "$INSTALL" --platform claude --path "$PROJ" --git-provider gitea
  assert_status 2
  assert_output_has "Unknown git provider: 'gitea'. Possible: github, gitlab, bitbucket-cloud, bitbucket-server, local."
  run "$INSTALL" --platform claude --path "$PROJ" --git-provider
  assert_status 2
  assert_output_has "--git-provider is missing its value."
  [ ! -e "$PROJ/.claude" ]
}

# @case T1-100 switches=--git-provider,--sdd-mode,--ci-agent ci=claude-code platforms=claude
@test "T1-100 kapcsoló nélkül nincs git_provider kulcs, üres CI_PROVIDER; gitlab-bal a három belépőben gitlab" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  [ "$(reg .claude/alespec-install.json "['git_provider'] if 'git_provider' in d else 'nincs'")" = "nincs" ]
  [ "$(grep -c '^CI_PROVIDER=""$' "$PROJ"/.ci/*.sh | grep -c ':1$')" = "3" ]
  assert_output_has "Git provider: not decided"
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  [ "$(cat "$PROJ"/.ci/*.sh | grep -c '^CI_PROVIDER="gitlab"$')" = "3" ]
  assert_output_has "Git provider: GitLab"
  # a kulcs a helyén: a project_lang után
  python3 -c 'import json,sys; k=list(json.load(open(sys.argv[1]))); assert k.index("git_provider")==k.index("project_lang")+1, k' \
    "$PROJ/.claude/alespec-install.json"
}

# @case T1-101 switches=--git-provider,--sdd-mode,--ci-agent errors="Centralized SDD needs GitHub or GitLab as the git provider" ci=claude-code platforms=claude
@test "T1-101 központosított út csak GitHub/GitLab mellett: kapcsolóval és örökölt értékkel is exit 2, írás nélkül" {
  for v in local bitbucket-cloud bitbucket-server; do
    run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent claude-code --git-provider "$v"
    assert_status 2
    assert_output_has "Centralized SDD needs GitHub or GitLab as the git provider (got: $v)."
  done
  [ ! -e "$PROJ/.claude" ]
  install_ok --platform claude --git-provider local
  before="$(full_hash)"
  run "$INSTALL" --platform claude --path "$PROJ" --force --sdd-mode centralized --ci-agent claude-code
  assert_status 2
  assert_output_has "Centralized SDD needs GitHub or GitLab as the git provider (got: local)."
  assert_output_has "The value was kept from the previous installation. Give --git-provider github|gitlab."
  [ "$(full_hash)" = "$before" ]
}

# @case T1-102 switches=--git-provider,--force ci=claude-code platforms=claude
@test "T1-102 öröklés: kapcsoló nélküli újratelepítés megtartja (a .ci/-ben is), a kapcsoló felülírja" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "gitlab" ]
  [ "$(cat "$PROJ"/.ci/*.sh | grep -c '^CI_PROVIDER="gitlab"$')" = "3" ]
  assert_output_has "Git provider: GitLab (kept from the previous installation)"
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code --git-provider github
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "github" ]
  [ "$(cat "$PROJ"/.ci/*.sh | grep -c '^CI_PROVIDER="github"$')" = "3" ]
}

# @case T1-103 switches=--git-provider ci=claude-code platforms=claude,cursor
@test "T1-103 egy projekt, egy szolgáltató: a második platform örököl, a kapcsoló minden nyilvántartást átír" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  install_ok --platform cursor --sdd-mode centralized --ci-agent claude-code
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "gitlab" ]
  install_ok --platform cursor --force --sdd-mode centralized --ci-agent claude-code --git-provider github
  assert_output_has ".claude/alespec-install.json: git_provider gitlab → github"
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "github" ]
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "github" ]
  # az első platform kapcsoló nélküli frissítése nem írja vissza
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code
  [ "$(cat "$PROJ"/.ci/*.sh | grep -c '^CI_PROVIDER="github"$')" = "3" ]
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "github" ]
  # kézzel átírt eltérő érték: a kapcsoló nélküli frissítés a sajátjára írja, egy sorral
  sed -i 's/"git_provider": "github"/"git_provider": "gitlab"/' "$PROJ/.cursor/alespec-install.json"
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code
  assert_output_has ".cursor/alespec-install.json: git_provider gitlab → github"
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "github" ]
}

# @case T1-104 switches=--git-provider platforms=claude,copilot,cursor
@test "T1-104 szolgáltató nélküli futás a többi nyilvántartáshoz nem nyúl; ellentmondó értékeknél nincs öröklés" {
  install_ok --platform claude
  before="$(sha256sum < "$PROJ/.claude/alespec-install.json")"
  install_ok --platform copilot
  [ "$(sha256sum < "$PROJ/.claude/alespec-install.json")" = "$before" ]
  # ellentmondás csak kézzel áll elő
  install_ok --platform claude --force --git-provider gitlab
  sed -i 's/"git_provider": "gitlab"/"git_provider": "github"/' "$PROJ/.github/alespec-install.json"
  install_ok --platform cursor
  assert_output_has "the registries of the project name different git providers (github, gitlab)"
  [ "$(reg .cursor/alespec-install.json "['git_provider'] if 'git_provider' in d else 'nincs'")" = "nincs" ]
}

# @case T1-105 switches=--uninstall,--git-provider platforms=claude,copilot
@test "T1-105 eltávolítás után: egy platformnál nincs öröklés, két platformnál a megmaradtból örököl" {
  install_ok --platform claude --git-provider gitlab
  run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 0
  install_ok --platform claude
  [ "$(reg .claude/alespec-install.json "['git_provider'] if 'git_provider' in d else 'nincs'")" = "nincs" ]
  install_ok --platform claude --force --git-provider gitlab
  install_ok --platform copilot
  [ "$(reg .github/alespec-install.json "['git_provider']")" = "gitlab" ]
  run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 0
  install_ok --platform claude
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "gitlab" ]
}

# @case T1-106 switches=--git-provider,--sdd-mode errors="The .ci/ folder of a centralized installation of another platform is wired to|The .ci/ folder of a centralized installation of another platform needs GitHub or GitLab:" ci=claude-code platforms=claude,copilot
@test "T1-106 egy másik platform központosított .ci/-je mellett: izoláltan eltérő vagy local érték → exit 2, írás nélkül; kapcsoló nélkül átmegy" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  install_ok --platform copilot --sdd-mode centralized --ci-agent claude-code
  before="$(full_hash)"
  run "$INSTALL" --platform copilot --path "$PROJ" --force --git-provider github
  assert_status 2
  assert_output_has "The .ci/ folder of a centralized installation of another platform is wired to gitlab: an isolated installation cannot switch it to github."
  assert_output_has "Reinstall centralized: --sdd-mode centralized --ci-agent claude-code --git-provider github"
  [ "$(full_hash)" = "$before" ]
  run "$INSTALL" --platform copilot --path "$PROJ" --force --git-provider local
  assert_status 2
  assert_output_has "needs GitHub or GitLab: local cannot be chosen next to it."
  assert_output_has "first reinstall the platform(s) holding .ci/ as isolated"
  [ "$(full_hash)" = "$before" ]
  # a „még egy platform” út: kapcsolók nélkül átmegy, a .ci/ bájtra változatlan
  ci_before="$(cat "$PROJ"/.ci/*.sh | sha256sum)"
  install_ok --platform cursor
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "gitlab" ]
  [ "$(cat "$PROJ"/.ci/*.sh | sha256sum)" = "$ci_before" ]
}

# @case T1-107 switches=--git-provider,--sdd-mode ci=claude-code platforms=claude,copilot
@test "T1-107 sor nélküli és üres CI_PROVIDER mellett az eltérő github átmegy, a local nem; egyplatformos .ci/ izoláltan törlődik" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  install_ok --platform copilot --git-provider github
  [ "$(reg .github/alespec-install.json "['git_provider']")" = "github" ]
  run "$INSTALL" --platform copilot --path "$PROJ" --force --git-provider local
  assert_status 2
  # a list26 előtti .ci/: nincs CI_PROVIDER sor
  sed -i '/^CI_PROVIDER=/d' "$PROJ/.ci/ci-run-review-merge.sh"
  install_ok --platform copilot --force --git-provider gitlab
  run "$INSTALL" --platform copilot --path "$PROJ" --force --git-provider bitbucket-server
  assert_status 2
  # egyplatformos központosított gitlab, izoláltan bitbucket-cloud: a .ci/ törlődik, nincs mitől eltérni
  rm -rf "$PROJ"; mkdir -p "$PROJ"
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  install_ok --platform claude --force --git-provider bitbucket-cloud
  [ ! -e "$PROJ/.ci" ]
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "bitbucket-cloud" ]
}

# @case T1-108 ci=claude-code platforms=claude,copilot
@test "T1-108 --print-git-provider: az örökölt érték, és a .ci/ értékei csak egy másik platform .ci/-je mellett" {
  run provider_query claude
  [ "$output" = "PROVIDER inherited= ci= ci_agent=" ]
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  run provider_query claude
  [ "$output" = "PROVIDER inherited=gitlab ci= ci_agent=" ]
  run provider_query copilot
  [ "$output" = "PROVIDER inherited=gitlab ci=gitlab ci_agent=claude-code" ]
  sed -i '/^CI_PROVIDER=/d' "$PROJ/.ci/ci-run-review-merge.sh"
  run provider_query copilot
  [ "$output" = "PROVIDER inherited=gitlab ci= ci_agent=claude-code" ]
}

# @case T1-109 platforms=claude
@test "T1-109 interaktív szolgáltató-menü: Enter = nincs döntés; a szürke Azure újrakérdez; Enter a korábbi értéket tartja" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Enter: [default] not decided now"
  [ "$(reg .claude/alespec-install.json "['git_provider'] if 'git_provider' in d else 'nincs'")" = "nincs" ]
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 6 9 2 '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Not implemented yet."
  assert_output_has "Please choose a number from 1 to 6, or press Enter."
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "gitlab" ]
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Enter: [default: keep gitlab]"
  assert_output_has "Git provider: GitLab (kept from the previous installation)"
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "gitlab" ]
}

# @case T1-110 platforms=claude
@test "T1-110 interaktív: local mellett a 2/d központosított sora szürke, nem választható" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 5 2 '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Centralized — needs GitHub or GitLab (the git provider: Local (no PR))"
  assert_output_has "Centralized SDD needs GitHub or GitLab — choose 1"
  [ ! -e "$PROJ/.ci" ]
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "local" ]
}

# @case T1-111 ci=claude-code platforms=claude,copilot
@test "T1-111 interaktív, egy másik platform .ci/-je mellett: local azonnal exit 2; eltérő github izoláltan exit 2, központosítottan átmegy" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  before="$(full_hash)"
  run bash -c "printf '%s\n' '$PROJ' 6 '' '' 5 | '$INSTALL'"
  assert_status 2
  assert_output_has "needs GitHub or GitLab: local cannot be chosen next to it."
  run bash -c "printf '%s\n' '$PROJ' 6 '' '' 1 '' | '$INSTALL'"
  assert_status 2
  assert_output_has "is wired to gitlab: an isolated installation cannot switch it to github."
  [ "$(full_hash)" = "$before" ]
  run bash -c "printf '%s\n' '$PROJ' 6 '' '' 1 2 1 1 '' | '$INSTALL'"
  assert_status 0
  [ "$(cat "$PROJ"/.ci/*.sh | grep -c '^CI_PROVIDER="github"$')" = "3" ]
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "github" ]
}

# @case T1-112 errors="An error occurred while reading the previous installation!" platforms=claude
@test "T1-112 a korábbi telepítés lekérdezése hibával: exit 1, írás nélkül" {
  printf 'import sys\nsys.exit(3)\n' > "$SRC/prompts/scripts/install-helper.py"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "An error occurred while reading the previous installation!"
  [ -z "$(ls -A "$PROJ")" ]
}

# ── gyakorló mód (--training-mode) ───────────────────────────────────────────

# @case T1-113 switches=--training-mode platforms=claude
@test "T1-113 --training-mode: a nyolc skill a gyakorló változat, a nyilvántartás kulcsa, az ON sor" {
  install_ok --platform claude --prompt-lang hu --project-lang hu --training-mode
  assert_output_has "TRAINING MODE — DO NOT USE IN PRODUCTION. 02–05, quick-flow, 07-validate and validate-quick-flow are the short training versions (the model decides instead of asking"
  # a sor a nyitóképernyőn (a „Welcome” blokk alatt) és az összefoglalóban is áll
  [ "$(printf '%s\n' "$output" | grep -c 'TRAINING MODE — DO NOT USE IN PRODUCTION')" -ge 2 ]
  for s in as-02-write-spec as-03a-write-code-plan as-03b-write-test-plan as-04-write-tasks as-quick-flow \
           as-05-analyze as-07-validate as-validate-quick-flow; do
    grep -q 'alespec:training-version' "$PROJ/.claude/skills/$s/SKILL.md"
  done
  ! grep -q 'alespec:training-version' "$PROJ/.claude/skills/as-06-implement/SKILL.md"
  grep -q '"training_mode": true' "$PROJ/.claude/alespec-install.json"
  python3 "$PROJ/.claude/scripts/alespec-version.py" | grep -q '(training mode)'
}

# @case T1-114 switches=--training-mode,--sdd-mode errors="--training-mode with --sdd-mode centralized only works with --ci-agent none" ci=claude-code
@test "T1-114 --training-mode + centralized CI-ágenssel → exit 2, írás nélkül" {
  run "$INSTALL" --platform claude --path "$PROJ" --training-mode --sdd-mode centralized --ci-agent claude-code --git-provider github
  assert_status 2
  assert_output_has "--training-mode with --sdd-mode centralized only works with --ci-agent none (ale-spec does not run on CI)."
  [ -z "$(ls -A "$PROJ")" ]
}

# @case T1-115 switches=--training-mode platforms=claude
@test "T1-115 újratelepítés kapcsoló nélkül: a teljes változat vissza, az OFF sor, a kulcs nincs" {
  install_ok --platform claude --training-mode
  install_ok --platform claude --force
  assert_output_has "Training mode: OFF — the full 02–05, quick-flow, 07-validate and validate-quick-flow are installed again"
  ! grep -q 'alespec:training-version' "$PROJ/.claude/skills/as-05-analyze/SKILL.md"
  ! grep -q 'alespec:training-version' "$PROJ/.claude/skills/as-02-write-spec/SKILL.md"
  ! grep -q 'training_mode' "$PROJ/.claude/alespec-install.json"
}

# @case T1-117 switches=--training-mode platforms=claude
@test "T1-117 --training-mode interaktívan: a nyelvekre és a ciklusvégre is kérdez (Enter = izolált)" {
  run bash -c "printf '%s\n' '$PROJ' 4 2 3 '' '' '' | '$INSTALL' --training-mode"
  assert_status 0
  assert_output_has "Which language should the PROMPTS be in?"
  assert_output_has "Which language should the PROJECT be in?"
  # a projekt-nyelv: 1) English [default] · 2) Hungarian; a tervezettek szürkén, sorszám nélkül —
  # a 3 nem választható (figyelmeztet, újra kérdez), az Enter az angol
  assert_output_has "1) English [default]"
  assert_output_has "Polish   (coming soon)"
  assert_output_has "German   (coming soon)"
  assert_output_has "Spanish  (coming soon)"
  # a szürke sorok mindkét nyelvi menüben (prompt és projekt), a lengyel az utolsó
  [ "$(printf '%s\n' "$output" | grep -c 'Polish   (coming soon)')" -eq 2 ]
  [ "$(printf '%s\n' "$output" | grep -o 'German   (coming soon)\|Spanish  (coming soon)\|Polish   (coming soon)' | head -3 | tr '\n' '|')" = "German   (coming soon)|Spanish  (coming soon)|Polish   (coming soon)|" ]
  assert_output_has "Please choose 1 or 2."
  assert_output_has "How does a cycle close?"
  grep -q '"prompt_lang": "hu"' "$PROJ/.claude/alespec-install.json"
  grep -q '"project_lang": "en"' "$PROJ/.claude/alespec-install.json"
  grep -q '"training_mode": true' "$PROJ/.claude/alespec-install.json"
  [ ! -d "$PROJ/.ci" ]
}

# @case T1-116 switches=--training-mode platforms=claude
@test "T1-116 --training-mode --sdd-mode nélkül: nincs ciklusvég-menü, izolált" {
  run "$INSTALL" --platform claude --path "$PROJ" --training-mode < /dev/null
  assert_status 0
  [[ "$output" != *"How does a cycle close?"* ]]
  [ ! -d "$PROJ/.ci" ]
  grep -q '"training_mode": true' "$PROJ/.claude/alespec-install.json"
}

# @case T1-123 switches=--default-agent platforms=claude,copilot errors="Unknown default agent:|is not installed in this project|--default-agent is missing its value."
@test "T1-123 --default-agent: a választás az agent.local.env-be (nem követett); érvénytelen → exit 2; nem telepített → exit 1; interaktívan csak második platformnál kérdez" {
  run "$INSTALL" --platform claude --path "$PROJ" --default-agent bogus
  assert_status 2
  assert_output_has "Unknown default agent: 'bogus'"
  run "$INSTALL" --platform claude --path "$PROJ" --default-agent
  assert_status 2
  assert_output_has "--default-agent is missing its value."
  run "$INSTALL" --platform claude --path "$PROJ" --default-agent copilot
  assert_status 1
  assert_output_has "--default-agent copilot is not installed in this project"
  [ ! -e "$PROJ/.alespec-env/agent.local.env" ]
  # egy platform: nincs kérdés, és nincs fájl
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  [[ "$output" != *"The default agent of ./alespec"* ]]
  [ ! -e "$PROJ/.alespec-env/agent.local.env" ]
  # a nyilvántartásban a ci_agent kulcs (a ./alespec modellje)
  [ "$(reg .claude/alespec-install.json "['ci_agent']['model']")" = "$(python3 -c "import json;print(json.load(open('$SRC/prompts/models.json'))['claude']['ci_agent']['model'])")" ]
  # második platform nem interaktívan: a választás a fájlba, a .gitignore-ba a sor
  run "$INSTALL" --platform copilot --path "$PROJ" --default-agent copilot
  assert_status 0
  assert_output_has "Default agent of ./alespec: copilot"
  grep -qx 'ALESPEC_DEFAULT_AGENT=copilot' "$PROJ/.alespec-env/agent.local.env"
  grep -qx '.alespec-env/agent.local.env' "$PROJ/.gitignore"
  # interaktívan, két platformmal: kérdez; az Enter a mentett választás (copilot), az 1 a telepítendő
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' 1 | '$INSTALL'"
  assert_status 0
  assert_output_has "The default agent of ./alespec"
  grep -qx 'ALESPEC_DEFAULT_AGENT=claude' "$PROJ/.alespec-env/agent.local.env"
  [ "$(grep -c ALESPEC_DEFAULT_AGENT "$PROJ/.alespec-env/agent.local.env")" = "1" ]
}
