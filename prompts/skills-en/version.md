---
name: as-version
description: "(descriptions.json)"
output: []
---
# The installed ale-spec version
<!-- INCLUDE:lang/output-language.md#output-language -->

---

This command tells which ale-spec state is installed **on this platform**: the branch and the commit of the source repository, and the version: with a clean source standing on a release tag, the tag (`v1.0.0`); for every other installation a snapshot, measured from the nearest release (`v1.0.0+27 (snapshot, …)` — 27 commits after `v1.0.0`). The data comes from the `alespec-install.json` written by the installer (in the folder of the platform, next to the scripts folder). It does not look at the installations of the other platforms: in the same project the different agents can be installed from different versions.

## Your task

1. **Run the script**, from the root of the project:

   > **Python command (platform-dependent):** the examples use `python3` (Linux/macOS). On **Windows** `python3` often does not exist — or it is the Microsoft Store stub, which opens the Store —, so there the correct call is `python` or `py -3`. If `python3` gives a "command not found" / "not recognized" error, **try again with `python`, then with `py -3`**, using the same parameters. This is not a bug in the script, and it is not a reason to stop.

   ```bash
   python3 <platform-scripts-mappa>/alespec-version.py
   ```

   If the user asks for the raw data (`--json`), run it with that switch. Two more switches:

   - **`--verify`** — when the user asks whether the installation is intact, whether anything is missing or changed among the framework's files (e.g. after a strange behaviour, or before a reinstall). The script measures the installed framework files against the installer's file list, and prints the missing and the locally modified ones file by file.
   - **`--check`** — when the user asks whether there is a newer ale-spec release. The script looks in the source repository (at the address recorded at installation) whether there is a `v*` release tag newer than the installed one. It needs the network; if the repository cannot be reached, it says so, and that is not an error.

2. **Give back the output word for word.** Do not interpret it, do not add to it, and do not search the file system for other version data — the script is the only source.

3. **`exit 2`** → the version of the installation is not known (the file is missing: the framework was installed by an installer older than this), or with `--verify` the installation has no file list. Give back the message of the script: the fix is a reinstall.

4. **`--verify` `exit 1`** → there is a difference. Give back the list, and say what to do: a reinstall brings back the missing file; about a locally modified file the installer asks whether to keep or overwrite it (if the change is intentional, it can be kept). **Do not restore or rewrite** the files yourself.

5. **`--check`** → always `exit 0` (information only). If there is a newer release, give back its tag and the address of the repository; the update is a reinstall from the new tag.
