"""Az eset-modell, a futtatási környezet és a rétegek regisztere.

Egy réteg-modul (`t0.py`, `t1.py`, `t1p.py`, `t2.py`, `t3.py`) egy
`cases(scope, selection) -> list[Case]` függvényt ad. Minden eset a saját ideiglenes
másolatában fut (`ctx.workdir`), így a párhuzamos esetek nem írják egymás fájljait.
"""

import importlib
import os
import shutil
import signal
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

LAYER_MODULES = {"T0": "t0", "T1": "t1", "T1p": "t1p", "T2": "t2", "T3": "t3", "E2E": "e2e"}


@dataclass
class Result:
    status: str                    # pass | fail | skip
    reason: str = ""
    details: dict = field(default_factory=dict)


@dataclass
class Case:
    id: str                        # pl. `T0/install/claude/hu-en/isolated`
    layer: str                     # T0 | T1 | T1p | T2 | T3 | E2E
    run: Callable                  # run(ctx) -> Result
    queue: str = "local"           # `local` vagy a platform neve (a T2–T3 sora)
    timeout: Optional[int] = None  # alapból a `config.CASE_TIMEOUT[layer]`
    retry: int = 0                 # a T3 egy újrapróbálást kap
    tags: dict = field(default_factory=dict)


class CaseContext:
    """Egy eset futása: ideiglenes munkamappa, napló, határidő, gyerekfolyamatok."""

    def __init__(self, case, log_path, deadline, registry):
        self.case = case
        self.log_path = log_path
        self.deadline = deadline
        self._registry = registry
        self._tmp = None
        self._log = open(log_path, "a", encoding="utf-8")

    # ── munkamappa ──
    @property
    def workdir(self):
        if self._tmp is None:
            self._tmp = Path(tempfile.mkdtemp(prefix="alespec-ft-"))
        return self._tmp

    def keep_workdir(self):
        """A bukott eset mappája megmarad a hibakereséshez (a napló megnevezi)."""
        if self._tmp is not None:
            self.log(f"[munkamappa megtartva: {self._tmp}]")
            self._tmp_keep = True

    def close(self, success):
        self._log.close()
        if self._tmp is not None and success and not getattr(self, "_tmp_keep", False):
            shutil.rmtree(self._tmp, ignore_errors=True)

    # ── napló ──
    def log(self, text):
        self._log.write(text.rstrip("\n") + "\n")
        self._log.flush()

    def remaining(self):
        return max(1.0, self.deadline - time.monotonic())

    # ── parancs ──
    def run(self, argv, cwd=None, env=None, input=None, timeout=None, stdin_devnull=False):
        """Gyerekfolyamat a határidőn belül; a kimenet a naplóba is. Időtúllépésnél a
        teljes folyamatcsoport leáll, és `TimeoutError` jön."""
        limit = min(timeout or self.remaining(), self.remaining())
        self.log(f"$ {' '.join(map(str, argv))}" + (f"   (cwd={cwd})" if cwd else ""))
        stdin = subprocess.PIPE if input is not None else (subprocess.DEVNULL if stdin_devnull else None)
        proc = subprocess.Popen(list(map(str, argv)), cwd=cwd, env=env, stdin=stdin,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                start_new_session=True)
        self._registry.add(proc)
        try:
            out, err = proc.communicate(input=input, timeout=limit)
        except subprocess.TimeoutExpired:
            _kill_group(proc)
            out, err = proc.communicate()
            self.log(out or "")
            self.log(err or "")
            raise TimeoutError(f"időtúllépés ({limit:.0f} s): {' '.join(map(str, argv))[:200]}")
        finally:
            self._registry.discard(proc)
        if out:
            self.log(out)
        if err:
            self.log("[stderr]\n" + err)
        self.log(f"[rc={proc.returncode}]")
        return subprocess.CompletedProcess(argv, proc.returncode, out, err)


def _kill_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


class ProcessRegistry:
    """A futó gyerekfolyamatok — a 60 perces leállításnál mind leáll."""

    def __init__(self):
        import threading
        self._lock = threading.Lock()
        self._procs = set()

    def add(self, proc):
        with self._lock:
            self._procs.add(proc)

    def discard(self, proc):
        with self._lock:
            self._procs.discard(proc)

    def kill_all(self):
        with self._lock:
            procs = list(self._procs)
        for proc in procs:
            _kill_group(proc)


def layer_module(layer):
    """A réteg modulja, vagy `None`, ha még nincs megírva."""
    name = LAYER_MODULES[layer]
    try:
        return importlib.import_module(f"lib.{name}")
    except ModuleNotFoundError as exc:
        if exc.name == f"lib.{name}":
            return None
        raise


def collect(scope, selection):
    """A hatókör esetei rétegenként; a hiányzó réteg-modul a listában jelölve."""
    out, missing = [], []
    for layer in ("T0", "T1", "T1p", "T2", "T3", "E2E"):
        if layer not in scope.layers:
            continue
        module = layer_module(layer)
        if module is None:
            missing.append(layer)
            continue
        out.extend(module.cases(scope, selection))
    return out, missing
