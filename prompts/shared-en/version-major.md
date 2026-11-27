<!-- Source note: the MAJOR signals of the version step of the product.
     Inlined by the 02 and 03a skills. Edit it in one place. -->
**The version step is mechanical by default** — a normal cycle → `MINOR`, a bugfix cycle → `PATCH` (bumped by `version-bump.py` on the merge branch); a support-code cycle (only test support code changed) does not bump. **The framework neither computes nor decides a `MAJOR`: on seeing a signal it ASKS**. If **any** of the signals below holds, you **must ask** — in a single question, with a proposal and a reason (principle 3):

| Signal | Where it can be read | Why it breaks |
|---|---|---|
| **removing** a contract element (endpoint, field, enum, error code) | the `DoD` item of the spec checking the removal ban | the old caller breaks |
| the **removing cycle of a compatibility version** | the removal item of the roadmap | the contract phase itself is the break |
| **a contract change without keeping the old version** | the contract `DoD` pair of the spec; the `<sec:schema_artifacts>` section of the plan | there is no compatibility version next to it |
| **a destructive schema migration** | the `<sec:planned_changes>` / `<sec:config_build_changes>` section of the plan | a break at the data level |

**Not a signal:** a breaking interface if the old version stays next to it (in-app versioning) — there `MINOR` is enough.

- **An approved `MAJOR`** → `**<field:f_version_step>:** major` goes into the header of `plan.md`; the field is written by `03a`. If the decision was already made in `02`, `02` writes it into `plan-input-from-prev.md` (IP1), and `03a` takes it over from there — **it does not ask again**.
- **A rejected proposal** → the field is left out; one line of the decision goes, in `02`, into `plan-input-from-prev.md`, in `03a`, into the `<sec:risks_and_decisions>` section, so that the next phase does not ask again.
- **Without a signal there is no question**, and the field is left out. Write no other value (`minor`, `patch`): `version-bump.py` only interprets `major`, and rejects everything else with `exit 2`.
