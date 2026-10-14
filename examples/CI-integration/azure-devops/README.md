# Azure Pipelines

🚧 **Under development.** There is no sample file here yet: on Azure DevOps the PR handling of the framework (opening and merging the PR) is not done, so the PR round cannot close with a merge there.

The planned job, with the same structure as the GitHub sample, is in the "Run examples" part of the [Centralized CI](../../../docs/en/centralized-ci.md) page (*A full Azure Pipelines job*). The Sonar variables are the same names as on GitHub (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` as pipeline variables, `SONAR_TOKEN` as a secret variable), bound into the environment of the job.

---

# Azure Pipelines

🚧 **Fejlesztés alatt.** Mintafájl még nincs itt: Azure DevOps-on a keret PR-kezelése (a PR megnyitása és beolvasztása) nincs kész, ezért ott a PR köre nem zárulhat beolvasztással.

A tervezett job, a GitHub-mintával azonos felépítéssel, a [Központosított CI](../../../docs/hu/centralized-ci.md) oldal „Futtatási példák” részében áll (*Teljes Azure Pipelines job*). A Sonar-változók neve ugyanaz, mint GitHubon (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`, `SONAR_ORGANIZATION` pipeline-változóként, a `SONAR_TOKEN` titkos változóként), a job környezetébe kötve.
