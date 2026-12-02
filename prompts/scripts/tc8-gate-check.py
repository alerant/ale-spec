#!/usr/bin/env python3
"""TC8 kapu — determinisztikus, LLM-ítélet nélküli ellenőrzések a
`specs/test-conventions.md` regiszterre (08-doc-sync fázis).

A DS22 magkapu a `docs-generated/` mappára fut; a `test-conventions.md` azon
KÍVÜL él (a `specs/roadmap.md` mellett), ezért saját kapuja van. Kilenc check:

  1. Útvonal-létezés (TC8/1)  — a fájlban megnevezett repo-belső útvonalak
     (tesztfájl, script, compose fájl, komponens-mappa) tényleg léteznek-e.
  2. Lógó hivatkozás (TC8/2)  — a 2./3. szekció minden tétele létező 1.
     szekciós receptre (R-ID) hivatkozik-e, és van-e egyáltalán hivatkozása.
  3. Titok-check (TC8/3)      — nem került-e be TC5 szerint tiltott
     credential (klaszter/registry/VPN/IAM/token).
  4. `Utolsó futás` marker (TC4) — minden tételnek van-e markere, és melyik
     avult el (staleness → kérdés a `doc-sync-questions.md`-be).
  5. Kötelező riport-sor (TC9/TR3) — a 2. és 3. szekció elején ott van-e a
     `**Kötelező riport (TR3):**` sor (a validálási kör mappájába —
     `test-report/validate/round-NN/` — kerülő riport-artefaktum +
     forrás-hivatkozás a `conventions.md`-re).
  6. Futtatható koordináták (TC11) — van-e minden receptnek `Indítás` mezője,
     van-e `Példa hívás` a végpontot érintőknek, és a 3. szekció környezeti
     előfeltételei hivatkoznak-e receptre (különben nem derül ki, HOGYAN).
  7. Önhordó tételek (TC10) — a 2./3. szekció leírásai nem hivatkozhatnak
     spec-szekció sorszámra vagy ciklusra: a regiszter magában is érthető.
  8. Tétel-részletezés (TC10/b) — a 2./3. szekció minden táblázat-tételéhez
     tartozik-e `### <ID>` részletező blokk (Cél / Lépések / Elvárt eredmény):
     a táblázatsor index, a blokk maga a reprodukálható teszteset.
  9. Koordináta-blokk (TC13) — a fájl elején ott van-e a `## 0. Koordináták`
     blokk (környezetek/végpontok, teszt-userek/kliensek, paraméterek), és
     van-e benne kitöltött — nem placeholder — adatsor.

A 2./3. szekció hibás sora mellé a script kiírja, KI írta a sort: a sort
behozó commitot (`git log -S`) és a tárgysorából a fázist (`cycle-NN: <fázis>`).
A regiszter gazdája a `08`; más fázis sora nem csendes javítás tárgya, hanem
döntésé — ezért a hibaüzenet a három kiutat is felsorolja (új recept · másik
recepthez tartozik · kivétel a döntés-naplóba, indokkal). Ha a git nem érhető
el, vagy nincs találat, ezt kimondja, és a check megy tovább.

FAIL (blokkoló) vs WARN (informatív, az ágensnek/embernek szól): a script csak
ott ad FAIL-t, ahol a jel egyértelmű. Bizonytalan esetben WARN — egy hamis
blokkolás rosszabb, mint egy emberi ránézés.

Kilépő kód: 0 = minden kemény check PASS (WARN megengedett),
            1 = legalább egy FAIL,
            2 = használati hiba.
A nem létező `test-conventions.md` NEM hiba (TC6: korai ciklusban a fájl
jogosan nincs meg) — ilyenkor a script 0-val, „kihagyva" jelzéssel tér vissza; ugyanígy, ha a fájl
csak a `00` „még nincs megadva” nyilatkozatát hordozza (`**Állapot:** még nincs megadva — <indok>`).
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import fld, sec, ui, doc

# A táblázat-FEJLÉC celláinak felismerése: a halmaz NYELVFÜGGETLEN — a magyar
# alakokat is bennhagyjuk, hogy egy korábban magyarul indult dokumentum
# fejléce `en` telepítés után se essen adat-sornak (10.7).
_HEADER_CELLS_BASE = {"id", "mit ellenőriz", "recept", "utolsó futás",
                      "előfeltétel"} | {fld(k).lower() for k in
                      ("f_what_it_checks", "f_recipe", "f_last_run", "f_prerequisite")}
_HEADER_CELLS = _HEADER_CELLS_BASE | {"bizonyíték", fld("f_evidence").lower()}

# ── Szekció-felismerés ────────────────────────────────────────────────────────
SECTION_RE = re.compile(r"^##\s*(\d)\.")
RECIPE_HEADING_RE = re.compile(r"^###\s*(R\d+)\b")
RECIPE_REF_RE = re.compile(r"\bR\d+\b")
# A `00-project-setup` is jelölő: a beállításkor ellenőrzött indító recept (a `00` írja az `R01`-et, ha
# a repó egy ellenőrzött indító parancsot mutat) — a kora a `cycle-00`-é.
LAST_RUN_RE = re.compile(re.escape(fld("f_last_run")) + r":\s*\**\s*(cycle-\d+(?:\.\d+)?|00-project-setup)",
                         re.IGNORECASE)
SETUP_MARKER = "00-project-setup"
# A ciklusazonosító (`cycle-12`, `cycle-12.1`): a kor a ciklusok egész részéből számol — egy
# beszúrt hibajavító ciklus (`12.1`) a 12-es korú.
CYCLE_NUM_RE = re.compile(r"cycle-0*(\d+)(?:\.\d+)?")

# Backtick-idézett tokenek — csak ezekből keresünk útvonalat (a szabad szöveg
# nem ad megbízható jelet).
BACKTICK_RE = re.compile(r"`([^`\n]+)`")

# Ismert fájl-kiterjesztések, amelyeknél a token akkor is útvonal-jelölt, ha
# nincs benne `/` (pl. gyökérben lévő `docker-compose.e2e.yml`).
PATH_EXT_RE = re.compile(
    r"\.(py|sh|bash|ps1|ts|tsx|js|mjs|cjs|json|ya?ml|toml|ini|env|sql|md|"
    r"spec\.ts|test\.ts|feature|http|avsc|conf|cfg|properties|xml|gradle|"
    r"dockerfile|tf)$",
    re.IGNORECASE,
)
HOSTNAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*(\.[a-z0-9][a-z0-9-]*)+$", re.IGNORECASE)

# ── TC5 titok-minták ─────────────────────────────────────────────────────────
# STRONG: önmagában bizonyíték (FAIL).
STRONG_SECRET_PATTERNS = [
    ("GitHub PAT", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{16,}")),
    ("GitLab PAT", re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}")),
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{12,}")),
    (ui("tc8_pat_private_key"), re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    (ui("tc8_pat_jwt"), re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.")),
    (ui("tc8_pat_oc_login"),
     re.compile(r"\b(oc|kubectl)\s+login\b[^\n]*(--password|-p)\s*[=\s]\S", re.IGNORECASE)),
    (ui("tc8_pat_registry_login"),
     re.compile(r"\b(docker|podman|helm|skopeo)\s+(login|registry\s+login)\b[^\n]*"
                r"(--password(?!-stdin)|-p)\s*[=\s]\S", re.IGNORECASE)),
]

# WEAK: kockázatos platform-szó ÉS credential-szó egy sorban (WARN).
WEAK_PLATFORM_RE = re.compile(
    r"\b(openshift|\boc\b|kubectl|kubeconfig|cluster|klaszter|nexus|artifactory|"
    r"registry|harbor|quay|vpn|vault|aws|azure|gcp|gcloud|iam|"
    r"service[- ]account|jenkins|argo|bitbucket|gitlab|github)\b",
    re.IGNORECASE,
)
WEAK_CRED_RE = re.compile(
    r"\b(password|passwd|jelszó|secret|token|credential|api[- ]?key|apikey|"
    r"private[- ]key|access[- ]key)\b",
    re.IGNORECASE,
)
# Pointer-jelzés: a sor kimondja, hogy nem az érték van itt (TC5 pointer-forma).
POINTER_HINT_RE = re.compile(
    r"\b(pointer|szerezhető|nem itt|nincs itt|külön kezelt|vault-ban|"
    r"vaultban|jelszókezelő|nem kerül be)\b",
    re.IGNORECASE,
)


def split_sections(lines):
    """Sorindex -> szekciószám (0/1/2/3) leképezés. A fejléc előtti rész: None."""
    section_of = [None] * len(lines)
    current = None
    for i, line in enumerate(lines):
        m = SECTION_RE.match(line)
        if m:
            current = int(m.group(1))
        section_of[i] = current
    return section_of


def in_fence(lines):
    """Sorindex -> kódblokkban van-e (a fence-nyitó/záró sor is True)."""
    flags = [False] * len(lines)
    fence = None
    for i, line in enumerate(lines):
        m = re.match(r"^\s{0,3}(`{3,})(.*)$", line)
        if m:
            ticks, rest = m.group(1), m.group(2).strip()
            if fence is None:
                fence = len(ticks)
                flags[i] = True
                continue
            if len(ticks) >= fence and rest == "":
                fence = None
                flags[i] = True
                continue
        flags[i] = fence is not None
    return flags


# ── 1. Útvonal-létezés ───────────────────────────────────────────────────────
def path_candidates(lines):
    """Backtick-tokenekből útvonal-jelöltek kiszedése (sorszámmal)."""
    out = []
    for lineno, line in enumerate(lines, 1):
        for token in BACKTICK_RE.findall(line):
            tok = token.strip()
            if not tok or len(tok) > 200:
                continue
            if any(ch in tok for ch in " \t<>*|$\"'"):
                continue
            if "://" in tok or tok.startswith(("-", "@", "#")):
                continue
            # `/` kezdet + nincs kiterjesztés → HTTP endpoint (pl. `/health/ready`),
            # nem repo-útvonal. A repo-belső hivatkozás mindig relatív.
            if tok.startswith("/") and not PATH_EXT_RE.search(tok):
                continue
            has_slash = "/" in tok.strip("/")
            if not (has_slash or PATH_EXT_RE.search(tok)):
                continue
            first = tok.strip("/").split("/")[0]
            # Registry image-ref (`host/repo:tag`) és hostname-kezdet kizárása.
            if ":" in tok.rsplit("/", 1)[-1]:
                continue
            if has_slash and HOSTNAME_RE.match(first) and "." in first:
                continue
            out.append((lineno, tok.strip()))
    return out


def check_paths(lines, project_root):
    """Létezés-ellenőrzés. FAIL csak akkor, ha a jelölt első szegmense létező
    mappa (tehát repo-belső útvonal, de a cél eltűnt) — egyébként WARN."""
    results = []
    seen = set()
    for lineno, tok in path_candidates(lines):
        if tok in seen:
            continue
        seen.add(tok)
        target = project_root / tok
        if target.exists():
            results.append({"path": tok, "line": lineno, "status": "PASS"})
            continue
        first = tok.strip("/").split("/")[0]
        anchored = "/" in tok.strip("/") and (project_root / first).is_dir()
        results.append({
            "path": tok,
            "line": lineno,
            "status": "FAIL" if anchored else "WARN",
        })
    return results


# ── 2. Lógó hivatkozás ──────────────────────────────────────────────────────
def is_table_data_row(line):
    s = line.strip()
    if not (s.startswith("|") and s.count("|") >= 3):
        return False
    cells = [c.strip() for c in s.strip("|").split("|")]
    if not cells:
        return False
    # Fejléc-elválasztó (|---|---|) és fejléc-sor kiszűrése a hívó dönti el.
    if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
        return False
    return True


def check_dangling_refs(lines, section_of, fenced):
    defined = set()
    for i, line in enumerate(lines):
        if fenced[i] or section_of[i] != 1:
            continue
        m = RECIPE_HEADING_RE.match(line)
        if m:
            defined.add(m.group(1))

    rows = []
    for i, line in enumerate(lines):
        if fenced[i] or section_of[i] not in (2, 3):
            continue
        if not is_table_data_row(line):
            continue
        refs = set(RECIPE_REF_RE.findall(line))
        # Fejléc-sor: nincs benne R-ID és tipikusan szöveges — ezt a
        # "nincs hivatkozás" ág külön kezeli, de a táblázat fejlécét
        # (első sora a szekcióban, ami nem tartalmaz cycle-markert sem)
        # nem tekintjük adat-sornak.
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        looks_like_header = not refs and not LAST_RUN_RE.search(line) and \
            not CYCLE_NUM_RE.search(line) and \
            any(c.lower() in _HEADER_CELLS_BASE for c in cells)
        if looks_like_header:
            continue
        rows.append({
            "line": i + 1,
            "section": section_of[i],
            "refs": sorted(refs),
            "text": line.strip()[:90],
        })

    findings = []
    for row in rows:
        if not row["refs"]:
            findings.append({**row, "status": "FAIL", "reason": ui("tc8_d_no_recipe_ref")})
            continue
        missing = [r for r in row["refs"] if r not in defined]
        if missing:
            findings.append({**row, "status": "FAIL",
                             "reason": ui("tc8_d_undefined_recipe", v1=', '.join(missing))})
        else:
            findings.append({**row, "status": "PASS", "reason": ""})

    unused = sorted(defined - {r for row in rows for r in row["refs"]})
    return {"defined": sorted(defined), "rows": findings, "unused_recipes": unused}


# ── 3. Titok-check ──────────────────────────────────────────────────────────
def check_secrets(lines):
    findings = []
    for lineno, line in enumerate(lines, 1):
        strong_hit = False
        for label, pattern in STRONG_SECRET_PATTERNS:
            if pattern.search(line):
                findings.append({"line": lineno, "status": "FAIL", "label": label,
                                 "text": line.strip()[:120]})
                strong_hit = True
        # Ha a soron már van biztos találat, a heurisztikus WARN csak zaj.
        if strong_hit or POINTER_HINT_RE.search(line):
            continue
        if WEAK_PLATFORM_RE.search(line) and WEAK_CRED_RE.search(line):
            findings.append({"line": lineno, "status": "WARN",
                             "label": ui("tc8_d_platform_cred"),
                             "text": line.strip()[:120]})
    return findings


# ── 4. Utolsó futás marker ──────────────────────────────────────────────────
def check_last_run(lines, section_of, fenced, marker, stale_after):
    """Minden R-recept és 2./3. szekciós adat-sor kap-e `Utolsó futás` markert,
    és melyik avult el. Hiányzó marker: FAIL. Elavult: WARN (kérdés-trigger)."""
    current = None
    if marker:
        m = CYCLE_NUM_RE.search(marker)
        current = int(m.group(1)) if m else None

    items = []
    # Receptek: a heading utáni blokkban keressük a markert a következő
    # `###`/`##` fejlécig.
    recipe_start = None
    recipe_id = None
    for i, line in enumerate(lines + [""]):
        at_end = i == len(lines)
        starts_new = at_end or (not fenced[i] and re.match(r"^#{2,3}\s", line))
        if recipe_start is not None and starts_new:
            block = lines[recipe_start:i]
            found = None
            for bl in block:
                m = LAST_RUN_RE.search(bl)
                if m:
                    found = m.group(1)
                    break
            items.append({"kind": "recept", "id": recipe_id,
                          "line": recipe_start + 1, "marker": found})
            recipe_start, recipe_id = None, None
        if at_end:
            break
        if not fenced[i] and section_of[i] == 1:
            m = RECIPE_HEADING_RE.match(line)
            if m:
                recipe_id, recipe_start = m.group(1), i

    for i, line in enumerate(lines):
        if fenced[i] or section_of[i] not in (2, 3):
            continue
        if not is_table_data_row(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if any(c.lower() in _HEADER_CELLS_BASE for c in cells):
            continue
        m = CYCLE_NUM_RE.search(line)
        items.append({"kind": ui("tc8_d_section_item", v1=section_of[i]),
                      "id": cells[0] if cells else "?",
                      "line": i + 1,
                      "marker": m.group(0) if m else None})

    results = []
    for it in items:
        if it["marker"] is None:
            results.append({**it, "status": "FAIL", "age": None})
            continue
        age = None
        if current is not None:
            m = CYCLE_NUM_RE.search(it["marker"])
            if m:
                age = current - int(m.group(1))
            elif it["marker"].lower() == SETUP_MARKER:
                age = current
        if age is not None and stale_after is not None and age >= stale_after:
            results.append({**it, "status": "WARN", "age": age})
        else:
            results.append({**it, "status": "PASS", "age": age})
    return results


# ── 5. Kötelező riport-sor (TC9 / TR3) ──────────────────────────────────────
# A mezőnév zárójeles utótagja elé `\s*` kell (a mai viselkedés megőrzése).
REPORT_LINE_RE = re.compile(
    r"\*\*" + re.escape(fld("f_required_report")).replace(r"\ \(", r"\s*\(")
    + r":\*\*[ \t]*(.*)$", re.IGNORECASE)
# Parancs-gyanús jelek a riport-sorban (a parancs a conventions.md dolga, TC1).
COMMAND_HINT_RE = re.compile(
    r"\b(npm|npx|yarn|pnpm|pytest|python3?|go|mvn|gradle|allure|playwright|"
    r"podman|docker|make|bash|sh)\b\s+\S", re.IGNORECASE)


def check_report_line(lines, section_of, fenced):
    """A 2. és 3. szekcióban ott van-e a `**Kötelező riport (TR3):**` sor.
    Hiány: FAIL. Parancsnak tűnő tartalom: WARN (duplikáció a conventions.md-vel)."""
    results = []
    for section in (2, 3):
        if not any(s == section for s in section_of):
            continue  # a szekció nem létezik — a szerkezeti figyelmeztetés máshol szól
        found = None
        for i, line in enumerate(lines):
            if fenced[i] or section_of[i] != section:
                continue
            m = REPORT_LINE_RE.search(line)
            if m:
                found = (i + 1, m.group(1).strip())
                break
        if found is None:
            results.append({"section": section, "status": "FAIL", "line": None, "value": None})
            continue
        line_no, value = found
        status = "WARN" if COMMAND_HINT_RE.search(value) else "PASS"
        results.append({"section": section, "status": status, "line": line_no, "value": value})
    return results


# ── 6. Futtatható koordináták (TC11) ────────────────────────────────────────
START_FIELD_RE = re.compile(r"\*\*" + re.escape(fld("f_startup")) + r":?\*\*", re.IGNORECASE)
CALL_FIELD_RE = re.compile(r"\*\*" + re.escape(fld("f_example_call")) + r":?\*\*",
                           re.IGNORECASE)
# Végpont-jel: a recept HTTP/CLI hívást érint → a példa hívás kötelező.
ENDPOINT_HINT_RE = re.compile(r"https?://|\bcurl\b|\bendpoint\b|\bREST\b|\bgRPC\b|\.http\b",
                              re.IGNORECASE)


def recipe_blocks(lines, section_of, fenced):
    """[(R-ID, kezdő sorindex, blokk sorai), ...] az 1. szekcióból."""
    blocks, start, rid = [], None, None
    for i, line in enumerate(lines + [""]):
        at_end = i == len(lines)
        new_heading = at_end or (not fenced[i] and re.match(r"^#{2,3}\s", line))
        if start is not None and new_heading:
            blocks.append((rid, start + 1, lines[start:i]))
            start, rid = None, None
        if at_end:
            break
        if not fenced[i] and section_of[i] == 1:
            m = RECIPE_HEADING_RE.match(line)
            if m:
                rid, start = m.group(1), i
    return blocks


def check_runnable(lines, section_of, fenced):
    """Minden receptnek van-e `Indítás` mezője, és — ha végpontot érint —
    `Példa hívás` blokkja (TC11)."""
    results = []
    for rid, lineno, block in recipe_blocks(lines, section_of, fenced):
        text = "\n".join(block)
        problems = []
        if not START_FIELD_RE.search(text):
            problems.append(ui("tc8_c200", v1=fld('f_startup')))
        if ENDPOINT_HINT_RE.search(text) and not CALL_FIELD_RE.search(text):
            problems.append(ui("tc8_c201", v1=fld('f_example_call')))
        results.append({"id": rid, "line": lineno,
                        "status": "FAIL" if problems else "PASS",
                        "problems": problems})
    return results


# ── 7. Önhordó tételek (TC10) ───────────────────────────────────────────────
# Spec-szekció sorszám a leírás elején: "1.2. ...", "2.3 ..."
SPEC_NUMBERING_RE = re.compile(r"^\d+\.\d+\.?\s")
CYCLE_REF_RE = re.compile(r"\bcycle[- ]?\d+(?:\.\d+)?\b", re.IGNORECASE)


def check_self_contained(lines, section_of, fenced):
    """A 2./3. szekció „Mit ellenőriz" cellája nem hivatkozhat spec-számozásra
    vagy ciklusra (TC10) — az ilyen leírás önmagában értelmezhetetlen."""
    results = []
    for i, line in enumerate(lines):
        if fenced[i] or section_of[i] not in (2, 3):
            continue
        if not is_table_data_row(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        if any(c.lower() in _HEADER_CELLS for c in cells):
            continue
        desc = cells[1]
        problems = []
        if SPEC_NUMBERING_RE.match(desc):
            problems.append(ui("tc8_c202"))
        if CYCLE_REF_RE.search(desc):
            problems.append(ui("tc8_c203", v1=fld('f_last_run'), v2=fld('f_evidence')))
        if problems:
            results.append({"line": i + 1, "section": section_of[i],
                            "id": cells[0], "desc": desc, "problems": problems})
    return results


# ── 8. Lógó előfeltétel (TC11) ──────────────────────────────────────────────
# „…fut”, „…aktív”, „…indítva” típusú előfeltétel R-ID hivatkozás nélkül.
# A szótár NYELVFÜGGETLEN: mindkét nyelv környezeti igéit felismeri.
PRECOND_ENV_RE = re.compile(
    r"\b(fut|futnia|aktív|indítva|elindítva|elérhető|feláll"
    r"|running|runs|active|started|launched|available|up)\b",
    re.IGNORECASE)


def check_dangling_preconditions(lines, section_of, fenced):
    """A 3. szekció `Előfeltétel` cellája környezeti feltételt említ, de nem
    hivatkozik receptre → nem derül ki, HOGYAN teljesítem (TC11)."""
    results = []
    for i, line in enumerate(lines):
        if fenced[i] or section_of[i] != 3:
            continue
        if not is_table_data_row(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        if any(c.lower() in _HEADER_CELLS for c in cells):
            continue
        precond = cells[3]
        if not precond or precond in ("-", "–", "—"):
            continue
        if PRECOND_ENV_RE.search(precond) and not RECIPE_REF_RE.search(precond):
            results.append({"line": i + 1, "id": cells[0], "text": precond})
    return results


# ── 9. Tétel-részletezés (TC10/b) ───────────────────────────────────────────
ITEM_HEADING_RE = re.compile(r"^###\s*([LI]\d+)\b")
ITEM_ID_RE = re.compile(r"^[LI]\d+$")
def _field_pattern(key):
    label = fld(key)
    return (label, re.compile(r"\*\*" + re.escape(label) + r":?\*\*", re.IGNORECASE))


DETAIL_FIELDS = (_field_pattern("f_goal"), _field_pattern("f_steps"),
                 _field_pattern("f_expected_result"))


def check_item_details(lines, section_of, fenced):
    """Minden 2./3. szekciós táblázat-tételhez tartozik-e `### <ID>` részletező
    blokk, és megvannak-e benne a kötelező mezők (TC10/b)."""
    # Táblázat-tételek összegyűjtése
    row_ids = []
    for i, line in enumerate(lines):
        if fenced[i] or section_of[i] not in (2, 3):
            continue
        if not is_table_data_row(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or not ITEM_ID_RE.match(cells[0]):
            continue
        row_ids.append((cells[0], section_of[i], i + 1))

    # Részletező blokkok összegyűjtése
    blocks = {}
    current, start = None, None
    for i, line in enumerate(lines + [""]):
        at_end = i == len(lines)
        new_heading = at_end or (not fenced[i] and re.match(r"^#{2,3}\s", line))
        if current is not None and new_heading:
            blocks[current] = (start + 1, "\n".join(lines[start:i]))
            current, start = None, None
        if at_end:
            break
        if not fenced[i]:
            m = ITEM_HEADING_RE.match(line)
            if m:
                current, start = m.group(1), i

    results = []
    for item_id, section, lineno in row_ids:
        if item_id not in blocks:
            results.append({"id": item_id, "section": section, "line": lineno,
                            "status": "FAIL",
                            "reason": ui("tc8_no_detail_block", id=item_id)})
            continue
        bl_line, text = blocks[item_id]
        missing = [name for name, rx in DETAIL_FIELDS if not rx.search(text)]
        if missing:
            results.append({"id": item_id, "section": section, "line": bl_line,
                            "status": "FAIL",
                            "reason": ui("tc8_detail_missing", v=", ".join(missing))})
        else:
            results.append({"id": item_id, "section": section, "line": bl_line,
                            "status": "PASS", "reason": ""})
    orphans = [b for b in blocks if b not in {r[0] for r in row_ids}]
    return results, orphans


# ── 10. Koordináta-blokk (TC13) ─────────────────────────────────────────────
# Placeholder-jel: kitöltetlen sablonsor (`<komponens>`, `<user>`, `PORT`).
PLACEHOLDER_RE = re.compile(r"<[^>]+>|\bPORT\b|\bVÁLTOZÓ\b|\bPARAMÉTER\b")


def check_coordinates(lines, section_of, fenced):
    """A `## 0. Koordináták` blokk létezik-e, a fájl ELEJÉN áll-e, és van-e
    benne legalább egy KITÖLTÖTT (nem placeholder) adatsor (TC13)."""
    zero_idx = None
    first_numbered = None
    for i, line in enumerate(lines):
        if fenced[i]:
            continue
        m = SECTION_RE.match(line)
        if not m:
            continue
        num = int(m.group(1))
        if num == 0 and zero_idx is None:
            zero_idx = i
        if num >= 1 and first_numbered is None:
            first_numbered = i
    if zero_idx is None:
        return {"status": "FAIL", "reason": ui("tc8_d_no_coords")}
    if first_numbered is not None and zero_idx > first_numbered:
        return {"status": "FAIL",
                "reason": ui("tc8_d_coords_late", v1=zero_idx + 1, v2=first_numbered + 1)}
    filled, placeholders = 0, 0
    for i, line in enumerate(lines):
        if fenced[i] or section_of[i] != 0:
            continue
        if not is_table_data_row(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if any(c.lower() in ("környezet", "komponens", "url / port", "health endpoint",
                             "név / azonosító", "titok", "scope / szerep", "név",
                             "érték / pointer", "hol használjuk") for c in cells):
            continue
        if PLACEHOLDER_RE.search(line):
            placeholders += 1
        else:
            filled += 1
    if filled == 0:
        return {"status": "FAIL",
                "reason": ui("tc8_d_coords_empty", placeholders=placeholders)}
    return {"status": "PASS", "filled": filled, "placeholders": placeholders}


# ── A hibás sor írója (a sort behozó commit és fázis) ───────────────────────
PHASE_TAG_RE = re.compile(r"cycle-\d+(?:\.\d+)?:\s*(\S+)")


def _git_introducing_commit(tc_path, needle):
    """A `needle` szöveget a fájlba behozó LEGRÉGEBBI commit (`%h %s`), vagy
    None. A `git log -S` azokat a commitokat adja, amelyek a szöveg
    előfordulás-számát változtatták; a `--reverse` után az első a behozó."""
    try:
        res = subprocess.run(
            ["git", "-C", str(tc_path.parent), "log", "--reverse", "-S", needle,
             "--format=%h %s", "--", tc_path.name],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode != 0:
        return None
    for line in res.stdout.splitlines():
        if line.strip():
            return line.strip()
    return None


class RowOrigin:
    """A 2./3. szekció hibás sorainak író-megnevezése, soronként egyszer
    lekérdezve (egy sor több checken is elbukhat)."""

    def __init__(self, tc_path, lines, section_of, fenced):
        self.tc_path = tc_path.resolve()
        self.lines = lines
        self.section_of = section_of
        self.fenced = fenced
        self.cache = {}
        self.shown = set()

    def _lookup(self, idx):
        if idx in self.cache:
            return self.cache[idx]
        line = self.lines[idx].strip()
        cells = [c.strip() for c in line.strip("|").split("|")]
        # A leírás-cella stabilabb, mint a teljes sor (a `08` marker-bumpja a
        # sort átírja, a leírást nem); ha rövid, a teljes sor a jel.
        needles = []
        if len(cells) >= 2 and len(cells[1]) >= 10:
            needles.append(cells[1])
        needles.append(line)
        found = None
        for needle in needles:
            found = _git_introducing_commit(self.tc_path, needle)
            if found:
                break
        self.cache[idx] = found
        return found

    def report(self, line_no):
        """A sor (1-alapú) író-megnevezése, behúzott alpontokként kiírva —
        csak táblázat-adatsorra a 2./3. szekcióban."""
        idx = line_no - 1
        if not (0 <= idx < len(self.lines)) or self.fenced[idx] \
                or self.section_of[idx] not in (2, 3) or not is_table_data_row(self.lines[idx]):
            return
        commit = self._lookup(idx)
        if commit is None:
            print(ui("tc8_writer_unknown"))
        else:
            m = PHASE_TAG_RE.search(commit)
            phase = m.group(1) if m else None
            if phase is None:
                who = ui("tc8_c204")
            elif phase.startswith("08"):
                who = ui("tc8_c205", phase=phase)
            else:
                who = (ui("tc8_c206", phase=phase))
            print(ui("tc8_writer", commit=commit, who=who))
        if idx in self.shown:
            return
        self.shown.add(idx)
        print(ui("tc8_ways_out", v1=sec('not_promoted')))


def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250 / cp1252)
    nem tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (—, →, ő, ű),
    és a `print()` ilyenkor `UnicodeEncodeError`-t dob. Ez azért veszélyes, mert a
    kivétel AZUTÁN keletkezne, hogy a szkript a fájlműveletet már elvégezte: a hívó
    ágens hibás kilépő kódot látna egy sikeres művelet után. Ezért a kimenetet
    UTF-8-ra kapcsoljuk, hibatűrő módban (Python 3.7+; régebbin csendben kimarad)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=doc(__doc__, "tc8_doc"),
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("test_conventions", nargs="?", default="specs/test-conventions.md",
                        help=ui("tc8_h170"))
    parser.add_argument("--project-root", default=".", metavar=ui("tc8_h171"),
                        help=ui("tc8_h172"))
    parser.add_argument("--marker", default=None, metavar="cycle-NN",
                        help=ui("tc8_h173"))
    parser.add_argument("--stale-after", type=int, default=3, metavar="N",
                        help=ui("tc8_h174"))
    args = parser.parse_args()

    tc_path = Path(args.test_conventions)
    project_root = Path(args.project_root)
    if not project_root.is_dir():
        print(ui("tc8_no_root", project_root=project_root), file=sys.stderr)
        return 2

    print(ui("tc8_title"))

    if not tc_path.exists():
        print(ui("tc8_no_file", tc_path=tc_path))
        print(ui("tc8_overall_skipped"))
        return 0

    text = tc_path.read_text(encoding="utf-8")
    from doc_parsers import _TC_NOT_YET_RE
    if _TC_NOT_YET_RE.search(text):
        # a `00` nyilatkozata („még nincs megadva”): a döntés nyoma, nem regiszter — mint a hiányzó fájl
        print(ui("tc8_not_yet", tc_path=tc_path))
        print(ui("tc8_overall_skipped"))
        return 0
    lines = text.splitlines()
    section_of = split_sections(lines)
    fenced = in_fence(lines)
    origin = RowOrigin(tc_path, lines, section_of, fenced)

    if not any(s == 1 for s in section_of):
        print(ui("tc8_no_sections"))

    overall_pass = True
    warn_count = 0

    # 1.
    print(ui("tc8_s1"))
    path_results = check_paths(lines, project_root)
    if not path_results:
        print(ui("tc8_no_paths"))
    for r in path_results:
        if r["status"] == "PASS":
            continue
        if r["status"] == "FAIL":
            overall_pass = False
            print(ui("tc8_stale_item", v1=r['path'], v2=r['line']))
        else:
            warn_count += 1
            print(ui("tc8_unresolved_path", v1=r['path'], v2=r['line']))
    ok_paths = sum(1 for r in path_results if r["status"] == "PASS")
    print(ui("tc8_paths", ok_paths=ok_paths, v1=len(path_results)))

    # 2.
    print(ui("tc8_s2"))
    ref = check_dangling_refs(lines, section_of, fenced)
    print(ui("tc8_recipes", v1=', '.join(ref['defined']) or ui("tc8_w_none")))
    bad_rows = [r for r in ref["rows"] if r["status"] == "FAIL"]
    for r in bad_rows:
        overall_pass = False
        print(ui("tc8_fail_row", v1=r['section'], v2=r['line'], v3=r['reason'], v4=r['text']))
        origin.report(r["line"])
    if not bad_rows:
        print(ui("tc8_refs_ok", v1=len(ref['rows'])))
    if ref["unused_recipes"]:
        warn_count += 1
        print(ui("tc8_unused_recipe", v1=', '.join(ref['unused_recipes'])))
    print()

    # 3.
    print(ui("tc8_s3"))
    secret_findings = check_secrets(lines)
    if not secret_findings:
        print(ui("tc8_no_secret"))
    for f in secret_findings:
        if f["status"] == "FAIL":
            overall_pass = False
            print(ui("tc8_fail_line", v1=f['line'], v2=f['label'], v3=f['text']))
        else:
            warn_count += 1
            print(ui("tc8_warn_secret", v1=f['line'], v2=f['label'], v3=f['text']))
    print()

    # 4.
    print(ui("tc8_s4"))
    if args.marker is None:
        print(ui("tc8_no_marker_flag"))
    lr = check_last_run(lines, section_of, fenced, args.marker, args.stale_after)
    if not lr:
        print(ui("tc8_no_items"))
    for r in lr:
        if r["status"] == "FAIL":
            overall_pass = False
            print(ui("tc8_no_last_run", v1=r['kind'], v2=r['id'], v3=r['line']))
            origin.report(r["line"])
        elif r["status"] == "WARN":
            warn_count += 1
            print(ui("tc8_last_run_old", v1=r['kind'], v2=r['id'], v3=r['line'], v4=r['marker'], v5=r['age']))
    ok_markers = sum(1 for r in lr if r["status"] == "PASS")
    print(f"- Friss marker: {ok_markers}/{len(lr)}\n")

    # 5.
    print(ui("tc8_s5"))
    for r in check_report_line(lines, section_of, fenced):
        if r["status"] == "FAIL":
            overall_pass = False
            print(ui("tc8_no_report_row", v1=r['section']))
        elif r["status"] == "WARN":
            warn_count += 1
            print(ui("tc8_report_row_command", v1=r['section'], v2=r['line']))
        else:
            print(ui("tc8_report_row_ok", v1=r['section'], v2=r['line'], v3=r['value']))
    print()

    # 6.
    print(ui("tc8_s6"))
    run_results = check_runnable(lines, section_of, fenced)
    if not run_results:
        print(ui("tc8_no_recipe"))
    for r in run_results:
        if r["status"] == "FAIL":
            overall_pass = False
            for prob in r["problems"]:
                print(ui("tc8_fail_prob", v1=r['id'], v2=r['line'], prob=prob))
    ok_recipes = sum(1 for r in run_results if r["status"] == "PASS")
    if run_results:
        print(ui("tc8_runnable", ok_recipes=ok_recipes, v1=len(run_results)))
    dangling = check_dangling_preconditions(lines, section_of, fenced)
    for d in dangling:
        overall_pass = False
        print(ui("tc8_precondition", v1=d['id'], v2=d['line'], v3=d['text']))
        origin.report(d["line"])
    if not dangling:
        print(ui("tc8_preconditions_ok"))
    print()

    # 7.
    print(ui("tc8_s7"))
    sc = check_self_contained(lines, section_of, fenced)
    if not sc:
        print(ui("tc8_self_contained_ok"))
    for r in sc:
        overall_pass = False
        print(ui("tc8_not_self_contained", v1=r['section'], v2=r['id'], v3=r['line'], v4=r['desc'], v5='; '.join(r['problems'])))
        origin.report(r["line"])
    print()

    print(ui("tc8_s8"))
    details, orphans = check_item_details(lines, section_of, fenced)
    if not details:
        print(ui("tc8_no_items_23"))
    for r in details:
        if r["status"] == "FAIL":
            overall_pass = False
            print(ui("tc8_no_detail", v1=r['section'], v2=r['id'], v3=r['line'], v4=r['reason'], v5=fld('f_goal'), v6=fld('f_prerequisite'), v7=fld('f_steps'), v8=fld('f_expected_result')))
            origin.report(r["line"])
    ok_details = sum(1 for r in details if r["status"] == "PASS")
    if details:
        print(ui("tc8_detailed", ok_details=ok_details, v1=len(details)))
    for o in sorted(orphans):
        warn_count += 1
        print(ui("tc8_orphan_detail", o=o))
    print()

    print(ui("tc8_s9"))
    coord = check_coordinates(lines, section_of, fenced)
    if coord["status"] == "FAIL":
        overall_pass = False
        print(ui("tc8_no_coords", v1=coord['reason']))
    else:
        extra = ui("tc8_c199", v1=coord['placeholders']) if coord["placeholders"] else ""
        print(ui("tc8_coords_ok", v1=coord['filled'], extra=extra))
    print()

    print(ui("tc8_overall", v1='PASS' if overall_pass else 'FAIL', warn_count=warn_count))
    return 0 if overall_pass else 1


if __name__ == "__main__":
    sys.exit(main())
