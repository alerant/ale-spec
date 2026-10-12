#!/usr/bin/env python3
"""Közös nyelvi kulcs-betöltő a kapu-scripteknek (LG18 / 10.5).

A projekt nyelve **telepítéskor dőlt el** (LG2/LG17), ezért itt nincs
`conventions.md`-olvasás és nincs kötelező CLI-flag. A telepítő
(`install-helper.py` → `copy_helper_scripts`) a scriptek mellé kiírja a
választott projekt-nyelv szeletét `lang-keys.json` néven:

    {"lang": "hu", "sections": {...}, "fields": {...}, "status": {...}}

Feloldási sorrend:

1. `Path(__file__).parent / "lang-keys.json"` — a telepített eset.
2. `Path(__file__).parent.parent / "lang" / "status-keys.json"` `hu` szelete —
   a repóban futtatott eset (`prompts/scripts/` mellett ott a `prompts/lang/`).
3. Egyik sem → egyszeri figyelmeztetés a stderr-re, és a kulcs-lekérdezés
   beszédes hibával áll meg (csendben rossz nyelven illeszteni rosszabb lenne).

Használat:

    from lang_keys import sec, fld, st
    section_text(plan_text, sec("planned_changes"))
"""

import json
import re
import sys
from pathlib import Path

_CACHE = None
_WARNED = False


def force_utf8_output():
    """A kimenet UTF-8 (`errors="replace"`), ha a konzol nem az: Windowson a régi kódlap
    (pl. `cp1252`) egy `→` vagy egy magyar ékezet kiírásánál `UnicodeEncodeError`-ral
    állítaná meg a scriptet — már a `--help`-nél. Az import egyszer lefuttatja."""
    for stream in (sys.stdout, sys.stderr):
        enc = (getattr(stream, "encoding", "") or "").lower().replace("-", "").replace("_", "")
        if enc != "utf8" and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass


force_utf8_output()

_HERE = Path(__file__).resolve().parent
_INSTALLED = _HERE / "lang-keys.json"
_REPO_FALLBACK = _HERE.parent / "lang" / "status-keys.json"
# A platform telepítésének nyilvántartása (eggyel a scriptek mappája fölött).
_INSTALL_INFO = _HERE.parent / "alespec-install.json"
# A parancs-alakú skill-hívás (`/as-…`): előtte nem betű, nem út-elválasztó — a `skills/as-…`
# és a `test-report/as-…` út nem parancs.
_COMMAND_RE = re.compile(r"(?<![\w./$-])/as-(?=[a-z0-9])")
_PREFIX = None


def command_prefix():
    """A skill-hívás előtagja a telepítés platformján: a Codex CLI a skillt `$<név>`
    alakban hívja (a `/<név>`-et ismeretlen parancsnak veszi — mérve, `codex-cli` 0.147.0),
    a többi platform `/<név>`-vel. A forrás a nyilvántartás `platform` mezője."""
    global _PREFIX
    if _PREFIX is None:
        try:
            platform = json.loads(_INSTALL_INFO.read_text(encoding="utf-8")).get("platform")
        except (OSError, ValueError, AttributeError):
            platform = None
        _PREFIX = "$" if platform == "codex" else "/"
    return _PREFIX


def commands(text):
    """A szövegben álló `/as-…` parancsok a platform előtagjával (Codexen `$as-…`)."""
    if text is None or command_prefix() == "/":
        return text
    return _COMMAND_RE.sub("$as-", text)


def load_keys(project_lang=None):
    """A nyelvi kulcs-szeletet adja vissza; cache-elve.

    `project_lang` csak fejlesztéshez/teszthez való opcionális felülbírálás —
    ilyenkor a repó `status-keys.json`-jából olvasunk, és nem cache-elünk."""
    global _CACHE, _WARNED

    if project_lang:
        raw = json.loads(_REPO_FALLBACK.read_text(encoding="utf-8"))
        if project_lang not in raw:
            raise SystemExit(_lk_msg("unknown_lang", None, v=project_lang))
        return dict(raw[project_lang], lang=project_lang)

    if _CACHE is not None:
        return _CACHE

    if _INSTALLED.is_file():
        _CACHE = json.loads(_INSTALLED.read_text(encoding="utf-8"))
    elif _REPO_FALLBACK.is_file():
        raw = json.loads(_REPO_FALLBACK.read_text(encoding="utf-8"))
        _CACHE = dict(raw["hu"], lang="hu")
    else:
        if not _WARNED:
            print(
                "⚠️  lang_keys: no `lang-keys.json` next to the scripts — reinstall the project "
                "(install.sh / install.ps1). / nincs `lang-keys.json` a scriptek mellett — "
                "telepítsd újra a projektet.",
                file=sys.stderr,
            )
            _WARNED = True
        _CACHE = {"lang": None, "sections": {}, "fields": {}, "status": {}}

    return _CACHE


_LK_MSG = {
    "unknown_lang": {"hu": "lang_keys: ismeretlen nyelv: {v}", "en": "lang_keys: unknown language: {v}"},
    "unknown_key": {
        "hu": "lang_keys: ismeretlen kulcs: {v} (nyelv: {lang}) — a `lang-keys.json` elavult, telepíts újra.",
        "en": "lang_keys: unknown key: {v} (language: {lang}) — the `lang-keys.json` is out of date, reinstall.",
    },
}


def _lk_msg(name, lang_code, **kw):
    """A betöltő saját hibaüzenete — a táblán kívül, mert akkor jön, amikor a tábla nem
    használható; a nyelv a betöltött szelet nyelve, ennek híján mindkét nyelven."""
    texts = _LK_MSG[name]
    if lang_code in texts:
        return texts[lang_code].format(lang=lang_code, **kw)
    return " / ".join(texts[c].format(lang=lang_code, **kw) for c in ("en", "hu"))


def lang():
    """A telepített projekt-nyelv kódja (`hu` / `en`), vagy `None`."""
    return load_keys().get("lang")


def _get(group, key):
    keys = load_keys()
    try:
        return keys[group][key]
    except KeyError:
        raise SystemExit(_lk_msg("unknown_key", keys.get("lang"), v=f"{group}:{key}"))


def sec(key):
    """Artefaktum-szekció fejlécének szövege (a `##` prefix NÉLKÜL)."""
    return _get("sections", key)


def fld(key):
    """Artefaktum-mezőnév (a `**…:**` keret NÉLKÜL)."""
    return _get("fields", key)


def st(key):
    """Státusz-érték vagy egyéb rögzített szókészlet-elem."""
    return _get("status", key)


# Egy üzenet-szöveg hivatkozhat egy másik kulcsra: `[[kulcs]]` (az `ui` csoportból),
# `[[sec:…]]`, `[[field:…]]`, `[[status:…]]`. Így egy jelölő, amelyet a promptok szó
# szerint idéznek (pl. a fázis-célt jelölő szó), egyetlen kulcsban él, és a kiírás meg a
# prompt `<ui:…>` tokenje mindig ugyanazt mondja.
_REF = re.compile(r"\[\[(?:(sec|field|status):)?([a-z0-9_]+)\]\]")
_REF_GROUP = {None: "ui", "sec": "sections", "field": "fields", "status": "status"}
_MISSING_WARNED = set()


def _expand(text, depth=0):
    if "[[" not in text or depth > 3:
        return text
    return _REF.sub(lambda m: _expand(_get(_REF_GROUP[m.group(1)], m.group(2)), depth + 1), text)


def ui(_key, /, _default=None, **fmt):
    """A felhasználónak szóló szöveg a projekt nyelvén: a scriptek üzenetei, az
    `as-cycle-status` kiírásai és a generált `cycle-status.md` címkéi.

    `fmt` megadásakor a szöveg `str.format`-tal kitöltve jön (`{név}` helyőrzők);
    nélküle a nyers szöveg (a hívó maga formázhatja). Hiányzó kulcsnál a `_default`,
    ennek híján egy `[ui:<kulcs>]` jelölő és egy egyszeri figyelmeztetés a stderr-re — egy
    elavult telepítés miatt a kapu ne álljon meg egy üzenet hiánya miatt."""
    keys = load_keys()
    text = keys.get("ui", {}).get(_key)
    if text is None:
        if _default is not None:
            text = _default
        else:
            if _key not in _MISSING_WARNED:
                _MISSING_WARNED.add(_key)
                print(_lk_msg("unknown_key", keys.get("lang"), v=f"ui:{_key}"), file=sys.stderr)
            text = f"[ui:{_key}]" + ("".join(f" {{{k}}}" for k in fmt) if fmt else "")
    text = _expand(text)
    return commands(text.format(**fmt) if fmt else text)


def doc(text, key):
    """A script leírása a `--help`-hez: magyar projektben maga a forrás docstringje
    (`text`), más nyelven a tábla `key` szövege — a docstring a fejlesztőnek szól, és
    magyar; a tábla rövid leírása a felhasználónak."""
    if lang() in (None, "hu"):
        return text
    return ui(key, text)
