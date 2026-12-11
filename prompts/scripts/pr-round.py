#!/usr/bin/env python3
"""A PR körének determinisztikus segédje — a `ci-run-review-merge.sh` hívja,
LLM nélkül.

Miért kell: a PR körében a validálás ugyanaz a skill, mint a fejlesztő gépén
(az `as-validate`, quick-flow ciklusban az `as-validate-quick-flow`, a
`test-report/pr-validate/` mappába). Ami a skillen KÍVÜL történik — a kihagyás
döntése, a kör kimenetének besorolása a kilépő kódhoz, a PR-komment, a CI által
észlelt két megállás (merge-ütközés, a generált dokumentáció kapuja) hibaleírása
—, az mind gépiesen eldönthető, és a projekt nyelvén kell kiírni. A bash script
ezeket ide delegálja, hogy a szövegek a `lang-keys.json` `ui` kulcsaiból jöjjenek,
és a döntések egy helyen, próbálhatóan éljenek.

Alparancsok:

  skip <ciklus> --base <ref> [--write]
      A PR-kör kihagyásának feltétele. A helyi validálás (`test-report/validate/`)
      utolsó lezárt köre zöld TELJES kör, a `results.json`-ja tiszta munkafán
      készült (`dirty: false`), és a commitja
        (a) már tartalmazza a fő branch mostani csúcsát
            (`git merge-base --is-ancestor <ref> <commit>`), és
        (b) azóta nincs kódváltozás (`git diff <commit> HEAD`; a `specs/`, a
            `docs-generated/` és a keret fájljai — `framework_files.py`: a telepített
            keretfájlok, a `conventions.md`, a `.alespec-*/` mappák a `.alespec-hooks/` és a
            `.alespec-plugins/` nélkül — nem számítanak).
      Ha a kör `results.json`-ja hordoz kód-ujjlenyomatot (`code_fingerprint`, a
      `run-tests.py` írja), a tiszta munkafa és a (b) helyett az dönt: a `HEAD` kódja
      egyezik-e a köréével — így a javító hurok commitolatlan javításain futott
      (`dirty: true`) zöld kör is érvényes, ha a commitolt kód ugyanaz. Ha a kör ideiglenes
      fája (`code_tree`) ebben a tárolóban megvan, a két oldal a fákból számolódik
      (`framework_files.tree_entries`): a kör commitjában és a `HEAD`-ben sem lévő, ma
      ignorált út kimarad — egy tesztfutás nem követett termékére egy `.gitignore`-sor elég.
      Ha az eltérés csak ilyen, a kör idején nem követett és azóta sem commitolt fájl, az ok
      ezt mondja (commit vagy `.gitignore`), nem az újravalidálást. A fa nélkül a tárolt
      ujjlenyomat dönt; a régi képlettel (`fingerprint_version` nélkül) készült kör eltérése
      ezt nevezi meg.
      exit 0 = kihagyható (`--write` mellett megírja a
      `test-report/pr-validate/skipped.md`-t a bizonyítékkal) · 1 = futnia kell
      (az ok a kimenetben) · 2 = használati hiba.

  fresh <ciklus> [--conventions conventions.md]
      A PR nélküli ciklusvég (`as-merge-deploy-test`) fő ág-ellenőrzése: a ciklus ága
      a mai fő ágon validált-e. A fő ág neve a `conventions.md` `Fő branch` mezőjéből;
      ha van `origin`, a script maga futtatja a `git fetch origin <fő ág>`-at, és a
      helyi meg az `origin/<fő ág>` csúcsa is számít (remote nélkül csak a helyi).
      A `skip` (a)–(b) feltételei, a zöld teljes kör és a tiszta munkafa közös; a
      próba-telepítés feltétele a `skip` saját része, itt nem kell. A kódváltozás a
      teljes flow-ban a ciklus utolsó `cycle-NN: 08-doc-sync` commitjától számít — a
      kör commitja és a `08` commit között csak a `08` fájljai (a ciklus mappája,
      `docs-generated/`, `README*`, `specs/test-conventions.md`) változhatnak —,
      quick-flow ciklusban (nincs `plan.md`) a kör commitjától. Ujjlenyomatos körnél (lásd
      `skip`) a tiszta munkafa és a kódváltozás helyett a `HEAD` ujjlenyomata dönt; a kör
      commitja és a `08` commit között a `08` fájljain és a keret fájljain kívül csak a
      kód változhat, és azt az ujjlenyomat egyezése igazolja. Ha az eltérés csak a kör idején
      nem követett, azóta sem commitolt fájl (`kind: untracked`), a teendő a commit vagy a
      `.gitignore`-sor, utána újra a ciklusvég — újravalidálás nélkül.
      exit 0 = tovább (a fő ág nem mozdult, vagy a behozása után zöld validálás
      futott) · 1 = STOP: a fő ág csúcsa nincs behozva (a kimenet a szinkron, a
      validálás és — teljes flow-ban — a doc-sync parancsát adja), vagy be van hozva,
      de utána nincs zöld teljes kör / azóta kód változott (a validálás parancsa) ·
      2 = a fetch hibája vagy használati hiba. Modulként: `fresh_decision()`.

  verdict <ciklus> [--folder pr-validate] [--no-fix]
      A validálás kimenetének besorolása a bukás-számlálóból
      (`<mappa>/failure-counter.json`) és a legújabb hibaleírásból:
        VERDICT: PASS          → az utolsó futás zöld teljes kör (exit 0)
        VERDICT: EXHAUSTED     → elfogyott a három javítási kísérlet (exit 1)
        VERDICT: NO-FIX        → a hívó nem engedett javítást (`--no-fix`,
                                 forkos PR), és a kör bukott (exit 1)
        VERDICT: NOT-FIXABLE   → a hurok javítás nélkül állt meg, nem javítható
                                 esetben, vagy drift-javaslattal (a hibaleírás
                                 javasolt fázisa `drift-NN` — akkor is, ha a
                                 három kísérlet elfogyott) (exit 2)
        VERDICT: INCOMPLETE    → a validálás nem zárult le (nincs futás, vagy
                                 az utolsó futás nem zöld teljes kör és nem
                                 megállás) — emberi döntés kell (exit 2)
      További sorok: `fixes: N`, `reason: …`, `description: <út>`.

  comment <ciklus> --since <sha> --out <fájl> [--folder pr-validate] [--fork]
      A PR-komment szövege (markdown, a projekt nyelvén): az eredmény, a javítási
      kísérletek száma és a javított tételek, a `--since` óta módosított
      tesztfájlok, a bizonyíték mappái; megálláskor a hibaleírás „hogyan
      folytasd" része szó szerint. A `skipped.md` mellett a kihagyás ténye. A
      `--no-rounds` mellett (a validálás el sem indult) a körök sorai kimaradnak.
      Kiírja: `fixes: N` (a hívó ebből dönt az értesítésről).

  describe <ciklus> --kind ds22|merge-conflict|write-scope --details-file <fájl>
           [--folder pr-validate] [--base <ág>]
      A CI által észlelt megállás hibaleírása (`failed-validation-NN.md`) a
      sablon szerkezetével: a sorszámot a `failed-validation.py` szabálya adja,
      a szöveg a `ui` kulcsokból jön, a részletek (a kapu kimenete, az ütköző
      fájlok, a hatókörön kívüli útvonalak) a `--details-file`-ból. Kiírja:
      `path: <út>`.

  open-ds22 <ciklus> [--folder pr-validate]
      exit 0, ha a mappában áll nem lezárt, a generált dokumentáció kapujából
      született hibaleírás (akkor a kapu javítás nélkül is lefut, hogy
      lezárhassa) · 1 = nincs.

Kilépő kódok: lásd alparancsonként; 2 = használati hiba mindenhol.
"""
import argparse
import importlib.util
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import commands, fld, load_keys, st, ui  # noqa: E402
import round_report as rr  # noqa: E402
import framework_files as ff  # noqa: E402

FV_RE = re.compile(r"^failed-validation-(\d+)\.md$")
TEST_PATH_RE = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|(^|/)test_[^/]*$|"
                          r"[._-](test|spec)s?\.[A-Za-z0-9]+$|Tests?\.[A-Za-z0-9]+$")


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def git(*args, check=False):
    out = subprocess.run(["git", *args], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if check and out.returncode != 0:
        return None
    return out


# ── a kör adatai ─────────────────────────────────────────────────────────────
def last_closed_round(cycle, folder):
    path = rr.report_path(cycle, folder)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    closed = rr.closed_rounds(text)
    return closed[-1] if closed else None


def counter(cycle, folder):
    path = rr.counter_path(cycle, folder)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return [], {}
    return data.get("runs", []), data.get("limits", {})


def current_window(runs):
    """Az utolsó futás validálása: az előző zöld teljes kör / megállás / beépített drift
    utáni futások (a drift után a javítási kísérletek számlálója újraindul)."""
    start = 0
    for idx, run in enumerate(runs[:-1]):
        res = str(run.get("result", "")).upper()
        if res in ("STOP", "DRIFT") or (res == "PASS" and run.get("round_type") != "quick"):
            start = idx + 1
    return runs[start:]


def descriptions(cycle, folder):
    base = Path(cycle) / "test-report" / folder
    out = []
    if base.is_dir():
        for p in base.iterdir():
            m = FV_RE.match(p.name)
            if m and p.is_file():
                out.append((int(m.group(1)), p))
    return sorted(out)


def field_value(text, label):
    m = re.search(r"^\*\*" + re.escape(label) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def section(text, title):
    m = re.search(r"^## " + re.escape(title) + r"\s*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return m.group(1).strip() if m else ""


def is_closed(text):
    status = field_value(text, fld("f_status")) or ""
    return status.lower().startswith(st("fv_closed").lower())


# ── skip ─────────────────────────────────────────────────────────────────────
def _deploy_affected(cycle):
    """A ciklus érinti-e a telepítést (a `run-tests.py` közös döntése) → az ok szövege, vagy ''."""
    import importlib.util
    path = Path(__file__).resolve().parent / "run-tests.py"
    try:
        spec = importlib.util.spec_from_file_location("_rt_skip", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yes, why = mod.cycle_deploy_affected(cycle, "conventions.md")
    except Exception:          # noqa: BLE001 — a döntés hiánya nem akasztja meg a kihagyást
        return ""
    return why if yes else ""


def support_round_product(cycle):
    """A segédkód-kör újramérése (a fogadó oldal): (van-e most termék-változás, az ok) a `run-tests.py`
    `cycle_product_change`-éből; a döntés hibája termék-változás (a biztonságos irány)."""
    try:
        path = Path(__file__).resolve().parent / "run-tests.py"
        spec = importlib.util.spec_from_file_location("_rt_product", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        res = mod.cycle_product_change(Path(cycle), "conventions.md")
    except Exception as exc:   # noqa: BLE001 — a mérés hibája nem ad zöldet
        return True, str(exc)
    if res["errors"]:
        return True, res["errors"][0]
    return res["product_change"], res["reason"]


def _green_round(cycle, folder="validate"):
    """A `<folder>/` (alap: `validate/`) utolsó lezárt köre zöld teljes kör — vagy zöld segédkód-kör, ha a
    ciklusban most sincs termék-változás —, a `results.json`-ja olvasható és commitot nevez meg →
    (kör, adat, commit, None), különben (…, az ok szövege)."""
    last = last_closed_round(cycle, folder)
    if last is None:
        return None, None, None, ui("prr_run_no_round")
    import training_banner
    accepted = training_banner.training_accepted(cycle, folder)
    if (last["type"] not in ("full", "support") or "pass" not in last["result"]) and not accepted:
        return last, None, None, ui("prr_run_not_green", v1=last['num'])
    if last["type"] == "support":
        product, why = support_round_product(cycle)
        if product:
            return last, None, None, ui("prr_run_support_product", v1=last['num'], why=why)
    results = rr.round_dir(cycle, last["num"], folder) / "results.json"
    try:
        data = json.loads(results.read_text(encoding="utf-8"))
    except Exception:
        return last, None, None, ui("prr_run_results_unreadable", v1=results.as_posix())
    commit = str(data.get("commit") or "").strip()
    if not commit:
        return last, data, None, ui("prr_run_no_commit")
    return last, data, commit, None


def _round_fingerprint(data):
    """A kör kód-ujjlenyomata (`run-tests.py` `code_fingerprint`), vagy None (régi `results.json`)."""
    fp = data.get("code_fingerprint")
    return fp if isinstance(fp, str) and fp else None


def short_files(files, limit=8):
    return ", ".join(files[:limit]) + (" …" if len(files) > limit else "")


def compare_round(data, commit, target="HEAD", root="."):
    """A kör validált kódja és a `target` (a `HEAD`, a `phase-commit.py`-nál a stage-elt fa) kódja.
    → {"state": "same" | "untracked" | "changed" | "old_formula" | "error",
       "untracked": [...], "changed": [...] | None}

    Ha a kör fája (`code_tree`) ebben a tárolóban megvan, a két oldal a fákból számolódik
    (`framework_files.tree_entries`, az alap-fák: a kör commitja és a `target`): a kör
    commitjában és a `target`-ben sem lévő, a mai ignore-szabályok szerint ignorált út kimarad.
    Az eltérő fájlok két osztálya: `untracked` — a kör fájában benne van, a kör commitjában és a
    `target`-ben nincs (a kör idején nem követett fájl, amelyet a commit nem vitt); `changed` — a
    többi (a zöld kör óta változott, vagy azóta került be). Csak `untracked` → `state: untracked`.
    A fa nélkül (a kör egy másik gépen készült) a tárolt ujjlenyomat dönt; eltérésnél a régi
    képlettel készült kör (`fingerprint_version` nélkül) `old_formula`, a fájlok nem nevezhetők meg."""
    revs = tuple(dict.fromkeys(("HEAD", commit, target)))
    tree = data.get("code_tree")
    if ff.has_tree(tree, root):
        files = ff.tree_diff(tree, target, root, revs, bases=(commit, target))
        in_round, in_commit, in_target = (ff.tree_paths(t, root) for t in (tree, commit, target))
        if files is None or in_round is None or in_commit is None or in_target is None:
            return {"state": "error", "untracked": [], "changed": []}
        if not files:
            return {"state": "same", "untracked": [], "changed": []}
        loose = [p for p in files if p in in_round and p not in in_commit and p not in in_target]
        changed = [p for p in files if p not in loose]
        return {"state": "changed" if changed else "untracked", "untracked": loose, "changed": changed}
    fp = ff.rev_fingerprint(target, root, revs=revs)
    if fp is None:
        return {"state": "error", "untracked": [], "changed": []}
    if fp == _round_fingerprint(data):
        return {"state": "same", "untracked": [], "changed": []}
    if data.get("fingerprint_version") != ff.FINGERPRINT_VERSION:
        return {"state": "old_formula", "untracked": [], "changed": None}
    return {"state": "changed", "untracked": [], "changed": None}


def changed_text(cmp):
    """A `changed` eltérés fájljai osztályonként (a vegyes eltérésnél a nem követettek is)."""
    if cmp["changed"] is None:
        return ui("prr_w_files_unknown")
    text = short_files(cmp["changed"])
    if cmp["untracked"]:
        text += "; " + ui("prr_w_untracked_class", files=short_files(cmp["untracked"]))
    return text


def fingerprint_now_line(root="."):
    """Egy sor arról, hogy a mostani telepítés a munkafán számol-e ujjlenyomatot — az ujjlenyomat
    nélküli kör megállása alá: a következő validálás után a ciklusvég átmegy-e."""
    try:
        fp = ff.worktree_fingerprint(root, revs=("HEAD",))[0]
    except Exception:          # noqa: BLE001 — a számítás hibája a „nem számol” ág
        fp = None
    return ui("prr_fp_now_ok") if fp else ui("prr_fp_now_missing")


def green_round_without_fingerprint(cycle):
    """A `validate/` utolsó lezárt köre zöld teljes kör, és a `results.json`-jában nincs
    `code_fingerprint` → a kör száma, különben None (a `07` belépőjének figyelmeztetéséhez)."""
    last, data, _commit, _why = _green_round(Path(cycle))
    if data is None or last["type"] not in ("full", "support") or "pass" not in last["result"]:
        return None
    return None if _round_fingerprint(data) else last["num"]


def _round_clean(data, commit):
    """A kör tiszta munkafán futott (ujjlenyomatos körnél ez nem feltétel — az ujjlenyomat dönt),
    és a commitja megvan ebben a repóban → None, különben az ok. Az ujjlenyomat nélküli,
    `dirty: true` kör oka ezt nevezi meg (egy régebbi keret-verzióval készült kör), nem csak a
    `dirty`-t: a teendő az egyszeri újravalidálás."""
    if data.get("dirty") and not _round_fingerprint(data):
        return ui("prr_run_no_fp_dirty", v1=commit[:12])
    if git("cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:
        return ui("prr_run_commit_missing", v1=commit[:12])
    return None


def _code_diff(since, until="HEAD"):
    """Kódváltozás `since` és `until` között: a `specs/`, a `docs-generated/` és a keret fájljai
    (`framework_files`: a két oldal és a munkafa nyilvántartásaiból) nem számítanak — egy
    újratelepítés vagy egy `conventions.md`-sor nem a ciklus kódja.
    → (0 = nincs · 1 = van · 2 = a git hibája, a változott fájlok listája vagy a hiba szövege)"""
    r = git("diff", "--name-only", "--no-renames", "-z", since, until)
    if r is None or r.returncode != 0:
        return 2, ((r.stderr if r is not None else "") or "").strip()
    frame = ff.FrameworkFiles(".", revs=(since, until))
    changed = [p for p in r.stdout.split("\0") if p and not p.startswith(("specs/", "docs-generated/"))
               and not ff.GITIGNORE_RE.search(p) and not frame.excluded(p)]
    return (1 if changed else 0), changed


def cmd_skip(args):
    cycle = Path(args.cycle)
    last, data, commit, why = _green_round(cycle)
    if why:
        print(why)
        return 1
    # Telepítést érintő ciklusnál a kihagyás csak akkor érvényes, ha a helyi zöld teljes
    # kör próba-telepítése VALÓBAN lefutott — a `package-smoke`-kal helyettesített (vagy
    # kimondottan kimaradt) próba-telepítés nem fedi, amit a PR körének kell igazolnia.
    affected = _deploy_affected(cycle)
    if affected:
        sandbox = [e for e in data.get("results", []) if (e.get("kategoria") or "").lower() == "sandbox"]
        if not sandbox or sandbox[-1].get("status") != "PASS":
            how = (f"`{sandbox[-1].get('status')}` — {sandbox[-1].get('kimaradas') or ''}".rstrip(" —")
                   if sandbox else ui("prr_w_not_run"))
            print(ui("prr_run_sandbox", affected=affected, v1=last['num'], how=how))
            return 1
    why = _round_clean(data, commit)
    if why:
        print(why)
        if data.get("dirty") and not _round_fingerprint(data):
            print(fingerprint_now_line())
        return 1
    base_sha = git("rev-parse", args.base, check=True)
    if base_sha is None:
        print(ui("prr_base_unresolved", base=args.base), file=sys.stderr)
        return 2
    base_sha = base_sha.stdout.strip()
    if git("merge-base", "--is-ancestor", base_sha, commit).returncode != 0:
        print(ui("prr_run_no_base_tip", v1=commit[:12], base=args.base, v2=base_sha[:12]))
        return 1
    if _round_fingerprint(data):
        cmp = compare_round(data, commit)
        if cmp["state"] == "error":
            print(ui("prr_diff_failed", v1="git ls-tree HEAD"), file=sys.stderr)
            return 2
        if cmp["state"] == "untracked":
            print(ui("prr_run_untracked_left", v1=commit[:12], files=short_files(cmp["untracked"])))
            return 1
        if cmp["state"] == "old_formula":
            print(ui("prr_run_old_formula", v1=commit[:12]))
            return 1
        if cmp["state"] == "changed":
            print(ui("prr_run_fingerprint_changed", v1=commit[:12], files=changed_text(cmp)))
            return 1
    else:
        code, detail = _code_diff(commit)
        if code == 1:
            print(ui("prr_run_no_fp_code_changed", v1=commit[:12]))
            print(fingerprint_now_line())
            return 1
        if code != 0:
            print(ui("prr_diff_failed", v1=detail), file=sys.stderr)
            return 2
    print(ui("prr_skip", v1=last['num'], v2=commit[:12], base=args.base, v3=base_sha[:12]))
    if args.write:
        out = cycle / "test-report" / "pr-validate" / "skipped.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        rel_round = f"../validate/round-{last['num']:02d}/"
        lines = [
            f"# {ui('pr_skip_title', cycle=cycle.name)}", "",
            ui("pr_skip_text"), "",
            f"- **{ui('pr_skip_round')}:** `{rel_round}` — "
            f"[`validation-report.md`](../validate/validation-report.md)",
            f"- **{ui('pr_skip_commit')}:** `{commit}`",
            f"- **{ui('pr_skip_base')}:** `{args.base}` = `{base_sha}`",
            f"- **{ui('pr_skip_diff')}:** {ui('pr_skip_diff_none')}",
            f"- **{ui('pr_skip_time')}:** {now()}", "",
        ]
        out.write_text("\n".join(lines), encoding="utf-8")
        print(f"path: {out.as_posix()}")
    return 0


# ── fresh ────────────────────────────────────────────────────────────────────
def _conv_field(conventions, key):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def main_branch(conventions):
    """A fő ág neve a `conventions.md` `Fő branch` mezőjéből (mint a `phase-commit.py`-ban)."""
    m = re.match(r"[\w./-]+", (_conv_field(conventions, "f_main_branch") or "").strip("`").strip())
    return m.group(0) if m else "main"


def _rev(ref):
    r = git("rev-parse", "--verify", "-q", f"{ref}^{{commit}}")
    return r.stdout.strip() if r.returncode == 0 else None


def _ancestor(a, b):
    return git("merge-base", "--is-ancestor", a, b).returncode == 0


def _strip_run(text):
    return re.sub(r"^RUN:\s*", "", text)


DOC_SYNC_README = re.compile(r"(^|/)readme[^/]*$", re.IGNORECASE)


def _last_doc_sync(cycle):
    """A ciklus utolsó `cycle-NN: 08-doc-sync` commitja a `HEAD` történetében, vagy None. Átszámozás
    után a ciklus régi számú commitja is (`cycle_ids.find_commits`: a ciklus mappáját érintő
    commitok közül, így az elé szúrt ciklus azonos számú commitja nem)."""
    from cycle_ids import find_commits, parse
    if not parse(cycle.name):
        return None
    top = (git("rev-parse", "--show-toplevel").stdout or "").strip() or "."
    hits = find_commits(top, cycle.name, "08-doc-sync", "HEAD")
    return hits[0][0] if hits else None


def _outside_doc_sync(cycle, since, until, code_ok=False):
    """A `since..until` diff azon fájljai, amelyeket a `08` (és a `07` mappája) nem írhat:
    a ciklus mappája, `docs-generated/`, `README*`, `specs/test-conventions.md`, a `.gitignore`
    és a keret fájljai szabad. `code_ok` (ujjlenyomatos kör): a ciklus kódja és a `specs/` is
    szabad — a javító hurok javításai a `07` commitjában; azokat a fájlnevük helyett az
    ujjlenyomat egyezése igazolja, a `specs/` nem kód."""
    r = git("diff", "--name-only", since, until)
    if r.returncode != 0:
        return None
    own = cycle.as_posix().rstrip("/") + "/"
    frame = ff.FrameworkFiles(".", revs=(since, until))
    bad = []
    for path in r.stdout.splitlines():
        if (path.startswith(own) or path.startswith("docs-generated/") or DOC_SYNC_README.search(path)
                or path == "specs/test-conventions.md" or ff.GITIGNORE_RE.search(path) or frame.excluded(path)):
            continue
        if code_ok and (path.startswith("specs/") or not ff.code_excluded(path, frame)):
            continue
        bad.append(path)
    return bad


def fresh_decision(cycle, conventions="conventions.md"):
    """A PR nélküli ciklusvég fő ág-ellenőrzése. → {"code": 0|1|2, "kind": "ok" | "sync" |
    "validate" | "error", "lines": [...]}.

    - `sync`: a fő ág csúcsa (a helyi, és ha van remote, a `git fetch` utáni `origin`-é is)
      nincs behozva a ciklus ágába (nem őse a `HEAD`-nek);
    - `validate`: be van hozva, de a `validate/` utolsó lezárt köre nem zöld teljes kör, nem
      tiszta munkafán futott, a commitja nincs az ágon vagy nem tartalmazza a csúcsokat, vagy
      azóta kód változott (teljes flow-ban a ciklus utolsó `08-doc-sync` commitjától mérve; a
      kör és a `08` commit között csak a `08` saját fájljai és a keret fájljai változhatnak);
      ujjlenyomatos körnél a munkafa tisztasága és a kódváltozás helyett: a `HEAD`
      ujjlenyomata nem egyezik a köréével (a kör és a `08` commit között a kód is változhat —
      a javító hurok javításai —, ha az ujjlenyomat egyezik);
    - `untracked`: ujjlenyomatos körnél az eltérés csak a kör idején nem követett, azóta sem
      commitolt fájl — a teendő a commit vagy a `.gitignore`-sor, utána újra a ciklusvég, a
      validálás nélkül (a `07` belépője ezt nem veszi a validálás okának);
    - `ok`: tovább (a „nem mozdult” eset is); `error`: a fetch vagy a git hibája."""
    cycle = Path(cycle)
    name = cycle.as_posix().rstrip("/")
    quick = not (cycle / "plan.md").is_file()
    main = main_branch(conventions)
    tips = []
    local = _rev(f"refs/heads/{main}")
    if local:
        tips.append((main, local))
    if git("remote", "get-url", "origin").returncode == 0:
        f = git("fetch", "-q", "origin", main)
        if f.returncode != 0:
            return {"code": 2, "kind": "error",
                    "lines": [ui("prr_fresh_fetch_failed", main=main, v1=(f.stderr or "").strip()[-300:])]}
        remote = _rev(f"refs/remotes/origin/{main}") or _rev("FETCH_HEAD")
        if remote:
            tips.append((f"origin/{main}", remote))
    if not tips:
        return {"code": 2, "kind": "error", "lines": [ui("prr_base_unresolved", base=main)]}
    tip_text = ", ".join(f"{ref} = {sha[:12]}" for ref, sha in tips)
    validate_cmd = (f"/as-validate-quick-flow input: @{name}" if quick else f"/as-validate input: @{name}")
    then = [] if quick else [f"/as-doc-sync input: @{name}"]
    back = f"/as-merge-deploy-test input: @{name}"
    missing = [ref for ref, sha in tips if not _ancestor(sha, "HEAD")]
    if missing:
        steps = [f"/as-synchronize input: @{name}", validate_cmd, *then, back]
        return {"code": 1, "kind": "sync",
                "lines": [ui("prr_fresh_sync", refs=", ".join(missing), tips=tip_text),
                          ui("prr_fresh_todo"), *[f"  {i}. {s}" for i, s in enumerate(steps, 1)]]}

    def stale(reason, extra=(), no_fingerprint=False):
        # Az ujjlenyomat nélküli kör megállása (`no_fingerprint`): az `extra` ok-mondat és a
        # mostani telepítés sora a STOP-sor és a teendő-lista közé; a `reason` (a `07`
        # belépőjének sora) az ok-mondatot is hordozza.
        steps = [validate_cmd, *then, back]
        reason = _strip_run(reason)
        extra = list(extra)
        return {"code": 1, "kind": "validate", "reason": " ".join([reason, *extra]),
                "no_fingerprint": no_fingerprint,
                "lines": [ui("prr_fresh_validate", reason=reason), *extra,
                          *([fingerprint_now_line()] if no_fingerprint else []),
                          ui("prr_fresh_todo"), *[f"  {i}. {s}" for i, s in enumerate(steps, 1)]]}

    last, data, commit, why = _green_round(cycle)
    if why:
        return stale(why)
    why = _round_clean(data, commit)
    if why:
        return stale(why, no_fingerprint=bool(data.get("dirty") and not _round_fingerprint(data)))
    if not _ancestor(commit, "HEAD"):
        return stale(ui("prr_fresh_round_off_branch", v1=commit[:12]))
    for ref, sha in tips:
        if not _ancestor(sha, commit):
            return stale(ui("prr_run_no_base_tip", v1=commit[:12], base=ref, v2=sha[:12]))
    since = commit
    fingerprint = _round_fingerprint(data)
    if not quick:
        ds = _last_doc_sync(cycle)
        if ds and ds != commit and _ancestor(commit, ds):
            bad = _outside_doc_sync(cycle, commit, ds, code_ok=bool(fingerprint))
            if bad is None:
                return {"code": 2, "kind": "error", "lines": [ui("prr_diff_failed", v1=f"{commit[:12]}..{ds[:12]}")]}
            if bad:
                return stale(ui("prr_fresh_before_doc_sync", v1=commit[:12], v2=ds[:12],
                                files=", ".join(bad[:8]) + (" …" if len(bad) > 8 else "")),
                             extra=() if fingerprint else (ui("prr_fresh_no_fp_doc_sync"),),
                             no_fingerprint=not fingerprint)
            since = ds
    if fingerprint:
        cmp = compare_round(data, commit)
        if cmp["state"] == "error":
            return {"code": 2, "kind": "error", "lines": [ui("prr_diff_failed", v1="git ls-tree HEAD")]}
        if cmp["state"] == "untracked":
            reason = ui("prr_fresh_untracked_left", v1=commit[:12], files=short_files(cmp["untracked"]))
            return {"code": 1, "kind": "untracked", "reason": reason,
                    "lines": [reason, ui("prr_fresh_untracked_todo"),
                              "  1. " + ui("prr_untracked_todo_code"),
                              "  2. " + ui("prr_untracked_todo_ignore"),
                              f"  3. {back}", ui("prr_untracked_no_revalidate")]}
        if cmp["state"] == "old_formula":
            return stale(ui("prr_fresh_old_formula", v1=commit[:12]))
        if cmp["state"] == "changed":
            return stale(ui("prr_fresh_fingerprint_changed", v1=commit[:12], files=changed_text(cmp)))
    else:
        code, detail = _code_diff(since)
        if code == 1:
            return stale(ui("prr_run_no_fp_code_changed", v1=since[:12]), no_fingerprint=True)
        if code != 0:
            return {"code": 2, "kind": "error", "lines": [ui("prr_diff_failed", v1=detail)]}
    return {"code": 0, "kind": "ok",
            "lines": [ui("prr_fresh_ok", v1=last["num"], v2=commit[:12], tips=tip_text)]}


def cmd_fresh(args):
    res = fresh_decision(args.cycle, args.conventions)
    stream = sys.stderr if res["kind"] == "error" else sys.stdout
    print(commands("\n".join(res["lines"])), file=stream)
    return res["code"]


# ── verdict ──────────────────────────────────────────────────────────────────
def newest_description(cycle, folder):
    items = descriptions(cycle, folder)
    for _, p in reversed(items):
        text = p.read_text(encoding="utf-8")
        if not is_closed(text):
            return p, text
    return None, ""


def proposes_drift(text):
    """A hibaleírás javasolt fázisa egy drift (`drift-NN`)?"""
    m = re.search(r"^\*\*" + re.escape(fld("f_fv_phase")) + r":\*\*[ \t]*(.*)$", text or "", re.MULTILINE)
    return bool(m) and bool(re.search(r"\bdrift-\d{2}\b", m.group(1)))


def stop_reason(text):
    why = section(text, ui("fv_h_why"))
    first = next((l.strip() for l in why.splitlines() if l.strip()), "")
    return first


def classify(cycle, folder, no_fix):
    runs, limits = counter(cycle, folder)
    if not runs:
        return "INCOMPLETE", 2, 0, ui("prr_c106")
    last = runs[-1]
    res = str(last.get("result", "")).upper()
    window = current_window(runs)
    fails = sum(1 for r in window if str(r.get("result", "")).upper() == "FAIL")
    if res == "PASS" and last.get("round_type") != "quick":
        return "PASS", 0, fails, ""          # minden bukott kör után egy javítás jött
    if res == "STOP":
        # az utolsó bukott kör után már nem javítás, hanem a megállás jött
        fixes = max(fails - 1, 0)
        max_fixes = int(limits.get("max_fixes", 3) or 3)
        # A drift-javaslattal megállt kör emberi döntés (a tartalmi hibát a hurok a
        # kimerülés ELŐTT sorolja be) — akkor is, ha a három kísérlet elfogyott.
        _path, text = newest_description(cycle, folder)
        if proposes_drift(text):
            return "NOT-FIXABLE", 2, min(fixes, max_fixes), ui("prr_c108")
        if fails > max_fixes:
            return "EXHAUSTED", 1, max_fixes, ui("prr_c109")
        if no_fix:
            return "NO-FIX", 1, 0, ui("prr_c110")
        return "NOT-FIXABLE", 2, fixes, ui("prr_c107")
    return "INCOMPLETE", 2, max(fails - 1, 0), ui("prr_c105")


def cmd_verdict(args):
    cycle = Path(args.cycle)
    verdict, code, fixes, reason = classify(cycle, args.folder, args.no_fix)
    path, text = newest_description(cycle, args.folder)
    if verdict != "PASS" and text:
        reason = stop_reason(text) or reason
    print(f"VERDICT: {verdict}")
    print(f"fixes: {fixes}")
    if reason:
        print(f"reason: {reason}")
    if path is not None:
        print(f"description: {path.as_posix()}")
    return code


# ── comment ──────────────────────────────────────────────────────────────────
def fixed_items(runs, fixes):
    """A javított tételek: az első `fixes` bukott kör tételei (az utolsó bukott kör
    után megálláskor már nem jött javítás)."""
    items = []
    fails = [r for r in (current_window(runs) if runs else [])
             if str(r.get("result", "")).upper() == "FAIL"]
    for r in fails[:fixes]:
        items.extend(r.get("failed_items", []))
    return list(dict.fromkeys(items))


def current_rounds(folder_dir, runs):
    """A mostani validálás kör-mappái: annyi utolsó `round-NN/`, ahány kör-bejegyzés
    (nem megállás) a számláló aktuális szakaszában áll."""
    rounds = sorted(p.name for p in folder_dir.glob("round-*") if p.is_dir())
    k = sum(1 for r in (current_window(runs) if runs else [])
            if str(r.get("result", "")).upper() != "STOP")
    return rounds[-k:] if k else rounds


def changed_tests(since):
    if not since:
        return []
    out = git("diff", "--name-only", since, "HEAD")
    if out.returncode != 0:
        return []
    return [p for p in out.stdout.splitlines() if p and TEST_PATH_RE.search(p)
            and not p.startswith("specs/")]


def cmd_comment(args):
    cycle = Path(args.cycle)
    folder_dir = cycle / "test-report" / args.folder
    lines = []
    skipped = folder_dir / "skipped.md"
    if skipped.exists() and not rr.counter_path(cycle, args.folder).exists():
        lines += [f"### {ui('pr_c_title_skipped')}", "",
                  ui("pr_c_skipped", path=skipped.as_posix())]
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("fixes: 0")
        return 0
    verdict, _, fixes, reason = classify(cycle, args.folder, args.fork)
    runs, _ = counter(cycle, args.folder)
    path, text = newest_description(cycle, args.folder)
    if verdict == "PASS" and path is not None:
        verdict = "STOPPED-AFTER"     # zöld validálás, de a CI egy későbbi kapuja megállt
    title = {"PASS": "pr_c_title_pass", "EXHAUSTED": "pr_c_title_fail",
             "NO-FIX": "pr_c_title_fail"}.get(verdict, "pr_c_title_stop")
    lines += [f"### {ui(title)}", ""]
    if args.fork:
        lines += [ui("pr_c_fork"), ""]
    none = ui("pr_c_none")
    if not args.no_rounds:
        items = fixed_items(runs, fixes) if fixes else []
        tests = changed_tests(args.since)
        rounds = current_rounds(folder_dir, runs)
        lines.append(f"- {ui('pr_c_fixes', n=fixes)}")
        lines.append(f"- {ui('pr_c_fixed_items', items=', '.join(f'`{i}`' for i in items) or none)}")
        lines.append(f"- {ui('pr_c_tests', files=', '.join(f'`{t}`' for t in tests) or none)}")
        lines.append(f"- {ui('pr_c_evidence', paths=', '.join(f'`{(folder_dir / r).as_posix()}/`' for r in rounds) or none)}")
    if fixes and not args.no_rounds and verdict in ("PASS", "STOPPED-AFTER"):
        lines += ["", ui("pr_c_pull")]     # csak ha a javító commit tényleg felkerült
    if verdict != "PASS":
        reason = stop_reason(text) if text else ""
        if not reason and verdict == "INCOMPLETE":
            # nincs hibaleírás: az ok a kör állapotából jön, nem a leírásból
            reason = ui("pr_c_reason_none" if not runs else "pr_c_reason_open")
        if reason:
            lines += ["", ui("pr_c_reason", reason=reason)]
        if path is not None:
            how = section(text, ui("fv_h_how"))
            lines += ["", ui("pr_c_continue", path=path.as_posix()), "", how]
    Path(args.out).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"fixes: {fixes}")
    return 0


# ── describe ─────────────────────────────────────────────────────────────────
def next_number(cycle, folder):
    items = descriptions(cycle, folder)
    return (items[-1][0] if items else 0) + 1, (items[-1][1] if items else None)


def cmd_describe(args):
    cycle = Path(args.cycle)
    try:
        details = Path(args.details_file).read_text(encoding="utf-8").rstrip()
    except OSError as exc:
        print(ui("prr_details_unreadable", exc=exc), file=sys.stderr)
        return 2
    n, prev = next_number(cycle, args.folder)
    folder_dir = cycle / "test-report" / args.folder
    folder_dir.mkdir(parents=True, exist_ok=True)
    path = folder_dir / f"failed-validation-{n:02d}.md"
    rel = path.as_posix()
    if args.kind == "ds22":
        check, phase = ui("fv_check_ds22"), "`08`"
        what, why, tried = ui("fv_ds22_what"), ui("fv_ds22_why"), ui("fv_ds22_tried")
        phase_text, how_text = ui("fv_ds22_phase"), ui("fv_ds22_how")
        command = commands(f"/as-doc-sync input: @{rel}")
        evidence = "`docs-generated/`"
    elif args.kind == "write-scope":
        check, phase = ui("fv_check_pr"), ui("fv_ws_phase")
        what, why, tried = ui("fv_ws_what"), ui("fv_ws_why"), ui("fv_ws_tried")
        phase_text, how_text = ui("fv_ws_phase_text"), ui("fv_ws_how")
        command = commands(f"/as-validate input: @{cycle.as_posix()}")
        evidence = f"`{(Path('test-report') / args.folder).as_posix()}/`"
    else:
        base = args.base or "main"
        check, phase = ui("fv_check_pr"), ui("fv_mc_phase")
        what, why, tried = ui("fv_mc_what", base=base), ui("fv_mc_why"), ui("fv_mc_tried")
        phase_text, how_text = ui("fv_mc_phase_text"), ui("fv_mc_how")
        command = f"git fetch origin && git merge origin/{base}"
        evidence = f"`{(Path('test-report') / args.folder).as_posix()}/`"
    cause_ref = (f"`{Path(args.details_file).as_posix()}`" if getattr(args, "details_file", None)
                 else evidence)
    prev_txt = "—"
    if prev is not None and not is_closed(prev.read_text(encoding="utf-8")):
        prev_txt = f"`{prev.name}`"
    lines = [
        f"# {ui('fv_title', n=f'{n:02d}', cycle=cycle.name)}", "",
        f"**{fld('f_status')}:** {st('fv_open')}",
        f"**{ui('fv_check')}:** {check}",
        f"**{ui('fv_evidence')}:** {evidence}",
        f"**{fld('f_fv_phase')}:** {phase}",
        # a gépi leírás oka mindig ellenőrzött: a kapu / a git kimenete a bizonyíték
        f"**{fld('f_fv_cause')}:** {st('fv_cause_verified')}",
        f"**{fld('f_fv_check_method')}:** {cause_ref}",
        f"**{ui('fv_predecessor')}:** {prev_txt}",
        *([f"**{fld('f_fv_prior_cause')}:** {st('fv_prior_unexamined')}"] if prev_txt != "—" else []),
        f"**{ui('fv_created')}:** {now()}", "",
        f"## {ui('fv_h_what')}", "", what, "", "```text", details, "```", "",
        f"## {ui('fv_h_why')}", "", why, "",
        f"## {ui('fv_h_tried')}", "", tried, "",
        f"## {ui('fv_h_phase')}", "", phase_text, "",
        f"## {ui('fv_h_how')}", "", "```", command, "```", how_text, "",
        f"## {ui('fv_h_close')}", "", ui("fv_close_text"), "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"path: {rel}")
    return 0


def cmd_open_ds22(args):
    marker = ui("fv_check_ds22")
    for _, p in descriptions(Path(args.cycle), args.folder):
        text = p.read_text(encoding="utf-8")
        if field_value(text, ui("fv_check")) == marker and not is_closed(text):
            print(f"nyitott: {p.as_posix()}")
            return 0
    print(ui("prr_no_open_doc_failure"))
    return 1


def _force_utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    _force_utf8_output()
    ap = argparse.ArgumentParser(description=ui("prr_h102"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("skip")
    sp.add_argument("cycle")
    sp.add_argument("--base", required=True, help=ui("prr_h103"))
    sp.add_argument("--write", action="store_true", help=ui("prr_h104"))
    sp.set_defaults(func=cmd_skip)
    sp = sub.add_parser("fresh")
    sp.add_argument("cycle")
    sp.add_argument("--conventions", default="conventions.md", help=ui("prr_h108"))
    sp.set_defaults(func=cmd_fresh)
    sp = sub.add_parser("verdict")
    sp.add_argument("cycle")
    sp.add_argument("--folder", default="pr-validate")
    sp.add_argument("--no-fix", action="store_true", help=ui("prr_h105"))
    sp.set_defaults(func=cmd_verdict)
    sp = sub.add_parser("comment")
    sp.add_argument("cycle")
    sp.add_argument("--folder", default="pr-validate")
    sp.add_argument("--since", default="", help=ui("prr_h106"))
    sp.add_argument("--out", required=True)
    sp.add_argument("--fork", action="store_true")
    sp.add_argument("--no-rounds", action="store_true",
                    help=ui("prr_h107"))
    sp.set_defaults(func=cmd_comment)
    sp = sub.add_parser("describe")
    sp.add_argument("cycle")
    sp.add_argument("--kind", required=True, choices=["ds22", "merge-conflict", "write-scope"])
    sp.add_argument("--details-file", required=True)
    sp.add_argument("--folder", default="pr-validate")
    sp.add_argument("--base", default="")
    sp.set_defaults(func=cmd_describe)
    sp = sub.add_parser("open-ds22")
    sp.add_argument("cycle")
    sp.add_argument("--folder", default="pr-validate")
    sp.set_defaults(func=cmd_open_ds22)
    args = ap.parse_args()
    if not Path(args.cycle).is_dir():
        print(ui("prr_no_cycle_dir", cycle=args.cycle), file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
