"""Real C++20 compilation & execution verifier using w64devkit GCC or system g++."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


DEFAULT_W64DEVKIT_GPP = Path(
    r"d:\explore\hackathons\santa-2026-evolve\tools\cpp\w64devkit\bin\g++.exe"
)


def find_cpp_compiler() -> Path | None:
    """Locate a working C++20 g++ compiler (w64devkit preferred, then PATH)."""
    env_bin = os.environ.get("DISTILL_GPP", "").strip()
    if env_bin and Path(env_bin).exists():
        return Path(env_bin)
    if DEFAULT_W64DEVKIT_GPP.exists():
        return DEFAULT_W64DEVKIT_GPP
    which = shutil.which("g++")
    return Path(which) if which else None


@dataclass
class CppVerificationResult:
    passed: bool
    compiled: bool
    compiler_path: str
    exit_code: int
    stdout: str
    stderr: str
    compile_ms: float
    run_ms: float
    error: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def verify_cpp20_program(
    cpp_source: str,
    *,
    compiler: Path | None = None,
    std: str = "c++20",
    timeout_s: float = 10.0,
) -> CppVerificationResult:
    """Compile a self-contained C++20 program and execute its built-in assertions."""
    gpp = compiler or find_cpp_compiler()
    if gpp is None or not gpp.exists():
        return CppVerificationResult(
            passed=False,
            compiled=False,
            compiler_path="",
            exit_code=-1,
            stdout="",
            stderr="",
            compile_ms=0.0,
            run_ms=0.0,
            error="C++20 compiler (g++) not found",
        )

    with tempfile.TemporaryDirectory(prefix="distill_cpp_") as tmpdir:
        tmp = Path(tmpdir)
        src_path = tmp / "solution.cpp"
        exe_name = "solution.exe" if os.name == "nt" else "solution"
        exe_path = tmp / exe_name
        src_path.write_text(cpp_source, encoding="utf-8")

        env = os.environ.copy()
        env["PATH"] = f"{gpp.parent}{os.pathsep}{env.get('PATH', '')}"

        t0 = time.perf_counter()
        comp = subprocess.run(
            [str(gpp), f"-std={std}", "-O2", "-Wall", "-Wextra", str(src_path), "-o", str(exe_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=max(10.0, timeout_s),
            env=env,
            cwd=tmpdir,
        )
        compile_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        if comp.returncode != 0 or not exe_path.exists():
            return CppVerificationResult(
                passed=False,
                compiled=False,
                compiler_path=str(gpp),
                exit_code=int(comp.returncode),
                stdout=comp.stdout.strip()[:400],
                stderr=comp.stderr.strip()[:400],
                compile_ms=compile_ms,
                run_ms=0.0,
                error=f"Compilation failed ({comp.returncode}): {comp.stderr.strip()[:220]}",
            )

        t1 = time.perf_counter()
        try:
            run_proc = subprocess.run(
                [str(exe_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_s,
                env=env,
                cwd=tmpdir,
            )
        except subprocess.TimeoutExpired:
            return CppVerificationResult(
                passed=False,
                compiled=True,
                compiler_path=str(gpp),
                exit_code=124,
                stdout="",
                stderr="",
                compile_ms=compile_ms,
                run_ms=round(timeout_s * 1000.0, 2),
                error=f"Execution timed out after {timeout_s:.1f}s",
            )

        run_ms = round((time.perf_counter() - t1) * 1000.0, 2)
        ok = run_proc.returncode == 0
        return CppVerificationResult(
            passed=ok,
            compiled=True,
            compiler_path=str(gpp),
            exit_code=int(run_proc.returncode),
            stdout=run_proc.stdout.strip()[:400],
            stderr=run_proc.stderr.strip()[:400],
            compile_ms=compile_ms,
            run_ms=run_ms,
            error="" if ok else f"Runtime exit {run_proc.returncode}: {run_proc.stderr.strip()[:200]}",
        )
