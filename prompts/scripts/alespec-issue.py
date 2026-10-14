#!/usr/bin/env python3
"""Az ale-spec elakadásairól írt elemzések (`.alespec-issues/NN-<rövid-név>.md`)
gépies része — sorszám, érzékeny adatok keresése, továbbítás — LLM nélkül.

Miért kell: ha a keret egy projektben elakad, a fejlesztő egy elemzést ír a
projekt gyökerének követett `.alespec-issues/` mappájába, és ha akarja,
továbbítja a keret fejlesztőinek. A sorszám SOSEM hasznosul újra (egy törölt
fájl után a kézzel kiszámolt sorszám csendben ütközne), a továbbítás előtt
pedig érdemes géppel átnézni, nem maradt-e a szövegben belső gépnév, IP-cím,
e-mail-cím vagy token. A tartalmat a hívó írja — ez a script csak a gépies
részt végzi.

Alparancsok:
  next <rövid-név> [--readme-src <útvonal>]
        létrehozza a `.alespec-issues/` mappát (és a `README.md`-t, ha nincs),
        és kiírja a következő szabad elemzés útvonalát
        (`.alespec-issues/NN-<rövid-név>.md`) — a fájlt NEM hozza létre. A
        sorszám = max(a `.sequence` számlálója, a legnagyobb meglévő sorszám) + 1;
        a számláló a mappában él (követett), így egy törölt fájl sorszáma sem
        jön vissza.
  scan <fájl> [--json] [--strict] [--conventions <fájl>] [--terms <fájl>]
        érzékenynek látszó elemek: belső gépnév, IPv4-cím, e-mail-cím,
        token-szerű sor, hosszú base64/hex blob, privát kulcs — és a projekt
        tiltott ügyfél-kifejezései (a `conventions.md` hibajelentés-szakaszának
        `Ügyfél-kifejezések` mezője, vagy a `--terms` fájl soronként egy
        kifejezéssel; kis- és nagybetűtől, a kötőjeltől, az aláhúzástól és a
        szóköztől függetlenül). Soronként `fajta<TAB>sor<TAB>kivonat` (a kivonat
        közepe maszkolva); tiszta fájlon üres kimenet. Alapból `exit 0` —
        tájékoztat; `--strict` mellett találatnál `exit 1` (kapu). A projekt-kód
        (gépi azonosító) nem találat.
  pending
        a még nem továbbított elemzések (nincs `Továbbítva` soruk), soronként
        `útvonal<TAB>ciklus<TAB>fázis<TAB>cím`; üres kimenet, ha nincs ilyen.
        Mindig `exit 0`. A skill ebből dönti el, hogy egy meglévő elemzést
        egészít-e ki újraírás helyett, és a záró üzenet ebből emlékeztet.
  send <fájl> [--body <küldhető változat>] [--dry-run] [--conventions conventions.md]
        továbbítás a `conventions.md` hibajelentés-szakasza szerint
        (`alespec-repo` | `jira` | `command` | `helyben`/`local`). A törzs a
        `--body` fájl (az elemzés átírt, küldhető változata, `NN-<név>.public.md`;
        nélküle maga az elemzés): a címe `[<projekt-kód>] <a törzs első H1 sora>`,
        a gépi fejléc-tábla (projekt, ciklus, fázis, ágens, ale-spec verzió,
        nyelvek, HEAD, dátum, észlelő) értékei a törzs fejlécéből jönnek, és a
        `command` cél `{file}`-ja is a törzsre mutat. Közvetlenül a küldés előtt
        (`--dry-run` mellett is) a teljes kimenő szövegen (cím + fejléc-tábla +
        törzs) a `scan --strict` fut: találatnál nem küld (`exit 1`). A nem
        `helyben` célhoz az `Ügyfél-kifejezések` mező kötelező (hiányzó vagy üres →
        `exit 2` a `/as-project-setup issue-report` paranccsal; kifejezés nélkül:
        `nincs — <indok>`). Sikeres küldés után az ELEMZÉS fejlécébe egy
        `**Továbbítva:** <url>` sor kerül; ha ilyen sor már van, nem küld újra.

A hibajelentés-szakasz (`## Ale-spec hibajelentés` / `## Ale-spec issue reporting`)
mezői `**Mező:** érték` sorok — lásd a `SECTION_TITLES` és a `FIELDS` szótárt.

Az `alespec-repo` cél adatai a két beállítás-mappában (a `secrets_env` tölti be):
  `.alespec-env/alespec-issue.env`      `ALESPEC_ISSUE_REPO=<GitHub-cím vagy owner/repo>`
                                        — követett; a régi `Ale-spec repó` mező
                                        tartalékként érvényes, végül a telepített
                                        keret forrása
  `.alespec-secrets/alespec-issue.env`  `ALESPEC_ISSUE_GITHUB_TOKEN=<token>` — ha van,
                                        a küldés a GitHub API-n megy, `gh` nélkül;
                                        ha nincs, a bejelentkezett `gh`-val

Kilépő kód: 0 = rendben · 1 = a küldés más okból bukott; `scan --strict` / `send`: a
            szöveg érzékeny elemet vagy ügyfél-kifejezést hordoz
            2 = használati / konfigurációs hiba
            4 = hiányzó eszköz vagy hozzáférés (gh, bejelentkezés, jogosultság, token)
"""
import argparse
import base64
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from lang_keys import ui, doc  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO_ENV = "ALESPEC_ISSUE_REPO"
TOKEN_ENV = "ALESPEC_ISSUE_GITHUB_TOKEN"
GITHUB_API = "https://api.github.com"
ISSUES_DIR = ".alespec-issues"
SEQUENCE_FILE = ".sequence"
# az elemzés fájlja — a küldhető változat (`NN-<név>.public.md`) nem külön elemzés
NAME_RE = re.compile(r"^(\d+)-.+(?<!\.public)\.md$")
DASH = "—"

# A conventions.md szakaszának címe és mezői — mindkét nyelven elfogadva.
SECTION_TITLES = {"hu": "Ale-spec hibajelentés", "en": "Ale-spec issue reporting"}
FIELDS = {
    "target": {"hu": "Hibajelentés célja", "en": "Issue target"},
    "code": {"hu": "Projekt-kód", "en": "Project code"},
    "repo": {"hu": "Ale-spec repó", "en": "Ale-spec repo"},
    "jira_project": {"hu": "Jira projekt", "en": "Jira project"},
    "jira_url": {"hu": "Jira cím", "en": "Jira URL"},
    "jira_token": {"hu": "Jira token (env var)", "en": "Jira token (env var)"},
    "command": {"hu": "Hibajelentés parancs", "en": "Issue command"},
    "terms": {"hu": "Ügyfél-kifejezések", "en": "Customer terms"},
}
TARGETS = {"alespec-repo": "alespec-repo", "jira": "jira", "command": "command",
           "helyben": "local", "local": "local"}

# Az elemzés saját fejléc-mezői — mindkét nyelven elfogadva.
HEADER_FIELDS = {
    "cycle": ("Érintett ciklus", "Affected cycle", "Ciklus", "Cycle"),
    "head": ("A projekt HEAD-je", "Project HEAD"),
    "phase": ("Fázis", "Phase"),
    "detected": ("Észlelte", "Detected by"),
    "forwarded": ("Továbbítva", "Forwarded"),
}
FORWARDED = {"hu": "Továbbítva", "en": "Forwarded"}


def _sync_with_lang_keys():
    """A projekt nyelvének neveit a telepített kulcs-szelet adja (a `status-keys.json`
    egyetlen forrása); a másik nyelv neve tartalékként elfogadott marad."""
    try:
        sys.path.insert(0, str(HERE))
        from lang_keys import load_keys
        keys = load_keys()
        lang = keys.get("lang")
        if lang not in ("hu", "en"):
            return
        SECTION_TITLES[lang] = keys["sections"].get("cv_alespec_issue", SECTION_TITLES[lang])
        for key, fk in (("target", "f_ai_target"), ("code", "f_ai_project_code"), ("repo", "f_ai_repo"),
                        ("jira_project", "f_ai_jira_project"), ("jira_url", "f_ai_jira_url"),
                        ("jira_token", "f_ai_jira_token"), ("command", "f_ai_command"),
                        ("terms", "f_ai_customer_terms")):
            FIELDS[key][lang] = keys["fields"].get(fk, FIELDS[key][lang])
        FORWARDED[lang] = keys["fields"].get("f_ai_forwarded", FORWARDED[lang])
    except Exception:          # noqa: BLE001 — a beégetett nevek tartalékként működnek
        pass


_sync_with_lang_keys()
EMPTY = ("", "-", DASH, "n/a", "na", "nincs", "none")

_MSG = {
    "hu": {
        "readme": (
            "# `.alespec-issues/`\n\n"
            "Az ale-spec keret elakadásairól írt elemzések (`NN-<rövid-név>.md`) — innen továbbíthatók a keret fejlesztőinek (`alespec-issue.py send`).\n"
            "A sorszám sosem hasznosul újra (a `.sequence` őrzi); a mappa követett, a repóba kerül.\n"),
        "bad_slug": "HIBA: a rövid név üres vagy érvénytelen: {slug!r} — kisbetű, szám, kötőjel.",
        "no_file": "HIBA: a fájl nem olvasható: {path}",
        "already": "már továbbítva: {url}",
        "no_section": "MEGJEGYZÉS: a `conventions.md`-ben nincs `## {title}` szakasz — a cél az alapértelmezett `alespec-repo`.",
        "no_code": "HIBA: hiányzik a `{field}` mező (conventions.md → `## {title}`) — minden célhoz kötelező.",
        "bad_target": "HIBA: ismeretlen hibajelentés-cél: {value!r} — érvényes: alespec-repo · jira · command · helyben/local (`{field}`).",
        "undecided": ("HIBA: a `conventions.md` `{field}` mezője még nincs eldöntve (`undecided`) — a jelentés helyben "
                      "maradt, nem találunk ki helyette célt. Javaslat: döntsd el most; parancs: `{cmd}`"),
        "no_repo": ("HIBA: a hibajelentések repója nem állapítható meg (az `alespec-install.json` forrása nem GitHub-cím) — "
                    "írd be a `.alespec-env/alespec-issue.env` fájlba: `{env}=https://github.com/<owner>/<repo>`."),
        "bad_repo": "HIBA: a `{field}` értéke nem GitHub-cím és nem `<owner>/<repo>` alakú: {value!r}",
        "api_access": "HIBA: a GitHub elutasította a tokent vagy a jogosultságot a(z) `{repo}` repóhoz (HTTP {code}) — a fájl helyben marad. A token (`{env}`) kapjon `Issues: Read and write` jogot erre a repóra.",
        "api_http": "HIBA: a GitHub HTTP {code} — {err}",
        "api_net": "HIBA: a GitHub nem érhető el: {err}",
        "missing_field": "HIBA: a `{target}` célhoz hiányzik a `{field}` mező (conventions.md → `## {title}`).",
        "no_token": ("HIBA: a(z) `{env}` környezeti változó (a Jira tokenje) nincs beállítva. Írd a gitignore-olt "
                     "`.alespec-secrets/` mappa egy fájljába (`{env}=<token>`, Jira Cloudon `<e-mail>:<token>`) — "
                     "a token értéke soha nem kerül a conventions.md-be."),
        "no_version": "MEGJEGYZÉS: az ale-spec verziója nem olvasható (`alespec-version.py --json`) — a verzió-cellák `—`.",
        "target": "Cél",
        "title": "Cím",
        "labels": "Címkék",
        "command": "Parancs",
        "request": "Kérés",
        "dry_run": "DRY-RUN: semmi nem lett elküldve.",
        "no_gh": "HIBA: a `gh` (GitHub CLI) nincs telepítve — a fájl helyben marad.",
        "gh_auth": "HIBA: a `gh` nincs bejelentkezve (`gh auth status` bukott) — a fájl helyben marad; `gh auth login` után futtasd újra.",
        "gh_access": "HIBA: nincs hozzáférés a(z) `{repo}` repóhoz — a fájl helyben marad.",
        "gh_failed": "HIBA: a `gh issue create` bukott: {err}",
        "manual": "Kézzel: {cmd}",
        "dropped": "A repóban nem létező, és létre sem hozható (nincs jog) címkék kimaradtak: {labels}",
        "created": "A repóban létrehozott címkék: {labels}",
        "sent": "Továbbítva: {url}",
        "jira_http": "HIBA: a Jira HTTP {code} — {err}",
        "jira_access": "HIBA: a Jira elutasította a tokent vagy a jogosultságot (HTTP {code}) — a fájl helyben marad.",
        "jira_net": "HIBA: a Jira nem érhető el: {err}",
        "cmd_failed": "HIBA: a hibajelentés-parancs `exit {code}` — {out}",
        "cmd_missing": "HIBA: a hibajelentés-parancs nem futtatható (exit {code}) — {out}",
        "local": "A célja `helyben`: az elemzés nem megy tovább.",
        "no_terms": ("HIBA: a `{field}` mező (conventions.md → `## {title}`) hiányzik vagy üres — a kifelé menő "
                     "jelentés ügyféladat-szűrése nem dönthető el, a jelentés helyben maradt. Javaslat: sorold fel a "
                     "projekt ügyfél- és alkalmazásneveit, domainjeit, klaszter- és környezetneveit (vesszővel), vagy "
                     "mondd ki: `nincs — <indok>`; parancs: `{cmd}`"),
        "strict_hits": ("STOP: a kifelé menő szöveg érzékeny elemet vagy ügyfél-kifejezést hordoz ({n} találat, fent) — "
                        "nincs küldés. Javaslat: írd át a küldhető változatot (helyettesítővel: `<app>`, `<modul>`, "
                        "`<környezet>`), és hívd újra."),
        "where_title": "cím", "where_table": "fejléc-tábla", "where_body": "törzs",
        # a fejléc-tábla
        "h_field": "Mező", "h_value": "Érték",
        "r_code": "Projekt-kód", "r_cycle": "Ciklus", "r_phase": "Fázis",
        "r_platform": "Ágens-platform", "r_model": "Modell",
        "r_version": "ale-spec verzió", "r_branch": "ale-spec branch", "r_commit": "ale-spec commit",
        "r_tag": "ale-spec tag", "r_dirty": "ale-spec commitolatlan változások",
        "r_prompt_lang": "Prompt nyelve", "r_project_lang": "Projekt nyelve",
        "r_head": "Projekt HEAD", "r_date": "Dátum", "r_detected": "Észlelte",
        "yes": "igen", "no": "nem",
    },
    "en": {
        "readme": (
            "# `.alespec-issues/`\n\n"
            "Analyses written about the ale-spec framework getting stuck (`NN-<short-name>.md`) — they can be forwarded to the framework developers from here (`alespec-issue.py send`).\n"
            "A sequence number is never reused (`.sequence` keeps it); the folder is tracked, it goes into the repo.\n"),
        "bad_slug": "ERROR: the short name is empty or invalid: {slug!r} — lowercase letters, digits, hyphens.",
        "no_file": "ERROR: the file cannot be read: {path}",
        "already": "already forwarded: {url}",
        "no_section": "NOTE: `conventions.md` has no `## {title}` section — the target is the default `alespec-repo`.",
        "no_code": "ERROR: the `{field}` field is missing (conventions.md → `## {title}`) — it is mandatory for every target.",
        "bad_target": "ERROR: unknown issue target: {value!r} — valid: alespec-repo · jira · command · helyben/local (`{field}`).",
        "undecided": ("ERROR: the `{field}` field of `conventions.md` is not decided yet (`undecided`) — the report stays "
                      "local, we do not make up a target for it. Recommendation: decide it now; command: `{cmd}`"),
        "no_repo": ("ERROR: the repo of the issue reports cannot be determined (the source in `alespec-install.json` is not a GitHub URL) — "
                    "write it into the `.alespec-env/alespec-issue.env` file: `{env}=https://github.com/<owner>/<repo>`."),
        "bad_repo": "ERROR: the value of `{field}` is neither a GitHub URL nor of the form `<owner>/<repo>`: {value!r}",
        "api_access": "ERROR: GitHub rejected the token or the permission for the `{repo}` repo (HTTP {code}) — the file stays local. Give the token (`{env}`) the `Issues: Read and write` permission on this repo.",
        "api_http": "ERROR: GitHub HTTP {code} — {err}",
        "api_net": "ERROR: GitHub cannot be reached: {err}",
        "missing_field": "ERROR: the `{field}` field is missing for the `{target}` target (conventions.md → `## {title}`).",
        "no_token": ("ERROR: the `{env}` environment variable (the Jira token) is not set. Write it into a file of the "
                     "gitignored `.alespec-secrets/` folder (`{env}=<token>`, on Jira Cloud `<e-mail>:<token>`) — "
                     "the value of the token never goes into conventions.md."),
        "no_version": "NOTE: the ale-spec version cannot be read (`alespec-version.py --json`) — the version cells are `—`.",
        "target": "Target",
        "title": "Title",
        "labels": "Labels",
        "command": "Command",
        "request": "Request",
        "dry_run": "DRY-RUN: nothing was sent.",
        "no_gh": "ERROR: `gh` (GitHub CLI) is not installed — the file stays local.",
        "gh_auth": "ERROR: `gh` is not logged in (`gh auth status` failed) — the file stays local; run again after `gh auth login`.",
        "gh_access": "ERROR: no access to the `{repo}` repo — the file stays local.",
        "gh_failed": "ERROR: `gh issue create` failed: {err}",
        "manual": "Manually: {cmd}",
        "dropped": "Labels that do not exist in the repo and could not be created (no permission) were dropped: {labels}",
        "created": "Labels created in the repo: {labels}",
        "sent": "Forwarded: {url}",
        "jira_http": "ERROR: Jira HTTP {code} — {err}",
        "jira_access": "ERROR: Jira rejected the token or the permission (HTTP {code}) — the file stays local.",
        "jira_net": "ERROR: Jira cannot be reached: {err}",
        "cmd_failed": "ERROR: the issue command `exit {code}` — {out}",
        "cmd_missing": "ERROR: the issue command cannot be run (exit {code}) — {out}",
        "local": "The target is `local`: the analysis goes no further.",
        "no_terms": ("ERROR: the `{field}` field (conventions.md → `## {title}`) is missing or empty — the customer-data "
                     "filtering of an outgoing report cannot be decided, the report stayed local. Recommendation: list the "
                     "customer and application names, domains, cluster and environment names of the project (with "
                     "commas), or state: `none — <reason>`; command: `{cmd}`"),
        "strict_hits": ("STOP: the outgoing text carries a sensitive item or a customer term ({n} hits, above) — nothing "
                        "was sent. Recommendation: rewrite the sendable version (with placeholders: `<app>`, `<module>`, "
                        "`<environment>`), and call it again."),
        "where_title": "title", "where_table": "header table", "where_body": "body",
        "h_field": "Field", "h_value": "Value",
        "r_code": "Project code", "r_cycle": "Cycle", "r_phase": "Phase",
        "r_platform": "Agent platform", "r_model": "Model",
        "r_version": "ale-spec version", "r_branch": "ale-spec branch", "r_commit": "ale-spec commit",
        "r_tag": "ale-spec tag", "r_dirty": "ale-spec uncommitted changes",
        "r_prompt_lang": "Prompt language", "r_project_lang": "Project language",
        "r_head": "Project HEAD", "r_date": "Date", "r_detected": "Detected by",
        "yes": "yes", "no": "no",
    },
}

_LANG = None


def project_lang():
    """A telepített projekt-nyelv (`hu` / `en`); a `--lang` felülbírálja."""
    global _LANG
    if _LANG:
        return _LANG
    try:
        from lang_keys import load_keys
        _LANG = load_keys().get("lang") or "hu"
    except (ImportError, SystemExit, OSError, ValueError):
        _LANG = "hu"
    if _LANG not in _MSG:
        _LANG = "hu"
    return _LANG


def msg(key, **kw):
    text = _MSG[project_lang()][key]
    return text.format(**kw) if kw else text


def err(key, **kw):
    print(msg(key, **kw), file=sys.stderr)


def project_root():
    """A projekt gyökere: a `secrets_env` keresője, vagy a munkakönyvtár."""
    try:
        from secrets_env import find_root
        root = find_root()
    except ImportError:
        root = None
    return root or Path.cwd().resolve()


# ── next ─────────────────────────────────────────────────────────────────────

def existing_numbers(folder):
    if not folder.is_dir():
        return []
    return sorted(int(m.group(1)) for p in folder.iterdir()
                  if p.is_file() and (m := NAME_RE.match(p.name)))


def read_counter(folder):
    try:
        return int((folder / SEQUENCE_FILE).read_text(encoding="utf-8").strip() or 0)
    except (OSError, ValueError):
        return 0


def ensure_readme(folder, src):
    readme = folder / "README.md"
    if readme.exists():
        return
    src = Path(src) if src else HERE / "issues-readme.md"
    if src.is_file():
        shutil.copyfile(src, readme)
    else:
        readme.write_text(msg("readme"), encoding="utf-8")


def cmd_next(args):
    slug = re.sub(r"[^a-z0-9-]+", "-", args.slug.strip().lower()).strip("-")
    if not slug:
        err("bad_slug", slug=args.slug)
        return 2
    root = project_root()
    folder = root / ISSUES_DIR
    folder.mkdir(parents=True, exist_ok=True)
    ensure_readme(folder, args.readme_src)
    nums = existing_numbers(folder)
    n = max(read_counter(folder), nums[-1] if nums else 0) + 1
    (folder / SEQUENCE_FILE).write_text(f"{n}\n", encoding="utf-8")
    print(f"{ISSUES_DIR}/{n:02d}-{slug}.md")
    return 0


# ── scan ─────────────────────────────────────────────────────────────────────

PUBLIC_HOSTS = ("github.com", "githubusercontent.com", "github.io", "example.com", "example.org",
                "example.net", "localhost", "python.org", "pypi.org", "npmjs.com", "nodejs.org",
                "anthropic.com", "claude.ai", "claude.com", "openai.com", "cursor.com", "cursor.sh",
                "microsoft.com", "visualstudio.com", "google.com", "atlassian.com", "sonarsource.com",
                "docker.com", "docker.io", "schema.org", "w3.org", "mozilla.org", "wikipedia.org")
INTERNAL_SUFFIXES = ("local", "internal", "corp", "lan", "intra", "intranet", "home", "localdomain",
                     "private", "int")
# a gépnévnek csak az számít, aminek a vége valódi (vagy belső) legfelső szintű tartomány —
# így a `conventions.md`, `os.environ` és társai nem jelennek meg gépnévként; a `.sh` sincs benne,
# mert a shell-scriptek (`install.sh`) neve gépnévnek látszana
REAL_TLDS = set((
    "com net org io dev app cloud co ai gov edu info biz me us uk eu de hu at ch fr it nl be pl cz sk "
    "ro es pt se no dk fi ie ru ua jp cn kr in au nz ca br mx tech online site xyz ly tv cc ws "
    "services solutions systems company digital group network").split()) | set(INTERNAL_SUFFIXES)

HOST_RE = re.compile(r"(?<![\w.@-])((?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z][A-Za-z0-9-]{0,62})(?![\w-])")
IPV4_RE = re.compile(r"(?<![\d.])((?:\d{1,3}\.){3}\d{1,3})(?![\d.]*\d)")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TOKEN_RES = (
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{6,}"),
    re.compile(r"\bAuthorization\s*:\s*\S.*", re.IGNORECASE),
    re.compile(r"\b[A-Z0-9_]*_(?:TOKEN|SECRET|PASSWORD|API_KEY)\s*=\s*\S+"),
    re.compile(r"\b(?:password|passwd|pwd|secret|api[_-]?key)\s*[=:]\s*\S+", re.IGNORECASE),
)
BLOB_RE = re.compile(r"(?<![A-Za-z0-9+=_-])[A-Za-z0-9+=_-]{32,}")
PRIVKEY_RE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")


def mask_text(s):
    """A kivonat közepe maszkolva: az elején és a végén néhány karakter marad."""
    s = s.strip()
    if len(s) <= 4:
        return s[:1] + "…"
    keep = 3 if len(s) <= 16 else 6
    keep = min(keep, len(s) // 3)
    return s[:keep] + "…" + s[-keep:]


def _host_kind(host):
    h = host.lower().rstrip(".")
    labels = h.split(".")
    if len(labels) < 2:
        return False
    if any(h == p or h.endswith("." + p) for p in PUBLIC_HOSTS):
        return False
    return labels[-1] in REAL_TLDS


def _is_blob(s):
    if re.fullmatch(r"[0-9a-fA-F]{32,}", s):
        return True
    return bool(re.search(r"\d", s) and re.search(r"[a-z]", s) and re.search(r"[A-Z]", s))


def scan_text(text):
    hits = []
    for no, line in enumerate(text.splitlines(), 1):
        taken = []

        def add(kind, start, end, excerpt=None):
            if any(start < e and end > s for s, e in taken):
                return
            taken.append((start, end))
            hits.append({"kind": kind, "line": no, "excerpt": mask_text(excerpt or line[start:end])})

        if PRIVKEY_RE.search(line):
            m = PRIVKEY_RE.search(line)
            hits.append({"kind": "private-key", "line": no, "excerpt": m.group(0)})
            taken.append((m.start(), m.end()))
        for rx in TOKEN_RES:
            for m in rx.finditer(line):
                add("token", m.start(), m.end())
        for m in EMAIL_RE.finditer(line):
            add("email", m.start(), m.end())
        for m in IPV4_RE.finditer(line):
            ip = m.group(1)
            if all(int(o) <= 255 for o in ip.split(".")) and ip not in ("127.0.0.1", "0.0.0.0"):
                add("ipv4", m.start(1), m.end(1))
        for m in HOST_RE.finditer(line):
            if _host_kind(m.group(1)):
                add("host", m.start(1), m.end(1))
        for m in BLOB_RE.finditer(line):
            if _is_blob(m.group(0)):
                add("blob", m.start(), m.end())
    return hits


NONE_TERMS_RE = re.compile(r"^(?:nincs|none)\s*[—–-]\s*\S", re.IGNORECASE)


def parse_terms(value):
    """A mező értéke → kifejezések listája; `nincs — <indok>` / `none — <reason>` → []
    (kimondottan nincs); hiányzó / üres / `undecided` → None (el nem döntött)."""
    v = (value or "").strip().strip("`").strip()
    if not v or v.lower().startswith("undecided") or v.lower() in EMPTY or v.startswith(("_", DASH)):
        return None
    if NONE_TERMS_RE.match(v):
        return []
    return [t.strip().strip("`").strip() for t in re.split(r"[,;]", v) if t.strip().strip("`").strip()]


def read_terms_file(path):
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    return [l.strip() for l in lines if l.strip() and not l.strip().startswith("#")]


def term_regex(term):
    """Kis- és nagybetűtől, a kötőjeltől, az aláhúzástól és a szóköztől független minta."""
    parts = [re.escape(p) for p in re.split(r"[-_\s]+", term.strip()) if p]
    if not parts:
        return None
    return re.compile(r"(?<![A-Za-z0-9])" + r"[-_\s]?".join(parts) + r"(?![A-Za-z0-9])", re.IGNORECASE)


def scan_terms(text, terms, code=None):
    hits = []
    rxs = [(t, term_regex(t)) for t in terms or []
           if not (code and t.strip().lower() == code.strip().lower())]
    for no, line in enumerate(text.splitlines(), 1):
        spans = []
        for _t, rx in rxs:
            if rx is None:
                continue
            for m in rx.finditer(line):
                if code and re.fullmatch(re.escape(code), m.group(0), re.IGNORECASE):
                    continue
                spans.append((m.start(), m.end()))
        taken = []
        for start, end in sorted(spans, key=lambda x: (x[0], -(x[1] - x[0]))):   # a leghosszabb nyer
            if any(start < e and end > s_ for s_, e in taken):
                continue
            taken.append((start, end))
            hits.append({"kind": "customer-term", "line": no, "excerpt": mask_text(line[start:end])})
    return hits


def strict_hits(text, terms, code=None):
    """A `--strict` találatai: a minták és a tiltott kifejezések — a projekt-kód nélkül."""
    hits = [h for h in scan_text(text)
            if not (code and code.lower() in h["excerpt"].lower())]
    return hits + scan_terms(text, terms, code)


def cmd_pending(args):
    folder = project_root() / ISSUES_DIR
    if not folder.is_dir():
        return 0
    for path in sorted(folder.iterdir(), key=lambda p: p.name):
        if not NAME_RE.match(path.name):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if header_value(text, "forwarded"):
            continue
        print("\t".join([f"{ISSUES_DIR}/{path.name}", header_value(text, "cycle") or DASH,
                         header_value(text, "phase") or DASH, h1_of(text) or DASH]))
    return 0


def cmd_scan(args):
    try:
        text = Path(args.file).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        err("no_file", path=args.file)
        return 2
    code, terms = None, []
    if args.strict or args.terms or args.conventions:
        cfg = read_config(args.conventions or str(project_root() / "conventions.md"))
        code = cfg.get("code")
        terms = parse_terms(cfg.get("terms_raw")) or []
        if args.terms:
            extra = read_terms_file(args.terms)
            if extra is None:
                err("no_file", path=args.terms)
                return 2
            terms += extra
    hits = strict_hits(text, terms, code) if (args.strict or terms) else scan_text(text)
    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        for h in hits:
            print(f"{h['kind']}\t{h['line']}\t{h['excerpt']}")
    return 1 if (args.strict and hits) else 0


# ── send: a beállítás ────────────────────────────────────────────────────────

def _section_body(text, titles):
    try:
        from doc_parsers import section_body
    except (ImportError, SystemExit):
        section_body = None
    for title in titles:
        if section_body:
            body = section_body(text, title)
        else:  # tartalék: a `##`–`####` címsor törzse a következő azonos/magasabb szintűig
            body, level, out = None, None, []
            for line in text.splitlines():
                m = re.match(r"^(#{2,4})\s+(.*)$", line)
                if body is None and m and title in m.group(2):
                    body, level = "", len(m.group(1))
                    continue
                if body is not None:
                    if m and len(m.group(1)) <= level:
                        break
                    out.append(line)
            body = "\n".join(out) if body is not None else ""
        if body or re.search(r"^#{2,4}\s+.*" + re.escape(title), text, re.MULTILINE):
            return body
    return None


def _field(body, key):
    for name in FIELDS[key].values():
        m = re.search(r"^[ \t]*[-*]?[ \t]*\*\*" + re.escape(name) + r":\*\*[ \t]*(.*)$", body or "",
                      re.MULTILINE | re.IGNORECASE)
        if m:
            value = m.group(1).strip().strip("`").strip()
            return None if value.lower() in EMPTY or value.startswith("_") else value
    return None


def fname(key):
    return FIELDS[key][project_lang()]


def read_config(conventions):
    """{"present": bool, mezőkulcs: érték|None}."""
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        text = ""
    body = _section_body(text, SECTION_TITLES.values())
    cfg = {"present": body is not None}
    for key in FIELDS:
        cfg[key] = _field(body, key) if body is not None else None
    cfg["terms_raw"] = _raw_field(body, "terms") if body is not None else None
    return cfg


def _raw_field(body, key):
    """A mező nyers értéke (a `nincs — <indok>` is), vagy None."""
    for name in FIELDS[key].values():
        m = re.search(r"^[ \t]*[-*]?[ \t]*\*\*" + re.escape(name) + r":\*\*[ \t]*(.*)$", body or "",
                      re.MULTILINE | re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def github_repo_of(url):
    """`<owner>/<repo>` egy GitHub-címből (https vagy ssh), vagy None."""
    m = re.match(r"^(?:https?://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                 r"([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", (url or "").strip())
    return f"{m.group(1)}/{m.group(2)}" if m else None


def version_label(info):
    """A verzió-cella: az `alespec-version.py` szabálya (kiadás: `v1.0.0`; snapshot:
    `v1.0.0+27 (snapshot)`; a régi, verzió nélküli ágas telepítés: `<ág> @ <commit> (snapshot)`)."""
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("alespec_version", HERE / "alespec-version.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.version_label(info)
    except (OSError, ImportError, AttributeError, SyntaxError):
        return info.get("version")


def install_info():
    """A telepítés adatai (`alespec-version.py --json`), vagy None."""
    try:
        r = subprocess.run([sys.executable, str(HERE / "alespec-version.py"), "--json"],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            data = json.loads(r.stdout)
            return data if isinstance(data, dict) else None
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    return None


def default_repo(info):
    """Az ale-spec repója a telepítés adataiból: a `source`, ha GitHub-cím; különben a
    dokumentáció-linkek GitHub-alapcíme (`https://github.com/<owner>`) + `ale-spec`."""
    if not info:
        return None
    repo = github_repo_of(info.get("source"))
    if repo:
        return repo
    base = (info.get("docs_base_url") or "").rstrip("/")
    m = re.match(r"^https?://github\.com/([\w.-]+)(?:/([\w.-]+?)(?:\.git)?)?$", base)
    if m:
        return f"{m.group(1)}/{m.group(2) or 'ale-spec'}"
    return None


# ── send: az elemzés fejléce ─────────────────────────────────────────────────

def header_lines(lines):
    """A fejléc vége: az első `##` címsor előtti utolsó `**…:**` sor indexe, vagy None."""
    last = None
    for i, line in enumerate(lines):
        if re.match(r"^#{2,6}\s", line):
            break
        if re.match(r"^\s*[-*]?\s*\*\*[^*]+:\*\*", line):
            last = i
    return last


def header_value(text, key):
    lines = text.splitlines()
    end = header_lines(lines)
    if end is None:
        return None
    for line in lines[:end + 1]:
        for name in HEADER_FIELDS[key]:
            m = re.match(r"^[ \t]*[-*]?[ \t]*\*\*" + re.escape(name) + r":\*\*[ \t]*(.*)$", line, re.IGNORECASE)
            if m:
                # `\`as-implement\`, 06`: a belső backtickek is mennek (a címke ép maradjon)
                v = m.group(1).replace("`", "").strip()
                return None if v.lower() in EMPTY or v.startswith("_") else v
    return None


def h1_of(text):
    for line in text.splitlines():
        m = re.match(r"^#\s+(.+?)\s*$", line)
        if m:
            return m.group(1)
    return None


def insert_forwarded(path, text, url):
    lines = text.splitlines()
    new = f"**{FORWARDED[project_lang()]}:** {url}"
    end = header_lines(lines)
    if end is None:
        h1 = next((i for i, l in enumerate(lines) if re.match(r"^#\s", l)), None)
        pos = 0 if h1 is None else h1 + 1
        lines[pos:pos] = ["", new] if h1 is not None else [new, ""]
    else:
        lines.insert(end + 1, new)
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def project_head():
    try:
        r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                           timeout=15)
        return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
    except (OSError, subprocess.SubprocessError):
        return None


def header_table(rows):
    out = [f"| {msg('h_field')} | {msg('h_value')} |", "|---|---|"]
    for key, value in rows:
        v = str(value) if value not in (None, "") else DASH
        out.append(f"| {msg(key)} | {v.replace('|', '/')} |")
    return "\n".join(out)


def build(text, path, code, info):
    title = f"[{code}] {h1_of(text) or Path(path).stem}"
    cycle, phase, detected = (header_value(text, k) for k in ("cycle", "phase", "detected"))
    info = info or {}
    commit = info.get("commit")
    docs_ref = info.get("docs_ref")
    release = info.get("version") if info.get("version") and not info.get("snapshot") else None
    tag = release or (docs_ref if docs_ref and docs_ref not in (commit, "main") else None)
    dirty = info.get("dirty")
    rows = [
        ("r_code", code), ("r_cycle", cycle), ("r_phase", phase),
        ("r_platform", info.get("platform")), ("r_model", os.environ.get("ALESPEC_AGENT_MODEL")),
        ("r_version", version_label(info) if info else None), ("r_branch", info.get("branch")),
        ("r_commit", commit[:12] if commit else None), ("r_tag", tag),
        ("r_dirty", None if dirty is None else msg("yes" if dirty else "no")),
        ("r_prompt_lang", info.get("prompt_lang")),
        ("r_project_lang", info.get("project_lang") or project_lang()),
        ("r_head", header_value(text, "head") or project_head()), ("r_date", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("r_detected", detected),
    ]
    table = header_table(rows)
    body = f"{table}\n\n---\n\n{text}"
    labels = ["alespec-issue", "reported", f"project:{code}"]
    if phase:
        # a címke egy szó: `as-implement, 06` → `phase:as-implement`
        word = re.split(r"[\s,;(]+", phase.strip())[0]
        if word:
            labels.append(f"phase:{word}")
    if info.get("platform"):
        labels.append(f"platform:{info['platform']}")
    return title, table, body, labels


# ── send: a célok ────────────────────────────────────────────────────────────

def _write_tmp(body):
    fd, tmp = tempfile.mkstemp(prefix="alespec-issue-", suffix=".md")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(body)
    return tmp


# A címkék színe és leírása — a hiányzó címkét a küldés ezzel hozza létre (a fejlesztői
# oldal ugyanezekkel), hogy a repóban minden bejelentő projekt címkéje egyforma legyen.
# A címkék angolok: a cél-repó minden projekté.
LABEL_SPECS = {
    "reported": ("fbca04", "Reported by a project, not yet triaged"),
    "alespec-issue": ("5319e7", "Analysis sent by as-report-alespec-issue"),
    "project:": ("0e8a16", "Project that sent the report"),
    "phase:": ("1d76db", "Framework phase where the problem occurred"),
    "platform:": ("c5def5", "Agent platform of the report"),
}


def label_spec(name):
    """A címke (szín, leírás) párja; az előtagos címkéknél az előtag közös párja."""
    if name in LABEL_SPECS:
        return LABEL_SPECS[name]
    for prefix, spec in LABEL_SPECS.items():
        if prefix.endswith(":") and name.startswith(prefix):
            return spec
    return ("ededed", "")


def ensure_labels(labels, existing, create):
    """A nem létező címkét létrehozza (`create(név, szín, leírás)` → sikerült-e); amelyiket
    nem sikerül (nincs jog), az kimarad. Kiírja a létrehozottakat és a kimaradtakat;
    visszaadja a küldhető címkék listáját — a küldés a kimaradt címke miatt nem bukik."""
    created, dropped = [], []
    for lb in labels:
        if lb in existing:
            continue
        color, desc = label_spec(lb)
        (created if create(lb, color, desc) else dropped).append(lb)
    if created:
        print(msg("created", labels=", ".join(created)), flush=True)
    if dropped:
        print(msg("dropped", labels=", ".join(dropped)), flush=True)
    return [lb for lb in labels if lb not in dropped]


def _gh_cmd(repo, title, body_file, labels):
    cmd = ["gh", "issue", "create", "-R", repo, "--title", title, "--body-file", body_file]
    for lb in labels:
        cmd += ["--label", lb]
    return cmd


def _show(args_list):
    return " ".join(shlex.quote(a) for a in args_list)


_ACCESS_RE = re.compile(r"permission|forbidden|403|404|not found|could not resolve|"
                        r"must have|not authorized|authentication|unauthorized|401", re.IGNORECASE)


def send_github(repo, title, body, labels, path, dry_run):
    manual = _show(["gh", "issue", "create", "-R", repo, "--title", title, "-F", str(path)])
    if dry_run:
        print(f"{msg('command')}: {_show(_gh_cmd(repo, title, '<body-file>', labels))}")
        return 0, None
    if not shutil.which("gh"):
        err("no_gh")
        err("manual", cmd=manual)
        return 4, None
    if subprocess.run(["gh", "auth", "status"], capture_output=True, text=True).returncode != 0:
        err("gh_auth")
        err("manual", cmd=manual)
        return 4, None
    r = subprocess.run(["gh", "label", "list", "-R", repo, "--limit", "1000", "--json", "name",
                        "-q", ".[].name"], capture_output=True, text=True)
    if r.returncode != 0:
        err("gh_access", repo=repo)
        err("manual", cmd=manual)
        return 4, None
    existing = set(r.stdout.split("\n"))

    def create(name, color, desc):
        return subprocess.run(["gh", "label", "create", name, "--color", color, "--description", desc,
                               "-R", repo], capture_output=True, text=True).returncode == 0
    kept = ensure_labels(labels, existing, create)
    tmp = _write_tmp(body)
    try:
        r = subprocess.run(_gh_cmd(repo, title, tmp, kept), capture_output=True, text=True)
    finally:
        os.unlink(tmp)
    if r.returncode != 0:
        out = (r.stderr or r.stdout).strip()
        if _ACCESS_RE.search(out):
            err("gh_access", repo=repo)
            err("manual", cmd=manual)
            return 4, None
        err("gh_failed", err=out[:300])
        err("manual", cmd=manual)
        return 1, None
    urls = re.findall(r"https?://\S+", r.stdout)
    return 0, (urls[-1] if urls else r.stdout.strip())


def _api(method, url, token, payload=None):
    req = urllib.request.Request(url, method=method,
                                 data=json.dumps(payload).encode("utf-8") if payload is not None else None,
                                 headers={"Accept": "application/vnd.github+json",
                                          "Authorization": f"Bearer {token}",
                                          "X-GitHub-Api-Version": "2022-11-28",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8", "replace") or "null")


def send_github_api(repo, title, body, labels, token, dry_run):
    """Küldés a GitHub REST API-n, a `.alespec-secrets/` tokenjével — `gh` nélkül."""
    if dry_run:
        print(f"{msg('request')}: POST {GITHUB_API}/repos/{repo}/issues (token: {TOKEN_ENV})")
        return 0, None
    try:
        existing = set()
        page = 1
        while True:
            got = _api("GET", f"{GITHUB_API}/repos/{repo}/labels?per_page=100&page={page}", token) or []
            existing.update(lb.get("name") for lb in got)
            if len(got) < 100:
                break
            page += 1

        def create(name, color, desc):
            try:
                _api("POST", f"{GITHUB_API}/repos/{repo}/labels", token,
                     {"name": name, "color": color, "description": desc})
                return True
            except urllib.error.HTTPError as exc:
                return exc.code == 422          # már létezik (a lista óta létrehozták)
        kept = ensure_labels(labels, existing, create)
        data = _api("POST", f"{GITHUB_API}/repos/{repo}/issues", token,
                    {"title": title, "body": body, "labels": kept})
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read().decode("utf-8", "replace")).get("message", "")
        except (ValueError, OSError, AttributeError):
            detail = ""
        if exc.code in (401, 403, 404):
            err("api_access", repo=repo, code=exc.code, env=TOKEN_ENV)
            if detail:
                print(f"GitHub: {detail.replace(token, '…')}", file=sys.stderr)
            return 4, None
        err("api_http", code=exc.code, err=str(exc.reason).replace(token, "…"))
        return 1, None
    except (urllib.error.URLError, OSError, ValueError) as exc:
        err("api_net", err=str(exc).replace(token, "…"))
        return 1, None
    return 0, (data or {}).get("html_url") or "github"


def send_jira(cfg, title, body, labels, dry_run):
    for key in ("jira_url", "jira_project", "jira_token"):
        if not cfg.get(key):
            err("missing_field", target="jira", field=fname(key), title=SECTION_TITLES[project_lang()])
            return 2, None
    try:
        from secrets_env import load_secrets
        load_secrets(quiet=True)
    except ImportError:
        pass
    env = cfg["jira_token"]
    token = os.environ.get(env, "")
    if not token:
        err("no_token", env=env)
        return 4, None
    url = cfg["jira_url"].rstrip("/") + "/rest/api/2/issue"
    payload = {"fields": {"project": {"key": cfg["jira_project"]}, "summary": title,
                          "description": body, "issuetype": {"name": "Task"},
                          "labels": [re.sub(r"\s+", "-", lb) for lb in labels]}}
    if dry_run:
        shown = json.loads(json.dumps(payload))
        shown["fields"]["description"] = f"<{len(body)} chars>"
        print(f"{msg('request')}: POST {url}  (token: ${env})")
        print(json.dumps(shown, ensure_ascii=False, indent=2))
        return 0, None
    # Jira Cloud: `<e-mail>:<token>` → Basic; Data Center / Server PAT → Bearer
    auth = ("Basic " + base64.b64encode(token.encode()).decode()) if ":" in token else f"Bearer {token}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": auth})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace") or "{}")
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            err("jira_access", code=exc.code)
            return 4, None
        err("jira_http", code=exc.code, err=str(exc.reason).replace(token, "…"))
        return 1, None
    except (urllib.error.URLError, OSError, ValueError) as exc:
        err("jira_net", err=str(exc).replace(token, "…"))
        return 1, None
    key = data.get("key")
    return 0, (f"{cfg['jira_url'].rstrip('/')}/browse/{key}" if key else data.get("self", "jira"))


def send_command(cfg, title, body, path, dry_run):
    command = cfg.get("command")
    if not command:
        err("missing_field", target="command", field=fname("command"),
            title=SECTION_TITLES[project_lang()])
        return 2, None
    full = command.replace("{file}", shlex.quote(str(path))).replace("{title}", shlex.quote(title))
    print(f"{msg('command')}: {full}")
    if dry_run:
        return 0, None
    tmp = _write_tmp(body)
    env = dict(os.environ, ALESPEC_ISSUE_FILE=str(path), ALESPEC_ISSUE_TITLE=title,
               ALESPEC_ISSUE_BODY_FILE=tmp)
    try:
        r = subprocess.run(full, shell=True, env=env, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as exc:
        err("cmd_missing", code="?", out=str(exc))
        return 4, None
    finally:
        os.unlink(tmp)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    if r.returncode in (126, 127):
        err("cmd_missing", code=r.returncode, out=out[:300])
        return 4, None
    if r.returncode != 0:
        err("cmd_failed", code=r.returncode, out=out[:300])
        return 1, None
    urls = re.findall(r"https?://\S+", r.stdout or "")
    return 0, (urls[-1] if urls else f"command {datetime.now().strftime('%Y-%m-%d %H:%M')}")


def cmd_send(args):
    path = Path(args.file)
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        err("no_file", path=args.file)
        return 2
    # A törzs: a küldhető változat (`--body`), nélküle maga az elemzés. A `Továbbítva` sor
    # mindig az elemzésbe kerül.
    body_path, body_text = path, text
    if args.body:
        body_path = Path(args.body)
        try:
            body_text = body_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            err("no_file", path=args.body)
            return 2
    forwarded = header_value(text, "forwarded")
    if forwarded:
        print(msg("already", url=forwarded))
        return 0

    conventions = args.conventions or str(project_root() / "conventions.md")
    cfg = read_config(conventions)
    title_sec = SECTION_TITLES[project_lang()]
    if not cfg["present"]:
        err("no_section", title=title_sec)
    raw_target = (cfg.get("target") or "alespec-repo").strip().lower()
    if raw_target.replace("`", "").split(" ")[0] == "undecided":
        try:
            from lang_keys import commands
        except Exception:          # noqa: BLE001
            commands = str
        err("undecided", field=fname("target"), cmd=commands("/as-project-setup issue-report"))
        return 2
    target = TARGETS.get(raw_target)
    if target is None:
        err("bad_target", value=raw_target, field=fname("target"))
        return 2
    code = cfg.get("code")
    if not code:
        err("no_code", field=fname("code"), title=title_sec)
        return 2

    if target == "local":
        print(path.as_posix())
        return 0

    # A kifelé menő jelentés ügyféladat-szűrése: a tiltott kifejezések nélkül nem küldünk.
    terms = parse_terms(cfg.get("terms_raw"))
    if terms is None:
        try:
            from lang_keys import commands
        except Exception:          # noqa: BLE001
            commands = str
        err("no_terms", field=fname("terms"), title=title_sec, cmd=commands("/as-project-setup issue-report"))
        return 2

    info = install_info()
    if info is None:
        err("no_version")
    title, table, body, labels = build(body_text, body_path, code, info)

    # A `scan --strict` a teljes kimenő szövegen, közvetlenül a küldés előtt.
    hits = []
    for where, part in (("where_title", title), ("where_table", table), ("where_body", body_text)):
        for h in strict_hits(part, terms, code):
            hits.append((msg(where), h))
    if hits:
        for where, h in hits:
            print(f"{h['kind']}\t{where}:{h['line']}\t{h['excerpt']}", file=sys.stderr)
        err("strict_hits", n=len(hits))
        return 1

    repo = None
    if target == "alespec-repo":
        try:
            from secrets_env import load_secrets
            load_secrets(quiet=True)
        except ImportError:
            pass
        # A sorrend: `ALESPEC_ISSUE_REPO` (környezet / `.alespec-env/`) → a régi
        # `conventions.md`-mező → a telepített keret forrása.
        raw, label = os.environ.get(REPO_ENV, "").strip(), REPO_ENV
        if not raw:
            raw, label = (cfg.get("repo") or "").strip(), fname("repo")
        if raw:
            repo = raw if re.fullmatch(r"[\w.-]+/[\w.-]+", raw) else github_repo_of(raw)
            if not repo:
                err("bad_repo", field=label, value=raw)
                return 2
        repo = repo or default_repo(info)
        if not repo:
            err("no_repo", env=REPO_ENV)
            return 2

    if args.dry_run:
        print(f"{msg('target')}: {target}" + (f" ({repo})" if repo else ""))
        print(f"{msg('title')}: {title}")
        print(f"{msg('labels')}: {', '.join(labels)}")
        print()
        print(table)
        print()

    if target == "alespec-repo":
        token = os.environ.get(TOKEN_ENV, "").strip()
        if token:
            rc, url = send_github_api(repo, title, body, labels, token, args.dry_run)
        else:
            rc, url = send_github(repo, title, body, labels, path, args.dry_run)
    elif target == "jira":
        rc, url = send_jira(cfg, title, body, labels, args.dry_run)
    else:
        rc, url = send_command(cfg, title, body, body_path, args.dry_run)

    if args.dry_run and rc == 0:
        print(msg("dry_run"))
        return 0
    if rc == 0 and url:
        insert_forwarded(path, text, url)
        print(msg("sent", url=url))
    return rc


def _force_utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def main():
    global _LANG
    _force_utf8_output()
    ap = argparse.ArgumentParser(description=doc(__doc__.split("\n")[0], "ai_doc"))
    ap.add_argument("--lang", choices=("hu", "en"), help=argparse.SUPPRESS)  # próbához
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("next", help=ui("ai_h000"))
    p.add_argument("slug")
    p.add_argument("--readme-src", help=ui("ai_h001"))
    p.set_defaults(func=cmd_next)
    p = sub.add_parser("scan", help=ui("ai_h002"))
    p.add_argument("file")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help=ui("ai_h_strict"))
    p.add_argument("--conventions", help=ui("ai_h005"))
    p.add_argument("--terms", help=ui("ai_h_terms"))
    p.set_defaults(func=cmd_scan)
    p = sub.add_parser("pending", help=ui("ai_h003"))
    p.set_defaults(func=cmd_pending)
    p = sub.add_parser("send", help=ui("ai_h004"))
    p.add_argument("file")
    p.add_argument("--body", help=ui("ai_h_body"))
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--conventions", help=ui("ai_h005"))
    p.set_defaults(func=cmd_send)
    args = ap.parse_args()
    if args.lang:
        _LANG = args.lang
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
