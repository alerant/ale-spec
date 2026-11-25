# CI integration

Pipeline samples for **centralized SDD**: the developer opens the PR with `/as-create-pr`, and from there the CI runs the PR round — bringing in the main branch, the version bump, the validation with the fix loop, the evidence and the status check — it does not merge: after the green check a human merges the PR at the provider. All of this lives in the `.ci/` entry point that the installer puts into the project (`--sdd-mode centralized --ci-agent <name>`); the pipeline only provides the environment.

| provider | folder | status |
|---|---|---|
| GitHub Actions | [`github/`](github/README.md) | ✅ done — the full PR round has run with the `antigravity` sample |
| GitLab CI/CD | [`gitlab/`](gitlab/README.md) | ✅ done — merge request pipeline, every GitLab call through `glab` |
| Azure Pipelines | [`azure-devops/`](azure-devops/README.md) | 🚧 under development |

**Every PR-round pipeline has the same five steps:**

1. **check out the PR branch** with its full history (the main branch is merged in, and the skip decision compares commits);
2. **install the tools** the validation needs: the agent CLI, Python, and the build and test tools of the project;
3. **install the framework** from its repository with the same flags as the local installation, plus `--sdd-mode centralized --ci-agent <name> --git-provider <github|gitlab>`;
4. **run the PR round:** `bash .ci/ci-run-review-merge.sh` — exit `0` every machine gate is green (merging the PR is up to a human), `1` failed, `2` a human decision is needed; On the PR of the external review of a spec / plan (`<cycle branch>--review-<phase>` → the cycle branch) the runner exits at once with `0` and one line — that PR is not the PR of the cycle.
5. **always:** a red status if the main step died (`bash .ci/ci-status.sh failure --only-if-missing`), and the evidence (`test-report/pr-validate/`) as an artifact.

The secrets (the provider token, the agent key, the code analyzer — for example Sonar) come from the secret store of the CI platform into the environment of the job — never into the repository. The details — the steps of the entry point, the secrets, Sonar in the central CI, the run examples and the troubleshooting table — are on the [Centralized CI](../../docs/en/centralized-ci.md) page.

---

# CI-integráció

Pipeline-minták a **központosított SDD-hez**: a fejlesztő a `/as-create-pr`-rel megnyitja a PR-t, onnan a CI futtatja a PR körét — a fő ág behozása, a verzió-léptetés, a validálás a javító hurokkal, a bizonyíték és a pipa — beolvasztás nincs: a zöld pipa után a PR-t az ember olvasztja be a szolgáltatónál. Mindez a `.ci/` belépőben él, amelyet a telepítő a projektbe tesz (`--sdd-mode centralized --ci-agent <név>`); a pipeline csak a környezetet adja.

| szolgáltató | mappa | állapot |
|---|---|---|
| GitHub Actions | [`github/`](github/README.md) | ✅ kész — az `antigravity`-mintával a teljes PR-kör lefutott |
| GitLab CI/CD | [`gitlab/`](gitlab/README.md) | ✅ kész — merge request pipeline, minden GitLab-hívás a `glab`-on át |
| Azure Pipelines | [`azure-devops/`](azure-devops/README.md) | 🚧 fejlesztés alatt |

**Minden PR-kör pipeline öt lépésből áll:**

1. **a PR ágának checkoutja** a teljes historyval (a fő ág behozása és a kihagyás döntése commitokat vet össze);
2. **a validáláshoz kellő eszközök telepítése:** az ágens CLI-je, a Python, és a projekt build- és teszt-eszközei;
3. **a keret telepítése** a repójából, ugyanazokkal a kapcsolókkal, mint helyben, plusz `--sdd-mode centralized --ci-agent <név> --git-provider <github|gitlab>`;
4. **a PR köre:** `bash .ci/ci-run-review-merge.sh` — exit `0` minden gépi kapu zöld (a PR beolvasztása az emberé), `1` bukás, `2` emberi döntés kell; A spec / terv külső review-jának PR-jén (`<ciklus-ág>--review-<fázis>` → a ciklus ága) a futtató azonnal, egy sorral `0`-val kilép — az a PR nem a ciklus PR-je.
5. **mindig:** piros pipa, ha a fő lépés elszállt (`bash .ci/ci-status.sh failure --only-if-missing`), és a bizonyíték (`test-report/pr-validate/`) artefaktumként.

A titkok (a szolgáltató tokenje, az ágens kulcsa, a kódelemző — például a Sonar) a CI-platform titok-tárából kerülnek a job környezetébe — soha nem a repóba. A részletek — a belépő lépései, a titkok, a Sonar a központi CI-ben, a futtatási példák és a hibakeresés táblája — a [Központosított CI](../../docs/hu/centralized-ci.md) oldalon.
