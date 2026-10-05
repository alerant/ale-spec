#!/usr/bin/env python3
"""A Sonar-réteg közös szabályai — a `static-checks.py`, a `sonar-gate.py` és a
`ci-run-review-merge.sh` ugyanezt hívja, hogy ne térhessenek el.

· `Sonar mode` mező a `conventions.md` Sonar-szekciójából: `local` · `central` · `none`.
  Hiányzó vagy ismeretlen érték NEM esik vissza semmire (a hívó `exit 2`-t ad).
· A ciklus a projekt-kulcsba: a scanner parancsában a `{cycle}` helyőrző `cycle-NN`,
  a `central` módú kapu kulcsa `<projekt-kulcs>-cycle-NN`.
· Az elérés-ellenőrzés: a szerver `UP`, és a projekt Quality Gate-je a
  rendelkezésre álló hitelesítéssel lekérdezhető.

CLI (a bash-belépőnek):

    sonar_common.py mode <conventions.md>        # a mód neve; exit 2, ha hiányzik/ismeretlen
    sonar_common.py reachable <conventions.md>   # exit 0 elérhető · exit 2 nem; a teendőt kiírja
"""

import base64
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from lang_keys import fld, sec

MODES = ("local", "central", "none")
_CYCLE_RE = re.compile(r"cycle-(\d+)")


def cycle_token(*candidates):
    """`cycle-NN` az első olyan útvonalból/névből, amelyben van; különben None."""
    for c in candidates:
        if not c:
            continue
        m = _CYCLE_RE.search(str(c))
        if m:
            return f"cycle-{m.group(1)}"
    return None


def project_key_for(key, cycle):
    """A ciklusonkénti kulcs: `<projekt-kulcs>-cycle-NN` (idempotens)."""
    if not key or not cycle or key.endswith("-" + cycle):
        return key
    return f"{key}-{cycle}"


def sonar_block(text):
    """A conventions.md Sonar-szekciójának törzse, vagy None, ha nincs ilyen szekció."""
    m = re.search(r"^##\s+" + re.escape(sec("cv_sonar")) + r"\s*$", text, re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    tail = text[m.end():]
    nxt = re.search(r"^##\s", tail, re.MULTILINE)
    return tail[: nxt.start()] if nxt else tail


def read_mode(conventions_path):
    """(mód, hiba). Szekció nélkül: (None, None) — nincs Sonar-réteg."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None, None
    block = sonar_block(text)
    if block is None:
        return None, None
    m = re.search(r"\*\*" + re.escape(fld("f_sonar_mode")) + r":\*\*\s*`?([^\s`]*)`?", block)
    value = (m.group(1).strip().lower() if m else "")
    if value not in MODES:
        shown = f"`{value}`" if value else "hiányzik"
        return None, (f"a `## {sec('cv_sonar')}` szekció `{fld('f_sonar_mode')}` mezője {shown}; "
                      f"az érvényes értékek: {' · '.join(MODES)} (nincs implicit alapérték)")
    return value, None


def _get(url, token, timeout=15):
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{token}:".encode()).decode())
    return urllib.request.urlopen(req, timeout=timeout)


def check_reachable(url, project_key, token):
    """(ok, üzenet). A szerver `UP`, és a Quality Gate lekérdezhető (auth nélkül is,
    ha a szerver így van beállítva). A 404 (a projekt még nem létezik) rendben van:
    az első elemzés hozza létre."""
    base = url.rstrip("/")
    try:
        with _get(base + "/api/system/status", token) as resp:
            status = json.loads(resp.read().decode("utf-8")).get("status")
        if status != "UP":
            return False, f"a Sonar szerver nem működik teljesen (státusz: {status})"
    except Exception as e:
        return False, f"a Sonar szerver nem érhető el ({base}): {e}"
    probe = f"{base}/api/qualitygates/project_status?" + urllib.parse.urlencode({"projectKey": project_key or "x"})
    try:
        with _get(probe, token):
            return True, "elérhető"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return True, "elérhető (a projekt az első elemzéskor jön létre)"
        if e.code in (401, 403):
            return False, f"a Sonar auth nélkül nem kérdezhető le ({e.code})"
        return False, f"a Sonar API {e.code} választ adott"
    except Exception as e:
        return False, f"a Sonar API nem érhető el: {e}"


def read_url_and_key(conventions_path):
    """(url, projekt-kulcs) a Sonar-szekcióból, best-effort."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None, None
    block = sonar_block(text) or ""
    url = re.search(r"https?://[^\s`)>]+", block)
    key = re.search(r"(?:projectKey|project key|projekt kulcs)[^:]*:\*?\*?\s*`?([\w.:\-]+)`?", block, re.IGNORECASE)
    return (url.group(0) if url else None), (key.group(1) if key else None)


def _main(argv):
    import os
    from secrets_env import load_secrets
    if len(argv) < 3 or argv[1] not in ("mode", "reachable"):
        print(__doc__, file=sys.stderr)
        return 2
    conv = argv[2]
    mode, err = read_mode(conv)
    if argv[1] == "mode":
        if err:
            print("HIBA: " + err, file=sys.stderr)
            return 2
        print(mode or "")
        return 0
    load_secrets(quiet=True)
    url, key = read_url_and_key(conv)
    url = os.environ.get("SONAR_HOST_URL") or url
    key = os.environ.get("SONAR_PROJECT_KEY") or key
    if not url:
        print("HIBA: nincs Sonar host URL (a conventions.md Sonar-szekciójában vagy a SONAR_HOST_URL-ben)",
              file=sys.stderr)
        return 2
    ok, msg = check_reachable(url, key, os.environ.get("SONAR_TOKEN"))
    print(msg, file=sys.stderr if not ok else sys.stdout)
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
