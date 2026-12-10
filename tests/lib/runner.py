"""The scheduler: the local layers (`local`) and the end-to-end run (`e2e`) in separate queues,
the queues in parallel, and in parallel within a queue up to the limit; a timeout per case; a hard
stop at 60 minutes."""

import json
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

from . import config
from .cases import CaseContext, ProcessRegistry, Result

TIMES_FILE = config.RESULTS / "case-times.json"


def queue_limit(queue):
    if queue == "local":
        return config.LOCAL_PARALLELISM
    return config.E2E_PARALLELISM


def _load_times():
    try:
        return json.loads(TIMES_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def estimate(cases):
    """The run's estimated time (s) from earlier run times; for an unknown case the layer's
    average, failing that half the timeout. The queues run in parallel → the slowest queue."""
    times = _load_times()
    by_layer = {}
    for cid, sec in times.items():
        by_layer.setdefault(cid.split("/", 1)[0], []).append(sec)
    per_queue = {}
    chain = [c for c in cases if c.queue == "e2e"]
    worst = _critical_path(chain, times) if chain else 0.0
    for case in cases:
        if case.queue == "e2e":
            continue
        if case.id in times:
            sec = times[case.id]
        elif by_layer.get(case.layer):
            sec = sum(by_layer[case.layer]) / len(by_layer[case.layer])
        else:
            sec = (case.timeout or config.CASE_TIMEOUT[case.layer]) / 2
        per_queue.setdefault(case.queue, []).append(sec)
    for queue, secs in per_queue.items():
        worst = max(worst, sum(secs) / queue_limit(queue), max(secs))
    return worst


def _critical_path(cases, times):
    """The end-to-end run's time: the longest path along the steps' `after` chain (a step waits
    for its parent); a step not measured yet counts as `config.E2E_STEP_ESTIMATE`."""
    by_id = {c.id: c for c in cases}
    memo = {}

    def finish(cid):
        if cid not in memo:
            case = by_id[cid]
            parent = case.tags.get("after", "")
            own = times.get(cid, 0.0 if parent in ("", "*") else config.E2E_STEP_ESTIMATE)
            before = finish(parent) if parent in by_id else 0.0
            memo[cid] = before + own
        return memo[cid]

    return max((finish(c.id) for c in cases), default=0.0)


def _save_times(records):
    times = _load_times()
    for rec in records:
        if rec["status"] not in ("pass", "fail") or not rec.get("duration"):
            continue
        if rec["queue"] == "e2e":
            # a step case also waits for its parent: its own time is the CLI call's; the total is not a step
            own = (rec.get("details") or {}).get("seconds")
            if rec["tags"].get("after") == "*" or (own is None and rec["tags"].get("after")):
                continue
            times[rec["id"]] = round(own if own is not None else rec["duration"], 2)
        else:
            times[rec["id"]] = round(rec["duration"], 2)
    config.RESULTS.mkdir(parents=True, exist_ok=True)
    TIMES_FILE.write_text(json.dumps(times, indent=1, sort_keys=True), encoding="utf-8")


def run_all(cases, cases_dir, progress=print):
    """Runs the cases; returns a list of case records (in the order of the input)."""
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
                result = Result("fail", "did not run: the run reached the 60-minute deadline")
            else:
                result = case.run(ctx)
                if not isinstance(result, Result):
                    result = Result("fail", f"the case returned no result: {result!r}")
        except TimeoutError as exc:
            result = Result("fail", f"timeout: {exc}")
        except Exception as exc:  # noqa: BLE001 — the case's error is a `fail`, not the runner's
            ctx.log(traceback.format_exc())
            result = Result("fail", f"exception: {type(exc).__name__}: {exc}")
        if stop.is_set() and result.status == "pass" and time.monotonic() > hard_deadline:
            result = Result("fail", "finished after the 60-minute deadline")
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
        queues.setdefault(case.queue, []).append(case)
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
        progress("  ✗ the run reached the 60-minute deadline — the running cases are stopped")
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
                   "reason": "did not run: the run reached the 60-minute deadline"}
        out.append(rec)
    _save_times(out)
    return out, time.monotonic() - started, stop.is_set()
