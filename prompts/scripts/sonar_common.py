#!/usr/bin/env python3
"""A Sonar-réteg közös szabályai — a `static-checks.py`, a `sonar-gate.py`, a
`roadmap-close.py` és a `ci-run-review-merge.sh` ugyanezt hívja, hogy ne térhessenek el.

A két mód (a `conventions.md` Sonar-szekciójának `Sonar mode` mezője — a DÖNTÉS):
  · `local`  — a szervert **a keret kezeli**: projektenként egy saját, címkés
               (`ale-spec.managed=local`) konténer, tartós nevesített kötettel, csak a
               helyi csatolón (`127.0.0.1:<port>`), token nélkül. A validálás `sonar`
               lépése előtt a keret elindítja (ha nincs, létrehozza; ha leállt, `start`),
               és a validálás végén leállítja — csak azt, amelyet ő indított el.
  · `remote` — minden szerver, amelyet NEM a keret kezel: a központi szerver, és a
               fejlesztő gépén tartósan futó, előre beállított (tokenes) konténer is.
               Kötelező adatai: host, port, séma (a `.alespec-env/`-ben) és a token
               (a `.alespec-secrets/`-ben vagy env varban).
  · `none — <ki, mikor>` — a Sonar-réteg kimarad (csak kifejezett utasításra).

Az ADATOK (cím, port, kulcs, a konténer és a kötet neve) a követett `.alespec-env/`
mappában állnak (`sonar.env`), nem a markdownban; a betöltési sorrend: env var →
`.alespec-secrets/` → `.alespec-env/` (`secrets_env.read_env_value`). A projekt-kulcs
ciklusonként külön (`<projekt-kulcs>-cycle-NN`, a `{cycle}` helyőrző) mindkét módban.

A `local` mód „új kód”-mérése: a ciklus első elemzése előtt egy **alap-scan** fut a
ciklus kiinduló állapotán (a fő ággal közös pont), egy önálló helyi klónban (a
`git worktree` és a `--shared` klón a scanner-konténerben nem nyitható meg); minden
`local`-scan `-Dsonar.scm.disabled=true`-val és rögzített `sonar.projectVersion`-nel
fut — enélkül a ciklus korábbi commitjai „régi kódnak” számítanak, és a kapu semmit nem
mér. A tár tartós, ezért az alap-scan ciklusonként egyszer fut; a ciklus lezárása
(`roadmap-close.py`) törli a ciklus kulcsát.

A régi alak (`Sonar mode: central`, a Sonar címe a `conventions.md`-ben `.alespec-env/`
nélkül) nem olvasódik: `exit 2` a kézi lépésekkel (a szöveg a `secrets_env` modulban).

CLI:
    sonar_common.py mode <conventions.md>          # a mód; exit 2, ha hiányzik / ismeretlen / régi,
                                                   # vagy a Sonar-szakasz címe rossz; üres: nincs Sonar-réteg
    sonar_common.py check <conventions.md>         # az `00` kapuja: szakasz + mód + a mód adatai
    sonar_common.py ci-mode <conventions.md>       # a `Sonar in CI` értéke; exit 2, ha hiányzik
    sonar_common.py reachable <conventions.md>     # exit 0 elérhető · exit 2 nem
    sonar_common.py ensure-local <conventions.md>  # exit 0 fut · exit 4 nem indítható (az okkal)
    sonar_common.py stop-local                     # a validálás végén: leállítja, ha ez a futás indította
    sonar_common.py init-local --project-key <k>   # az `as-project-setup`: szabad port, `.alespec-env/sonar.env`
    sonar_common.py delete-key --cycle <ciklus>    # a ciklus lezárásakor (`local`): a ciklus kulcsa törölve
"""

import base64
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from lang_keys import fld, sec
from secrets_env import find_root, legacy_exit, read_env_value

MODES = ("local", "remote", "none")
LEGACY_MODES = ("central",)
LABEL = "ale-spec.managed=local"
IMAGE = "docker.io/library/sonarqube:community"
STARTED_MARK = "alespec-sonar-started"     # a `.git/` alatt: a futás indította-e a konténert
_CYCLE_RE = re.compile(r"cycle-(\d+)")
_URL_RE = re.compile(r"https?://[^\s`)>]+")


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


def _stray_sonar(text):
    """Ha a Sonar-szakasz címe rossz (pl. `## Sonar`), vagy a `Sonar mode` mező más szakaszban
    áll: a lelet leírása; különben None (tényleg nincs Sonar-réteg)."""
    for m in re.finditer(r"^(#{1,6})\s+(.*?)\s*$", text, re.MULTILINE):
        if "sonar" in m.group(2).lower():
            return f"`{m.group(1)} {m.group(2)}` címsor van"
    if _mode_line(text):
        return f"a `{fld('f_sonar_mode')}` mező egy másik szakaszban áll"
    return None


def _mode_line(block):
    return re.search(r"\*\*" + re.escape(fld("f_sonar_mode")) + r":\*\*[ \t]*`?([^\s`]*)`?(.*)$",
                     block, re.MULTILINE)


def _legacy_messages(value, block, root):
    """A régi alak tételei (a `secrets_env.legacy_exit` listájához)."""
    from secrets_env import msg
    out = []
    if value in LEGACY_MODES:
        out.append(msg("sonar_central"))
    env_file = (root / ".alespec-env" / "sonar.env") if root else None
    if value in ("local", "remote", "central") and _URL_RE.search(block or "") and \
            not (env_file and env_file.is_file()):
        out.append(msg("sonar_url"))
    return out


def read_mode(conventions_path, strict=False):
    """(mód, hiba). Szekció nélkül: (None, None) — nincs Sonar-réteg; `strict=True` (az
    `00` kapuja) mellett a hiányzó szekció is hiba, és a `none` indoklás nélkül hiba.
    A régi alak (`central`, URL a markdownban `.alespec-env/` nélkül) → `exit 2` a kézi
    lépésekkel."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None, (f"a `{conventions_path}` nem olvasható" if strict else None)
    block = sonar_block(text)
    if block is None:
        stray = _stray_sonar(text)
        if stray:
            return None, (f"a `conventions.md`-ben nincs `## {sec('cv_sonar')}` szekció, de {stray} — "
                          f"a Sonar-szakasz címe pontosan `## {sec('cv_sonar')}` legyen, különben "
                          "a keret nem találja a `" + fld('f_sonar_mode') + "` mezőt")
        if strict:
            return None, (f"a `## {sec('cv_sonar')}` szekció hiányzik — nem hagyható ki: a "
                          f"`{fld('f_sonar_mode')}` mondja meg, hogyan érhető el a Sonar "
                          "(`local`, `remote`, vagy a felhasználó kimondott utasítására `none`)")
        return None, None
    m = _mode_line(block)
    value = (m.group(1).strip().lower() if m else "")
    legacy = _legacy_messages(value, block, find_root(Path(conventions_path).resolve().parent))
    if legacy:
        legacy_exit(legacy)
    if value not in MODES:
        shown = f"`{value}`" if value else "hiányzik"
        return None, (f"a `## {sec('cv_sonar')}` szekció `{fld('f_sonar_mode')}` mezője {shown}; "
                      f"az érvényes értékek: {' · '.join(MODES)} (nincs implicit alapérték)")
    env_mode = (read_env_value("SONAR_MODE", Path(conventions_path).resolve().parent) or "").strip().lower()
    if env_mode and env_mode != value:
        return None, (f"ellentmondás: a `conventions.md` `{fld('f_sonar_mode')}` mezője `{value}`, a "
                      f"`.alespec-env/` `SONAR_MODE` értéke `{env_mode}` — a döntés a "
                      "`conventions.md`-é; igazítsd a kettőt (`/as-project-setup`)")
    if strict and value == "none":
        reason = re.sub(r"^[\s`*_—–-]+", "", m.group(2) or "").strip()
        if len(reason) < 8:
            return None, (f"`{fld('f_sonar_mode')}: none` indoklás nélkül — a Sonar nélküli futás "
                          "csak a felhasználó kimondott utasítására érvényes, és a mező rögzíti, ki "
                          "és mikor mondta ki (`none — <a felhasználó utasítása, dátum>`)")
    return value, None


# ── a beállítások (`.alespec-env/` + `.alespec-secrets/` + env var) ──────────────
def settings(conventions_path, mode):
    """A Sonar adatai a betöltési sorrend szerint: {url, host, port, scheme, key, token,
    container, volume}. A `SONAR_HOST_URL` env var (CI) felülírja a hármasból képzett URL-t.
    `local` módban nincs token: a keret konténere token nélkül fut, és egy másik szerverhez
    való (pl. a `.alespec-secrets/`-ben maradt) token ott 401-et adna."""
    start = Path(conventions_path).resolve().parent
    get = lambda n: (read_env_value(n, start) or "").strip() or None
    root = find_root(start) or start
    host, port, scheme = get("SONAR_HOST"), get("SONAR_PORT"), get("SONAR_SCHEME")
    if mode == "local":
        host, scheme = host or "127.0.0.1", scheme or "http"
    url = os.environ.get("SONAR_HOST_URL") or (f"{scheme}://{host}:{port}" if host and port and scheme else None)
    name = re.sub(r"[^a-z0-9_.-]+", "-", root.name.lower()).strip("-") or "project"
    return {"url": url, "host": host, "port": port, "scheme": scheme, "key": get("SONAR_PROJECT_KEY"),
            "token": None if mode == "local" else get("SONAR_TOKEN"), "container": get("SONAR_CONTAINER") or f"ale-spec-sonar-{name}",
            "volume": get("SONAR_VOLUME") or f"ale-spec-sonar-{name}-data", "root": root}


def missing_settings(conventions_path, mode):
    """A mód kötelező adatai közül a hiányzók: [(név, hely)]."""
    s = settings(conventions_path, mode)
    out = []
    if mode == "remote":
        if not os.environ.get("SONAR_HOST_URL"):
            for name, val in (("SONAR_HOST", s["host"]), ("SONAR_PORT", s["port"]), ("SONAR_SCHEME", s["scheme"])):
                if not val:
                    out.append((name, ".alespec-env/sonar.env"))
        if not s["token"]:
            out.append(("SONAR_TOKEN", ".alespec-secrets/<fájl> (vagy env var)"))
    if mode == "local" and not s["port"]:
        out.append(("SONAR_PORT", ".alespec-env/sonar.env (az `/as-project-setup` választja)"))
    if mode in ("local", "remote") and not s["key"]:
        out.append(("SONAR_PROJECT_KEY", ".alespec-env/sonar.env"))
    return out


def read_ci_mode(conventions_path):
    """A `Sonar in CI` mező értéke (`container` / `none`), vagy None, ha hiányzik."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None
    block = sonar_block(text) or ""
    m = re.search(r"\*\*" + re.escape(fld("f_sonar_in_ci")) + r":\*\*[ \t]*`?([^\s`]*)`?", block)
    value = (m.group(1).strip().lower() if m else "")
    return value if value in ("container", "none") else None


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
    generátort nevez meg, a `conventions.md` egy régebbi útját őrzi. A Sonar-szakaszt és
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


# ── HTTP ──────────────────────────────────────────────────────────────────────
def _get(url, token, timeout=15):
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{token}:".encode()).decode())
    return urllib.request.urlopen(req, timeout=timeout)


def _status(url):
    try:
        with _get(url.rstrip("/") + "/api/system/status", None, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8")).get("status")
    except Exception:
        return None


def _admin(url, method, path, data=None):
    req = urllib.request.Request(url.rstrip("/") + path,
                                 data=urllib.parse.urlencode(data or {}).encode() if method == "POST" else None,
                                 method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode(b"admin:admin").decode())
    try:
        with urllib.request.urlopen(req, timeout=15):
            return True
    except Exception:
        return False


def anonymous_access(url):
    """A token nélküli elemzés működik-e: a névtelen felhasználó globális jogai között
    ott van-e az elemzés (`scan`) és a projekt létrehozása (`provisioning`)."""
    try:
        with _get(url.rstrip("/") + "/api/users/current", None) as resp:
            perms = json.loads(resp.read().decode("utf-8")).get("permissions", {}).get("global", [])
    except Exception:
        return False
    return {"scan", "provisioning"} <= set(perms)


def project_exists(url, key, token=None):
    try:
        with _get(url.rstrip("/") + "/api/components/show?" + urllib.parse.urlencode({"component": key}), token):
            return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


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


def is_local_url(url):
    host = (urllib.parse.urlparse(url or "").hostname or "").lower()
    return host in ("localhost", "127.0.0.1", "::1")


# ── a keret helyi konténere (`local`) ──────────────────────────────────────────
def _runner():
    for r in ("podman", "docker"):
        if shutil.which(r):
            return r
    return None


def _inspect(runner, name):
    """(létezik, fut, címkés)."""
    proc = subprocess.run([runner, "container", "inspect", name], capture_output=True, text=True)
    if proc.returncode != 0:
        return False, False, False
    try:
        data = json.loads(proc.stdout)[0]
    except (ValueError, IndexError):
        return True, False, False
    labels = (data.get("Config") or {}).get("Labels") or {}
    running = bool((data.get("State") or {}).get("Running"))
    key, _, val = LABEL.partition("=")
    return True, running, labels.get(key) == val


def _mark_path(root):
    proc = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=root, capture_output=True, text=True)
    git_dir = Path(proc.stdout.strip()) if proc.returncode == 0 else None
    if git_dir and not git_dir.is_absolute():
        git_dir = Path(root) / git_dir
    return (git_dir if git_dir and git_dir.is_dir() else Path(tempfile.gettempdir())) / STARTED_MARK


def ensure_local_server(conventions_path, wait_s=300, log=print):
    """(ok, üzenet). A keret saját, címkés konténere: ha nincs, létrehozza (tartós
    kötettel, `127.0.0.1:<port>`-ra kötve, token nélkül), ha leállt, `start`-olja, és
    mindkét esetben megjegyzi, hogy ez a futás indította (a validálás végén a
    `stop-local` csak ezt állítja le). `UP` szervernél is megnézi a token nélküli
    hozzáférést. Címke nélküli konténerhez nem nyúl."""
    s = settings(conventions_path, "local")
    if not s["port"]:
        return False, ("`Sonar mode: local`, de a `.alespec-env/sonar.env`-ben nincs `SONAR_PORT` — "
                       "futtasd az `/as-project-setup`-ot (a Sonar-szakasz), az választ szabad portot")
    url = s["url"]
    runner = _runner()
    if not runner:
        return False, ("a helyi Sonar szerverhez konténer-futtató kell (`podman` vagy `docker`), de "
                       "egyik sem érhető el ezen a gépen")
    exists, running, labeled = _inspect(runner, s["container"])
    if exists and not labeled:
        return False, (f"a `{s['container']}` konténer nem a keret konténere (nincs `{LABEL}` címkéje) — "
                       "a keret nem indítja és nem állítja le; használd `remote`-ként, tokennel "
                       "(`/as-project-setup`)")
    started = False
    if exists and running:
        log(f"· a keret Sonar-konténere fut (`{s['container']}`, {url})")
    elif exists:
        log(f"· a `{s['container']}` konténer leállt — `{runner} start`")
        proc = subprocess.run([runner, "start", s["container"]], capture_output=True, text=True)
        if proc.returncode != 0:
            return False, "a Sonar konténer nem indult el: " + (proc.stderr or proc.stdout).strip()[-200:]
        started = True
    else:
        if _port_busy(int(s["port"])):
            return False, (f"a `{s['port']}` port foglalt — a keret konténere nem indítható; válassz "
                           "másik portot (`/as-project-setup`, `sonar_common.py init-local`)")
        cmd = [runner, "run", "-d", "--name", s["container"], "--label", LABEL,
               "-p", f"127.0.0.1:{s['port']}:9000", "-e", "SONAR_FORCEAUTHENTICATION=false",
               "-v", f"{s['volume']}:/opt/sonarqube/data", IMAGE]
        log(f"· a keret Sonar-konténere nem létezik — létrehozás: `{' '.join(cmd)}`")
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            return False, "a Sonar konténer nem jött létre: " + (proc.stderr or proc.stdout).strip()[-200:]
        started = True
    if started:
        _mark_path(s["root"]).write_text(s["container"] + "\n", encoding="utf-8")
    deadline = time.time() + wait_s
    while _status(url) != "UP":
        if time.time() > deadline:
            return False, f"a Sonar szerver {wait_s} másodperc alatt sem lett `UP` ({url})"
        time.sleep(3)
    if not anonymous_access(url):
        granted = all(_admin(url, "POST", "/api/permissions/add_group",
                             {"groupName": "Anyone", "permission": p}) for p in ("scan", "provisioning"))
        if not granted or not anonymous_access(url):
            return False, (f"a keret Sonar-konténere (`{s['container']}`) hitelesítést követel — `local` "
                           "módban így nem használható: az `/as-project-setup` felajánlja a törlését (a "
                           "kötettel együtt), vagy paraméterezd `remote`-ként, tokennel")
        log("· token nélküli hozzáférés beállítva (Anyone: scan, provisioning)")
    return True, f"a helyi Sonar szerver fut (`{s['container']}`, {url})"


def stop_local_server(conventions_path, log=print):
    """A validálás végén: leállítja a keret konténerét, ha EZ a futás indította."""
    s = settings(conventions_path, "local")
    mark = _mark_path(s["root"])
    if not mark.is_file():
        log("· a Sonar-konténert nem ez a futás indította — nem állítom le")
        return True
    name = mark.read_text(encoding="utf-8").strip() or s["container"]
    runner = _runner()
    mark.unlink()
    if not runner:
        return False
    exists, running, labeled = _inspect(runner, name)
    if not (exists and labeled):
        return True
    if running:
        subprocess.run([runner, "stop", name], capture_output=True, text=True)
        log(f"· a keret Sonar-konténere leállítva (`{name}`)")
    return True


def _port_busy(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def free_port(start=9100, end=9400):
    for port in range(start, end):
        if not _port_busy(port):
            return port
    return None


def init_local(conventions_path, project_key, port=None):
    """Az `as-project-setup` lépése: szabad port, a konténer és a kötet neve, a
    `.alespec-env/sonar.env` (meglévő sorait megőrzi, a Sonar-sorokat felülírja)."""
    root = find_root(Path(conventions_path).resolve().parent) or Path.cwd()
    s = settings(conventions_path, "local")
    port = port or (int(s["port"]) if s["port"] else None) or free_port()
    if port is None:
        raise SystemExit("HIBA: nincs szabad port a 9100–9399 tartományban")
    values = {"SONAR_MODE": "local", "SONAR_HOST": "127.0.0.1", "SONAR_PORT": str(port),
              "SONAR_SCHEME": "http", "SONAR_PROJECT_KEY": project_key,
              "SONAR_CONTAINER": s["container"], "SONAR_VOLUME": s["volume"]}
    env = root / ".alespec-env" / "sonar.env"
    env.parent.mkdir(parents=True, exist_ok=True)
    kept = []
    if env.is_file():
        kept = [l for l in env.read_text(encoding="utf-8").splitlines()
                if not re.match(r"^\s*(?:export\s+)?(" + "|".join(values) + r")\s*=", l)]
    env.write_text("\n".join(kept + [f"{k}={v}" for k, v in values.items()]) + "\n", encoding="utf-8")
    return env, values


def delete_cycle_key(conventions_path, cycle, log=print):
    """A ciklus lezárásakor, `local` módban: a ciklus kulcsa törlődik a keret szerveréről
    (az `admin:admin` fiókkal). Hiba nem állít meg semmit — legfeljebb egy sor."""
    mode, err = read_mode(conventions_path)
    if err or mode != "local":
        return True
    s = settings(conventions_path, "local")
    if not (s["url"] and s["key"] and cycle):
        return True
    key = project_key_for(s["key"], cycle)
    if _status(s["url"]) != "UP":
        log(f"· a ciklus Sonar-kulcsa (`{key}`) nem törölhető most: a keret konténere nem fut — "
            "a következő indításkor kézzel: `sonar_common.py delete-key`")
        return False
    if _admin(s["url"], "POST", "/api/projects/delete", {"project": key}):
        log(f"· a ciklus Sonar-kulcsa törölve: `{key}`")
        return True
    log(f"· a ciklus Sonar-kulcsa (`{key}`) nem volt a szerveren, vagy nem törölhető")
    return False


# ── az alap-scan (a ciklus kiinduló állapota) ─────────────────────────────────
def main_ref(root):
    for ref in ("origin/HEAD", "origin/main", "main", "origin/master", "master"):
        proc = subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref + "^{commit}"],
                              cwd=root, capture_output=True, text=True)
        if proc.returncode == 0:
            return ref
    return None


def merge_base(root):
    ref = main_ref(root)
    if not ref:
        return None
    proc = subprocess.run(["git", "merge-base", ref, "HEAD"], cwd=root, capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else None


def local_scan_command(command, cycle):
    """A `local`-scan kötelező kapcsolói (a projekt parancsához fűzve, ha hiányoznak):
    `-Dsonar.scm.disabled=true` és a rögzített `sonar.projectVersion` (a ciklus neve)."""
    extra = []
    if "sonar.scm.disabled" not in command:
        extra.append("-Dsonar.scm.disabled=true")
    if "sonar.projectVersion" not in command and cycle:
        extra.append(f"-Dsonar.projectVersion={cycle}")
    return command + ("".join(" " + e for e in extra))


def base_scan(command, root, log=print, timeout=1800):
    """Az alap-scan egy önálló helyi klónban, a fő ággal közös ponton (`git clone` +
    `checkout --detach <merge-base>`); a végén a klón törlődik. (ok, üzenet)."""
    base = merge_base(root)
    if not base:
        return False, "az alap-scanhez nem állapítható meg a fő ág (a merge-base)"
    tmp = Path(tempfile.mkdtemp(prefix="alespec-base-"))
    clone = tmp / "base"
    try:
        for args in (["git", "clone", "-q", str(root), str(clone)],
                     ["git", "-C", str(clone), "checkout", "-q", "--detach", base]):
            proc = subprocess.run(args, capture_output=True, text=True)
            if proc.returncode != 0:
                return False, "az alap-scan klónja nem készült el: " + (proc.stderr or "").strip()[-200:]
        log(f"· alap-scan a ciklus kiinduló állapotán ({base[:7]}, önálló klónban)")
        proc = subprocess.run(command, shell=True, cwd=clone, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout)
        if proc.returncode != 0:
            return False, ("az alap-scan nem futott le (kilépő kód "
                           f"{proc.returncode}): " + ((proc.stdout or "") + (proc.stderr or "")).strip()[-300:])
        return True, f"alap-scan kész ({base[:7]})"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _main(argv):
    from secrets_env import load_secrets
    cmds = ("mode", "reachable", "check", "ci-mode", "ensure-local", "stop-local", "init-local", "delete-key")
    if len(argv) < 2 or argv[1] not in cmds:
        print(__doc__, file=sys.stderr)
        return 2
    import argparse
    ap = argparse.ArgumentParser(prog="sonar_common.py " + argv[1])
    ap.add_argument("conventions", nargs="?", default="conventions.md")
    ap.add_argument("--project-key", default=None)
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--cycle", default=None)
    args = ap.parse_args(argv[2:])
    conv, cmd = args.conventions, argv[1]
    load_secrets(quiet=True)
    if cmd == "check":
        mode, err = read_mode(conv, strict=True)
        if err:
            print("HIBA: " + err, file=sys.stderr)
            return 2
        missing = missing_settings(conv, mode)
        if missing:
            print(f"HIBA: `Sonar mode: {mode}` — hiányzó adat: "
                  + "; ".join(f"`{n}` ({where})" for n, where in missing), file=sys.stderr)
            return 2
        print(f"Sonar mode: {mode}")
        for w in local_mode_warnings(conv):
            print(w, file=sys.stderr)
        return 0
    if cmd == "ci-mode":
        value = read_ci_mode(conv)
        if value is None:
            print(f"HIBA: a `## {sec('cv_sonar')}` szekcióban nincs `{fld('f_sonar_in_ci')}` mező "
                  "(`container` · `none`) — a PR köre nem találgat, emberi döntés kell", file=sys.stderr)
            return 2
        print(value)
        return 0
    if cmd == "ensure-local":
        ok, msg = ensure_local_server(conv, log=lambda m: print(m, file=sys.stderr))
        print(msg, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 4
    if cmd == "stop-local":
        mode, err = read_mode(conv)
        if mode == "local":
            stop_local_server(conv)
        return 0
    if cmd == "init-local":
        if not args.project_key:
            print("HIBA: --project-key kötelező", file=sys.stderr)
            return 2
        path, values = init_local(conv, args.project_key, args.port)
        print(f"{path}: " + ", ".join(f"{k}={v}" for k, v in values.items()))
        return 0
    if cmd == "delete-key":
        delete_cycle_key(conv, cycle_token(args.cycle))
        return 0
    mode, err = read_mode(conv)
    if cmd == "mode":
        if err:
            print("HIBA: " + err, file=sys.stderr)
            return 2
        print(mode or "")
        return 0
    s = settings(conv, mode or "remote")
    if not s["url"]:
        print("HIBA: nincs Sonar cím (a `.alespec-env/sonar.env` `SONAR_HOST` / `SONAR_PORT` / "
              "`SONAR_SCHEME` sorai, vagy a `SONAR_HOST_URL` env var)", file=sys.stderr)
        return 2
    ok, msg = check_reachable(s["url"], s["key"], s["token"])
    print(msg, file=sys.stderr if not ok else sys.stdout)
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
