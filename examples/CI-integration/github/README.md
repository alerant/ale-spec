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
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | variables | both PR rounds, if the code analyzer is the Sonar plugin and `Sonar mode in CI: remote` | the Sonar server, the constant project key, and the organization if the server asks for it (SonarCloud) |
| `SONAR_TOKEN` | secret | both PR rounds, if the code analyzer is the Sonar plugin and `Sonar mode in CI: remote` | the token of the Sonar server |
| `TESTDINO_TOKEN` | secret | `github-test-management` | the token of the test manager |

**The placeholders:** `<az-alespec-repó-url>` (the framework repository), `<prompt-nyelv>` / `<projekt-nyelv>` (the language pair of your installation — `hu` or `en`, as in `alespec-install.json`), and in the test-management sample the deploy command and the Playwright project. The install step of the samples installs the framework from its main branch; for a pinned version see the note in `github-pr-round.example.yml`. The `npm ci` step of the `antigravity` sample is an example of the project's own dependencies — replace it with yours.

**Branch protection — the human approval.** The PR round does not merge: it ends with the green `alespec/review-and-test-runner` check, and a human merges the PR. That the merge needs the check **and** a human approval is set in the repository, not in the workflow (*Settings → Branches* or *Rules → Rulesets*, a rule on the main branch): **The external review of a spec / plan:** the samples run only on a PR to the main branch (`branches: [<PR target branch>]`); a review PR goes to the cycle branch and starts no round. Whether someone other than the author accepted it is checked by the framework (the phase does not close without it) — a branch protection rule on the cycle branches (`feature/*`) with a required approval makes the self-merge impossible.

- **Require a pull request before merging** → **Required approvals:** at least 1 (recommended: 2, one from a Tester and one from a Developer);
- **Dismiss stale pull request approvals when new commits are pushed** — an approval given before the CI's fix commit does not count;
- **Require status checks to pass** → the required check: `alespec/review-and-test-runner`.

The author of a PR cannot approve their own PR on GitHub: in a one-person repository a required approval can only be bypassed by an admin.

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
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | változók | mindkét PR-kör, ha a kódelemző a Sonar-plugin, és `Sonar mode in CI: remote` | a Sonar-szerver, az állandó projekt-kulcs, és a szervezet, ha a szerver kéri (SonarCloud) |
| `SONAR_TOKEN` | titok | mindkét PR-kör, ha a kódelemző a Sonar-plugin, és `Sonar mode in CI: remote` | a Sonar-szerver tokenje |
| `TESTDINO_TOKEN` | titok | `github-test-management` | a teszt-menedzser tokenje |

**A helyőrzők:** `<az-alespec-repó-url>` (a keret-repó), `<prompt-nyelv>` / `<projekt-nyelv>` (a telepítésed nyelvpárja — `hu` vagy `en`, ahogy az `alespec-install.json`-ban áll), a teszt-menedzsment mintában pedig a deploy parancsa és a Playwright-projekt. A minták telepítő lépése a keretet a fő ágáról telepíti; rögzített verzióhoz lásd a `github-pr-round.example.yml` megjegyzését. Az `antigravity`-minta `npm ci` lépése a projekt saját függőségeinek példája — cseréld a sajátodra.

**Branch protection — az emberi jóváhagyás.** A PR köre nem olvaszt be: a zöld `alespec/review-and-test-runner` pipával zár, és a PR-t ember olvasztja be. Hogy a beolvasztáshoz a pipa **és** egy emberi jóváhagyás is kelljen, azt a repóban kell beállítani, nem a workflow-ban (*Settings → Branches* vagy *Rules → Rulesets*, egy szabály a fő ágra): **A spec / terv külső review-ja:** a minták csak a fő ágra nyitott PR-en futnak (`branches: [<PR target branch>]`); a review-PR a ciklus ágára megy, és nem indít kört. Hogy a szerzőn kívül valaki elfogadta-e, a keret ellenőrzi (a fázis enélkül nem zár) — a ciklus-ágakra (`feature/*`) tett, kötelező jóváhagyást kérő ágvédelem a saját beolvasztást ki is zárja.

- **Require a pull request before merging** → **Required approvals:** legalább 1 (ajánlott: 2, egy Tesztelőtől és egy Fejlesztőtől);
- **Dismiss stale pull request approvals when new commits are pushed** — a CI javító commitja előtt adott jóváhagyás nem számít;
- **Require status checks to pass** → a kötelező check: `alespec/review-and-test-runner`.

A PR szerzője a GitHubon a saját PR-jét nem hagyhatja jóvá: egyszemélyes repóban a kötelező jóváhagyást csak admin tudja megkerülni.

A kör, a titkok, a Sonar a központi CI-ben és a hibakeresés táblája: [Központosított CI](../../../docs/hu/centralized-ci.md).
