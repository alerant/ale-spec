"""Az ütemező: platformonként külön sor, a sorok párhuzamosan, a soron belül is
párhuzamosan a felső határig; esetenkénti időkorlát; kemény leállítás 60 percnél."""

import json
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

from . import config
from .cases import CaseContext, ProcessRegistry, Result

# A CI-ágens melyik platform kéréskorlátján osztozik.
CI_QUEUE = {"claude-code": "claude", "command": "claude", "antigravity": "antigravity",
            "cursor": "cursor", "copilot": "copilot"}

TIMES_FILE = config.RESULTS / "case-times.json"


def queue_limit(queue):
    if queue == "local":
        return config.LOCAL_PARALLELISM
    return config.PLATFORM_PARALLELISM.get(CI_QUEUE.get(queue, queue), 4)


def _load_times():
    try:
        return json.loads(TIMES_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def estimate(cases):
    """A futás becsült ideje (s) a korábbi futásidőkből; ismeretlen esetnél a réteg
    átlaga, ennek híján az időkorlát fele. A sorok párhuzamosak → a leglassabb sor."""
    times = _load_times()
    by_layer = {}
    for cid, sec in times.items():
        by_layer.setdefault(cid.split("/", 1)[0], []).append(sec)
    per_queue = {}
    for case in cases:
        if case.id in times:
            sec = times[case.id]
        elif by_layer.get(case.layer):
            sec = sum(by_layer[case.layer]) / len(by_layer[case.layer])
        else:
            sec = (case.timeout or config.CASE_TIMEOUT[case.layer]) / 2
        per_queue.setdefault(_queue_key(case), []).append(sec)
    worst = 0.0
    for queue, secs in per_queue.items():
        worst = max(worst, sum(secs) / queue_limit(queue), max(secs))
    return worst


def _queue_key(case):
    return CI_QUEUE.get(case.queue, case.queue)


def _save_times(records):
    times = _load_times()
    for rec in records:
        if rec["status"] in ("pass", "fail") and rec.get("duration"):
            times[rec["id"]] = round(rec["duration"], 2)
    config.RESULTS.mkdir(parents=True, exist_ok=True)
    TIMES_FILE.write_text(json.dumps(times, indent=1, sort_keys=True), encoding="utf-8")


def run_all(cases, cases_dir, progress=print):
    """Lefuttatja az eseteket; a visszatérés eset-rekordok listája (a bemenet sorrendjében)."""
    started = time.monotonic()
    hard_deadline = started + config.HARD_DEADLINE_SECONDS
    registry = ProcessRegistry()
    stop = threading.Event()
    records = {c.id: None for c in cases}
    lock = threading.Lock()

    def attempt(case, n):
        log_name = case.id.replace("/", "__") + (f".retry{n}" if n else "") + ".log"
        log_path = cases_dir / log_name
        limit = case.timeout or config.CASE_TIMEOUT[case.layer]
        deadline = min(time.monotonic() + limit, hard_deadline)
        ctx = CaseContext(case, log_path, deadline, registry)
        t0 = time.monotonic()
        try:
            if stop.is_set():
                result = Result("fail", "nem futott le: a futás elérte a 60 perces határidőt")
            else:
                result = case.run(ctx)
                if not isinstance(result, Result):
                    result = Result("fail", f"az eset nem adott eredményt: {result!r}")
        except TimeoutError as exc:
            result = Result("fail", f"időtúllépés: {exc}")
        except Exception as exc:  # noqa: BLE001 — az eset hibája `fail`, nem a futtatóé
            ctx.log(traceback.format_exc())
            result = Result("fail", f"kivétel: {type(exc).__name__}: {exc}")
        if stop.is_set() and result.status == "pass" and time.monotonic() > hard_deadline:
            result = Result("fail", "a 60 perces határidő után fejeződött be")
        duration = time.monotonic() - t0
        if result.status == "fail":
            ctx.keep_workdir()
        ctx.close(result.status != "fail")
        return {"status": result.status, "reason": result.reason, "duration": duration,
                "log": log_path.relative_to(config.ROOT).as_posix() if log_path.is_relative_to(config.ROOT) else str(log_path),
                "details": result.details}

    def run_case(case):
        attempts = [attempt(case, 0)]
        n = 1
        while attempts[-1]["status"] == "fail" and n <= case.retry and not stop.is_set():
            attempts.append(attempt(case, n))
            n += 1
        final = dict(attempts[-1])
        rec = {"id": case.id, "layer": case.layer, "queue": case.queue, "tags": case.tags,
               **final, "duration": sum(a["duration"] for a in attempts)}
        if len(attempts) > 1:
            rec["attempts"] = attempts
        with lock:
            records[case.id] = rec
        mark = {"pass": "✓", "fail": "✗", "skip": "⊘"}.get(rec["status"], "?")
        progress(f"  {mark} {case.id}" + (f" — {rec['reason']}" if rec["status"] != "pass" and rec["reason"] else ""))
        return rec

    queues = {}
    for case in cases:
        queues.setdefault(_queue_key(case), []).append(case)
    pools = {q: ThreadPoolExecutor(max_workers=queue_limit(q), thread_name_prefix=f"q-{q}")
             for q in queues}
    futures = {}
    for q, items in queues.items():
        for case in items:
            futures[pools[q].submit(run_case, case)] = case

    pending = set(futures)
    while pending:
        timeout = hard_deadline - time.monotonic()
        if timeout <= 0:
            break
        done, pending = wait(pending, timeout=min(timeout, 5), return_when=FIRST_COMPLETED)
    if pending:
        stop.set()
        progress("  ✗ a futás elérte a 60 perces határidőt — a futó esetek leállnak")
        registry.kill_all()
        for pool in pools.values():
            pool.shutdown(wait=False, cancel_futures=True)
        wait(pending, timeout=30)
    for pool in pools.values():
        pool.shutdown(wait=True, cancel_futures=True)

    out = []
    for case in cases:
        rec = records[case.id]
        if rec is None:
            rec = {"id": case.id, "layer": case.layer, "queue": case.queue, "tags": case.tags,
                   "status": "fail", "duration": 0.0, "log": None, "details": {},
                   "reason": "nem futott le: a futás elérte a 60 perces határidőt"}
        out.append(rec)
    _save_times(out)
    return out, time.monotonic() - started, stop.is_set()
