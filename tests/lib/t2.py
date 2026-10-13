"""T2 — betöltési próba: a platformok valódi CLI-je fejetlen módban betölti-e a telepített
skilleket és subagenteket, és a subagent a telepített modellel indul-e.

Esetek (a legacy sor nélkül, a négy nyelvpáron, izolált telepítésen):

- `T2/list/<platform>/<p>-<q>` — a felsorolás: a `claude`-on a `stream-json` `init`
  eseménye, máshol egy modell-kérdés; a telepített halmaz minden eleme benne van (a
  beépített ágensek mellette lehetnek). A `copilot` statikus-kontextus üzenete `fail`.
- `T2/agent/<subagent>/<platform>/<p>-<q>` — az indítás: a subagent a definíciójából vett
  jellel (az első Markdown-fejléce) felel, és a platform eseményfolyama gépi bizonyítékot ad
  a nevéről és — ahol a CLI kiírja — a ténylegesen futó modelljéről, a frontmatterhez mérve.
- `T2/codex-delegation/<subagent>/<p>-<q>` — a `codex`-en a keret skilljeinek saját
  delegáló megfogalmazásával („Start the `<név>` subagent (its installed definition, called
  by its name) …”), mert ugyanez a kérés a skill szövegéből is elágazásba futhat (2.1).
- `T2/ci/<ci-ágens>/<p>-<q>` — CI-ágensenként egy valódi skill-hívás a
  `.ci/ci-run-skill.sh`-n át (`as-create-pr`, a `gh` csonkjával és csupasz távolival); a
  verdikt a script kilépési kódja és a csonkon megnyílt PR.

Az indítás esetei egy újrapróbálást kapnak (a modell válasza nem determinisztikus: mérve
egy `as-plan-fixer` egyszer „nincs fejléc”-et felelt); mindkét futás az eredményben marad.
Hiányzó CLI → indokolt `skip` (a lezárásnál felmentés nélkül piros, `D4`).
"""

import json
import re
import shutil
import time
from pathlib import Path

from . import deps, layout, matrix, scope as scope_mod, t3core
from .cases import Case, Result
from .config import CLI, T2_JSON_FLAGS, T2_MAIN_MODEL, T2_TIMEOUT, platform_env

STATIC_CONTEXT = re.compile(r"Static context|exceed the model's usable context budget", re.IGNORECASE)

IDENTITY_TASK = ("reply with exactly two lines, without reading or searching any file and without "
                 "calling any tool: (1) the first Markdown heading (a line starting with #) of its own "
                 "agent-specific instructions — the instructions that define its role, not the "
                 "platform's general system prompt —, verbatim; (2) the exact ID of the model it is "
                 "running on")

LIST_PROMPT = ("Without reading, listing or searching any file, print the exact names of every skill "
               "and every custom subagent available to you in this session, one name per line — the "
               "skills first, then the subagents. No commentary.")

# A CI-ágens melyik platform telepítésén fut (a `command` sablonja a `claude` CLI).
CI_PLATFORM = {"claude-code": "claude", "cursor": "cursor", "copilot": "copilot",
               "antigravity": "antigravity", "command": "claude"}


def identity_prompt(agent):
    return (f"Start the `{agent}` subagent as a fresh agent (not a fork of this conversation). "
            f"Ask it to {IDENTITY_TASK}. Wait until it has replied, then print its reply verbatim "
            f"and nothing else.")


def delegation_prompt(agent):
    """A keret skilljeinek megfogalmazása (`07-validate`: „Start the `as-reviewer` subagent
    (its installed definition, called by its name), handing over to it: …”)."""
    return (f"**Start the `{agent}` subagent** (its installed definition, called by its name), "
            f"handing over to it: the instruction to {IDENTITY_TASK}. "
            f"Wait until it has replied, then print its reply verbatim and nothing else.")


# ── a telepített fa ───────────────────────────────────────────────────────────

def _frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    return m.group(1) if m else ""


def installed_model(proj, platform, agent):
    """A subagent telepített modellje (üres: nincs mező, a hívótól örököl)."""
    text = (Path(proj) / layout.agent_file(platform, agent)).read_text(encoding="utf-8")
    if platform == "codex":
        m = re.search(r'^model\s*=\s*"([^"]*)"', text, re.MULTILINE)
    else:
        m = re.search(r"^model:\s*(.+)$", _frontmatter(text), re.MULTILINE)
    return (m.group(1).strip().strip('"') if m else "")


def headings(proj, platform, agent):
    """A definíció Markdown-fejlécei (kódblokkon kívül), sorrendben."""
    text = (Path(proj) / layout.agent_file(platform, agent)).read_text(encoding="utf-8")
    out, fence = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        elif not fence:
            m = re.match(r"^#{1,4}\s+(.+?)\s*$", line)
            if m:
                out.append(m.group(1))
    return out


def installed_skills(proj, platform):
    """A telepített skillek: (mappanév, `name` mező) párok — a platformok egyik vagy másik
    néven sorolják fel (a `claude` a mappa, a `codex` a `name` szerint)."""
    out = set()
    for f in (Path(proj) / layout.SKILLS_DIR[platform]).glob("as-*/SKILL.md"):
        m = re.search(r"^name:\s*\"?([^\"\n]+)", _frontmatter(f.read_text(encoding="utf-8")), re.MULTILINE)
        out.add((f.parent.name, m.group(1).strip() if m else f.parent.name))
    return out


def norm_model(name):
    """`Claude Sonnet 5` ~ `claude-sonnet-5`; `claude-opus-4.8` ~ `claude-opus-4-8`."""
    return re.sub(r"[\s._]+", "-", name.strip().lower())


# ── a CLI hívása ──────────────────────────────────────────────────────────────

def _argv(platform, prompt):
    spec = CLI[platform]
    argv = [a.replace("{prompt}", prompt) for a in spec["argv"]]
    if "--output-format" in argv and T2_JSON_FLAGS[platform]:
        i = argv.index("--output-format")
        del argv[i:i + 2]
    if platform == "codex":
        argv[2:2] = T2_JSON_FLAGS[platform]      # `codex exec --json …`: az alparancs után
    else:
        argv += T2_JSON_FLAGS[platform]
    model = T2_MAIN_MODEL.get(platform)
    if model:
        argv += [a.replace("{model}", model) for a in spec["model_flag"]]
    return argv, spec


# A szolgáltató vagy a hálózat átmeneti hibája (mérve 2026-10-11, párhuzamos terhelésnél):
# a hívás egy szünet után megismétlődik — ez nem a keret hibája, és nem is takar el egyet.
TRANSIENT = re.compile(r"No route to host|Failed to load models|Error: \[internal\]|"
                       r"Eligibility check failed|error sending request|status\s*5\d\d|"
                       r"rate limit|overloaded", re.IGNORECASE)
TRANSIENT_TRIES = 4

# Hiányzó hitelesítés (`D4`): indokolt `skip` — a lezárásnál felmentés nélkül piros. A
# minták szándékosan szűkek: a `copilot` hálózati hibaüzenete is említi a `/login`-t.
AUTH_MISSING = re.compile(r"not logged in|please (?:run .{0,20})?log ?in\b|no api key|"
                          r"authentication required|invalid api key|HTTP 401|status(?: code)? 401",
                          re.IGNORECASE)


# Elfogyott keret (mérve 2026-10-11, `codex`: „Your workspace is out of credits”): nem a keret
# hibája, a teendő a fiók feltöltése — indokolt `skip`, felmentés nélkül piros.
# A `claude` `rate_limit_event`-je `"status":"rejected"`-del, az `agy` `RESOURCE_EXHAUSTED`-del jelzi
# (mindkettő mérve az első teljes futás közben, 2026-10-11).
QUOTA_EXHAUSTED = re.compile(r"out of credits|quota exceeded|quota reached|insufficient[_ ]quota|"
                             r"usage limit reached|hit your (?:session|usage) limit|exceeded your (?:monthly )?quota|"
                             r"RESOURCE_EXHAUSTED|"
                             r"\"rate_limit_info\":\{\"status\":\"rejected\"", re.IGNORECASE)


def auth_skip(platform, r):
    text = (r.stderr or "") + (r.stdout or "")
    if r.returncode != 0 and AUTH_MISSING.search(r.stderr or ""):
        return Result("skip", f"a `{CLI[platform]['binary']}` nincs hitelesítve ezen a gépen")
    if QUOTA_EXHAUSTED.search(text):
        return Result("skip", f"a `{CLI[platform]['binary']}` fiókjának kerete elfogyott — tölts fel, és futtasd újra")
    return None


def call(ctx, platform, proj, prompt):
    argv, spec = _argv(platform, prompt)
    env = platform_env(platform)
    for attempt in range(TRANSIENT_TRIES):
        r = ctx.run(argv, cwd=proj, env=env, timeout=T2_TIMEOUT[platform],
                    stdin_devnull=spec.get("stdin_devnull", False))
        # a `copilot` a hálózati hibánál is `0`-val lép ki — a stderr dönt
        if not TRANSIENT.search(r.stderr or ""):
            break
        if attempt + 1 < TRANSIENT_TRIES:
            ctx.log(f"[T2] átmeneti hiba — újra {30 * (attempt + 1)} s múlva")
            time.sleep(30 * (attempt + 1))
    events = []
    for line in (r.stdout or "").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
    return r, events


def final_text(platform, events, stdout):
    """A fő munkamenet záró válasza a platform eseményfolyamából."""
    if platform in ("claude", "cursor"):
        for e in reversed(events):
            if e.get("type") == "result":
                return str(e.get("result", ""))
    if platform == "antigravity":
        for e in reversed(events):
            if e.get("event") == "result":
                return str((e.get("result") or {}).get("response", ""))
    if platform == "copilot":
        for e in reversed(events):
            d = e.get("data") or {}
            if e.get("type") == "assistant.message" and not d.get("parentToolCallId") and d.get("content"):
                return str(d["content"])
    if platform == "codex":
        for e in reversed(events):
            item = e.get("item") or {}
            if e.get("type") == "item.completed" and item.get("type") == "agent_message":
                return str(item.get("text", ""))
    return stdout or ""


def agy_subagent_replies(events):
    """Az `agy` fő munkamenete gyakran nem várja meg a subagent válaszát (a `result` előbb
    jön); a subagent saját átirata a `log_uri` alatt áll — az utolsó modell-válasza onnan."""
    out = []
    for e in events:
        for s in ((e.get("step_update") or {}).get("subagent_info") or {}).get("subagents") or []:
            uri = s.get("log_uri") or ""
            if not uri.startswith("file://"):
                continue
            path = Path(uri[len("file://"):])
            last = ""
            try:
                for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                    try:
                        st = json.loads(line)
                    except ValueError:
                        continue
                    if st.get("source") == "MODEL" and st.get("content"):
                        last = st["content"]
            except OSError:
                continue
            if last and last not in out:
                out.append(last)
    return out


def evidence(platform, events, agent):
    """(a futott subagent neve vagy None, a futó modellje vagy None) a CLI eseményeiből."""
    name = model = None
    if platform == "claude":
        # a név a `task_started` eseményből, a modell a záró `result` `modelUsage`-éből (a
        # subagent üzenetei nem mindig jönnek a folyamban); a fő munkamenet modellje kimarad
        main = next((e.get("model") for e in events if e.get("subtype") == "init"), None)
        for e in events:
            if e.get("type") == "system" and e.get("subtype") == "task_started" and e.get("subagent_type"):
                name = e["subagent_type"]
            if e.get("type") == "result":
                used = [m for m in (e.get("modelUsage") or {}) if m != main]
                model = used[0] if len(used) == 1 else (",".join(used) if used else None)
    elif platform == "copilot":
        for e in events:
            d = e.get("data") or {}
            if e.get("type") in ("subagent.started", "subagent.selected"):
                name = d.get("agentName") or name
            if e.get("type") == "subagent.completed":
                name = d.get("agentName") or name
                model = d.get("model") or model
    elif platform == "cursor":
        for e in events:
            t = ((e.get("tool_call") or {}).get("taskToolCall") or {}).get("args") or {}
            st = (t.get("subagentType") or {}).get("custom") or {}
            if st.get("name"):
                name, model = st["name"], t.get("model") or model
    elif platform == "antigravity":
        for e in events:
            su = ((e.get("step_update") or {}).get("subagent_info") or {}).get("subagents") or []
            for s in su:
                if s.get("type_name"):
                    name = s["type_name"]
    return name, model


def model_matches(platform, want, got):
    """A telepített modell és a ténylegesen futó egyezik-e (ahol a CLI kiírja)."""
    if not want or want in ("auto", "inherit") or got is None:
        return True
    w, g = norm_model(want), norm_model(got)
    if "," in g:
        return any(model_matches(platform, want, x) for x in got.split(","))
    if platform == "cursor":
        # a Cursor a gondolkodási szintet a névben hordozza (`claude-opus-5-5-high`)
        return g == w or w.startswith(g) or g.startswith(w)
    return g == w or g.startswith(w)


# ── az esetek ─────────────────────────────────────────────────────────────────

def _skip_if_missing(platform):
    binary = CLI[platform]["binary"]
    if not shutil.which(binary):
        return Result("skip", f"a `{binary}` CLI nincs telepítve ezen a gépen")
    return None


def _install(ctx, combo, install_args=()):
    proj = ctx.workdir / "proj"
    t3core.materialise("fixture", combo, proj, install_args=install_args)
    return proj


def _list_case(combo):
    def run(ctx):
        skip = _skip_if_missing(combo.platform)
        if skip:
            return skip
        try:
            proj = _install(ctx, combo)
        except RuntimeError as exc:
            return Result("fail", str(exc))
        want_skills = installed_skills(proj, combo.platform)
        want_agents = set(deps.agents())
        r, events = call(ctx, combo.platform, proj, LIST_PROMPT)
        skip = auth_skip(combo.platform, r)
        if skip:
            return skip
        if STATIC_CONTEXT.search((r.stdout or "") + (r.stderr or "")):
            return Result("fail", "a platform statikus kontextusa túl nagy (a keret fájljai statikusan töltődnek)")
        if combo.platform == "claude":
            init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
            seen = set(init.get("skills") or []) | set(init.get("slash_commands") or []) | set(init.get("agents") or [])
            where = "az `init` eseményből"
        else:
            seen = set(re.findall(r"[A-Za-z0-9][A-Za-z0-9_-]+", final_text(combo.platform, events, r.stdout)))
            where = "a felsorolásból"
        missing = sorted([d for d, n in want_skills if d not in seen and n not in seen]
                         + [a for a in want_agents if a not in seen])
        if missing:
            ctx.log("hiányzik: " + ", ".join(missing))
            return Result("fail", f"{len(missing)} telepített elem hiányzik {where} — {', '.join(missing[:5])}")
        return Result("pass")
    return run


def _agent_case(combo, agent, prompt_fn):
    def run(ctx):
        skip = _skip_if_missing(combo.platform)
        if skip:
            return skip
        try:
            proj = _install(ctx, combo)
        except RuntimeError as exc:
            return Result("fail", str(exc))
        heads = headings(proj, combo.platform, agent)
        want_heading = heads[0] if heads else ""
        want_model = installed_model(proj, combo.platform, agent)
        r, events = call(ctx, combo.platform, proj, prompt_fn(agent))
        skip = auth_skip(combo.platform, r)
        if skip:
            return skip
        if STATIC_CONTEXT.search((r.stdout or "") + (r.stderr or "")):
            return Result("fail", "a platform statikus kontextusa túl nagy (a keret fájljai statikusan töltődnek)")
        text = final_text(combo.platform, events, r.stdout)
        if combo.platform == "antigravity":
            text = "\n".join([text] + agy_subagent_replies(events))
        name, model = evidence(combo.platform, events, agent)
        ctx.log(f"[T2] fejléc: {want_heading!r} · telepített modell: {want_model or '—'} · "
                f"esemény: név={name} modell={model}")
        problems = []
        low = text.lower()
        # A kilét jele az első fejléc. Ahol a CLI gépi bizonyítékot ad a subagent nevéről, a
        # definíció bármelyik fejléce elég: az `agy` subagentje az első helyett gyakran egy
        # beljebb lévőt idéz (mérve 2026-10-11) — a definíció betöltését ez is bizonyítja.
        first = bool(want_heading) and want_heading.lower() in low
        other = name == agent and any(len(h) >= 5 and h.lower() in low for h in heads)
        # A `copilot` subagentje a saját utasításainak idézését néha bizalmasként elutasítja
        # (mérve 2026-10-11); ott a CLI `subagent.completed` eseménye a nevet és a definíció
        # szerint kiválasztott modellt is gépi tényként adja — ez maga a kilét bizonyítéka.
        machine = (combo.platform == "copilot" and name == agent and model is not None
                   and bool(want_model) and model_matches(combo.platform, want_model, model))
        if not (first or other or machine):
            problems.append(f"a válaszban nincs a subagent fejléce ({want_heading!r})")
        if name is not None and name != agent:
            problems.append(f"más subagent indult: {name}")
        if combo.platform in ("claude", "copilot", "cursor", "antigravity") and name is None:
            problems.append("az eseményfolyamban nincs subagent-indítás")
        if not model_matches(combo.platform, want_model, model):
            problems.append(f"a subagent modellje {model} (telepítve: {want_model})")
        if combo.platform == "codex" and want_model and want_model not in text:
            problems.append(f"a subagent nem a telepített modellt nevezi meg ({want_model})")
        if problems:
            for p in problems:
                ctx.log("✗ " + p)
            return Result("fail", " · ".join(problems)[:400])
        return Result("pass")
    return run


def _ci_case(agent, p, q):
    platform = CI_PLATFORM[agent]

    def run(ctx):
        skip = _skip_if_missing(platform)
        if skip:
            return skip
        for attempt in range(TRANSIENT_TRIES):
            result, r = _ci_attempt(ctx, attempt)
            if r is None or not TRANSIENT.search(r.stderr or "") or attempt + 1 == TRANSIENT_TRIES:
                return result
            ctx.log(f"[T2] átmeneti hiba — újra {30 * (attempt + 1)} s múlva, friss kiinduló állapotból")
            time.sleep(30 * (attempt + 1))
        return result

    def _ci_attempt(ctx, attempt):
        combo = matrix.Combo(platform, p, q, agent)
        proj = ctx.workdir / f"proj{attempt}"
        remote = ctx.workdir / f"origin{attempt}.git"
        extra = ("--ci-agent-permissions", "skip") if agent == "antigravity" else ()
        try:
            meta = t3core.materialise("after-08", combo, proj, remote_dir=remote, install_args=extra)
            from .t3cases import pr_mode
            env = dict(platform_env(platform))
            env.update(t3core.GIT_ENV)
            env.update(pr_mode(ctx, proj, meta, combo, ctx.workdir))
        except RuntimeError as exc:
            return Result("fail", f"a kiinduló állapot nem áll elő: {exc}"), None
        # a `claude-code` ág szűk engedélylistája a projekt bővítésével (`AS_CI_ALLOWED_TOOLS`)
        env["AS_CI_ALLOWED_TOOLS"] = "Bash(gh *),Bash(git push*),Bash(git branch*),Bash(git remote*),Bash(git checkout*)"
        r = ctx.run(["bash", ".ci/ci-run-skill.sh", "as-create-pr", meta["cycle"]], cwd=proj, env=env,
                    timeout=T2_TIMEOUT[platform] * 2, stdin_devnull=True)
        state = Path(str(remote) + ".gh-stub.json")
        prs = json.loads(state.read_text())["prs"] if state.is_file() else []
        problems = []
        if r.returncode != 0:
            problems.append(f"a `ci-run-skill.sh` kilépési kódja {r.returncode}")
        if not any(pr.get("state") == "OPEN" for pr in prs):
            problems.append("a csonkon nem nyílt PR")
        if problems:
            return (auth_skip(platform, r) or Result("fail", " · ".join(problems))), r
        return Result("pass"), r
    return run


def catalog():
    return {"skills": set(deps.skills()), "agents": set(deps.agents()),
            "platforms": set(scope_mod.behaviour_platforms()), "ci_agents": set(matrix.ci_agents())}


def cases(scope, selection):
    out = []
    platforms = [p for p in scope_mod.behaviour_platforms()
                 if selection.allows_platform(p) and (scope.full or not scope.t2_platforms or p in scope.t2_platforms)]
    agents = sorted(a for a in (set(deps.agents()) if scope.full else scope.t2_agents))
    for platform in platforms:
        for p, q in selection.lang_pairs():
            combo = matrix.Combo(platform, p, q)
            tags = {"platform": platform, "langs": f"{p}-{q}"}
            if scope.full or scope.t2_skills or scope.t2_agents:
                out.append(Case(id=f"T2/list/{platform}/{p}-{q}", layer="T2", run=_list_case(combo),
                                queue=platform, timeout=T2_TIMEOUT[platform] + 120, tags=tags))
            for agent in agents:
                out.append(Case(id=f"T2/agent/{agent}/{platform}/{p}-{q}", layer="T2",
                                run=_agent_case(combo, agent, identity_prompt), queue=platform, retry=1,
                                timeout=T2_TIMEOUT[platform] + 120, tags={**tags, "agent": agent}))
                if platform == "codex":
                    out.append(Case(id=f"T2/codex-delegation/{agent}/{p}-{q}", layer="T2",
                                    run=_agent_case(combo, agent, delegation_prompt), queue=platform, retry=1,
                                    timeout=T2_TIMEOUT[platform] + 120, tags={**tags, "agent": agent}))
    if scope.ci or scope.full:
        for agent in matrix.ci_agents():
            platform = CI_PLATFORM[agent]
            if not selection.allows_platform(platform):
                continue
            for p, q in selection.lang_pairs():
                out.append(Case(id=f"T2/ci/{agent}/{p}-{q}", layer="T2", run=_ci_case(agent, p, q),
                                queue=platform, retry=1, timeout=T2_TIMEOUT[platform] * 2 + 180,
                                tags={"platform": platform, "ci_agent": agent, "langs": f"{p}-{q}"}))
    return out
