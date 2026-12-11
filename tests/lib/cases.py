"""The case model, the run context and the register of the layers.

A layer module (`t0.py`, `t1.py`, `t1p.py`, `e2e.py`) provides a
`cases(selection) -> list[Case]` function. Every case runs in its own temporary
copy (`ctx.workdir`), so parallel cases do not write each other's files.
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

LAYERS = ("T0", "T1", "T1p", "E2E")
LAYER_MODULES = {"T0": "t0", "T1": "t1", "T1p": "t1p", "E2E": "e2e"}


@dataclass
class Result:
    status: str                    # pass | fail | skip
    reason: str = ""
    details: dict = field(default_factory=dict)


@dataclass
class Case:
    id: str                        # e.g. `T0/install/claude/hu-en/isolated`
    layer: str                     # T0 | T1 | T1p | E2E
    run: Callable                  # run(ctx) -> Result
    queue: str = "local"           # `local`, or `e2e` (the end-to-end steps)
    timeout: Optional[int] = None  # `config.CASE_TIMEOUT[layer]` by default
    retry: int = 0                 # this many retries after a failure (none by default)
    tags: dict = field(default_factory=dict)


class CaseContext:
    """One case's run: temporary work folder, log, deadline, child processes."""

    def __init__(self, case, log_path, deadline, registry):
        self.case = case
        self.log_path = log_path
        self.deadline = deadline
        self._registry = registry
        self._tmp = None
        self._log = open(log_path, "a", encoding="utf-8")

    # ── work folder ──
    @property
    def workdir(self):
        if self._tmp is None:
            self._tmp = Path(tempfile.mkdtemp(prefix="alespec-ft-"))
        return self._tmp

    def keep_workdir(self):
        """The failed case's folder is kept for debugging (the log names it)."""
        if self._tmp is not None:
            self.log(f"[work folder kept: {self._tmp}]")
            self._tmp_keep = True

    def close(self, success):
        self._log.close()
        if self._tmp is not None and success and not getattr(self, "_tmp_keep", False):
            shutil.rmtree(self._tmp, ignore_errors=True)

    # ── log ──
    def log(self, text):
        self._log.write(text.rstrip("\n") + "\n")
        self._log.flush()

    def remaining(self):
        return max(1.0, self.deadline - time.monotonic())

    # ── command ──
    def run(self, argv, cwd=None, env=None, input=None, timeout=None, stdin_devnull=False):
        """A child process within the deadline; the output goes to the log too. On a timeout the
        whole process group is killed, and a `TimeoutError` is raised."""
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
            raise TimeoutError(f"timeout ({limit:.0f} s): {' '.join(map(str, argv))[:200]}")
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
    """The running child processes — all of them are killed at the 60-minute stop."""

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
    """The layer's module, or `None` if it is not implemented yet."""
    name = LAYER_MODULES[layer]
    try:
        return importlib.import_module(f"lib.{name}")
    except ModuleNotFoundError as exc:
        if exc.name == f"lib.{name}":
            return None
        raise


def collect(layers, selection):
    """The cases of the layers that run; a missing layer module is marked in the list."""
    out, missing = [], []
    for layer in LAYERS:
        if layer not in layers:
            continue
        module = layer_module(layer)
        if module is None:
            missing.append(layer)
            continue
        out.extend(module.cases(selection))
    return out, missing
