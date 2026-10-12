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
  [ -f "$PROJ/.claude/agents/reviewer.md" ]
  [ -f "$PROJ/.claude/scripts/lang-keys.json" ]
  [ ! -d "$PROJ/.ci" ]
}

# @case T1-002 switches=--platform errors="A --platform után hiányzik az érték."
@test "T1-002 --platform érték nélkül → exit 2" {
  run "$INSTALL" --platform
  assert_status 2
  assert_output_has "A --platform után hiányzik az érték."
}

# @case T1-003 switches=--platform errors="Ismeretlen platform:"
@test "T1-003 --platform ismeretlen → exit 2" {
  run "$INSTALL" --platform nope --path "$PROJ"
  assert_status 2
  assert_output_has "Ismeretlen platform: 'nope'"
}

# @case T1-004 switches=--platform platforms=codex
@test "T1-004 --platform codex" {
  install_ok --platform codex
  [ -f "$PROJ/.codex/agents/reviewer.toml" ]
  [ -f "$PROJ/.agents/skills/as-07-validate/SKILL.md" ]
}

# @case T1-005 switches=--platform platforms=antigravity
@test "T1-005 --platform antigravity" {
  install_ok --platform antigravity
  [ -f "$PROJ/.agents/agents/reviewer/agent.md" ]
}

# @case T1-006 switches=--platform platforms=cursor
@test "T1-006 --platform cursor" {
  install_ok --platform cursor
  [ -f "$PROJ/.cursor/agents/reviewer.md" ]
}

# @case T1-007 switches=--platform platforms=copilot
@test "T1-007 --platform copilot" {
  install_ok --platform copilot
  [ -f "$PROJ/.github/agents/reviewer.agent.md" ]
  [ -f "$PROJ/.github/skills/as-07-validate/SKILL.md" ]
}

# @case T1-008 switches=--platform errors="A régi Antigravity-sor (deprecated) csak --force mellett telepíthető." platforms=antigravity-legacy
@test "T1-008 --platform antigravity-legacy --force nélkül → exit 2" {
  run "$INSTALL" --platform antigravity-legacy --path "$PROJ"
  assert_status 2
  assert_output_has "A régi Antigravity-sor (deprecated) csak --force mellett telepíthető."
  [ ! -d "$PROJ/.agents" ]
}

# @case T1-009 switches=--platform,--force platforms=antigravity-legacy
@test "T1-009 --platform antigravity-legacy --force → agent.json" {
  install_ok --platform antigravity-legacy --force
  [ -f "$PROJ/.agents/agents/reviewer/agent.json" ]
}

# ── a nyelvek ────────────────────────────────────────────────────────────────

# @case T1-010 switches=--prompt-lang,--project-lang
@test "T1-010 --prompt-lang hu --project-lang en: a skill magyar, a szótár angol" {
  install_ok --platform claude --prompt-lang hu --project-lang en
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
  grep -q 'Ciklus' "$PROJ/.claude/skills/as-cycle-status/SKILL.md"
}

# @case T1-011 switches=--prompt-lang errors="A --prompt-lang után hiányzik az érték."
@test "T1-011 --prompt-lang érték nélkül → exit 2" {
  run "$INSTALL" --prompt-lang
  assert_status 2
  assert_output_has "A --prompt-lang után hiányzik az érték."
}

# @case T1-012 switches=--prompt-lang errors="A(z) --prompt-lang értéke csak 'hu' vagy 'en' lehet"
@test "T1-012 --prompt-lang de → exit 2" {
  run "$INSTALL" --prompt-lang de --platform claude --path "$PROJ"
  assert_status 2
  assert_output_has "A(z) --prompt-lang értéke csak 'hu' vagy 'en' lehet (kaptam: 'de')."
}

# @case T1-013 switches=--project-lang errors="A --project-lang után hiányzik az érték."
@test "T1-013 --project-lang érték nélkül → exit 2" {
  run "$INSTALL" --project-lang
  assert_status 2
  assert_output_has "A --project-lang után hiányzik az érték."
}

# @case T1-014 switches=--project-lang errors="A(z) --project-lang értéke csak 'hu' vagy 'en' lehet"
@test "T1-014 --project-lang fr → exit 2" {
  run "$INSTALL" --project-lang fr --platform claude --path "$PROJ"
  assert_status 2
  assert_output_has "A(z) --project-lang értéke csak 'hu' vagy 'en' lehet (kaptam: 'fr')."
}

# @case T1-015 switches=--platform,--path
@test "T1-015 nem interaktív alapértelmezés: prompt en, projekt hu, izolált" {
  install_ok --platform claude
  grep -q '"lang": "hu"' "$PROJ/.claude/scripts/lang-keys.json"
  [ ! -d "$PROJ/.ci" ]
}

# ── --path és --force ────────────────────────────────────────────────────────

# @case T1-016 switches=--path errors="A --path után hiányzik az érték."
@test "T1-016 --path érték nélkül → exit 2" {
  run "$INSTALL" --platform claude --path
  assert_status 2
  assert_output_has "A --path után hiányzik az érték."
}

# @case T1-017 switches=--path errors="A megadott célprojekt nem létezik:"
@test "T1-017 --path nem létező mappa → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ/nincs-ilyen"
  assert_status 2
  assert_output_has "A megadott célprojekt nem létezik:"
}

# @case T1-018 switches=--force errors="Már létezik:"
@test "T1-018 második telepítés --force nélkül → exit 1, érintetlen" {
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Már létezik:"
  grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
}

# @case T1-019 switches=--force
@test "T1-019 második telepítés --force-szal → felülír" {
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  install_ok --platform claude --force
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

# @case T1-021 switches=--sdd-mode errors="A --sdd-mode után hiányzik az érték."
@test "T1-021 --sdd-mode érték nélkül → exit 2" {
  run "$INSTALL" --sdd-mode
  assert_status 2
  assert_output_has "A --sdd-mode után hiányzik az érték."
}

# @case T1-022 switches=--sdd-mode errors="Ismeretlen SDD mode:"
@test "T1-022 --sdd-mode ismeretlen → exit 2" {
  run "$INSTALL" --sdd-mode hybrid --platform claude --path "$PROJ"
  assert_status 2
  assert_output_has "Ismeretlen SDD mode: 'hybrid'"
}

# @case T1-023 switches=--sdd-mode errors="A --sdd-mode centralized mellett a --ci-agent kötelező"
@test "T1-023 centralized --ci-agent nélkül → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized
  assert_status 2
  assert_output_has "A --sdd-mode centralized mellett a --ci-agent kötelező"
}

# @case T1-024 switches=--ci-agent errors="A --ci-agent után hiányzik az érték."
@test "T1-024 --ci-agent érték nélkül → exit 2" {
  run "$INSTALL" --ci-agent
  assert_status 2
  assert_output_has "A --ci-agent után hiányzik az érték."
}

# @case T1-025 switches=--ci-agent errors="Ismeretlen CI agent:"
@test "T1-025 --ci-agent ismeretlen → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent gemini
  assert_status 2
  assert_output_has "Ismeretlen CI agent: 'gemini'"
}

# @case T1-026 switches=--ci-agent errors="A --ci-agent csak --sdd-mode centralized mellett értelmes."
@test "T1-026 --ci-agent izolált módban → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --ci-agent cursor
  assert_status 2
  assert_output_has "A --ci-agent csak --sdd-mode centralized mellett értelmes."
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

# @case T1-031 switches=--ci-agent-command errors="A --ci-agent-command után hiányzik az érték."
@test "T1-031 --ci-agent-command érték nélkül → exit 2" {
  run "$INSTALL" --ci-agent-command
  assert_status 2
  assert_output_has "A --ci-agent-command után hiányzik az érték."
}

# @case T1-032 switches=--ci-agent-command errors="A --ci-agent command mellett a --ci-agent-command kötelező"
@test "T1-032 --ci-agent command sablon nélkül → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent command
  assert_status 2
  assert_output_has "A --ci-agent command mellett a --ci-agent-command kötelező ({prompt} helyőrzővel)."
}

# @case T1-033 switches=--ci-agent-command errors="Hiba történt a fájlok másolása során!"
@test "T1-033 --ci-agent-command {prompt} nélkül → a telepítő megáll" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent command \
    --ci-agent-command 'mytool run'
  assert_status 1
  assert_output_has "nincs \`{prompt}\` helyőrző"
  assert_output_has "Hiba történt a fájlok másolása során!"
}

# @case T1-034 switches=--ci-agent-permissions ci=antigravity
@test "T1-034 --ci-agent-permissions skip" {
  install_ok --platform antigravity --sdd-mode centralized --ci-agent antigravity \
    --ci-agent-permissions skip
  grep -q '^CI_AGENT_PERMISSIONS="skip"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-035 switches=--ci-agent-permissions errors="A --ci-agent-permissions után hiányzik az érték."
@test "T1-035 --ci-agent-permissions érték nélkül → exit 2" {
  run "$INSTALL" --ci-agent-permissions
  assert_status 2
  assert_output_has "A --ci-agent-permissions után hiányzik az érték."
}

# @case T1-036 switches=--ci-agent-permissions errors="Ismeretlen --ci-agent-permissions:"
@test "T1-036 --ci-agent-permissions ismeretlen → exit 2" {
  run "$INSTALL" --ci-agent-permissions all
  assert_status 2
  assert_output_has "Ismeretlen --ci-agent-permissions: 'all'"
}

# @case T1-037 switches=--ci-agent-permissions errors="A --ci-agent-permissions csak --ci-agent antigravity mellett értelmes."
@test "T1-037 --ci-agent-permissions nem antigravity ágon → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent claude-code \
    --ci-agent-permissions skip
  assert_status 2
  assert_output_has "A --ci-agent-permissions csak --ci-agent antigravity mellett értelmes."
}

# @case T1-038 switches=--ci-agent-permissions errors="A --ci-agent-permissions csak --sdd-mode centralized --ci-agent antigravity mellett értelmes."
@test "T1-038 --ci-agent-permissions izolált módban → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --ci-agent-permissions rules
  assert_status 2
  assert_output_has "A --ci-agent-permissions csak --sdd-mode centralized --ci-agent antigravity mellett értelmes."
}

# ── a dokumentáció-linkek ────────────────────────────────────────────────────

# @case T1-039 switches=--docs-base-url
@test "T1-039 --docs-base-url: a linkek az új alapra mutatnak" {
  install_ok --platform claude --docs-base-url https://git.example.org/team
  grep -rq 'https://git.example.org/team/ale-spec/' "$PROJ/.claude/skills"
}

# @case T1-040 switches=--docs-base-url errors="A --docs-base-url után hiányzik az érték."
@test "T1-040 --docs-base-url érték nélkül → exit 2" {
  run "$INSTALL" --docs-base-url
  assert_status 2
  assert_output_has "A --docs-base-url után hiányzik az érték."
}

# @case T1-041 switches=--docs-url-template
@test "T1-041 --docs-url-template: a teljes link-sablon" {
  install_ok --platform claude \
    --docs-url-template 'https://gitlab.example/x/ale-spec/-/blob/{ref}/docs/{lang}/{page}.md#{anchor}'
  grep -rq 'https://gitlab.example/x/ale-spec/-/blob/' "$PROJ/.claude/skills"
}

# @case T1-042 switches=--docs-url-template errors="A --docs-url-template után hiányzik az érték."
@test "T1-042 --docs-url-template érték nélkül → exit 2" {
  run "$INSTALL" --docs-url-template
  assert_status 2
  assert_output_has "A --docs-url-template után hiányzik az érték."
}

# @case T1-043 switches=--docs-url-template errors="Hiba történt a fájlok másolása során!"
@test "T1-043 --docs-url-template ismeretlen helyőrzővel → a telepítő megáll" {
  run "$INSTALL" --platform claude --path "$PROJ" --docs-url-template 'https://x/{nope}/{page}'
  assert_status 1
  assert_output_has "ismeretlen helyőrzőt tartalmaz: {nope}"
}

# ── súgó és ismeretlen kapcsoló ──────────────────────────────────────────────

# @case T1-044 switches=-h
@test "T1-044 -h → a súgó, exit 0" {
  run "$INSTALL" -h
  assert_status 0
  assert_output_has "AleSpec telepítő"
  assert_output_has "--ci-agent-permissions"
}

# @case T1-045 errors="Ismeretlen kapcsoló:"
@test "T1-045 ismeretlen kapcsoló → exit 2 és a súgó" {
  run "$INSTALL" --nincs-ilyen
  assert_status 2
  assert_output_has "Ismeretlen kapcsoló: '--nincs-ilyen'"
  assert_output_has "Flagek:"
}

# ── interaktív menük (a válaszok a standard bemenetről) ──────────────────────

# @case T1-050 platforms=claude
@test "T1-050 interaktív út: mappa, Claude Code, alapértelmezett nyelvek, izolált; history" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Telepítés kész!"
  [ -f "$PROJ/.claude/skills/as-07-validate/SKILL.md" ]
  grep -q "^LAST_PROJECT_PATH=$PROJ\$" "$SRC/history"
  grep -q '^LAST_PLATFORM=claude$' "$SRC/history"
}

# @case T1-051 errors="A mappa nem létezik:"
@test "T1-051 interaktív: nem létező, majd létező mappa" {
  run bash -c "printf '%s\n' '$PROJ/nincs' '$PROJ' 4 '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "A mappa nem létezik: $PROJ/nincs"
}

# @case T1-052 errors="Nem telepítheted az AleSpec-et önmagába!"
@test "T1-052 interaktív: a keret saját mappája célként" {
  run bash -c "printf '%s\n' '$SRC' '$PROJ' 4 '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Nem telepítheted az AleSpec-et önmagába!"
}

# @case T1-053
@test "T1-053 history: Enter = a legutóbbi hely; a megszűnt hely jelezve" {
  printf 'LAST_PROJECT_PATH=%s\n' "$PROJ" > "$SRC/history"
  run bash -c "printf '%s\n' '' 4 '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Legutóbbi telepítés helye: $PROJ"
  [ -d "$PROJ/.claude/skills" ]
  printf 'LAST_PROJECT_PATH=%s\n' "$PROJ/torolve" > "$SRC/history"
  rm -rf "$PROJ/.claude"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "A legutóbbi telepítési hely már nem létezik"
}

# @case T1-054
@test "T1-054 interaktív: a Gemini CLI még nincs kész → exit 0, telepítés nélkül" {
  run bash -c "printf '%s\n' '$PROJ' 3 | '$INSTALL'"
  assert_status 0
  assert_output_has "Még nincs implementálva."
  [ -z "$(ls -A "$PROJ")" ]
}

# @case T1-055 platforms=antigravity-legacy
@test "T1-055 interaktív: a régi Antigravity-sor megerősítéssel; elutasítás után más platform" {
  run bash -c "printf '%s\n' '$PROJ' 2 n 9 2 i '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Kérlek válassz 1-7 közötti számot."
  [ -f "$PROJ/.agents/agents/reviewer/agent.json" ]
}

# @case T1-056
@test "T1-056 interaktív: magyar prompt, angol projekt (érvénytelen válasz után)" {
  run bash -c "printf '%s\n' '$PROJ' 4 x 2 2 '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Kérlek válassz 1 vagy 2 közül."
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
}

# @case T1-057 ci=antigravity
@test "T1-057 interaktív: központosított, antigravity, skip engedély" {
  run bash -c "printf '%s\n' '$PROJ' 1 '' '' 2 4 2 | '$INSTALL'"
  assert_status 0
  grep -q '^CI_AGENT="antigravity"' "$PROJ/.ci/ci-run-skill.sh"
  grep -q '^CI_AGENT_PERMISSIONS="skip"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-058 ci=command
@test "T1-058 interaktív: command ág, a sablon {prompt} nélkül nem fogadható el" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 2 7 5 'tool run' 'tool run {prompt}' | '$INSTALL'"
  assert_status 0
  assert_output_has "Kérlek válassz 1 és 5 közül."
  assert_output_has "A sablonnak tartalmaznia kell a {prompt} helyőrzőt."
  grep -q 'tool run {prompt}' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-059 errors="Telepítés megszakítva."
@test "T1-059 interaktív ütközés: kihagyás, megszakítás, felülírás" {
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' k | '$INSTALL'"
  assert_status 0
  assert_output_has "Telepítés kihagyva"
  grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' m | '$INSTALL'"
  assert_status 1
  assert_output_has "Telepítés megszakítva."
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' f | '$INSTALL'"
  assert_status 0
  ! grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
}

# @case T1-060 errors="Nem interaktív módban megállok. Adj meg --force-ot, ha tudatosan felülírod.|Telepítés megszakítva." platforms=codex,antigravity
@test "T1-060 Codex ↔ Antigravity kizárás: nem interaktívan megáll, --force-szal folytat, interaktívan kérdez" {
  install_ok --platform antigravity
  run "$INSTALL" --platform codex --path "$PROJ"
  assert_status 1
  assert_output_has "Nem interaktív módban megállok. Adj meg --force-ot, ha tudatosan felülírod."
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' n | '$INSTALL'"
  assert_status 1
  assert_output_has "Telepítés megszakítva."
  install_ok --platform codex --force
  [ -f "$PROJ/.codex/agents/reviewer.toml" ]
}

# @case T1-061 errors="Telepítés megszakítva. Töröld vagy nevezd át a .codex fájlt, majd futtasd újra." platforms=codex
@test "T1-061 .codex fájl (nem mappa): elutasítás → megáll; jóváhagyás → mappa lesz" {
  touch "$PROJ/.codex"
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' n | '$INSTALL'"
  assert_status 1
  assert_output_has "Töröld vagy nevezd át a .codex fájlt, majd futtasd újra."
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' i | '$INSTALL'"
  assert_status 0
  [ -d "$PROJ/.codex/agents" ]
}

# @case T1-062 errors="Hiba történt a fájlok másolása során!"
@test "T1-062 Python nélkül → a telepítő megáll" {
  mkdir -p "$BATS_TEST_TMPDIR/bin"
  printf '#!/bin/sh\nexit 127\n' > "$BATS_TEST_TMPDIR/bin/python3"
  chmod +x "$BATS_TEST_TMPDIR/bin/python3"
  run env PATH="$BATS_TEST_TMPDIR/bin:$PATH" "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Hiba történt a fájlok másolása során!"
}

# ── a CI-belépők (tokenköltség nélkül) ───────────────────────────────────────

# @case T1-070 ci=claude-code
@test "T1-070 ci-status.sh: szolgáltató nélkül → exit 2, megnevezve" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  cd "$PROJ"
  run env -u GITHUB_ACTIONS -u TF_BUILD -u GH_TOKEN -u GITHUB_TOKEN PATH=/usr/bin:/bin bash .ci/ci-status.sh --query
  assert_status 2
  assert_output_has "AS_PROVIDER=github|azure"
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
  assert_status 0
  grep -q '"version": "v9.9.9"' "$PROJ/.claude/alespec-install.json"
}
