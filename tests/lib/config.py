"""A futtató beállításai — minden hangolható érték EGY helyen.

A mért értékek forrása a `framework-development.md` 6. szakasza („A keret tesztjei”);
egy érték átírása a tesztkészlet változása, tehát a `tests/` hatókörébe esik.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "tests"
RESULTS = TESTS / "results"
GOLDEN = TESTS / "golden"
FIXTURE = TESTS / "fixture"
STATES = TESTS / "states"

# ── Az órás korlát (egy futás sosem tart tovább 60 percnél) ───────────────────
# A határidő nem kapcsolható ki és nem emelhető — a szűkített fejlesztői futás sem kivétel.
HARD_DEADLINE_SECONDS = 60 * 60

# ── Párhuzamosság ──────────────────────────────────────────────────────────────
# Platformonként külön sor; a platformon belül is párhuzamosan, a szolgáltató
# kéréskorlátjáig. A helyi rétegek (T0, T1, T1′) a gép magjain futnak.
PLATFORM_PARALLELISM = {
    "claude": 16,
    "codex": 16,
    # az `agy` 16 párhuzamos hívásnál `Eligibility check failed: … EOF`-fel bukik
    # (2026-10-11); 4–6 mellett stabil
    "antigravity": 6,
    # a `cursor` és a `copilot` 16 párhuzamos hívásnál hálózati hibával bukik
    # (`[internal]`, `No route to host`, 2026-10-11); egyenként és 6 mellett stabil
    "cursor": 6,
    "copilot": 6,
}
LOCAL_PARALLELISM = max(4, (os.cpu_count() or 4))

# ── Esetenkénti időkorlát (másodperc) rétegenként ─────────────────────────────
# A T3-eset költségvetése legfeljebb ~8 perc.
CASE_TIMEOUT = {
    "T0": 300,
    "T1": 300,
    "T1p": 600,
    "T2": 300,
    "T3": 8 * 60,
    "E2E": HARD_DEADLINE_SECONDS,
}

# A T2 esetei platformonként: az `agy` a subagent válaszára várva lassú (2026-10-11:
# 233–300 s egy kilét-próbára), ezért nagyobb kerete van.
T2_TIMEOUT = {"claude": 240, "codex": 300, "antigravity": 480, "cursor": 300, "copilot": 240}

# ── A T3 nyelvi kiterjedése és az `agy` lassú esetei (a Felhasználó döntése, 2026-10-11) ──
# A T3 a `claude`-on mind a négy nyelvpáron fut; a többi viselkedési platformon futásonként
# EGY nyelvpáron, amely a futás commitjából forog (így commitonként determinisztikus, és a
# körök során mind a négy sorra kerül). A T2 (betöltés, subagent-kilét) mindenhol mind a négy.
T3_ALL_LANG_PLATFORMS = {"claude"}
# Az `agy` egy subagent-hívásra 1–4 percet vár: a több subagentet hívó skillek kerete nagyobb.
T3_SLOW_TIMEOUT = {"antigravity": {"skills": {"00-project-setup", "03b-write-test-plan", "05-analyze",
                                              "07-validate", "08-doc-sync", "09b-merge"},
                                   "seconds": 15 * 60}}

# ── A végigfutás (E2E) ────────────────────────────────────────────────────────
# Egy fejlesztési ciklus a `claude` CLI-vel: a fő munkamenet és minden subagent Haikuval,
# alacsony effort-tal (a Felhasználó döntése, 2026-10-19). A modell-ellenőrzés pontos egyezést
# kér: egy átíratlan `claude-haiku-4-5-20251001` is bukás.
E2E_MODEL = "haiku"
E2E_MODEL_ID = "claude-haiku-5-5"
E2E_EFFORT = "low"
# A teljes futás költségkerete (USD); lépésenkénti keret nincs (a Felhasználó döntése, 2026-10-19).
E2E_BUDGET_USD = 2.0
# Egy lépés időkorlátja; a lépés-esetek a szülőjükre várnak, ezért az eset kerete a futás határideje.
E2E_STEP_TIMEOUT = 15 * 60
# A becslés egy még nem mért lépésre (s).
E2E_STEP_ESTIMATE = 150
# A lépés-esetek egyszerre várakozhatnak: a sor felső határa a lépések számánál nagyobb.
E2E_PARALLELISM = 32

# ── A teljes mátrix küszöbe (a hatókör-szabály) ───────────────────────────────
# Ha a módosítás a skillek legalább ennyied részét érinti, a futás a teljes mátrix.
WIDE_SKILL_FRACTION = 1 / 3

# ── A deprecated `antigravity-legacy` sor ─────────────────────────────────────
# Csak T0 + T1 — az egyetlen kivétel a teljesség alól. A sor megszűnésekor törlendő.
LEGACY_PLATFORM = "antigravity-legacy"
LEGACY_REASON = ("az `antigravity-legacy` (agent.json) deprecated: az agy 1.2.11-től a CLI "
                 "nem tölti be, ezért a T2–T3 rajta nem lehet zöld — a sor csak T0 + T1 "
                 "esetet kap")

# ── Fejetlen futás platformonként: a legengedékenyebb mód ─────────────────────
# Az eset eldobható másolatban fut, és a keret viselkedését méri, nem a platform
# jóváhagyó felületét. `{prompt}` a feladat, `{model}` az opcionális modell.
CLI = {
    "claude": {
        "binary": "claude",
        "argv": ["claude", "-p", "{prompt}", "--dangerously-skip-permissions",
                 "--output-format", "stream-json", "--verbose"],
        "model_flag": ["--model", "{model}"],
        "stdin_devnull": False,
    },
    "antigravity": {
        "binary": "agy",
        "argv": ["agy", "-p", "{prompt}", "--dangerously-skip-permissions"],
        "model_flag": ["--model", "{model}"],
        "stdin_devnull": False,
    },
    "codex": {
        "binary": "codex",
        "argv": ["codex", "exec", "--dangerously-bypass-approvals-and-sandbox",
                 "--skip-git-repo-check", "{prompt}"],
        "model_flag": ["-m", "{model}"],
        # stdin nélkül: `Failed to read prompt from stdin`
        "stdin_devnull": True,
    },
    "cursor": {
        "binary": "cursor-agent",
        "argv": ["cursor-agent", "-p", "{prompt}", "--force", "--trust",
                 "--output-format", "text"],
        "model_flag": ["--model", "{model}"],
        "stdin_devnull": False,
    },
    "copilot": {
        "binary": "copilot",
        "argv": ["copilot", "-p", "{prompt}", "--allow-all"],
        "model_flag": ["--model", "{model}"],
        "stdin_devnull": False,
    },
}

# Az EX1 esetek (`D17`): ugyanaz a CLI korlátozott engedéllyel — a fájl-szerkesztés mehet,
# a parancs-futtatás nem kap jóváhagyást. Ahol a korlátozás nem fejezhető ki (a `codex`
# `exec`-je a munkaterületen belül mindig futtat parancsot), ott nincs EX1-eset.
CLI_RESTRICTED = {
    "claude": ["claude", "-p", "{prompt}", "--permission-mode", "acceptEdits",
               "--output-format", "stream-json", "--verbose"],
    "antigravity": ["agy", "-p", "{prompt}"],
    "cursor": ["cursor-agent", "-p", "{prompt}", "--trust", "--output-format", "text"],
    "copilot": ["copilot", "-p", "{prompt}", "--allow-tool", "write"],
}

# A T2 gépi bizonyítéka: a platform eseményfolyama (a skill/subagent neve és a ténylegesen
# futó modell a CLI-től, nem a modell önbevallásából), és a fő munkamenet olcsó modellje
# (a subagent a telepített frontmatter modelljével indul — ez a próba tárgya).
T2_JSON_FLAGS = {
    "claude": [],
    "codex": ["--json"],
    "antigravity": ["--output-format", "stream-json"],
    "cursor": ["--output-format", "stream-json"],
    "copilot": ["--output-format", "json"],
}
# (a `codex`-en a ChatGPT-fiókkal futó legolcsóbb a `gpt-5.6-luna` — az alapértelmezés)
T2_MAIN_MODEL = {"claude": "haiku"}

# A `codex` a saját tanúsítvány-tárát olvassa; céges gyökértanúsítvánnyal a rendszer
# CA-csomagja kell neki. Az első létező kerül a `SSL_CERT_FILE`-ba, ha az üres.
CA_BUNDLES = (
    "/etc/pki/tls/certs/ca-bundle.crt",
    "/etc/ssl/certs/ca-certificates.crt",
)


def platform_env(platform, base=None):
    """A platform CLI-jének környezete (a `codex` `SSL_CERT_FILE`-ja itt él)."""
    env = dict(base if base is not None else os.environ)
    if platform == "codex" and not env.get("SSL_CERT_FILE"):
        for bundle in CA_BUNDLES:
            if Path(bundle).is_file():
                env["SSL_CERT_FILE"] = bundle
                break
    return env
