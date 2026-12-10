#!/usr/bin/env bats
# T1 — the branches of `install.sh`. Above every case a `# @case` line says what it covers
# (`T0/completeness` counts from it): switches= the switches · errors= the fixed start of the error message
# (several separated by `|`) · platforms= · ci=. The case ID matches its T1′ (Pester) pair.

load helpers

# ── --platform ───────────────────────────────────────────────────────────────

# @case T1-001 switches=--platform,--path,--prompt-lang,--project-lang platforms=claude
@test "T1-001 --platform claude: installs, the tree is in place" {
  install_ok --platform claude --prompt-lang en --project-lang hu
  [ -f "$PROJ/.claude/skills/as-07-validate/SKILL.md" ]
  [ -f "$PROJ/.claude/agents/as-reviewer.md" ]
  [ -f "$PROJ/.claude/scripts/lang-keys.json" ]
  [ ! -d "$PROJ/.ci" ]
}

# @case T1-002 switches=--platform errors="--platform is missing its value."
@test "T1-002 --platform without a value → exit 2" {
  run "$INSTALL" --platform
  assert_status 2
  assert_output_has "--platform is missing its value."
}

# @case T1-003 switches=--platform errors="Unknown platform:"
@test "T1-003 --platform unknown → exit 2" {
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
@test "T1-008 --platform antigravity-legacy without --force → exit 2" {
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

# ── the languages ────────────────────────────────────────────────────────────

# @case T1-010 switches=--prompt-lang,--project-lang
@test "T1-010 --prompt-lang hu --project-lang en: the skill is Hungarian, the dictionary English" {
  install_ok --platform claude --prompt-lang hu --project-lang en
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
  grep -q 'Ciklus' "$PROJ/.claude/skills/as-cycle-status/SKILL.md"
}

# @case T1-011 switches=--prompt-lang errors="--prompt-lang is missing its value."
@test "T1-011 --prompt-lang without a value → exit 2" {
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
@test "T1-013 --project-lang without a value → exit 2" {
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
@test "T1-015 non-interactive default: prompt en, project en, isolated" {
  install_ok --platform claude
  # the closing message: every agent must be restarted in the target project
  assert_output_has "RESTART EVERY AGENT in the target project."
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
  [ ! -d "$PROJ/.ci" ]
}

# ── --path and --force ───────────────────────────────────────────────────────

# @case T1-016 switches=--path errors="--path is missing its value."
@test "T1-016 --path without a value → exit 2" {
  run "$INSTALL" --platform claude --path
  assert_status 2
  assert_output_has "--path is missing its value."
}

# @case T1-017 switches=--path errors="The given target project does not exist:"
@test "T1-017 --path to a missing folder → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ/nincs-ilyen"
  assert_status 2
  assert_output_has "The given target project does not exist:"
}

# @case T1-018 switches=--force errors="Locally modified framework files: not overwritten in non-interactive mode." platforms=copilot
@test "T1-018 locally modified framework file: stops without --force, naming the file, untouched" {
  install_ok --platform claude
  # reinstalling the unchanged tree neither asks nor stops
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "Locally modified framework files: not overwritten in non-interactive mode."
  assert_output_has ".claude/skills/as-version/SKILL.md"
  grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
  # a shared framework file (in the Claude registry) modified: the first Copilot install stops too
  echo "saját" > "$PROJ/.alespec-secrets/README.md"
  run "$INSTALL" --platform copilot --path "$PROJ"
  assert_status 1
  assert_output_has ".alespec-secrets/README.md"
  [ ! -e "$PROJ/.github/alespec-install.json" ]
}

# @case T1-019 switches=--force
@test "T1-019 locally modified framework file with --force: overwritten, the log lists it" {
  install_ok --platform claude
  echo "saját" > "$PROJ/.claude/skills/as-version/SKILL.md"
  install_ok --platform claude --force
  assert_output_has "Overwritten (locally modified framework file): .claude/skills/as-version/SKILL.md"
  ! grep -qx "saját" "$PROJ/.claude/skills/as-version/SKILL.md"
}

# ── the cycle-end mode and the CI agent ──────────────────────────────────────

# @case T1-020 switches=--sdd-mode,--ci-agent ci=claude-code
@test "T1-020 --sdd-mode centralized --ci-agent claude-code → .ci/ wired in" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  grep -q '^CI_AGENT="claude-code"' "$PROJ/.ci/ci-run-skill.sh"
  [ -x "$PROJ/.ci/ci-run-review-merge.sh" ]
  [ -f "$PROJ/.ci/ci-status.sh" ]
}

# @case T1-021 switches=--sdd-mode errors="--sdd-mode is missing its value."
@test "T1-021 --sdd-mode without a value → exit 2" {
  run "$INSTALL" --sdd-mode
  assert_status 2
  assert_output_has "--sdd-mode is missing its value."
}

# @case T1-022 switches=--sdd-mode errors="Unknown SDD mode:"
@test "T1-022 --sdd-mode unknown → exit 2" {
  run "$INSTALL" --sdd-mode hybrid --platform claude --path "$PROJ"
  assert_status 2
  assert_output_has "Unknown SDD mode: 'hybrid'"
}

# @case T1-023 switches=--sdd-mode errors="With --sdd-mode centralized, --ci-agent is required"
@test "T1-023 centralized without --ci-agent → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized
  assert_status 2
  assert_output_has "With --sdd-mode centralized, --ci-agent is required"
}

# @case T1-024 switches=--ci-agent errors="--ci-agent is missing its value."
@test "T1-024 --ci-agent without a value → exit 2" {
  run "$INSTALL" --ci-agent
  assert_status 2
  assert_output_has "--ci-agent is missing its value."
}

# @case T1-025 switches=--ci-agent errors="Unknown CI agent:"
@test "T1-025 --ci-agent unknown → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent gemini
  assert_status 2
  assert_output_has "Unknown CI agent: 'gemini'"
}

# @case T1-026 switches=--ci-agent errors="--ci-agent only makes sense with --sdd-mode centralized."
@test "T1-026 --ci-agent in isolated mode → exit 2" {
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
@test "T1-029 --ci-agent antigravity: the permission mode defaults to rules" {
  install_ok --platform antigravity --sdd-mode centralized --ci-agent antigravity
  grep -q '^CI_AGENT="antigravity"' "$PROJ/.ci/ci-run-skill.sh"
  grep -q '^CI_AGENT_PERMISSIONS="rules"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-030 switches=--ci-agent,--ci-agent-command ci=command
@test "T1-030 --ci-agent command with a template" {
  install_ok --platform claude --sdd-mode centralized --ci-agent command \
    --ci-agent-command 'mytool run {prompt}'
  grep -q '^CI_AGENT="command"' "$PROJ/.ci/ci-run-skill.sh"
  grep -q 'mytool run {prompt}' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-031 switches=--ci-agent-command errors="--ci-agent-command is missing its value."
@test "T1-031 --ci-agent-command without a value → exit 2" {
  run "$INSTALL" --ci-agent-command
  assert_status 2
  assert_output_has "--ci-agent-command is missing its value."
}

# @case T1-032 switches=--ci-agent-command errors="With --ci-agent command, --ci-agent-command is required"
@test "T1-032 --ci-agent command without a template → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent command
  assert_status 2
  assert_output_has "With --ci-agent command, --ci-agent-command is required (with the {prompt} placeholder)."
}

# @case T1-033 switches=--ci-agent-command errors="An error occurred while copying the files!"
@test "T1-033 --ci-agent-command without {prompt} → the installer stops" {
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
@test "T1-035 --ci-agent-permissions without a value → exit 2" {
  run "$INSTALL" --ci-agent-permissions
  assert_status 2
  assert_output_has "--ci-agent-permissions is missing its value."
}

# @case T1-036 switches=--ci-agent-permissions errors="Unknown --ci-agent-permissions:"
@test "T1-036 --ci-agent-permissions unknown → exit 2" {
  run "$INSTALL" --ci-agent-permissions all
  assert_status 2
  assert_output_has "Unknown --ci-agent-permissions: 'all'"
}

# @case T1-037 switches=--ci-agent-permissions errors="--ci-agent-permissions only makes sense with --ci-agent antigravity."
@test "T1-037 --ci-agent-permissions on a non-antigravity branch → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent claude-code \
    --ci-agent-permissions skip
  assert_status 2
  assert_output_has "--ci-agent-permissions only makes sense with --ci-agent antigravity."
}

# @case T1-038 switches=--ci-agent-permissions errors="--ci-agent-permissions only makes sense with --sdd-mode centralized --ci-agent antigravity."
@test "T1-038 --ci-agent-permissions in isolated mode → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --ci-agent-permissions rules
  assert_status 2
  assert_output_has "--ci-agent-permissions only makes sense with --sdd-mode centralized --ci-agent antigravity."
}

# ── the documentation links ──────────────────────────────────────────────────

# @case T1-039 switches=--docs-base-url
@test "T1-039 --docs-base-url: the links point to the new base" {
  install_ok --platform claude --docs-base-url https://git.example.org/team
  grep -rq 'https://git.example.org/team/ale-spec/' "$PROJ/.claude/skills"
}

# @case T1-040 switches=--docs-base-url errors="--docs-base-url is missing its value."
@test "T1-040 --docs-base-url without a value → exit 2" {
  run "$INSTALL" --docs-base-url
  assert_status 2
  assert_output_has "--docs-base-url is missing its value."
}

# @case T1-041 switches=--docs-url-template
@test "T1-041 --docs-url-template: the full link template" {
  install_ok --platform claude \
    --docs-url-template 'https://gitlab.example/x/ale-spec/-/blob/{ref}/docs/{lang}/{page}.md#{anchor}'
  grep -rq 'https://gitlab.example/x/ale-spec/-/blob/' "$PROJ/.claude/skills"
}

# @case T1-042 switches=--docs-url-template errors="--docs-url-template is missing its value."
@test "T1-042 --docs-url-template without a value → exit 2" {
  run "$INSTALL" --docs-url-template
  assert_status 2
  assert_output_has "--docs-url-template is missing its value."
}

# @case T1-043 switches=--docs-url-template errors="An error occurred while copying the files!"
@test "T1-043 --docs-url-template with an unknown placeholder → the installer stops" {
  run "$INSTALL" --platform claude --path "$PROJ" --docs-url-template 'https://x/{nope}/{page}'
  assert_status 1
  assert_output_has "contains an unknown placeholder: {nope}"
}

# ── help and unknown switch ──────────────────────────────────────────────────

# @case T1-044 switches=-h
@test "T1-044 -h → the help, exit 0" {
  run "$INSTALL" -h
  assert_status 0
  assert_output_has "AleSpec installer"
  assert_output_has "--ci-agent-permissions"
}

# @case T1-045 errors="Unknown option:"
@test "T1-045 unknown switch → exit 2 and the help" {
  run "$INSTALL" --nincs-ilyen
  assert_status 2
  assert_output_has "Unknown option: '--nincs-ilyen'"
  assert_output_has "Options:"
}

# ── interactive menus (the answers from standard input) ──────────────────────

# @case T1-050 platforms=claude
@test "T1-050 interactive path: folder, Claude Code, default languages, isolated; history" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | ALESPEC_NO_HISTORY= '$INSTALL'"
  assert_status 0
  assert_output_has "Installation complete!"
  [ -f "$PROJ/.claude/skills/as-07-validate/SKILL.md" ]
  grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  grep -q "^LAST=$PROJ\$" "$SRC/history"
}

# @case T1-118 platforms=claude
@test "T1-118 interactive: provider detected from the target folder's git repository: DETECTED, and Enter picks it" {
  git -C "$PROJ" init -q
  git -C "$PROJ" remote add origin "git@github.com:acme/shop.git"
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "GitHub DETECTED"
  [[ "$output" != *"GitLab DETECTED"* ]]
  assert_output_has "Enter: [default: GitHub — detected]"
  assert_output_has "Git provider: GitHub"
  # repository without a remote: Local — on Enter the detected value comes before the previous install's value (GitHub)
  git -C "$PROJ" remote remove origin
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_output_has "Local (no PR) DETECTED"
  assert_output_has "Git provider: Local (no PR)"
}

# @case T1-120 switches=--ci-agent errors="--ci-agent-command only makes sense with --ci-agent command"
@test "T1-120 --ci-agent-command next to --ci-agent none → exit 2" {
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent none \
    --ci-agent-command 'x {prompt}'
  assert_status 2
  assert_output_has "--ci-agent-command only makes sense with --ci-agent command"
}

# @case T1-122 switches=--training-mode platforms=claude
@test "T1-122 --training-mode interactively: centralized → the CI agent cannot be chosen, rule-based" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 1 2 1 2 | '$INSTALL' --training-mode"
  assert_status 0
  assert_output_has "not in training mode"
  assert_output_has "In training mode ale-spec does not run on CI — choose 2 (rule-based)."
  assert_output_has "Cycle end: centralized · rule-based"
  grep -qx 'CI_AGENT="none"' "$PROJ/.ci/README.md"
  grep -q '"training_mode": true' "$PROJ/.claude/alespec-install.json"
}

# @case T1-121 platforms=claude
@test "T1-121 interactive: centralized → rule-based (L35-D14): only the README in .ci/, CI_AGENT=\"none\"" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 1 2 2 | '$INSTALL'"
  assert_status 0
  assert_output_has "Will ale-spec run on CI?"
  assert_output_has "Cycle end: centralized · rule-based"
  [[ -f "$PROJ/.ci/README.md" && ! -e "$PROJ/.ci/ci-run-skill.sh" ]]
  grep -qx 'CI_AGENT="none"' "$PROJ/.ci/README.md"
}

# @case T1-119 platforms=claude
@test "T1-119 interactive: the row of a platform already installed in the target folder: Already installed (<version>)" {
  install_ok --platform claude
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Claude Code Already installed ("
  [[ "$output" != *"Cursor Already installed"* ]]
  [[ "$output" != *"Codex CLI Already installed"* ]]
}

# @case T1-051 errors="The folder does not exist:"
@test "T1-051 interactive: a missing, then an existing folder" {
  run bash -c "printf '%s\n' '$PROJ/nincs' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "The folder does not exist: $PROJ/nincs"
}

# @case T1-052 errors="You cannot install AleSpec into itself!"
@test "T1-052 interactive: the framework's own folder as the target" {
  run bash -c "printf '%s\n' '$SRC' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "You cannot install AleSpec into itself!"
}

# @case T1-053
@test "T1-053 history: Enter = the last location; a location that no longer exists is flagged" {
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
@test "T1-054 interactive: Gemini CLI is not ready yet → exit 0, without installing" {
  run bash -c "printf '%s\n' '$PROJ' 3 | '$INSTALL'"
  assert_status 0
  assert_output_has "Not implemented yet."
  [ -z "$(ls -A "$PROJ")" ]
}

# @case T1-055 platforms=antigravity-legacy
@test "T1-055 interactive: the legacy Antigravity row with confirmation; after declining, another platform" {
  run bash -c "printf '%s\n' '$PROJ' 2 n 9 2 y '' '' '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Please choose a number from 1 to 7."
  [ -f "$PROJ/.agents/agents/as-reviewer/agent.json" ]
}

# @case T1-056
@test "T1-056 interactive: Hungarian prompt, English project (after an invalid answer)" {
  run bash -c "printf '%s\n' '$PROJ' 4 x 2 1 '' '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Please choose 1 or 2."
  grep -q '"lang": "en"' "$PROJ/.claude/scripts/lang-keys.json"
}

# @case T1-057 ci=antigravity
@test "T1-057 interactive: centralized, antigravity, skip permission" {
  run bash -c "printf '%s\n' '$PROJ' 1 '' '' '' 2 1 4 2 | '$INSTALL'"
  assert_status 0
  grep -q '^CI_AGENT="antigravity"' "$PROJ/.ci/ci-run-skill.sh"
  grep -q '^CI_AGENT_PERMISSIONS="skip"' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-058 ci=command
@test "T1-058 interactive: command branch, a template without {prompt} is not accepted" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' 2 1 7 5 'tool run' 'tool run {prompt}' | '$INSTALL'"
  assert_status 0
  assert_output_has "Please choose from 1 to 5."
  assert_output_has "The template must contain the {prompt} placeholder."
  grep -q 'tool run {prompt}' "$PROJ/.ci/ci-run-skill.sh"
}

# @case T1-059 errors="Installation aborted."
@test "T1-059 interactive, locally modified framework file: keep, abort, overwrite" {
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
@test "T1-060 Codex ↔ Antigravity exclusion: stops non-interactively, continues with --force, asks interactively" {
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
@test "T1-061 .codex file (not a folder): declining → stops; approving → becomes a folder" {
  touch "$PROJ/.codex"
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' '' n | '$INSTALL'"
  assert_status 1
  assert_output_has "Delete or rename the .codex file, then run again."
  run bash -c "printf '%s\n' '$PROJ' 7 '' '' '' '' y | '$INSTALL'"
  assert_status 0
  [ -d "$PROJ/.codex/agents" ]
}

# @case T1-062 errors="Python is too old or cannot be run|Python was not found on the system! The framework needs at least Python 3.9 (python3)."
@test "T1-062 without Python (or with a Python that cannot run) → the installer stops" {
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
@test "T1-063 Python 3.8 rejected, the minimum named" {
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
@test "T1-064 the working Python chosen, its call prefix in the installed tree" {
  install_ok --platform claude
  grep -rq 'python3 .claude/scripts/' "$PROJ/.claude/skills"
}

# ── the CI entry points (no token cost) ──────────────────────────────────────

# @case T1-070 ci=claude-code
@test "T1-070 ci-status.sh: without a provider → exit 2, named" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  cd "$PROJ"
  run env -u GITHUB_ACTIONS -u TF_BUILD -u GH_TOKEN -u GITHUB_TOKEN PATH=/usr/bin:/bin bash .ci/ci-status.sh --query
  assert_status 2
  assert_output_has "AS_PROVIDER=github|gitlab|azure"
}

# @case T1-071 ci=claude-code
@test "T1-071 ci-status.sh: without a GitHub token → exit 2" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  cd "$PROJ"
  run env -u GH_TOKEN -u GITHUB_TOKEN AS_PROVIDER=github bash .ci/ci-status.sh success --sha deadbeef
  assert_status 2
  assert_output_has "GH_TOKEN"
}

# @case T1-072 ci=claude-code
@test "T1-072 ci-status.sh: unknown argument → exit 2" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  cd "$PROJ"
  run bash .ci/ci-status.sh --nincs
  assert_status 2
}

# @case T1-073 ci=command
@test "T1-073 ci-run-skill.sh: a closed question does not stop it, a yes written during the run does" {
  install_ok --platform claude --sdd-mode centralized --ci-agent command \
    --ci-agent-command 'true {prompt}'
  cd "$PROJ"
  mkdir -p specs/cycle-01-x "${BATS_TEST_TMPDIR}/bin"
  printf '%s\n' '- [x] Q01 — lezárva → (a)' > specs/cycle-01-x/doc-sync-questions.md
  printf '%s\n' '#!/bin/sh' 'echo OPEN' > "${BATS_TEST_TMPDIR}/bin/gh"
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 0
  # the `CI agent command` field of `conventions.md` overrides the wired-in template
  printf '%s\n' '## Review and merge' '' '- **CI agent command:** printf "%s\n" "Kérdés: melyik?" >> specs/cycle-01-x/create-pr-questions.md; true {prompt}' > conventions.md
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 2
  assert_output_has "create-pr-questions.md"
}

# @case T1-074
@test "T1-074 write-scope-check.py: the validation's version stamp is not a write outside the scope" {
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
@test "T1-075 ci-run-skill.sh: the {prompt} of the command template reaches the agent as a single word" {
  install_ok --platform claude --sdd-mode centralized --ci-agent command \
    --ci-agent-command "printf '%s\n' {prompt} > prompt.txt"
  cd "$PROJ"
  mkdir -p specs/cycle-01-x "${BATS_TEST_TMPDIR}/bin"
  printf '%s\n' '#!/bin/sh' 'echo OPEN' > "${BATS_TEST_TMPDIR}/bin/gh"
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 0
  [ "$(cat prompt.txt)" = "/as-create-pr input: @specs/cycle-01-x" ]
  # the placeholder already written in quotes works the same way (`conventions.md` overrides the template)
  printf '%s\n' '## Review and merge' '' "- **CI agent command:** printf '%s\n' \"{prompt}\" > prompt.txt" > conventions.md
  run env PATH="${BATS_TEST_TMPDIR}/bin:${PATH}" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x
  assert_status 0
  [ "$(cat prompt.txt)" = "/as-create-pr input: @specs/cycle-01-x" ]
}

# ── the version of a source without git ──────────────────────────────────────

# @case T1-080
@test "T1-080 source without git: from VERSION, unknown when unfilled" {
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

# ── the file list: modification, cleanup, removal, conflict, several platforms ──

# One field of a platform's registry (Python, with a JSON path).
reg() {
  python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(eval("d"+sys.argv[2]))' "$PROJ/$1" "$2"
}

# @case T1-081 ci=claude-code
@test "T1-081 the registry's file list: every framework file with the correct sha256; the project and shared files are not in it" {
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
@test "T1-082 a framework file gone from the source: deleted; kept when modified; the other platform's is not deleted" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  install_ok --platform copilot --sdd-mode centralized --ci-agent claude-code
  echo "# saját" >> "$PROJ/.claude/scripts/round-log.py"
  rm "$SRC/prompts/scripts/round-log.py" "$SRC/prompts/scripts/dod-check.py" "$SRC/prompts/ci/ci-status.sh"
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  assert_output_has "Removed (framework file no longer in the source): .claude/scripts/dod-check.py"
  assert_output_has "Orphaned, locally modified framework file"
  [ ! -e "$PROJ/.claude/scripts/dod-check.py" ]
  [ -f "$PROJ/.claude/scripts/round-log.py" ]
  # .ci/ci-status.sh is in the Copilot registry too: it stays, only leaves the Claude list
  [ -f "$PROJ/.ci/ci-status.sh" ]
  [ "$(reg .claude/alespec-install.json "['files'].get('.ci/ci-status.sh')")" = "None" ]
  [ "$(reg .github/alespec-install.json "['files'].get('.ci/ci-status.sh') is not None")" = "True" ]
}

# @case T1-083 switches=--uninstall ci=claude-code platforms=copilot errors="Nothing to remove"
@test "T1-083 --uninstall: the unchanged framework file is deleted; the modified, the shared and the project files stay" {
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
@test "T1-084 conflicting project file in the framework's place: stops non-interactively, with --force too; can be skipped interactively" {
  # the project's own, unprefixed `reviewer.md` does not conflict with the framework's `as-reviewer.md`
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
@test "T1-085 old installation without a file list: stops with the action to take, writes nothing (with centralized --force too)" {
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
  # a conflicting project file stops the centralized --force reinstall too
  rm -rf "$PROJ/.claude"
  mkdir -p "$PROJ/.claude/agents"
  echo "saját" > "$PROJ/.claude/agents/as-reviewer.md"
  run "$INSTALL" --platform claude --path "$PROJ" --force --sdd-mode centralized --ci-agent claude-code
  assert_status 1
  assert_output_has "Conflicting files"
}

# @case T1-086 ci=claude-code,cursor platforms=claude,antigravity,copilot,codex
@test "T1-086 several platforms in one project: one after the other without conflict; the hash of the shared framework file is the same everywhere" {
  # READMEs left over after deleting the framework folders of an old installation do not stop it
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
  # a different CI agent overwrites the shared entry point, with a log line, and the new hash is everywhere
  run "$INSTALL" --platform claude --path "$PROJ" --sdd-mode centralized --ci-agent cursor
  assert_status 0
  assert_output_has "Shared framework file with new content (also updated in the registries of the other platforms): .ci/ci-run-skill.sh"
  new="$(sha256sum "$PROJ/.ci/ci-run-skill.sh" | cut -d' ' -f1)"
  [ "$(reg .agents/alespec-install.json "['files']['.ci/ci-run-skill.sh']")" = "$new" ]
  [ "$(reg .github/alespec-install.json "['files']['.ci/ci-run-skill.sh']")" = "$new" ]
  # Codex after Antigravity (the exclusion overridden with --force): the shared .agents/skills/ paths
  # leave the Antigravity list and show as missing there
  run "$INSTALL" --platform codex --path "$PROJ" --force --sdd-mode centralized --ci-agent cursor
  assert_status 0
  [ "$(reg .agents/alespec-install.json "['files'].get('.agents/skills/as-version/SKILL.md')")" = "None" ]
  [ "$(reg .agents/alespec-install.json "['displaced'].count('.agents/skills/as-version/SKILL.md')")" = "1" ]
  run python3 "$PROJ/.agents/scripts/alespec-version.py" --verify
  assert_status 1
  assert_output_has "missing (overwritten by the installation of another platform): .agents/skills/as-version/SKILL.md"
  # and the other way round: Antigravity after Codex — they leave the Codex list; after removing
  # Antigravity, reinstalling Codex brings its skills back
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
@test "T1-087 --uninstall interactively: list, question; stops on an old installation and on a helper error" {
  install_ok --platform claude
  run bash -c "printf '%s\n' '$PROJ' 4 n | '$INSTALL' --uninstall"
  assert_status 1
  assert_output_has "To be deleted (unchanged framework file)"
  assert_output_has "Uninstall aborted."
  [ -f "$PROJ/.claude/alespec-install.json" ]
  # a helper error (e.g. permissions) does not stay silent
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
@test "T1-088 the source address (source_url) goes into the registry without credentials" {
  ( cd "$SRC" && git init -q && git remote add origin "https://u:t0ken@example.invalid/x/ale-spec.git" )
  install_ok --platform claude
  [ "$(reg .claude/alespec-install.json "['source_url']")" = "https://example.invalid/x/ale-spec.git" ]
  ! grep -q "t0ken" "$PROJ/.claude/alespec-install.json"
}

# ── the Copilot session settings: .github/copilot/settings.json ─────────────────

# One key of settings.json, and the state of the registry's flag.
csv() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get(sys.argv[2]))' "$PROJ/.github/copilot/settings.json" "$1"; }
csmark() { python3 -c 'import json,sys; print((json.load(open(sys.argv[1])).get("copilot_settings") or {}).get(sys.argv[2], {}).get("state"))' "$PROJ/.github/alespec-install.json" "$1"; }
cs_seed() { mkdir -p "$PROJ/.github/copilot"; printf '%s\n' "$1" > "$PROJ/.github/copilot/settings.json"; }

# @case T1-089 switches=--force platforms=copilot
@test "T1-089 Copilot: the reasoning-effort, the two keys of settings.json (the rest stays), the phase-effort.json; non-interactively without --force it keeps, unflagged" {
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
@test "T1-090 Copilot: --on-copilot-settings keep → permanent (project), not even --force overwrites it; a project and a non-project key together with --force; overwrite overwrites both" {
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
@test "T1-091 Copilot: the framework value changes between two installs → silent update; --uninstall only removes the framework value, deletes the emptied file" {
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
@test "T1-092 Copilot interactively: a different model → question; k = keep (project), o = overwrite" {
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
@test "T1-093 --on-copilot-settings: missing and unknown value" {
  run "$INSTALL" --platform copilot --path "$PROJ" --on-copilot-settings
  assert_status 2
  assert_output_has "--on-copilot-settings is missing its value."
  run "$INSTALL" --platform copilot --path "$PROJ" --on-copilot-settings maybe
  assert_status 2
  assert_output_has "Unknown --on-copilot-settings value"
}

# ── the old installation without a registry, and the lifecycle per platform ───────

# The hash of the project's files without the registries (`installed_at` changes on every install).
tree_hash() { (cd "$PROJ" && find . -path ./.git -prune -o -type f ! -name alespec-install.json -exec sha256sum {} + | sort); }

# @case T1-094 switches=--uninstall errors="Old installation (no file list): delete the framework folders listed above, then install again.|Old installation (no file list): delete the framework folders listed above by hand.|Nothing to remove:" platforms=claude,codex,antigravity,copilot
@test "T1-094 old installation without a registry: at least 5 framework files → old installation; below the threshold a conflict; shared folder; Copilot file pattern" {
  # (a) today's install, the registry deleted → the install sees an old installation, writes nothing
  install_ok --platform claude
  rm "$PROJ/.claude/alespec-install.json"
  before="$(tree_hash)"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "the platform has no registry, but its framework folders hold"
  assert_output_has "If these folders also hold skills or agents of the project, save them first."
  assert_output_has "Old installation (no file list): delete the framework folders listed above, then install again."
  assert_output_has ".claude/skills"
  # (b) the uninstall too: an old installation, not "no installation"; deletes nothing
  run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "If these folders also hold skills or agents of the project"
  assert_output_has "Old installation (no file list): delete the framework folders listed above by hand."
  [ "$(tree_hash)" = "$before" ]
  # (c) four own, framework-named files without a registry: below the threshold, conflicting files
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
  # (d) an old codex (without a registry) next to today's antigravity: the shared .agents/skills
  # is not among the folders to delete, a line names it
  rm -rf "$PROJ"/.claude "$PROJ"/.alespec-*
  OTHER="$BATS_TEST_TMPDIR/other"
  mkdir -p "$OTHER"
  run "$INSTALL" --platform codex --path "$OTHER"
  assert_status 0
  install_ok --platform antigravity
  cp -r "$OTHER/.codex" "$PROJ/.codex"
  rm "$PROJ/.codex/alespec-install.json"
  # --force only overrides the installer's shared-folder exclusion (T1-086); not the old installation
  run "$INSTALL" --platform codex --path "$PROJ" --force
  assert_status 1
  assert_output_has "${PROJ}/.agents/skills also belongs to another installed platform (antigravity) — do not delete it."
  assert_output_has "- ${PROJ}/.codex/agents"
  ! printf '%s' "$output" | grep -q -- "- ${PROJ}/.agents/skills$"
  # (e) Copilot without a registry: the framework's instruction files as a file pattern, the project's own not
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

# The platform's scripts folder in the test project.
scripts_dir() { case "$1" in claude) echo .claude ;; codex) echo .codex ;; antigravity*) echo .agents ;; cursor) echo .cursor ;; copilot) echo .github ;; esac; }

# @case T1-095 switches=--uninstall,--force platforms=claude,codex,antigravity,antigravity-legacy,cursor,copilot
@test "T1-095 the lifecycle on every platform: empty install, unchanged reinstall, uninstall from an existing and a missing installation, old installation without a registry" {
  for p in claude codex antigravity antigravity-legacy cursor copilot; do
    rm -rf "$PROJ"; mkdir -p "$PROJ/specs"; echo "saját" > "$PROJ/specs/notes.md"
    force=(); [ "$p" = "antigravity-legacy" ] && force=(--force)
    d="$(scripts_dir "$p")"
    # 1. into an empty project
    run "$INSTALL" --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 0
    [ "$(reg "$d/alespec-install.json" "['schema']")" = "2" ]
    run python3 "$PROJ/$d/scripts/alespec-version.py" --verify
    assert_status 0
    # 2. unchanged reinstall: no question, no modified or conflicting file, the tree and the list are the same
    before="$(tree_hash)"
    files="$(reg "$d/alespec-install.json" "['files']")"
    run "$INSTALL" --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 0
    ! printf '%s' "$output" | grep -q "Locally modified\|Conflicting files\|Overwritten"
    [ "$(tree_hash)" = "$before" ]
    [ "$(reg "$d/alespec-install.json" "['files']")" = "$files" ]
    # 3. uninstall: every file of the list and the registry are gone, the project's files stayed
    cp "$PROJ/$d/alespec-install.json" "$BATS_TEST_TMPDIR/reg-$p.json"
    run "$INSTALL" --uninstall --platform "$p" --path "$PROJ" "${force[@]}"
    assert_status 0
    [ ! -e "$PROJ/$d/alespec-install.json" ]
    run python3 -c 'import json,os,sys; left=[f for f in json.load(open(sys.argv[1]))["files"] if os.path.lexists(os.path.join(sys.argv[2], f))]; print("maradt:", left); sys.exit(1 if left else 0)' "$BATS_TEST_TMPDIR/reg-$p.json" "$PROJ"
    assert_status 0
    grep -qx "saját" "$PROJ/specs/notes.md"
    # 4. uninstall where there is no installation: after 3., and in an untouched empty project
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
    # 5. old installation without a registry: both install and uninstall stop, write nothing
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
@test "T1-097 .gitignore: .alespec-docs/ is gitignored, once — not twice after a reinstall either" {
  install_ok --platform claude
  [ -d "$PROJ/.alespec-docs" ]
  [ "$(grep -cx '.alespec-docs/\*' "$PROJ/.gitignore")" = "1" ]
  run "$INSTALL" --platform claude --path "$PROJ" --force
  assert_status 0
  [ "$(grep -cx '.alespec-docs/\*' "$PROJ/.gitignore")" = "1" ]
}

# @case T1-098
@test "T1-098 interactive: the old Hungarian answer letters are accepted too (t = keep, i = yes)" {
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
@test "T1-096 history: an install with --path goes on the list too, as the latest; not with ALESPEC_NO_HISTORY=1; --uninstall takes it off after the last agent" {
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
  # after the first uninstall an agent remains: the list stays; after the last one it is removed
  ALESPEC_NO_HISTORY= run "$INSTALL" --uninstall --platform claude --path "$PROJ"
  assert_status 0
  grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  ALESPEC_NO_HISTORY= run "$INSTALL" --uninstall --platform codex --path "$PROJ"
  assert_status 0
  ! grep -q "^PROJECT=$PROJ\$" "$SRC/history"
  grep -q '^LAST=/valahol/mashol$' "$SRC/history"
}

# ── the installations on the machine: the opening question, the tree of option 2, option 3, --update-all ──

# Two installed projects on the list (`PROJ` claude, in training mode; `PROJ2` cursor, hu/hu).
two_projects() {
  PROJ2="${BATS_TEST_TMPDIR}/proj2"
  mkdir -p "${PROJ2}"
  ALESPEC_NO_HISTORY= run "$INSTALL" --platform claude --path "$PROJ" --training-mode
  assert_status 0
  ALESPEC_NO_HISTORY= run "$INSTALL" --platform cursor --path "$PROJ2" --prompt-lang hu --project-lang hu
  assert_status 0
}

# The menu with the keystrokes (redirected input: `ALESPEC_KEYS_FROM_STDIN=1`).
menu() {
  run bash -c "printf '$1' | ALESPEC_NO_HISTORY= ALESPEC_KEYS_FROM_STDIN=1 '$INSTALL'"
}

# @case T1-124 platforms=claude
@test "T1-124 opening question: none with an empty list; with only deleted paths it prints once, and asks nothing" {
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
@test "T1-125 the tree of option 2: ↑/↓, space, Enter; Esc and b go back; q quits; does not start with nothing ticked; only the ticked one is updated" {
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
  # untick all, Enter: nothing to start; down to the agent of PROJ2, tick, Enter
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
@test "T1-126 option 3: the agent's settings are the defaults, without a path question; the row for entering the path by hand with an empty question" {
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
@test "T1-127 --update-all: everyone with their own settings (training mode stays); a conflict is skipped, summarized; --path only that project" {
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
@test "T1-128 --update-all with another install switch: stops" {
  run "$INSTALL" --update-all --platform claude
  assert_status 2
  assert_output_has "--update-all keeps the settings of every installation: it can only be combined with --path."
  run "$INSTALL" --update-all --training-mode
  assert_status 2
}

# ── the git provider: switch, registry, inheritance, wiring into .ci/ ─────────

# The hash of every file of the project, registries included (for the "nothing was written" check).
full_hash() { (cd "$PROJ" && find . -path ./.git -prune -o -type f -exec sha256sum {} + | sort); }

# The helper's read-only query (`PROVIDER inherited=… ci=… ci_agent=…`).
provider_query() { python3 "$SRC/prompts/scripts/install-helper.py" --print-git-provider "$PROJ" "$1"; }

# @case T1-099 switches=--git-provider errors="--git-provider is missing its value.|Azure DevOps is not implemented yet.|Unknown git provider:" platforms=claude
@test "T1-099 --git-provider: every value into the registry; azure, unknown and missing value → exit 2" {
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
@test "T1-100 without the switch no git_provider key, empty CI_PROVIDER; with gitlab, gitlab in the three entry points" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  [ "$(reg .claude/alespec-install.json "['git_provider'] if 'git_provider' in d else 'nincs'")" = "nincs" ]
  [ "$(grep -c '^CI_PROVIDER=""$' "$PROJ"/.ci/*.sh | grep -c ':1$')" = "3" ]
  assert_output_has "Git provider: not decided"
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  [ "$(cat "$PROJ"/.ci/*.sh | grep -c '^CI_PROVIDER="gitlab"$')" = "3" ]
  assert_output_has "Git provider: GitLab"
  # the key in its place: after project_lang
  python3 -c 'import json,sys; k=list(json.load(open(sys.argv[1]))); assert k.index("git_provider")==k.index("project_lang")+1, k' \
    "$PROJ/.claude/alespec-install.json"
}

# @case T1-101 switches=--git-provider,--sdd-mode,--ci-agent errors="Centralized SDD needs GitHub or GitLab as the git provider" ci=claude-code platforms=claude
@test "T1-101 the centralized path only with GitHub/GitLab: exit 2 with the switch and with an inherited value too, without writing" {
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
@test "T1-102 inheritance: a reinstall without the switch keeps it (in .ci/ too), the switch overwrites it" {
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
@test "T1-103 one project, one provider: the second platform inherits, the switch rewrites every registry" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  install_ok --platform cursor --sdd-mode centralized --ci-agent claude-code
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "gitlab" ]
  install_ok --platform cursor --force --sdd-mode centralized --ci-agent claude-code --git-provider github
  assert_output_has ".claude/alespec-install.json: git_provider gitlab → github"
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "github" ]
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "github" ]
  # an update of the first platform without the switch does not write it back
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code
  [ "$(cat "$PROJ"/.ci/*.sh | grep -c '^CI_PROVIDER="github"$')" = "3" ]
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "github" ]
  # a different value edited by hand: the update without the switch writes it to its own, with a line
  sed -i 's/"git_provider": "github"/"git_provider": "gitlab"/' "$PROJ/.cursor/alespec-install.json"
  install_ok --platform claude --force --sdd-mode centralized --ci-agent claude-code
  assert_output_has ".cursor/alespec-install.json: git_provider gitlab → github"
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "github" ]
}

# @case T1-104 switches=--git-provider platforms=claude,copilot,cursor
@test "T1-104 a run without a provider does not touch the other registries; no inheritance with contradicting values" {
  install_ok --platform claude
  before="$(sha256sum < "$PROJ/.claude/alespec-install.json")"
  install_ok --platform copilot
  [ "$(sha256sum < "$PROJ/.claude/alespec-install.json")" = "$before" ]
  # a contradiction only arises by hand
  install_ok --platform claude --force --git-provider gitlab
  sed -i 's/"git_provider": "gitlab"/"git_provider": "github"/' "$PROJ/.github/alespec-install.json"
  install_ok --platform cursor
  assert_output_has "the registries of the project name different git providers (github, gitlab)"
  [ "$(reg .cursor/alespec-install.json "['git_provider'] if 'git_provider' in d else 'nincs'")" = "nincs" ]
}

# @case T1-105 switches=--uninstall,--git-provider platforms=claude,copilot
@test "T1-105 after uninstall: no inheritance with one platform, with two platforms it inherits from the remaining one" {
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
@test "T1-106 next to another platform's centralized .ci/: an isolated different or local value → exit 2, without writing; passes without the switch" {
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
  # the "one more platform" path: passes without switches, .ci/ unchanged byte for byte
  ci_before="$(cat "$PROJ"/.ci/*.sh | sha256sum)"
  install_ok --platform cursor
  [ "$(reg .cursor/alespec-install.json "['git_provider']")" = "gitlab" ]
  [ "$(cat "$PROJ"/.ci/*.sh | sha256sum)" = "$ci_before" ]
}

# @case T1-107 switches=--git-provider,--sdd-mode ci=claude-code platforms=claude,copilot
@test "T1-107 next to a missing or empty CI_PROVIDER line a different github passes, local does not; a single-platform .ci/ is deleted when isolated" {
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code
  install_ok --platform copilot --git-provider github
  [ "$(reg .github/alespec-install.json "['git_provider']")" = "github" ]
  run "$INSTALL" --platform copilot --path "$PROJ" --force --git-provider local
  assert_status 2
  # a .ci/ from before list26: no CI_PROVIDER line
  sed -i '/^CI_PROVIDER=/d' "$PROJ/.ci/ci-run-review-merge.sh"
  install_ok --platform copilot --force --git-provider gitlab
  run "$INSTALL" --platform copilot --path "$PROJ" --force --git-provider bitbucket-server
  assert_status 2
  # single-platform centralized gitlab, isolated bitbucket-cloud: .ci/ is deleted, nothing to differ from
  rm -rf "$PROJ"; mkdir -p "$PROJ"
  install_ok --platform claude --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
  install_ok --platform claude --force --git-provider bitbucket-cloud
  [ ! -e "$PROJ/.ci" ]
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "bitbucket-cloud" ]
}

# @case T1-108 ci=claude-code platforms=claude,copilot
@test "T1-108 --print-git-provider: the inherited value, and the values of .ci/ only next to another platform's .ci/" {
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
@test "T1-109 interactive provider menu: Enter = no decision; the greyed-out Azure asks again; Enter keeps the previous value" {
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
@test "T1-110 interactive: with local the centralized row of 2/d is greyed out, cannot be chosen" {
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' 5 2 '' | '$INSTALL'"
  assert_status 0
  assert_output_has "Centralized — needs GitHub or GitLab (the git provider: Local (no PR))"
  assert_output_has "Centralized SDD needs GitHub or GitLab — choose 1"
  [ ! -e "$PROJ/.ci" ]
  [ "$(reg .claude/alespec-install.json "['git_provider']")" = "local" ]
}

# @case T1-111 ci=claude-code platforms=claude,copilot
@test "T1-111 interactive, next to another platform's .ci/: local exit 2 at once; a different github exit 2 when isolated, passes when centralized" {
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
@test "T1-112 querying the previous installation fails: exit 1, without writing" {
  printf 'import sys\nsys.exit(3)\n' > "$SRC/prompts/scripts/install-helper.py"
  run "$INSTALL" --platform claude --path "$PROJ"
  assert_status 1
  assert_output_has "An error occurred while reading the previous installation!"
  [ -z "$(ls -A "$PROJ")" ]
}

# ── training mode (--training-mode) ──────────────────────────────────────────

# @case T1-113 switches=--training-mode platforms=claude
@test "T1-113 --training-mode: the eight skills are the training version, the registry key, the ON line" {
  install_ok --platform claude --prompt-lang hu --project-lang hu --training-mode
  assert_output_has "TRAINING MODE — DO NOT USE IN PRODUCTION. 02–05, quick-flow, 07-validate and validate-quick-flow are the short training versions (the model decides instead of asking"
  # the line is on the opening screen (below the "Welcome" block) and in the summary too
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
@test "T1-114 --training-mode + centralized with a CI agent → exit 2, without writing" {
  run "$INSTALL" --platform claude --path "$PROJ" --training-mode --sdd-mode centralized --ci-agent claude-code --git-provider github
  assert_status 2
  assert_output_has "--training-mode with --sdd-mode centralized only works with --ci-agent none (ale-spec does not run on CI)."
  [ -z "$(ls -A "$PROJ")" ]
}

# @case T1-115 switches=--training-mode platforms=claude
@test "T1-115 reinstall without the switch: the full version back, the OFF line, no key" {
  install_ok --platform claude --training-mode
  install_ok --platform claude --force
  assert_output_has "Training mode: OFF — the full 02–05, quick-flow, 07-validate and validate-quick-flow are installed again"
  ! grep -q 'alespec:training-version' "$PROJ/.claude/skills/as-05-analyze/SKILL.md"
  ! grep -q 'alespec:training-version' "$PROJ/.claude/skills/as-02-write-spec/SKILL.md"
  ! grep -q 'training_mode' "$PROJ/.claude/alespec-install.json"
}

# @case T1-117 switches=--training-mode platforms=claude
@test "T1-117 --training-mode interactively: asks about the languages and the cycle end too (Enter = isolated)" {
  run bash -c "printf '%s\n' '$PROJ' 4 2 3 '' '' '' | '$INSTALL' --training-mode"
  assert_status 0
  assert_output_has "Which language should the PROMPTS be in?"
  assert_output_has "Which language should the PROJECT be in?"
  # the project language: 1) English [default] · 2) Hungarian; the planned ones greyed out, without a number —
  # 3 cannot be chosen (warns, asks again), Enter is English
  assert_output_has "1) English [default]"
  assert_output_has "Polish   (coming soon)"
  assert_output_has "German   (coming soon)"
  assert_output_has "Spanish  (coming soon)"
  # the greyed-out rows in both language menus (prompt and project), Polish is the last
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
@test "T1-116 --training-mode without --sdd-mode: no cycle-end menu, isolated" {
  run "$INSTALL" --platform claude --path "$PROJ" --training-mode < /dev/null
  assert_status 0
  [[ "$output" != *"How does a cycle close?"* ]]
  [ ! -d "$PROJ/.ci" ]
  grep -q '"training_mode": true' "$PROJ/.claude/alespec-install.json"
}

# @case T1-123 switches=--default-agent platforms=claude,copilot errors="Unknown default agent:|is not installed in this project|--default-agent is missing its value."
@test "T1-123 --default-agent: the choice goes into agent.local.env (untracked); invalid → exit 2; not installed → exit 1; interactively it only asks with a second platform" {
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
  # one platform: no question, and no file
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' | '$INSTALL'"
  assert_status 0
  [[ "$output" != *"The default agent of ./alespec"* ]]
  [ ! -e "$PROJ/.alespec-env/agent.local.env" ]
  # the ci_agent key in the registry (the model of ./alespec)
  [ "$(reg .claude/alespec-install.json "['ci_agent']['model']")" = "$(python3 -c "import json;print(json.load(open('$SRC/prompts/models.json'))['claude']['ci_agent']['model'])")" ]
  # second platform non-interactively: the choice into the file, the line into .gitignore
  run "$INSTALL" --platform copilot --path "$PROJ" --default-agent copilot
  assert_status 0
  assert_output_has "Default agent of ./alespec: copilot"
  grep -qx 'ALESPEC_DEFAULT_AGENT=copilot' "$PROJ/.alespec-env/agent.local.env"
  grep -qx '.alespec-env/agent.local.env' "$PROJ/.gitignore"
  # interactively, with two platforms: asks; Enter is the saved choice (copilot), 1 is the one being installed
  run bash -c "printf '%s\n' '$PROJ' 4 '' '' '' '' 1 | '$INSTALL'"
  assert_status 0
  assert_output_has "The default agent of ./alespec"
  grep -qx 'ALESPEC_DEFAULT_AGENT=claude' "$PROJ/.alespec-env/agent.local.env"
  [ "$(grep -c ALESPEC_DEFAULT_AGENT "$PROJ/.alespec-env/agent.local.env")" = "1" ]
}
