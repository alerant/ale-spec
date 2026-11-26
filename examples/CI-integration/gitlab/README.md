# GitLab CI/CD sample

**How to use:** copy [`gitlab-pr-round.example.yml`](gitlab-pr-round.example.yml) into the `.gitlab-ci.yml` of your project (or merge its jobs into yours), fill in the `<…>` placeholders, set the CI/CD variables below, and commit it. The installer does not copy this file and never overwrites your pipeline. Install the framework with `--git-provider gitlab` — locally and in the pipeline too —, so the `.ci/` entry points know the provider without an `AS_PROVIDER` variable.

| file | when to use it |
|---|---|
| [`gitlab-pr-round.example.yml`](gitlab-pr-round.example.yml) | the merge request round with the `claude-code` CI agent (`--ci-agent claude-code`), in a merge request pipeline (`$CI_PIPELINE_SOURCE == "merge_request_event"`) |

**The runner image** needs `git`, Python (at least 3.9), the CLI of the agent, **`glab`** (every GitLab call of the entry points — the status check, finding the MR, the MR comment — goes through it), and the build and test tools of your project — with the dependencies of the project installed (the placeholder line at the end of the `before_script`, e.g. `poetry install --no-interaction`): the validation runs the project's tests, and without them it stops with an environment error.

**CI/CD variables** (*Settings → CI/CD → Variables*):

| name | kind | what it is |
|---|---|---|
| `GITLAB_TOKEN` | masked variable | a **project access token** (*Settings → Access tokens*), at least the Developer role, scopes `api` and `write_repository`: the status check, the MR comment, and the push of the evidence and the fix commits onto the MR branch. `CI_JOB_TOKEN` is not enough — it cannot post a commit status or an MR comment, and cannot push by default. If the MR branches are not protected, do not mark the variable protected either |
| `ANTHROPIC_API_KEY` | masked variable | the key of the `claude-code` agent |
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | variables | if the code analyzer is the Sonar plugin and `Sonar mode in CI: remote`: the Sonar server, the constant project key, and the organization if the server asks for it |
| `SONAR_TOKEN` | masked variable | if the code analyzer is the Sonar plugin and `Sonar mode in CI: remote`: the token of the Sonar server |

**A self-managed GitLab:** the sample sets `GITLAB_HOST` to the address of the instance (`$CI_SERVER_URL`), so `glab` talks to it; with an own certificate, make the CA trusted in the runner image (or use the `ca_cert` setting of `glab`). On the developer's machine `glab auth login --hostname <host>` does the same once.

**The push target.** The checkout of a GitLab job comes with `CI_JOB_TOKEN`, which cannot push: the `before_script` of the sample points `origin` at the project with `GITLAB_TOKEN` (a masked variable is masked in the job log too). The evidence commit carries `[skip ci]`, so its push starts no new pipeline.

**The red check if the job died.** The `alespec-red-check` job (`when: always`, a later stage) posts a red check with `--only-if-missing` — a green one already posted is not overwritten.

**Merging — the human decision.** The round does not merge: it ends with the green `alespec/review-and-test-runner` commit status, and a human merges the MR. That the merge needs it is set in the project, not in the pipeline (*Settings → Merge requests*):

- **Pipelines must succeed** — a merge request can only be merged with a green pipeline; the commit status of the round belongs to the pipeline of the commit; The external review MR of a spec / plan (to the cycle branch) gets a job too, and the runner exits green at once — so do not add a target-branch filter to `rules`, or the review MR could not be merged.
- **Merge request approvals** (where your GitLab edition has them): at least 1 approval (recommended: 2, one from a Tester and one from a Developer), and **Remove all approvals when commits are added to the source branch** — an approval given before the CI's fix commit does not count;
- protect the main branch (*Settings → Repository → Protected branches*): nobody pushes to it directly.

The description of the round, the secrets, Sonar in the central CI and the troubleshooting table: [Centralized CI](../../../docs/en/centralized-ci.md).

---

# GitLab CI/CD minta

**Használat:** másold a [`gitlab-pr-round.example.yml`](gitlab-pr-round.example.yml)-t a projekted `.gitlab-ci.yml`-jébe (vagy illeszd a jobjait a tiédbe), töltsd ki a `<…>` helyőrzőket, állítsd be a lenti CI/CD-változókat, és commitold. A telepítő ezt a fájlt nem másolja, és a pipeline-odat soha nem írja felül. A keretet `--git-provider gitlab`-bal telepítsd — helyben és a pipeline-ban is —, így a `.ci/` belépők `AS_PROVIDER` változó nélkül is tudják a szolgáltatót.

| fájl | mikor |
|---|---|
| [`gitlab-pr-round.example.yml`](gitlab-pr-round.example.yml) | a merge request köre a `claude-code` CI-ágenssel (`--ci-agent claude-code`), merge request pipeline-ban (`$CI_PIPELINE_SOURCE == "merge_request_event"`) |

**A futtatókép** tartalmazza a `git`-et, a Pythont (legalább 3.9), az ágens CLI-jét, a **`glab`**-ot (a belépők minden GitLab-hívása — a pipa, az MR keresése, az MR-komment — ezen megy át), és a projekted build- és teszt-eszközeit — a projekt függőségeit telepítve (a `before_script` végén a helyőrző sor, pl. `poetry install --no-interaction`): a validálás a projekt tesztjeit futtatja, és nélkülük környezeti hibával megáll.

**CI/CD-változók** (*Settings → CI/CD → Variables*):

| név | fajta | mi ez |
|---|---|---|
| `GITLAB_TOKEN` | maszkolt változó | **projekt-token** (*Settings → Access tokens*), legalább Developer szerep, `api` és `write_repository` hatókör: a pipa, az MR-komment, és a bizonyíték meg a javító commitok push-a az MR ágára. A `CI_JOB_TOKEN` nem elég — nem ír commit-státuszt és MR-kommentet, és alapból nem pusholhat. Ha az MR ágai nem védettek, a változót se jelöld védettnek |
| `ANTHROPIC_API_KEY` | maszkolt változó | a `claude-code` ágens kulcsa |
| `SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` | változók | ha a kódelemző a Sonar-plugin, és `Sonar mode in CI: remote`: a Sonar-szerver, az állandó projekt-kulcs, és a szervezet, ha a szerver kéri |
| `SONAR_TOKEN` | maszkolt változó | ha a kódelemző a Sonar-plugin, és `Sonar mode in CI: remote`: a Sonar-szerver tokenje |

**Saját üzemeltetésű GitLab:** a minta a `GITLAB_HOST`-ot a példány címére állítja (`$CI_SERVER_URL`), így a `glab` azzal beszél; saját tanúsítványnál a CA legyen megbízható a futtatóképben (vagy a `glab` `ca_cert` beállítása). A fejlesztő gépén ugyanezt egyszer a `glab auth login --hostname <host>` végzi.

**A push-cél.** A GitLab-job checkoutja a `CI_JOB_TOKEN`-nel jön, az nem pusholhat: a minta `before_script`-je az `origin`-t a `GITLAB_TOKEN`-nel a projektre állítja (a maszkolt változó a job-logban is maszkolt). A bizonyíték-commit `[skip ci]`-t visel, így a push-a nem indít új pipeline-t.

**A piros pipa, ha a job elszállt.** Az `alespec-red-check` job (`when: always`, egy későbbi stage) `--only-if-missing`-gel tesz ki piros pipát — a már kint lévő zöldet nem írja felül.

**A beolvasztás — az emberi döntés.** A kör nem olvaszt be: a zöld `alespec/review-and-test-runner` commit-státusszal zár, és az MR-t ember olvasztja be. Hogy a beolvasztáshoz ez kelljen, azt a projektben kell beállítani, nem a pipeline-ban (*Settings → Merge requests*):

- **Pipelines must succeed** — merge request csak zöld pipeline-nal olvasztható be; a kör commit-státusza a commit pipeline-jához tartozik; A spec / terv külső review-MR-je (a ciklus ágára) is kap jobot, és a futtató azonnal zölden kilép — ezért ne tegyetek cél-ág szűrést a `rules`-ba, mert a review-MR nem volna beolvasztható.
- **Merge request approvals** (ahol a GitLab-kiadásod tudja): legalább 1 jóváhagyás (ajánlott: 2, egy Tesztelőtől és egy Fejlesztőtől), és **Remove all approvals when commits are added to the source branch** — a CI javító commitja előtt adott jóváhagyás nem számít;
- a fő ág védett legyen (*Settings → Repository → Protected branches*): közvetlenül senki nem pushol rá.

A kör, a titkok, a Sonar a központi CI-ben és a hibakeresés táblája: [Központosított CI](../../../docs/hu/centralized-ci.md).
