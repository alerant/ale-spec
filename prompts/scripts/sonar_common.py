#!/usr/bin/env python3
"""A Sonar-réteg közös szabályai — a `static-checks.py`, a `sonar-gate.py` és a
`ci-run-review-merge.sh` ugyanezt hívja, hogy ne térhessenek el.

· `Sonar mode` mező a `conventions.md` Sonar-szekciójából: `local` · `central` · `none`.
  Hiányzó vagy ismeretlen érték NEM esik vissza semmire (a hívó `exit 2`-t ad).
· A ciklus a projekt-kulcsba: a scanner parancsában a `{cycle}` helyőrző `cycle-NN`,
  a `central` módú kapu kulcsa `<projekt-kulcs>-cycle-NN`.
· Az elérés-ellenőrzés: a szerver `UP`, és a projekt Quality Gate-je a
  rendelkezésre álló hitelesítéssel lekérdezhető.

· A szigorú ellenőrzés (az `00` kapuja): a Sonar-szekció NEM hagyható ki, a `Sonar mode`
  kötelező, és a `none` csak a felhasználó kimondott utasításával érvényes
  (`Sonar mode: none — <a felhasználó utasítása, dátum>`).
· A `Sonar in CI` mező (`container` · `none`): központi szerver nélkül a PR körében
  indíthat-e a CI Sonar-konténert. A hiánya a PR körében emberi döntés (`exit 2`).
· A helyi szerver automatikus indítása (`local` mód): ha nem fut, a szekció (A) sorának
  indító parancsával elindul (a meglévő, leállt konténer `start`-tal), a script megvárja az
  `UP`-ot, és a friss szerveren beállítja a token nélküli hozzáférést.

CLI (a bash-belépőnek és az `00` kapujának):

    sonar_common.py mode <conventions.md>        # a mód neve; exit 2, ha hiányzik/ismeretlen
    sonar_common.py check <conventions.md>       # az `00` kapuja: szakasz + mód + a `none` indoklása
    sonar_common.py ci-mode <conventions.md>     # a `Sonar in CI` értéke; exit 2, ha hiányzik
    sonar_common.py reachable <conventions.md>   # exit 0 elérhető · exit 2 nem; a teendőt kiírja
    sonar_common.py ensure-local <conventions.md> # exit 0 fut · exit 4 nem indítható (az okkal)
"""

import base64
import json
import re
import shutil
import subprocess
import sys
import time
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


def _mode_line(block):
    return re.search(r"\*\*" + re.escape(fld("f_sonar_mode")) + r":\*\*\s*`?([^\s`]*)`?(.*)$",
                     block, re.MULTILINE)


def read_mode(conventions_path, strict=False):
    """(mód, hiba). Szekció nélkül: (None, None) — nincs Sonar-réteg; `strict=True` (az
    `00` kapuja) mellett a hiányzó szekció is hiba, és a `none` indoklás nélkül hiba."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None, (f"a `{conventions_path}` nem olvasható" if strict else None)
    block = sonar_block(text)
    if block is None:
        if strict:
            return None, (f"a `## {sec('cv_sonar')}` szekció hiányzik — nem hagyható ki: a "
                          f"`{fld('f_sonar_mode')}` mondja meg, hogyan érhető el a Sonar "
                          "(`central`, `local`, vagy a felhasználó kimondott utasítására `none`)")
        return None, None
    m = _mode_line(block)
    value = (m.group(1).strip().lower() if m else "")
    if value not in MODES:
        shown = f"`{value}`" if value else "hiányzik"
        return None, (f"a `## {sec('cv_sonar')}` szekció `{fld('f_sonar_mode')}` mezője {shown}; "
                      f"az érvényes értékek: {' · '.join(MODES)} (nincs implicit alapérték)")
    if strict and value == "none":
        reason = re.sub(r"^[\s`*_—–-]+", "", m.group(2) or "").strip()
        if len(reason) < 8:
            return None, (f"`{fld('f_sonar_mode')}: none` indoklás nélkül — a Sonar nélküli futás "
                          "csak a felhasználó kimondott utasítására érvényes, és a mező rögzíti, ki "
                          "és mikor mondta ki (`none — <a felhasználó utasítása, dátum>`)")
    return value, None


_TOKEN_ARG_RE = re.compile(r"sonar\.token|sonar\.login|SONAR_TOKEN", re.IGNORECASE)
_OWN_REPORT_RE = re.compile(r"[\w./-]*sonar[\w-]*report[\w-]*\.(?:py|sh|js|ts)|"
                            r"[\w./-]*report[\w-]*sonar[\w-]*\.(?:py|sh|js|ts)", re.IGNORECASE)


def _section_text(text, title):
    m = re.search(r"^##\s+" + re.escape(title) + r"\s*$", text, re.MULTILINE | re.IGNORECASE)
    if not m:
        return ""
    tail = text[m.end():]
    nxt = re.search(r"^##\s", tail, re.MULTILINE)
    return tail[: nxt.start()] if nxt else tail


def local_mode_warnings(conventions_path):
    """Figyelmeztetések (nem bukás) a `local` módhoz: a keret helyi konténere token
    nélkül fut, ezért ha a scanner-parancs tokent kap, vagy a projekt saját Sonar-riport
    generátort nevez meg, a `conventions.md` egy régebbi útját őrzi. A Sonar-szekciót és
    a statikus ellenőrzések `sonar` sorát nézi."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return []
    mode, _ = read_mode(conventions_path)
    if mode != "local":
        return []
    out = []
    static = _section_text(text, sec("cv_static_checks"))
    sonar_rows = [ln for ln in static.splitlines()
                  if ln.lstrip().startswith("|") and re.search(r"sonar", ln, re.IGNORECASE)]
    scope = "\n".join(sonar_rows) + "\n" + (sonar_block(text) or "")
    if any(_TOKEN_ARG_RE.search(ln) and ("-D" in ln or "sonar-scanner" in ln or "scanner" in ln.lower())
           for ln in scope.splitlines()):
        out.append("FIGYELEM: `Sonar mode: local`, de a scanner-parancs tokent kap (`sonar.token` / "
                   "`SONAR_TOKEN`) — a keret helyi konténere token nélkül fut; a parancsból a token "
                   "elhagyható (lásd az `/as-project-setup` Sonar-interjújának token nélküli útját)")
    m = _OWN_REPORT_RE.search(scope)
    if m:
        out.append(f"FIGYELEM: a `conventions.md` saját Sonar-riport generátort nevez meg (`{m.group(0)}`) "
                   "— a Sonar-riportot a `sonar-gate.py` állítja elő (`--out`); a generátor kivezethető "
                   "(lásd az `/as-project-setup` Sonar-interjúját)")
    return out


def read_ci_mode(conventions_path):
    """A `Sonar in CI` mező értéke (`container` / `none`), vagy None, ha hiányzik."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None
    block = sonar_block(text) or ""
    m = re.search(r"\*\*" + re.escape(fld("f_sonar_in_ci")) + r":\*\*\s*`?([^\s`]*)`?", block)
    value = (m.group(1).strip().lower() if m else "")
    return value if value in ("container", "none") else None


# ── a helyi szerver automatikus indítása (`local` mód) ─────────────────────────
_RUN_CMD_RE = re.compile(r"`((?:podman|docker)\s+run\s[^`]+)`")


def start_command(conventions_path):
    """A Sonar-szekció indító parancsa: az (A) — token nélküli — sor `podman/docker run`
    parancsa, ha van; különben az első ilyen parancs. None, ha nincs."""
    try:
        block = sonar_block(Path(conventions_path).read_text(encoding="utf-8")) or ""
    except OSError:
        return None
    for line in block.splitlines():
        if "(A)" in line:
            m = _RUN_CMD_RE.search(line)
            if m:
                return m.group(1).strip()
    m = _RUN_CMD_RE.search(block)
    return m.group(1).strip() if m else None


def _status(url):
    try:
        with _get(url.rstrip("/") + "/api/system/status", None, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8")).get("status")
    except Exception:
        return None


def _post_admin(url, path, data):
    req = urllib.request.Request(url.rstrip("/") + path, data=urllib.parse.urlencode(data).encode(),
                                 method="POST")
    req.add_header("Authorization", "Basic " + base64.b64encode(b"admin:admin").decode())
    try:
        with urllib.request.urlopen(req, timeout=15):
            return True
    except Exception:
        return False


def ensure_local_server(conventions_path, url, wait_s=300, log=print):
    """(ok, üzenet). Ha a helyi szerver nem fut, kérdés nélkül elindítja a szekció
    indító parancsával (meglévő, leállt konténer → `start`), megvárja az `UP`-ot, és a
    friss szerveren beállítja a token nélküli hozzáférést (az `Anyone` csoport `scan`
    és `provisioning` joga, az alapértelmezett admin fiókkal)."""
    if _status(url) == "UP":
        return True, "a helyi Sonar szerver fut"
    cmd = start_command(conventions_path)
    if not cmd:
        return False, (f"a helyi Sonar szerver nem fut ({url}), és a `## {sec('cv_sonar')}` "
                       "szekcióban nincs indító parancs (`podman run …` / `docker run …`)")
    runner = cmd.split()[0]
    if not shutil.which(runner):
        return False, (f"a helyi Sonar szerver nem fut, és a konténer-futtató (`{runner}`) nem "
                       "érhető el ezen a gépen — telepítsd, vagy indítsd el a szervert kézzel")
    name = re.search(r"--name[ =]([\w.-]+)", cmd)
    started_fresh = True
    if name:
        probe = subprocess.run([runner, "container", "inspect", name.group(1)],
                               capture_output=True, text=True)
        if probe.returncode == 0:
            started_fresh = False
            log(f"· a `{name.group(1)}` konténer létezik, leállt — `{runner} start`")
            proc = subprocess.run([runner, "start", name.group(1)], capture_output=True, text=True)
        else:
            log(f"· a helyi Sonar szerver nem fut — indítás: `{cmd}`")
            proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    else:
        log(f"· a helyi Sonar szerver nem fut — indítás: `{cmd}`")
        proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if proc.returncode != 0:
        return False, ("a Sonar konténer nem indult el: "
                       + ((proc.stderr or proc.stdout or "").strip().splitlines() or ["?"])[-1][:200])
    deadline = time.time() + wait_s
    while time.time() < deadline:
        if _status(url) == "UP":
            break
        time.sleep(5)
    else:
        return False, f"a Sonar szerver {wait_s} másodperc alatt sem lett `UP` ({url})"
    if started_fresh:
        ok = all(_post_admin(url, "/api/permissions/add_group",
                             {"groupName": "Anyone", "permission": p}) for p in ("scan", "provisioning"))
        log("· token nélküli hozzáférés beállítva (Anyone: scan, provisioning)" if ok else
            "· a token nélküli hozzáférés beállítása nem sikerült (az admin jelszó nem az "
            "alapértelmezett?) — ha a scanner tokent kér, a szekció (B) útja kell")
    return True, "a helyi Sonar szerver elindult, `UP`"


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
    if len(argv) < 3 or argv[1] not in ("mode", "reachable", "check", "ci-mode", "ensure-local"):
        print(__doc__, file=sys.stderr)
        return 2
    conv = argv[2]
    if argv[1] == "check":
        mode, err = read_mode(conv, strict=True)
        if err:
            print("HIBA: " + err, file=sys.stderr)
            return 2
        print(f"Sonar mode: {mode}")
        for w in local_mode_warnings(conv):
            print(w, file=sys.stderr)
        return 0
    if argv[1] == "ci-mode":
        value = read_ci_mode(conv)
        if value is None:
            print(f"HIBA: a `## {sec('cv_sonar')}` szekcióban nincs `{fld('f_sonar_in_ci')}` mező "
                  "(`container` · `none`) — a PR köre nem találgat, emberi döntés kell",
                  file=sys.stderr)
            return 2
        print(value)
        return 0
    if argv[1] == "ensure-local":
        url, _key = read_url_and_key(conv)
        ok, msg = ensure_local_server(conv, os.environ.get("SONAR_HOST_URL") or url or "http://localhost:9000",
                                      log=lambda m: print(m, file=sys.stderr))
        print(msg, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 4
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
