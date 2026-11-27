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

# ── Az órás korlát (egy futás sosem tart tovább 60 percnél) ───────────────────
# A határidő nem kapcsolható ki és nem emelhető — a szűkített fejlesztői futás sem kivétel.
HARD_DEADLINE_SECONDS = 60 * 60

# ── Párhuzamosság ──────────────────────────────────────────────────────────────
# A helyi rétegek (T0, T1, T1′) a gép magjain futnak; a végigfutás saját sorban (`E2E_PARALLELISM`).
LOCAL_PARALLELISM = max(4, (os.cpu_count() or 4))

# ── Esetenkénti időkorlát (másodperc) rétegenként ─────────────────────────────
CASE_TIMEOUT = {
    "T0": 300,
    "T1": 300,
    "T1p": 600,
    "E2E": HARD_DEADLINE_SECONDS,
}

# ── A végigfutás (E2E) ────────────────────────────────────────────────────────
# Egy fejlesztési ciklus a `claude` CLI-vel: a fő munkamenet és minden subagent Haikuval,
# alacsony effort-tal (a Felhasználó döntése, 2026-10-19). A modell-ellenőrzés pontos egyezést
# kér: egy átíratlan `claude-haiku-4-5-20251001` is bukás.
E2E_MODEL = "haiku"
E2E_MODEL_ID = "claude-haiku-5-5"
E2E_EFFORT = "low"
# A költségkeret két részből áll. Az első kísérletek kerete a teljes futásra szól, lépésenkénti
# keret nincs (a Felhasználó döntése, 2026-10-19; 2,00 → 2,30 USD a hetedik, segédkód-ággal, 2026-11-26).
E2E_BUDGET_USD = 2.3
# A lépés-ismétlések külön kerete: egy piros lépés egyszer újra fut, a lépés előtti állapotról,
# ebből a keretből (a Felhasználó döntése, 2026-11-20). Egy futás így legfeljebb a kettő összege.
E2E_RETRY_BUDGET_USD = 1.0
# Egy lépés időkorlátja; a lépés-esetek a szülőjükre várnak, ezért az eset kerete a futás határideje.
E2E_STEP_TIMEOUT = 15 * 60
# A becslés egy még nem mért lépésre (s).
E2E_STEP_ESTIMATE = 150
# A lépés-esetek egyszerre várakozhatnak: a sor felső határa a lépések számánál nagyobb.
E2E_PARALLELISM = 32

# ── A deprecated `antigravity-legacy` sor ─────────────────────────────────────
# A T0 a sor saját sémáját méri (agent.json). A sor megszűnésekor törlendő.
LEGACY_PLATFORM = "antigravity-legacy"
