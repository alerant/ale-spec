# cycle 01 design input from user

> **This file is Yours.** Write down here, in your own words, what you would like in this cycle:
> expectations, a sketch of the behavior, an example request/response, a process description, constraints, references, notes.
>
> **Filling it in is not mandatory** — left empty, the flow works unchanged.
> If you do write here, however, two phases read it automatically:
> - `as-write-spec` (02) — the **behavioral** content, as the starting point of `spec.md` (alongside the entry in `roadmap.md`);
> - `as-write-code-plan` (03a) — the **technical/procedural** content (commands, hosts, components, constraints) for `plan.md`.
>
> The format is not constrained: running text, a list, a table, a code snippet — anything works.
> No phase overwrites this file.

The design input of this cycle is `docs/test-LLD.md`, section 5, "Cycle 1 — Core" — read it together with section 2 (API), section 4 (rules M1-R1, M1-R2), section 6 (defaults), section 7 (tests) and section 9 (technical notes).

**The cycle builds the build system (mandatory item):** the build is not built yet, so this cycle builds it — the `planned` rows of `conventions.md`:
  1. Test execution · unit: `mvn -q test -Dgroups=unit`
  2. Test execution · integration: `mvn -q verify -Dgroups=integration`
  3. Versioning · —: `mvn -q versions:set -DnewVersion={version} -DgenerateBackupPoms=false`

The plan takes it over with `**The cycle builds the build system:** yes`.
