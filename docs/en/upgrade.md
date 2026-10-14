# Updating, uninstalling, troubleshooting

← [Back to the landing page](../../README.md) · [Page index](README.md)

The installer keeps a file list of the framework's installed files per platform (`alespec-install.json` in the platform's folder, with sha256). From it a reinstall sees what you modified locally, what is not the framework's, and what left the source; uninstalling and `/as-version --verify` work from it too. The detailed behaviour is on the [Installation](installation.md#reinstalling-the-file-list-modified-and-conflicting-files) page; this page collects the common tasks and the reasons of the stops in one place.

## What do you want to do?

The commands run from the framework's source folder (where you cloned the ale-spec repository); on Windows `.\install.ps1` takes the same switches, in PowerShell form (`-Platform`, `-Path`, `-Force`, `-Uninstall`).

| what you want | command | when |
|---|---|---|
| update to a newer release | `git checkout v<X.Y.Z>` in the framework's source, then `./install.sh --platform <name> --path <project>` | when `/as-version --check` reports a newer release; the unchanged framework files are updated without a question |
| carry over a `conventions.md` in the old format | `/as-project-setup update` | after a major-version change, if the entry of a phase stops because of an "old-format `conventions.md`": the existing values in one table, with the proposed new form (the literals of the deploy states, the template-form branch name, deleting retired fields, the missing non-core sections with an `undecided` proposal; from format `3` on the two Sonar fields: `Sonar mode` → `Sonar mode in cycle` with its value, `Sonar in CI` → `Sonar mode in CI` with `container` → `local`, and the `sonar` row with the `{sonar_url}` / `{sonar_key}` placeholders; from format `4` on the `Run categories` column of the `## Test reporting` table, proposed row by row from the tool and the artifact), with one approval; the probes run only for the changed rows |
| install one more platform into the same project | `./install.sh --platform <other> --path <project>` | any time; it reports no conflict on the shared framework files (`.alespec-*/README.md`, `.ci/*.sh`). Codex and Antigravity use a shared `.agents/skills/` folder: of the two, one belongs in a project |
| check whether the installation is intact | `/as-version --verify` | after a strange behaviour, or before a reinstall: it prints the missing and the locally modified framework files |
| see whether there is a newer release | `/as-version --check` | any time; it needs the network, and it only informs |
| uninstall a platform | `./install.sh --uninstall --platform <name> --path <project>` | the unchanged framework files are deleted; the modified ones, the project's files and the read ban on the secrets stay |
| switch platforms | `./install.sh --uninstall --platform <old> --path <project>`, then `./install.sh --platform <new> --path <project>` | when the team moves to another agent; the cycles (`specs/`) and the settings (`.alespec-*`) stay |

The Codex CLI invokes a skill as `$as-<name>` (`$as-version --verify`); the other platforms as `/as-<name>`.

## Troubleshooting

This section is about the stops of the installer; the stops of the phases and the scripts (and the identifiers seen in their output) are collected on the [Troubleshooting](troubleshooting.md) page.

| symptom | cause | what to do |
|---|---|---|
| "Helyben módosított keretfájlok: nem interaktív módban nem írom felül őket." (framework files modified locally) | you modified one of the framework's files (a skill, a subagent, a script, `.alespec-*/README.md`, `.ci/*.sh`) locally, and the installation is non-interactive | run it interactively and decide: overwrite them all, or keep them all (the other files are updated); or pass `--force` if the change may be lost |
| "Ütköző fájlok: a keret a projekt saját fájljait nem írja felül, --force mellett sem." (conflicting files) | a file stands in one of the framework's places that the framework did not install (e.g. an own `.claude/agents/as-reviewer.md`) | rename your own file (the framework's files carry the `as-` prefix, a name without the prefix does not clash), or run the installer interactively and skip it — the rest of the framework is installed |
| "Régi telepítés (nincs fájllista): töröld a fenti keret-mappákat, majd telepíts újra." (old installation without a file list) | the platform was installed by an installer that did not keep a file list yet — the registry has no file list, or there is no registry at all, but at least five framework files stand in the framework folders —, so it cannot be seen what you modified | if the project's own skills or agents stand in the printed folders too, save them first; delete the framework folders it prints (e.g. `.claude/agents`, `.claude/skills`, `.claude/scripts`, `.claude/alespec-install.json`; for Copilot the `.github/instructions/as-*.instructions.md` files too), and install again; the `specs/` and `.alespec-*` folders are untouched. If the output names a folder as another installed platform's (the shared `.agents/skills/`), do not delete it. The `Projekt:` line above it shows which folder the installer looked at — if it is not the one you expected, give the target folder in step 1 (do not accept the offered one with Enter) |
| the centralized pipeline stopped at the installation (a conflicting file or an old installation) | the pipeline reinstalls with `--force`, but `--force` overwrites neither the project's own file nor the old installation | a one-off local task: renaming the own file, or saving the own skills and agents, deleting the old framework folders and a local installation — both committed to the source branch of the PR; the next run passes ([CICD](centralized-ci.md)) |
| "Eltérő Copilot-modell: megtartom" or "Megtartva (a projekt korábban megtartotta)" (a differing / kept Copilot model) | the `model` / `effortLevel` key of `.github/copilot/settings.json` is not the framework value (the cheaper session model); a value kept deliberately before survives the `--force` update too | if you want the framework value (recommended, the cost depends on it): `--on-copilot-settings overwrite`; if the project's: `--on-copilot-settings keep` (lasting) |
| "⚠ Elárvult, helyben módosított keretfájl — megmarad" (orphaned, locally modified framework file) | the file left the new version of the framework, but you modified it locally | the framework no longer tracks it; if you do not need it, delete it |
| `/as-version --verify` prints a "missing (overwritten by the installation of another platform)" line | the installation of the other platform wrote into the `.agents/skills/` folder shared by Codex and Antigravity | reinstalling your own platform brings back its own version; for good, one of the two belongs in a project |
| "Nincs mit eltávolítani" (nothing to uninstall) | there is no installation of this platform in the given project, and no old installation without a registry either (for that the line of the old installation applies) | check the values of `--platform` and `--path` |
| a phase stops: "`conventions.md` is in the old format" | a major-version change of the framework changed the structure of `conventions.md` (the `Conventions format` marker at the top of the file is missing or older), and the framework does not guess the old values | `/as-project-setup update`, then the stopped phase can be started again |
| in Codex: "Unrecognized command '/as-…'" | Codex invokes a skill with the `$` prefix | `$as-<name>` |
