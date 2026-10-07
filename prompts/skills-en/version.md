---
name: as-version
description: "alespec - helper command. The installed ale-spec version: from which source branch and commit the installation was made, and if from a tagged commit of the main branch, from which release. It prints one line from the alespec-install.json file of the platform folder; with --json the raw data. It is not a phase: it is not part of the 00-09 process, it can be called at any time."
output: []
---
# The installed ale-spec version
<!-- INCLUDE:lang/output-language.md#output-language -->

---

This command tells which ale-spec state is installed **on this platform**: the branch and the commit of the source repository, and if you installed from a tagged commit of the main branch (`main` / `master`), the release tag. The data comes from the `alespec-install.json` written by the installer (in the folder of the platform, next to the scripts folder). It does not look at the installations of the other platforms: in the same project the different agents can be installed from different versions.

## Your task

1. **Run the script**, from the root of the project:

   > **Python command (platform-dependent):** the examples use `python3` (Linux/macOS). On **Windows** `python3` often does not exist — or it is the Microsoft Store stub, which opens the Store —, so there the correct call is `python` or `py -3`. If `python3` gives a "command not found" / "not recognized" error, **try again with `python`, then with `py -3`**, using the same parameters. This is not a bug in the script, and it is not a reason to stop.

   ```bash
   python3 <platform-scripts-mappa>/alespec-version.py
   ```

   If the user asks for the raw data (`--json`), run it with that switch.

2. **Give back the output word for word.** Do not interpret it, do not add to it, and do not search the file system for other version data — the script is the only source.

3. **`exit 2`** → the version of the installation is not known (the file is missing: the framework was installed by an installer older than this). Give back the message of the script: the fix is a reinstall.
