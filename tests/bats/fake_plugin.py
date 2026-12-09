#!/usr/bin/env python3
"""Hamis gyári plugin a T1/T1′ `install-plugin` eseteihez (a forrásmásolat
`prompts/plugins/<név>/` mappájába; a valódi repóba nem ír).

    fake_plugin.py <src> <név> internal-import|old-contract|bad-answer|env-fatal|ok [<verzió>]
"""

import json
import sys
from pathlib import Path

BODY = {
    "ok": ('import alespec_plugin as ap\n'
           'ctx = ap.context()\nctx.finish("PASS", "fine")\n'),
    "internal-import": ('import lang_keys\nimport alespec_plugin as ap\n'
                        'ctx = ap.context()\nctx.finish("PASS", "fine")\n'),
    "old-contract": ('import alespec_plugin as ap\n'
                     'ctx = ap.context()\nctx.finish("PASS", "fine")\n'),
    "bad-answer": 'print("no answer")\n',
    "env-fatal": ('import alespec_plugin as ap\n'
                  'ctx = ap.context()\n'
                  'ctx.finish("FAIL_FATAL", "no podman on this machine", '
                  'instructions="install podman or use sonar-remote")\n'),
}


def main(src, name, mode, version="1.0.0"):
    d = Path(src) / "prompts" / "plugins" / name
    d.mkdir(parents=True, exist_ok=True)
    manifest = {"contract": 0 if mode == "old-contract" else 1, "name": name, "type": "command",
                "version": version, "description": f"Test plugin ({mode}).",
                "defaults": {"run": [], "teardown": [], "plugin_settings": {}}}
    (d / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (d / "run.py").write_text(BODY[mode], encoding="utf-8")
    # a telepítő a beállítás sémáját is ellenőrzi (`setup.json` és a két nyelvi szöveg)
    (d / "setup.json").write_text(json.dumps({"schema": 1, "questions": []}) + "\n", encoding="utf-8")
    for lang in ("hu", "en"):
        (d / "lang" / lang).mkdir(parents=True, exist_ok=True)
        (d / "lang" / lang / "setup.json").write_text(
            json.dumps({"intro": f"Test plugin ({mode}).", "questions": {}}) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
