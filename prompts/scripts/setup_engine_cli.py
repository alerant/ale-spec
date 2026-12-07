"""A `./alespec setup-engine` (az `alespec_cli` tölti be): a projekt-beállítás motorja, `setup-engine.py`.
Az `/as-project-setup` skill hívja; a fejlesztő a terminálból is léptetheti (`next`, `answer`, `status`)."""

import alespec_cli as cli


@cli.command("setup-engine", "cli_desc_setup_engine")
def _setup_engine(args):
    return cli.run_script("setup-engine.py", args)
