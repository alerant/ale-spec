#!/usr/bin/env python3
"""A keret beépített Sonar-pluginjának közös modulja — a plugin hookjai (`check`, `command`,
`setup`, `verdict`, `teardown`, `forget-cycle`) ezt hívják, hogy ne térhessenek el. A plugin a
statikus ellenőrzések táblájába `plugin: sonar` cellával kötődik; a `static-checks.py` futtatja.

Két mező, két hely (a `conventions.md` Sonar-szekciójában — a DÖNTÉS):
  · `Sonar mode in cycle` — a fejlesztő gépén futó elemzés (a ciklus, a helyi PR-kör is);
  · `Sonar mode in CI`    — a központi CI-ben futó PR-kör (`none` · `local` · `remote` ·
                            `undecided`; `n/a`, ha a PR köre nem a központi CI-ben fut).
Hogy egy futásban melyik érvényes, azt az `effective_mode` mondja meg (a futás effektív
Sonar-módja): a központi CI-ben (`AS_CI_RUN=1`, a `--ci` kapcsoló, vagy a CI-belépő
`AS_SONAR_SCOPE=ci`-je) a CI-mező, minden más futásban — a `--local` PR-kör is — a ciklus-mező.

A ciklus-mező értékei:
  · `local`  — a szervert **a keret kezeli**: projektenként egy saját, címkés
               (`ale-spec.managed=local`) konténer, tartós nevesített kötettel, csak a
               helyi csatolón (`127.0.0.1:<port>`), token nélkül. A validálás `sonar`
               lépése előtt a keret elindítja (ha nincs, létrehozza; ha leállt, `start`),
               és a validálás végén leállítja — csak azt, amelyet ő indított el.
  · `remote` — minden szerver, amelyet NEM a keret kezel: a központi szerver, és a
               fejlesztő gépén tartósan futó, előre beállított (tokenes) konténer is.
               Kötelező adatai: host, port, séma (a `.alespec-env/`-ben) és a token
               (a `.alespec-secrets/`-ben vagy env varban); választható a `SONAR_PATH`,
               ha a szerver útvonal-előtag alatt fut (például `/sonar`).
  · `none — <ki, mikor>` — a Sonar-réteg kimarad (csak kifejezett utasításra).

A CI-mező `local` értéke a keret konténere a futtatón (futásonként alap-scannel); a
`remote` értéknél MINDEN adat a CI környezetéből jön (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`,
`SONAR_TOKEN`, ha a szerver kéri, `SONAR_ORGANIZATION`) — a `.alespec-secrets/` és a
`.alespec-env/` itt nem számít (`secrets_env.env_only`), és a projekt-kulcs állandó.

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
(`roadmap-close.py` → `static-checks.py --forget-cycle` → a `forget-cycle` hook) törli a ciklus
kulcsát.

A régi alak (a Sonar címe a `conventions.md`-ben `.alespec-env/` nélkül; a régi `Sonar mode`
és `Sonar in CI` mezőnév) nem olvasódik: `exit 2` a teendővel (a szöveg a `secrets_env`
modulban; a mezőneveknél a `/as-project-setup frissítés`).

CLI (kézi és a `00` lépései; a validálás a hookokon át fut):
    sonar_common.py mode <conventions.md>          # a mód; exit 2, ha hiányzik / ismeretlen / régi,
                                                   # vagy a Sonar-szakasz címe rossz; üres: nincs Sonar-réteg
    sonar_common.py check <conventions.md>         # az `00` kapuja: szakasz + mód + a mód adatai
    sonar_common.py effective-mode [--ci] <conv.>  # a futás effektív módja (a CI-belépő is ezt
                                                   # kérdezi); exit 2: a mező hiányzik / `undecided`
    sonar_common.py reachable <conventions.md>     # exit 0 elérhető · exit 2 nem
    sonar_common.py ensure-local <conventions.md>  # exit 0 fut · exit 4 nem indítható (az okkal)
    sonar_common.py stop-local                     # leállítja, ha ez a futás indította (a `teardown` hook is)
    sonar_common.py init-local --project-key <k>   # az `as-project-setup`: szabad port, `.alespec-env/sonar.env`
    sonar_common.py delete-key --cycle <ciklus>    # a ciklus lezárásakor (`local`): a ciklus kulcsa törölve
"""

import os
import sys
from pathlib import Path

# A keret moduljai (`lang_keys`, `secrets_env`, `plugin_loader`): telepítve a scriptek mappája a
# plugin fölött négy szinttel (`<scripts>/plugins/command/sonar/hooks/`), a forrásfában a
# `prompts/scripts/`; a hookok a betöltőtől az `AS_SCRIPTS_DIR`-t is megkapják.
_UP = Path(__file__).resolve().parents[4]
for _d in (os.environ.get("AS_SCRIPTS_DIR"), _UP, _UP / "scripts"):
    if _d and (Path(_d) / "lang_keys.py").is_file():
        if str(_d) not in sys.path:
            sys.path.insert(0, str(_d))
        break

import base64
import json
import re
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

from lang_keys import fld, sec, ui, doc
from secrets_env import env_only, find_root, legacy_exit, read_env_value
from plugin_loader import cycle_token  # noqa: F401 — a hookok innen veszik

# A két mező értékkészlete (a plugin `check` hookja méri; a keret kötött mezői között nincs).
MODES = ("local", "remote", "none")
CI_VALUES = ("local", "remote", "none", "undecided", "n/a")
LEGACY_MODES = ("central",)
OLD_FIELDS = ("Sonar mode", "Sonar in CI")      # a két mező régi neve (formátum 2)
_OLD_FIELD_RE = re.compile(r"\*\*(" + "|".join(re.escape(f) for f in OLD_FIELDS) + r"):\*\*")
CI_VARS = ("SONAR_HOST_URL", "SONAR_PROJECT_KEY", "SONAR_TOKEN")
DEFAULT_PORTS = {"https": "443", "http": "80"}   # `remote`: a hiányzó `SONAR_PORT` a sémából
LABEL = "ale-spec.managed=local"
IMAGE = "docker.io/library/sonarqube:community"
STARTED_MARK = "alespec-sonar-started"     # a `.git/` alatt: a futás indította-e a konténert
_URL_RE = re.compile(r"https?://[^\s`)>]+")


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
    """Ha a Sonar-szakasz címe rossz (pl. `## Sonar`), vagy a `Sonar mode in cycle` mező más szakaszban
    áll: a lelet leírása; különben None (tényleg nincs Sonar-réteg)."""
    for m in re.finditer(r"^(#{1,6})\s+(.*?)\s*$", text, re.MULTILINE):
        if "sonar" in m.group(2).lower():
            return ui("sqc_c168", v1=m.group(1), v2=m.group(2))
    if _mode_line(text):
        return ui("sqc_c159", v1=fld('f_sonar_mode'))
    return None


def _mode_line(block):
    return re.search(r"\*\*" + re.escape(fld("f_sonar_mode")) + r":\*\*[ \t]*`?([^\s`]*)`?(.*)$",
                     block, re.MULTILINE)


def old_field_names(text):
    """A régi mezőnevek (`Sonar mode`, `Sonar in CI`), amelyek a szövegben állnak."""
    return sorted({m.group(1) for m in _OLD_FIELD_RE.finditer(text or "")})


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
        return None, (ui("sqc_c169", conventions_path=conventions_path) if strict else None)
    old = old_field_names(text)
    if old:
        from secrets_env import msg
        legacy_exit([msg("sonar_fields").format(names=", ".join(f"`{n}`" for n in old))],
                    steps="steps_update")
    block = sonar_block(text)
    if block is None:
        stray = _stray_sonar(text)
        if stray:
            return None, (ui("sqc_c170", v1=sec('cv_sonar'), stray=stray, v2=fld('f_sonar_mode')))
        if strict:
            return None, (ui("sqc_c171", v1=sec('cv_sonar'), v2=fld('f_sonar_mode')))
        return None, None
    m = _mode_line(block)
    value = (m.group(1).strip().lower() if m else "")
    legacy = _legacy_messages(value, block, find_root(Path(conventions_path).resolve().parent))
    if legacy:
        legacy_exit(legacy)
    if value == "undecided":
        return None, ui("sqc_core_undecided", v1=fld('f_sonar_mode'))
    if value not in MODES:
        shown = f"`{value}`" if value else ui("sqc_c160")
        return None, (ui("sqc_c161", v1=sec('cv_sonar'), v2=fld('f_sonar_mode'), shown=shown, v3=' · '.join(MODES)))
    env_mode = (read_env_value("SONAR_MODE", Path(conventions_path).resolve().parent) or "").strip().lower()
    if env_mode and env_mode != value:
        return None, (ui("sqc_c162", v1=fld('f_sonar_mode'), value=value, env_mode=env_mode))
    if strict and value == "none":
        reason = re.sub(r"^[\s`*_—–-]+", "", m.group(2) or "").strip()
        if len(reason) < 8:
            return None, (ui("sqc_c172", v1=fld('f_sonar_mode')))
    return value, None


# ── a beállítások (`.alespec-env/` + `.alespec-secrets/` + env var) ──────────────
def settings(conventions_path, mode):
    """A Sonar adatai a betöltési sorrend szerint: {url, host, port, scheme, path, key, token,
    container, volume}. A `SONAR_HOST_URL` env var (CI) felülírja a hármasból képzett URL-t.
    `remote` módban a választható `SONAR_PATH` (például `/sonar`) a szerver útvonal-előtagja:
    a cím `<séma>://<host>:<port><útvonal>`; a keret konténere (`local`) előtag nélkül fut.
    `remote` módban a hiányzó `SONAR_PORT` a sémából jön (`https` → 443, `http` → 80).
    `local` módban nincs token: a keret konténere token nélkül fut, és egy másik szerverhez
    való (pl. a `.alespec-secrets/`-ben maradt) token ott 401-et adna."""
    start = Path(conventions_path).resolve().parent
    get = lambda n: (read_env_value(n, start) or "").strip() or None
    root = find_root(start) or start
    host, port, scheme = get("SONAR_HOST"), get("SONAR_PORT"), get("SONAR_SCHEME")
    path = ""
    if mode == "local":
        host, scheme = host or "127.0.0.1", scheme or "http"
    else:
        path = (get("SONAR_PATH") or "").strip("/")
        path = f"/{path}" if path else ""
        if not port and scheme:
            port = DEFAULT_PORTS.get(scheme.lower())
    url = os.environ.get("SONAR_HOST_URL") or (f"{scheme}://{host}:{port}{path}" if host and port and scheme else None)
    name = re.sub(r"[^a-z0-9_.-]+", "-", root.name.lower()).strip("-") or "project"
    return {"url": url, "host": host, "port": port, "scheme": scheme, "path": path, "key": get("SONAR_PROJECT_KEY"),
            "token": None if mode == "local" else get("SONAR_TOKEN"), "container": get("SONAR_CONTAINER") or f"ale-spec-sonar-{name}",
            "volume": get("SONAR_VOLUME") or f"ale-spec-sonar-{name}-data", "root": root}


def missing_settings(conventions_path, mode):
    """A mód kötelező adatai közül a hiányzók: [(név, hely)]."""
    s = settings(conventions_path, mode)
    out = []
    if mode == "remote":
        if not os.environ.get("SONAR_HOST_URL"):
            # a port csak akkor hiányzik, ha a sémából sem jön (ismeretlen séma); séma nélkül a séma hiányzik
            for name, val in (("SONAR_HOST", s["host"]), ("SONAR_SCHEME", s["scheme"]),
                              ("SONAR_PORT", s["port"] or not s["scheme"])):
                if not val:
                    out.append((name, ".alespec-env/sonar.env"))
        if not s["token"]:
            out.append(("SONAR_TOKEN", ui("sqc_c184")))
    if mode == "local" and not s["port"]:
        out.append(("SONAR_PORT", ui("sqc_c173")))
    if mode in ("local", "remote") and not s["key"]:
        out.append(("SONAR_PROJECT_KEY", ".alespec-env/sonar.env"))
    return out


def read_ci_mode(conventions_path):
    """A `Sonar mode in CI` mező értéke (`none` / `local` / `remote` / `undecided` / `n/a`),
    vagy None, ha hiányzik vagy ismeretlen."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None
    block = sonar_block(text) or ""
    m = re.search(r"\*\*" + re.escape(fld("f_sonar_in_ci")) + r":\*\*[ \t]*`?([^\s`]*)`?", block)
    value = (m.group(1).strip().lower() if m else "")
    return value if value in CI_VALUES else None


def ci_scope(ci=False):
    """Igaz, ha a futás a központi CI-ben megy: a CI-belépő `AS_SONAR_SCOPE`-ja (`ci` ·
    `cycle` — a `--local` kör `cycle`), különben a `--ci` kapcsoló vagy az `AS_CI_RUN=1`."""
    scope = os.environ.get("AS_SONAR_SCOPE", "").strip().lower()
    if scope in ("ci", "cycle"):
        return scope == "ci"
    return bool(ci) or os.environ.get("AS_CI_RUN") == "1"


def effective_mode(conventions_path, ci=False):
    """(mód, mező, hiba) — a futás effektív Sonar-módja, és melyik mező adta. A központi
    CI-ben (`ci_scope`) a `Sonar mode in CI`, minden más futásban a `Sonar mode in cycle`.
    Sonar-szakasz nélkül (None, mező, None): nincs Sonar-réteg. A CI-mező hiánya, `undecided`
    és `n/a` értéke a CI-ben emberi döntés (a hiba szövegével)."""
    mode, err = read_mode(conventions_path)
    if err or not ci_scope(ci):
        return mode, fld("f_sonar_mode"), err
    name = fld("f_sonar_in_ci")
    if mode is None:
        return None, name, None
    value = read_ci_mode(conventions_path)
    if value is None:
        return None, name, ui("sqc_ci_field_missing", v1=sec("cv_sonar"), v2=name)
    if value == "undecided":
        return None, name, ui("sqc_ci_undecided", v1=name)
    if value == "n/a":
        return None, name, ui("sqc_ci_field_na", v1=name)
    return value, name, None


def ci_settings():
    """A CI-mező `remote` ágának adatai — kizárólag a futás környezetéből."""
    return {"url": env_only("SONAR_HOST_URL"), "key": env_only("SONAR_PROJECT_KEY"),
            "token": env_only("SONAR_TOKEN"), "organization": env_only("SONAR_ORGANIZATION")}


def missing_ci_settings():
    """A CI `remote` ágának hiányzó változói (a nevük)."""
    s = ci_settings()
    return [n for n, k in zip(CI_VARS, ("url", "key", "token")) if not s[k]]


def ci_missing_message(names):
    """A hiányzó CI-változók üzenete: a nevük és a helyük a CI-platformon."""
    return ui("sqc_ci_missing", v1=fld("f_sonar_in_ci"), names=", ".join(f"`{n}`" for n in names))


PR_VARS = (("AS_PR_ID", "sonar.pullrequest.key"), ("AS_HEAD_REF", "sonar.pullrequest.branch"),
           ("AS_BASE_REF", "sonar.pullrequest.base"))


def run_target(conventions_path, mode, in_ci, cycle):
    """A futás elemzésének célja az effektív mód szerint: {url, key, token, organization, pr,
    missing}. A `missing` a hiányzó adatok neve (a hívó `exit 2`-vel áll meg rajta).
      · `local`             → a keret konténere (`127.0.0.1:<SONAR_PORT>`), `<kulcs>-cycle-NN`;
      · `remote`, ciklus    → a `.alespec-env/` címe, `<kulcs>-cycle-NN`, a token a betöltési
                              sorrend szerint, a szervezet a `SONAR_ORGANIZATION` (ha van);
      · `remote`, CI        → minden a futás környezetéből, ÁLLANDÓ kulccsal (utótag nélkül),
                              PR-elemzés: `pr` = {AS_PR_ID, AS_HEAD_REF, AS_BASE_REF}."""
    out = {"url": None, "key": None, "token": None, "organization": None, "pr": None, "missing": []}
    if mode == "remote" and in_ci:
        s = ci_settings()
        out.update(url=s["url"], key=s["key"], token=s["token"], organization=s["organization"])
        out["missing"] = missing_ci_settings()
        pr = {n: (os.environ.get(n) or "").strip() for n, _ in PR_VARS}
        out["pr"] = pr
        out["missing"] += [n for n, v in pr.items() if not v]
        return out
    s = settings(conventions_path, mode)
    out.update(url=s["url"], token=s["token"])
    if s["key"]:
        out["key"] = project_key_for(s["key"], cycle) if cycle else None
    if mode == "remote":
        out["organization"] = (read_env_value("SONAR_ORGANIZATION",
                                              Path(conventions_path).resolve().parent) or "").strip() or None
    if not s["url"]:
        names = [n for n, _ in missing_settings(conventions_path, mode)
                 if n in ("SONAR_HOST", "SONAR_SCHEME", "SONAR_PORT")]
        out["missing"] += names or ["SONAR_PORT" if mode == "local" else "SONAR_HOST"]
    if not s["key"]:
        out["missing"].append("SONAR_PROJECT_KEY")
    return out


def scan_command(command, target):
    """A `sonar` sor parancsa a futás céljával: a `{sonar_url}` / `{sonar_key}` helyőrző
    kitöltve, és a hiányzó kapcsolók hozzáfűzve — a szervezet (`-Dsonar.organization`), és
    a CI `remote` ágán a PR-elemzés három kapcsolója. Ami a parancsban már áll, marad."""
    cmd = command.replace("{sonar_url}", target["url"] or "{sonar_url}") \
                 .replace("{sonar_key}", target["key"] or "{sonar_key}")
    extra = []
    if target.get("organization") and "sonar.organization" not in cmd:
        extra.append(f"-Dsonar.organization={target['organization']}")
    for name, prop in PR_VARS:
        value = (target.get("pr") or {}).get(name)
        if value and prop not in cmd:
            extra.append(f"-D{prop}={value}")
    return cmd + "".join(" " + e for e in extra)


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
        out.append(ui("sqc_c174"))
    m = _OWN_REPORT_RE.search(scope)
    if m:
        out.append(ui("sqc_c175", v1=m.group(0)))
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


def check_reachable(url, project_key, token, strict=False):
    """(ok, üzenet). A szerver `UP`, és a Quality Gate lekérdezhető (auth nélkül is,
    ha a szerver így van beállítva). A 404 (a projekt még nem létezik) a ciklusonkénti
    kulcsnál rendben van: az első elemzés hozza létre. A `strict` (a CI `remote` ága,
    állandó kulcs) mellett a 404 hiba: a projektnek már léteznie kell — és egy privát
    projekt jogosulatlan kérésre is 404-et ad."""
    base = url.rstrip("/")
    try:
        with _get(base + "/api/system/status", token) as resp:
            status = json.loads(resp.read().decode("utf-8")).get("status")
        if status != "UP":
            return False, ui("sqc_c176", status=status)
    except Exception as e:
        return False, ui("sqc_c177", base=base, e=e)
    probe = f"{base}/api/qualitygates/project_status?" + urllib.parse.urlencode({"projectKey": project_key or "x"})
    try:
        with _get(probe, token):
            return True, ui("sqc_c178")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            if strict:
                return False, ui("sqc_not_found_strict", key=project_key)
            return True, ui("sqc_c185")
        if e.code in (401, 403):
            return False, ui("sqc_c186", code=e.code)
        return False, ui("sqc_c179", code=e.code)
    except Exception as e:
        return False, ui("sqc_c180", e=e)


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
        return False, (ui("sqc_c163"))
    url = s["url"]
    runner = _runner()
    if not runner:
        return False, (ui("sqc_c164"))
    exists, running, labeled = _inspect(runner, s["container"])
    if exists and not labeled:
        return False, (ui("sqc_c165", v1=s['container'], LABEL=LABEL))
    started = False
    if exists and running:
        log(ui("sqc_container_running", v1=s['container'], url=url))
    elif exists:
        log(ui("sqc_container_stopped_start", v1=s['container'], runner=runner))
        proc = subprocess.run([runner, "start", s["container"]], capture_output=True, text=True)
        if proc.returncode != 0:
            return False, ui("sqc_c187", v1=(proc.stderr or proc.stdout).strip()[-200:])
        started = True
    else:
        if _port_busy(int(s["port"])):
            return False, (ui("sqc_c188", v1=s['port']))
        cmd = [runner, "run", "-d", "--name", s["container"], "--label", LABEL,
               "-p", f"127.0.0.1:{s['port']}:9000", "-e", "SONAR_FORCEAUTHENTICATION=false",
               "-v", f"{s['volume']}:/opt/sonarqube/data", IMAGE]
        log(ui("sqc_container_missing", v1=' '.join(cmd)))
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            return False, ui("sqc_c189", v1=(proc.stderr or proc.stdout).strip()[-200:])
        started = True
    if started:
        _mark_path(s["root"]).write_text(s["container"] + "\n", encoding="utf-8")
    deadline = time.time() + wait_s
    while _status(url) != "UP":
        if time.time() > deadline:
            return False, ui("sqc_c181", wait_s=wait_s, url=url)
        time.sleep(3)
    if not anonymous_access(url):
        granted = all(_admin(url, "POST", "/api/permissions/add_group",
                             {"groupName": "Anyone", "permission": p}) for p in ("scan", "provisioning"))
        if not granted or not anonymous_access(url):
            return False, (ui("sqc_c182", v1=s['container']))
        log(ui("sqc_tokenless"))
    return True, ui("sqc_w_running", v1=s['container'], url=url)


def stop_local_server(conventions_path, log=print):
    """A validálás végén: leállítja a keret konténerét, ha EZ a futás indította."""
    s = settings(conventions_path, "local")
    mark = _mark_path(s["root"])
    if not mark.is_file():
        log(ui("sqc_not_started_here"))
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
        log(ui("sqc_container_stopped", name=name))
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
        raise SystemExit(ui("sqc_no_free_port"))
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
    mode, _name, err = effective_mode(conventions_path)
    if err or mode != "local":
        return True
    s = settings(conventions_path, "local")
    if not (s["url"] and s["key"] and cycle):
        return True
    key = project_key_for(s["key"], cycle)
    if _status(s["url"]) != "UP":
        log(ui("sqc_key_not_now", key=key))
        return False
    if _admin(s["url"], "POST", "/api/projects/delete", {"project": key}):
        log(ui("sqc_key_deleted", key=key))
        return True
    log(ui("sqc_key_not_on_server", key=key))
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
        return False, ui("sqc_c166")
    tmp = Path(tempfile.mkdtemp(prefix="alespec-base-"))
    clone = tmp / "base"
    try:
        for args in (["git", "clone", "-q", str(root), str(clone)],
                     ["git", "-C", str(clone), "checkout", "-q", "--detach", base]):
            proc = subprocess.run(args, capture_output=True, text=True)
            if proc.returncode != 0:
                return False, ui("sqc_c190", v1=(proc.stderr or "").strip()[-200:])
        log(ui("sqc_base_scan", v1=base[:7]))
        proc = subprocess.run(command, shell=True, cwd=clone, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout)
        if proc.returncode != 0:
            return False, (ui("sqc_c183", returncode=proc.returncode, v1=((proc.stdout or "") + (proc.stderr or "")).strip()[-300:]))
        return True, ui("sqc_c167", v1=base[:7])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def ci_field_error(conventions_path):
    """Az `00` kapuja a CI-mezőre: ismeretlen érték, vagy `SDD mode: centralized` mellett
    hiányzó / `n/a` mező → a hiba szövege; az `undecided` itt nyitott, nem hiba."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None
    block = sonar_block(text) or ""
    name = fld("f_sonar_in_ci")
    m = re.search(r"\*\*" + re.escape(name) + r":\*\*[ \t]*`?([^\s`]*)`?", block)
    value = read_ci_mode(conventions_path)
    if m and value is None:
        return ui("sqc_ci_field_bad", v1=name, shown=f"`{m.group(1)}`", v2=" · ".join(CI_VALUES))
    from doc_parsers import read_review_and_merge
    sdd = (read_review_and_merge(conventions_path).get("sdd mode") or "").replace("`", "").strip().lower()
    if sdd.startswith("centralized") and value in (None, "n/a"):
        return ui("sqc_ci_field_central", v1=name)
    return None


def hook_context():
    """A hook futása a betöltő környezetéből: a futás fajtája (`AS_RUN`) a Sonar-mezők
    választójába (`AS_SONAR_SCOPE`) is beíródik, a titkok betöltve (csendben)."""
    from secrets_env import load_secrets
    run = os.environ.get("AS_RUN") or "local"
    os.environ["AS_SONAR_SCOPE"] = "ci" if run == "ci" else "cycle"
    load_secrets(quiet=True)
    return {"conv": os.environ.get("AS_CONVENTIONS") or "conventions.md", "ci": run == "ci",
            "in_run": bool(os.environ.get("AS_ROUND_DIR")), "cycle": os.environ.get("AS_CYCLE") or None,
            "out": os.environ.get("AS_OUT_DIR") or None, "row": os.environ.get("AS_ROW") or "sonar"}


def _main(argv):
    from secrets_env import load_secrets
    cmds = ("mode", "reachable", "check", "effective-mode", "ensure-local", "stop-local", "init-local",
            "delete-key")
    if len(argv) < 2 or argv[1] not in cmds:
        print(doc(__doc__, "sqc_doc"), file=sys.stderr)
        return 2
    import argparse
    ap = argparse.ArgumentParser(prog="sonar_common.py " + argv[1])
    ap.add_argument("conventions", nargs="?", default="conventions.md")
    ap.add_argument("--project-key", default=None)
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--cycle", default=None)
    ap.add_argument("--allow-undecided", action="store_true", help=ui("rt_h_allow_undecided"))
    ap.add_argument("--ci", action="store_true", help=ui("sqc_h_ci"))
    args = ap.parse_args(argv[2:])
    conv, cmd = args.conventions, argv[1]
    load_secrets(quiet=True)
    if cmd == "check":
        mode, err = read_mode(conv, strict=True)
        if err:
            print(ui("sqc_error_prefix") + err, file=sys.stderr)
            return 2
        missing = missing_settings(conv, mode)
        if missing:
            print(ui("sqc_missing_data", v1=fld("f_sonar_mode"), mode=mode)
                  + "; ".join(f"`{n}` ({where})" for n, where in missing), file=sys.stderr)
            return 2
        ci_err = ci_field_error(conv)
        if ci_err:
            print(ui("sqc_error_prefix") + ci_err, file=sys.stderr)
            return 2
        print(f"{fld('f_sonar_mode')}: {mode}")
        ci_value = read_ci_mode(conv)
        if ci_value:
            print(f"{fld('f_sonar_in_ci')}: {ci_value}")
        for w in local_mode_warnings(conv):
            print(w, file=sys.stderr)
        return 0
    if cmd == "effective-mode":
        mode, _name, err = effective_mode(conv, ci=args.ci)
        if err:
            print(ui("sqc_error_prefix") + err, file=sys.stderr)
            return 2
        print(mode or "")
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
            print(ui("sqc_project_key_required"), file=sys.stderr)
            return 2
        path, values = init_local(conv, args.project_key, args.port)
        print(f"{path}: " + ", ".join(f"{k}={v}" for k, v in values.items()))
        return 0
    if cmd == "delete-key":
        delete_cycle_key(conv, cycle_token(args.cycle))
        return 0
    if cmd == "mode":
        mode, err = read_mode(conv)
        if err:
            print(ui("sqc_error_prefix") + err, file=sys.stderr)
            return 2
        print(mode or "")
        return 0
    # `reachable` — a futás effektív módja szerint; a CI `remote` ága csak a környezetből
    # olvas, és ott a 404 hiba (állandó kulcs: a projektnek léteznie kell)
    mode, _name, err = effective_mode(conv, ci=args.ci)
    if err:
        print(ui("sqc_error_prefix") + err, file=sys.stderr)
        return 2
    in_ci = ci_scope(args.ci)
    if mode == "remote" and in_ci:
        missing = missing_ci_settings()
        if missing:
            print(ui("sqc_error_prefix") + ci_missing_message(missing), file=sys.stderr)
            return 2
        s = ci_settings()
        ok, msg = check_reachable(s["url"], s["key"], s["token"], strict=True)
    else:
        s = settings(conv, mode or "remote")
        if not s["url"]:
            print(ui("sqc_no_address"), file=sys.stderr)
            return 2
        ok, msg = check_reachable(s["url"], s["key"], s["token"])
    print(msg, file=sys.stderr if not ok else sys.stdout)
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
