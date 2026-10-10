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
    "antigravity": 16,
    "cursor": 16,
    "copilot": 16,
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
}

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
