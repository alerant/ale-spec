#!/usr/bin/env python3
"""A próba-kódelemző ítélete: mindig PASS (a végigfutás a bekötést és a `result.json` útját méri)."""
import json
import os
from pathlib import Path

out = Path(os.environ["AS_OUT_DIR"])
out.mkdir(parents=True, exist_ok=True)
(out / "result.json").write_text(json.dumps({"plugin": os.environ.get("AS_PLUGIN_NAME", "fake-analyzer"),
                                             "verdict": "PASS", "items": []}) + "\n", encoding="utf-8")
