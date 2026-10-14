# GitHub Actions samples

**How to use:** copy the file you need into `.github/workflows/` of your project (for example as `.github/workflows/alespec-pr-round.yml`), fill in the `<…>` placeholders, set the secrets and variables below, and commit it. The installer does not copy these files and never overwrites your workflow.

| file | when to use it |
|---|---|
| [`github-pr-round.example.yml`](github-pr-round.example.yml) | the PR round with the `claude-code` CI agent (`--ci-agent claude-code`) |
| [`github-pr-round-antigravity.example.yml`](github-pr-round-antigravity.example.yml) | the PR round with the `antigravity` CI agent (the `agy` CLI, `--ci-agent antigravity`); made from the workflow of a live project — the full round has run with it |
| [`github-test-management.example.yml`](github-test-management.example.yml) | a test-management upload (TestDino) after the merge — **outside** the cycle, in the project's own CI/CD; not evidence |

**Secrets and variables** (*Settings → Secrets and variables → Actions*):

| name | kind | needed by | what it is |
|---|---|---|---|
| `GITHUB_TOKEN` | built in | both PR rounds | the job's own token, passed as `GH_TOKEN`; its rights are set by the `permissions:` block |
| `ANTHROPIC_API_KEY` | secret | `github-pr-round` | the key of the `claude-code` agent |
| `GEMINI_API_KEY` | secret | `github-pr-round-antigravity` | a paid Gemini key of the `agy` CLI |
| `ALESPEC_REPO_URL` | variable | `github-pr-round-antigravity` | the https address of the framework repository |
| `ALESPEC_REPO_TOKEN` | secret | `github-pr-round-antigravity` | read-only access to a private framework repository (not needed for a public one) |
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | variables | both PR rounds, with `Sonar mode in CI: remote` | the Sonar server, the constant project key, and the organization if the server asks for it (SonarCloud) |
| `SONAR_TOKEN` | secret | both PR rounds, with `Sonar mode in CI: remote` | the token of the Sonar server |
| `TESTDINO_TOKEN` | secret | `github-test-management` | the token of the test manager |

**The placeholders:** `<az-alespec-repó-url>` (the framework repository), `<prompt-nyelv>` / `<projekt-nyelv>` (the language pair of your installation — `hu` or `en`, as in `alespec-install.json`), and in the test-management sample the deploy command and the Playwright project. The install step of the samples installs the framework from its main branch; for a pinned version see the note in `github-pr-round.example.yml`. The `npm ci` step of the `antigravity` sample is an example of the project's own dependencies — replace it with yours.

The description of the round, the secrets, Sonar in the central CI and the troubleshooting table: [Centralized CI](../../../docs/en/centralized-ci.md).

---

# GitHub Actions minták

**Használat:** másold a kellő fájlt a projekted `.github/workflows/` mappájába (például `.github/workflows/alespec-pr-round.yml` néven), töltsd ki a `<…>` helyőrzőket, állítsd be a lenti titkokat és változókat, és commitold. A telepítő ezeket a fájlokat nem másolja, és a workflow-dat soha nem írja felül.

| fájl | mikor |
|---|---|
| [`github-pr-round.example.yml`](github-pr-round.example.yml) | a PR köre a `claude-code` CI-ágenssel (`--ci-agent claude-code`) |
| [`github-pr-round-antigravity.example.yml`](github-pr-round-antigravity.example.yml) | a PR köre az `antigravity` CI-ágenssel (az `agy` CLI, `--ci-agent antigravity`); egy élő projekt workflow-jából készült — a teljes kör lefutott vele |
| [`github-test-management.example.yml`](github-test-management.example.yml) | teszt-menedzsment feltöltés (TestDino) a beolvasztás után — a cikluson **kívül**, a projekt saját CI/CD-jében; nem bizonyíték |

**Titkok és változók** (*Settings → Secrets and variables → Actions*):

| név | fajta | kinek kell | mi ez |
|---|---|---|---|
| `GITHUB_TOKEN` | beépített | mindkét PR-kör | a job saját tokenje, `GH_TOKEN`-ként átadva; a jogait a `permissions:` blokk adja |
| `ANTHROPIC_API_KEY` | titok | `github-pr-round` | a `claude-code` ágens kulcsa |
| `GEMINI_API_KEY` | titok | `github-pr-round-antigravity` | az `agy` CLI fizetős Gemini-kulcsa |
| `ALESPEC_REPO_URL` | változó | `github-pr-round-antigravity` | a keret-repó https-címe |
| `ALESPEC_REPO_TOKEN` | titok | `github-pr-round-antigravity` | csak olvasási jog a privát keret-repóra (nyilvánosnál nem kell) |
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | változók | mindkét PR-kör, `Sonar mode in CI: remote` mellett | a Sonar-szerver, az állandó projekt-kulcs, és a szervezet, ha a szerver kéri (SonarCloud) |
| `SONAR_TOKEN` | titok | mindkét PR-kör, `Sonar mode in CI: remote` mellett | a Sonar-szerver tokenje |
| `TESTDINO_TOKEN` | titok | `github-test-management` | a teszt-menedzser tokenje |

**A helyőrzők:** `<az-alespec-repó-url>` (a keret-repó), `<prompt-nyelv>` / `<projekt-nyelv>` (a telepítésed nyelvpárja — `hu` vagy `en`, ahogy az `alespec-install.json`-ban áll), a teszt-menedzsment mintában pedig a deploy parancsa és a Playwright-projekt. A minták telepítő lépése a keretet a fő ágáról telepíti; rögzített verzióhoz lásd a `github-pr-round.example.yml` megjegyzését. Az `antigravity`-minta `npm ci` lépése a projekt saját függőségeinek példája — cseréld a sajátodra.

A kör, a titkok, a Sonar a központi CI-ben és a hibakeresés táblája: [Központosított CI](../../../docs/hu/centralized-ci.md).
