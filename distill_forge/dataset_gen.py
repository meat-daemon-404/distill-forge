"""Module A.1: Synthetic CoT Dataset Distillation Pipeline.

Stages:
1. SeedTaskGenerator — loads curated seed tasks or expands new self-testing tasks via LLM.
2. MultiPathSolver   — generates N diverse Chain-of-Thought + Python solutions per seed task
                       using distinct reasoning personas and temperatures.
3. AST & Execution Verifier — statically audits AST safety/complexity/canonical fingerprint,
                       then executes candidate code in an isolated Python subprocess with
                       strict timeout against every unit and edge-case assertion.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

from .llm_client import OpenAICompatClient, extract_json_object

FORBIDDEN_IMPORTS = frozenset(
    {
        "os",
        "sys",
        "subprocess",
        "shutil",
        "socket",
        "urllib",
        "http",
        "ftplib",
        "smtplib",
        "pathlib",
        "ctypes",
        "multiprocessing",
        "threading",
        "signal",
        "importlib",
        "builtins",
        "pickle",
        "marshal",
        "tempfile",
        "glob",
        "webbrowser",
    }
)

FORBIDDEN_CALLS = frozenset(
    {
        "eval",
        "exec",
        "compile",
        "open",
        "__import__",
        "input",
        "breakpoint",
        "globals",
        "locals",
        "vars",
        "getattr",
        "setattr",
        "delattr",
    }
)

SOLVER_PERSONAS: tuple[dict[str, Any], ...] = (
    {
        "name": "algorithms-first",
        "temperature": 0.4,
        "system": (
            "You are a principal algorithms engineer. First analyze the problem structure, "
            "derive optimal time and space complexity inside <think>...</think>, prove key "
            "invariants, enumerate edge cases, and then provide clean, typed Python 3 code "
            "inside a single ```python``` block."
        ),
    },
    {
        "name": "invariant-proof",
        "temperature": 0.7,
        "system": (
            "You are a formal-methods and competitive programming specialist. Inside "
            "<think>...</think>, explicitly formulate loop invariants, state transitions, "
            "and termination guarantees before writing concise, self-contained Python 3 code "
            "in a ```python``` block."
        ),
    },
    {
        "name": "edge-case-driven",
        "temperature": 0.85,
        "system": (
            "You are a reliability-focused systems engineer. Inside <think>...</think>, "
            "start from degenerate inputs (empty, single element, duplicates, overflow, "
            "disconnected components, ties), design the cleanest algorithm that handles "
            "every boundary without hacks, and output typed Python 3 in ```python```."
        ),
    },
    {
        "name": "clean-modular",
        "temperature": 0.6,
        "system": (
            "You are a Python core contributor. Inside <think>...</think>, compare at least "
            "two candidate approaches, justify the winning complexity trade-off, and implement "
            "an idiomatic, readable Python 3 solution with type hints inside ```python```."
        ),
    },
)


@dataclass
class SeedTask:
    task_id: str
    category: str
    difficulty: str
    title: str
    prompt: str
    entrypoint: str
    tests: list[str]
    tags: list[str] = field(default_factory=list)
    reference_complexity: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SeedTask":
        return cls(
            task_id=str(data["task_id"]),
            category=str(data.get("category", "algorithms")),
            difficulty=str(data.get("difficulty", "medium")),
            title=str(data.get("title", data["task_id"])),
            prompt=str(data["prompt"]),
            entrypoint=str(data["entrypoint"]),
            tests=[str(t) for t in data.get("tests", [])],
            tags=[str(t) for t in data.get("tags", [])],
            reference_complexity=str(data.get("reference_complexity", "")),
        )


@dataclass
class VerificationResult:
    passed: bool
    ast_valid: bool
    safe_imports: bool
    entrypoint_found: bool
    cyclomatic_complexity: int
    loc: int
    tests_passed: int
    tests_total: int
    runtime_ms: float
    error: str = ""
    ast_fingerprint: str = ""
    has_type_hints: bool = False
    has_docstring: bool = False
    exit_code: int = 0
    stdout: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CandidateSolution:
    task_id: str
    path_id: int
    persona: str
    category: str
    difficulty: str
    title: str
    prompt: str
    entrypoint: str
    reasoning: str
    code: str
    tests: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    reference_complexity: str = ""
    verification: VerificationResult | None = None
    model: str = "offline-curated"

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CandidateSolution":
        ver = data.get("verification")
        return cls(
            task_id=str(data["task_id"]),
            path_id=int(data.get("path_id", 0)),
            persona=str(data.get("persona", "algorithms-first")),
            category=str(data.get("category", "algorithms")),
            difficulty=str(data.get("difficulty", "medium")),
            title=str(data.get("title", data["task_id"])),
            prompt=str(data["prompt"]),
            entrypoint=str(data["entrypoint"]),
            reasoning=str(data["reasoning"]),
            code=str(data["code"]),
            tests=[str(t) for t in data.get("tests", [])],
            tags=[str(t) for t in data.get("tags", [])],
            reference_complexity=str(data.get("reference_complexity", "")),
            verification=VerificationResult(**ver) if isinstance(ver, dict) else None,
            model=str(data.get("model", "unknown")),
        )


class _Canonicalizer(ast.NodeTransformer):
    """Strip docstrings and normalize local identifier names for structural dedup."""

    def __init__(self) -> None:
        self._name_map: dict[str, str] = {}
        self._counter = 0

    def _norm(self, name: str) -> str:
        if name.startswith("__") and name.endswith("__"):
            return name
        if name not in self._name_map:
            self._counter += 1
            self._name_map[name] = f"v{self._counter}"
        return self._name_map[name]

    def visit_arg(self, node: ast.arg) -> ast.AST:
        node.arg = self._norm(node.arg)
        node.annotation = None
        return node

    def visit_Name(self, node: ast.Name) -> ast.AST:
        if isinstance(node.ctx, (ast.Store, ast.Param)):
            node.id = self._norm(node.id)
        elif node.id in self._name_map:
            node.id = self._name_map[node.id]
        return node

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        node.returns = None
        if (
            node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
        ):
            node.body = node.body[1:] or [ast.Pass()]
        return self.generic_visit(node)


def compute_cyclomatic_complexity(tree: ast.AST) -> int:
    """Compute McCabe cyclomatic complexity over an AST."""
    complexity = 1
    for node in ast.walk(tree):
        if isinstance(
            node,
            (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.With,
                ast.AsyncWith,
                ast.IfExp,
                ast.match_case,
            ),
        ):
            complexity += 1
        elif isinstance(node, ast.BoolOp):
            complexity += max(0, len(node.values) - 1)
        elif isinstance(node, ast.comprehension):
            complexity += 1 + len(node.ifs)
    return complexity


def analyze_code_ast(code: str, entrypoint: str) -> dict[str, Any]:
    """Perform static AST validation, safety checks, metrics, and canonical fingerprinting."""
    loc = sum(1 for line in code.splitlines() if line.strip() and not line.strip().startswith("#"))
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return {
            "ast_valid": False,
            "safe_imports": False,
            "entrypoint_found": False,
            "cyclomatic_complexity": 0,
            "loc": loc,
            "error": f"SyntaxError: {exc}",
            "ast_fingerprint": "",
            "has_type_hints": False,
            "has_docstring": False,
        }

    unsafe_reasons: list[str] = []
    defined_top_level: set[str] = set()
    has_type_hints = False
    has_docstring = False

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defined_top_level.add(node.name)
            if ast.get_docstring(node):
                has_docstring = True
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.returns is not None or any(a.annotation is not None for a in node.args.args):
                    has_type_hints = True
        elif isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    defined_top_level.add(tgt.id)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in FORBIDDEN_IMPORTS:
                    unsafe_reasons.append(f"forbidden import '{root}'")
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root in FORBIDDEN_IMPORTS:
                unsafe_reasons.append(f"forbidden from-import '{root}'")
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                unsafe_reasons.append(f"forbidden call '{node.func.id}()'")
            elif isinstance(node.func, ast.Attribute) and node.func.attr in {"system", "popen", "execv"}:
                unsafe_reasons.append(f"forbidden method '.{node.func.attr}()'")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.returns is not None or any(a.annotation is not None for a in node.args.args):
                has_type_hints = True
            if ast.get_docstring(node):
                has_docstring = True

    complexity = compute_cyclomatic_complexity(tree)

    canon_tree = _Canonicalizer().visit(ast.parse(code))
    ast_dump = ast.dump(canon_tree, include_attributes=False)
    ast_fingerprint = hashlib.sha256(ast_dump.encode("utf-8")).hexdigest()[:24]

    return {
        "ast_valid": True,
        "safe_imports": len(unsafe_reasons) == 0,
        "entrypoint_found": entrypoint in defined_top_level,
        "cyclomatic_complexity": complexity,
        "loc": loc,
        "error": "; ".join(sorted(set(unsafe_reasons))),
        "ast_fingerprint": ast_fingerprint,
        "has_type_hints": has_type_hints,
        "has_docstring": has_docstring,
    }


_HARNESS_TEMPLATE = r'''
import json
import sys
import time
import traceback

code_path = sys.argv[1]
tests_path = sys.argv[2]

with open(code_path, "r", encoding="utf-8") as f:
    source = f.read()
with open(tests_path, "r", encoding="utf-8") as f:
    tests = json.load(f)

ns = {"__name__": "__distill_sandbox__"}
t0 = time.perf_counter()
try:
    exec(compile(source, "<candidate>", "exec"), ns)
except Exception as exc:
    elapsed = (time.perf_counter() - t0) * 1000.0
    print(json.dumps({
        "passed": 0,
        "total": len(tests),
        "runtime_ms": round(elapsed, 3),
        "error": f"Import/Definition error: {type(exc).__name__}: {exc}",
    }))
    sys.exit(0)

passed = 0
errors = []
for idx, test_stmt in enumerate(tests):
    try:
        exec(compile(test_stmt, f"<test_{idx}>", "exec"), ns)
        passed += 1
    except Exception as exc:
        errors.append(f"test[{idx}] failed ({type(exc).__name__}: {exc})")

elapsed = (time.perf_counter() - t0) * 1000.0
print(json.dumps({
    "passed": passed,
    "total": len(tests),
    "runtime_ms": round(elapsed, 3),
    "error": "; ".join(errors[:3]),
}))
'''


def verify_solution(
    code: str,
    entrypoint: str,
    tests: list[str],
    *,
    timeout_s: float = 5.0,
) -> VerificationResult:
    """Run static AST audit + isolated subprocess execution against test assertions."""
    info = analyze_code_ast(code, entrypoint)
    total = len(tests)
    if not info["ast_valid"] or not info["safe_imports"] or not info["entrypoint_found"]:
        err = info["error"]
        if info["ast_valid"] and info["safe_imports"] and not info["entrypoint_found"]:
            err = f"Missing required entrypoint '{entrypoint}'"
        return VerificationResult(
            passed=False,
            ast_valid=bool(info["ast_valid"]),
            safe_imports=bool(info["safe_imports"]),
            entrypoint_found=bool(info["entrypoint_found"]),
            cyclomatic_complexity=int(info["cyclomatic_complexity"]),
            loc=int(info["loc"]),
            tests_passed=0,
            tests_total=total,
            runtime_ms=0.0,
            error=err,
            ast_fingerprint=str(info["ast_fingerprint"]),
            has_type_hints=bool(info["has_type_hints"]),
            has_docstring=bool(info["has_docstring"]),
        )

    with tempfile.TemporaryDirectory(prefix="distill_verify_") as tmpdir:
        tmp = Path(tmpdir)
        harness_file = tmp / "harness.py"
        code_file = tmp / "candidate.py"
        tests_file = tmp / "tests.json"
        harness_file.write_text(_HARNESS_TEMPLATE, encoding="utf-8")
        code_file.write_text(code, encoding="utf-8")
        tests_file.write_text(json.dumps(tests, ensure_ascii=False), encoding="utf-8")

        env = {
            "PATH": os.environ.get("PATH", ""),
            "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
            "PYTHONIOENCODING": "utf-8",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(harness_file), str(code_file), str(tests_file)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_s,
                env=env,
                cwd=tmpdir,
            )
        except subprocess.TimeoutExpired:
            return VerificationResult(
                passed=False,
                ast_valid=True,
                safe_imports=True,
                entrypoint_found=True,
                cyclomatic_complexity=int(info["cyclomatic_complexity"]),
                loc=int(info["loc"]),
                tests_passed=0,
                tests_total=total,
                runtime_ms=round(timeout_s * 1000.0, 2),
                error=f"Execution timed out after {timeout_s:.1f}s",
                ast_fingerprint=str(info["ast_fingerprint"]),
                has_type_hints=bool(info["has_type_hints"]),
                has_docstring=bool(info["has_docstring"]),
                exit_code=124,
                stdout="",
            )

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        stdout_lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
        if proc.returncode != 0 or not stdout_lines:
            err_msg = (proc.stderr or proc.stdout or f"exit code {proc.returncode}").strip()[:300]
            return VerificationResult(
                passed=False,
                ast_valid=True,
                safe_imports=True,
                entrypoint_found=True,
                cyclomatic_complexity=int(info["cyclomatic_complexity"]),
                loc=int(info["loc"]),
                tests_passed=0,
                tests_total=total,
                runtime_ms=round(elapsed_ms, 2),
                error=err_msg,
                ast_fingerprint=str(info["ast_fingerprint"]),
                has_type_hints=bool(info["has_type_hints"]),
                has_docstring=bool(info["has_docstring"]),
                exit_code=int(proc.returncode),
                stdout=proc.stdout.strip()[:240],
            )

        try:
            res = json.loads(stdout_lines[-1])
        except json.JSONDecodeError as exc:
            return VerificationResult(
                passed=False,
                ast_valid=True,
                safe_imports=True,
                entrypoint_found=True,
                cyclomatic_complexity=int(info["cyclomatic_complexity"]),
                loc=int(info["loc"]),
                tests_passed=0,
                tests_total=total,
                runtime_ms=round(elapsed_ms, 2),
                error=f"Malformed harness output: {exc}",
                ast_fingerprint=str(info["ast_fingerprint"]),
                has_type_hints=bool(info["has_type_hints"]),
                has_docstring=bool(info["has_docstring"]),
                exit_code=int(proc.returncode),
                stdout=proc.stdout.strip()[:240],
            )

        tests_passed = int(res.get("passed", 0))
        tests_total = int(res.get("total", total))
        return VerificationResult(
            passed=(tests_total > 0 and tests_passed == tests_total),
            ast_valid=True,
            safe_imports=True,
            entrypoint_found=True,
            cyclomatic_complexity=int(info["cyclomatic_complexity"]),
            loc=int(info["loc"]),
            tests_passed=tests_passed,
            tests_total=tests_total,
            runtime_ms=float(res.get("runtime_ms", round(elapsed_ms, 2))),
            error=str(res.get("error", "")),
            ast_fingerprint=str(info["ast_fingerprint"]),
            has_type_hints=bool(info["has_type_hints"]),
            has_docstring=bool(info["has_docstring"]),
            exit_code=int(proc.returncode),
            stdout=stdout_lines[-1][:240],
        )


def parse_cot_and_code(response: str) -> tuple[str, str]:
    """Extract (reasoning, python_code) from a CoT model response."""
    reasoning = ""
    think_match = re.search(r"<think>(.*?)</think>", response, flags=re.DOTALL | re.IGNORECASE)
    if think_match:
        reasoning = think_match.group(1).strip()

    code_blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", response, flags=re.DOTALL | re.IGNORECASE)
    code = code_blocks[-1].strip() if code_blocks else ""

    if not reasoning:
        if code_blocks:
            prefix = response.split("```")[0].strip()
            reasoning = prefix
        else:
            reasoning = ""
    return reasoning, code


class SeedTaskGenerator:
    """Loads seed tasks from JSONL and optionally synthesizes new self-tested seed tasks via LLM."""

    def __init__(self, llm: OpenAICompatClient | None = None) -> None:
        self.llm = llm

    @staticmethod
    def load_jsonl(path: Path) -> list[SeedTask]:
        tasks: list[SeedTask] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            tasks.append(SeedTask.from_dict(json.loads(line)))
        return tasks

    @staticmethod
    def save_jsonl(tasks: list[SeedTask], path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="\n") as fh:
            for t in tasks:
                fh.write(json.dumps(t.to_dict(), ensure_ascii=False) + "\n")

    def expand_with_llm(
        self,
        categories: list[str],
        *,
        count_per_category: int = 2,
        existing_ids: set[str] | None = None,
    ) -> list[SeedTask]:
        """Use an LLM to synthesize new self-contained coding tasks with executable tests."""
        if self.llm is None or not self.llm.is_configured:
            raise RuntimeError("SeedTaskGenerator.expand_with_llm requires a configured OpenAICompatClient")
        seen = set(existing_ids or ())
        generated: list[SeedTask] = []
        for cat in categories:
            for idx in range(count_per_category):
                messages = [
                    {
                        "role": "system",
                        "content": (
                            "Generate a novel, self-contained Python algorithm/systems benchmark task "
                            "as strict JSON with keys: task_id, category, difficulty (easy|medium|hard), "
                            "title, prompt, entrypoint, tests (list of 5+ assert statements including "
                            "edge cases), tags, reference_complexity."
                        ),
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Category: {cat}. Variant #{idx + 1}. Avoid standard toy FizzBuzz/TwoSum. "
                            f"Existing IDs to avoid: {sorted(seen)[:15]}. Output JSON only."
                        ),
                    },
                ]
                raw = self.llm.chat(messages, temperature=0.8, max_tokens=1600)
                obj = extract_json_object(raw)
                task = SeedTask.from_dict(obj)
                if task.task_id in seen:
                    task.task_id = f"{task.task_id}_{len(seen) + 1}"
                if task.tests and task.entrypoint:
                    seen.add(task.task_id)
                    generated.append(task)
        return generated


class MultiPathSolver:
    """Generates multi-path CoT reasoning trajectories and verifies each via AST + sandbox execution."""

    def __init__(
        self,
        llm: OpenAICompatClient | None = None,
        *,
        timeout_s: float = 5.0,
        personas: tuple[dict[str, Any], ...] = SOLVER_PERSONAS,
    ) -> None:
        self.llm = llm
        self.timeout_s = timeout_s
        self.personas = personas

    def solve_task(
        self,
        task: SeedTask,
        *,
        num_paths: int = 3,
        max_tokens: int = 2400,
    ) -> list[CandidateSolution]:
        if self.llm is None or not self.llm.is_configured:
            raise RuntimeError("MultiPathSolver.solve_task requires a configured OpenAICompatClient")
        candidates: list[CandidateSolution] = []
        for path_idx in range(num_paths):
            persona = self.personas[path_idx % len(self.personas)]
            messages = [
                {"role": "system", "content": persona["system"]},
                {
                    "role": "user",
                    "content": (
                        f"Problem: {task.title}\n"
                        f"Required entrypoint symbol: `{task.entrypoint}`\n"
                        f"Target complexity: {task.reference_complexity or 'optimal'}\n\n"
                        f"{task.prompt}\n\n"
                        "Constraints:\n"
                        "- Use Python 3 standard library only (no os/subprocess/network/file I/O).\n"
                        "- Put your complete step-by-step analysis inside <think>...</think>.\n"
                        "- Put your complete runnable Python solution in a single ```python``` block."
                    ),
                },
            ]
            raw = self.llm.chat(
                messages,
                temperature=float(persona["temperature"]),
                max_tokens=max_tokens,
            )
            reasoning, code = parse_cot_and_code(raw)
            verification = verify_solution(
                code,
                task.entrypoint,
                task.tests,
                timeout_s=self.timeout_s,
            )
            candidates.append(
                CandidateSolution(
                    task_id=task.task_id,
                    path_id=path_idx,
                    persona=str(persona["name"]),
                    category=task.category,
                    difficulty=task.difficulty,
                    title=task.title,
                    prompt=task.prompt,
                    entrypoint=task.entrypoint,
                    reasoning=reasoning,
                    code=code,
                    tests=list(task.tests),
                    tags=list(task.tags),
                    reference_complexity=task.reference_complexity,
                    verification=verification,
                    model=self.llm.config.models[0] if self.llm.config.models else "unknown",
                )
            )
        return candidates


def run_distillation_pipeline(
    tasks: list[SeedTask],
    *,
    llm: OpenAICompatClient | None,
    output_candidates_path: Path,
    num_paths: int = 3,
    timeout_s: float = 5.0,
    resume: bool = True,
    progress_cb: Callable[[str], None] | None = None,
) -> list[CandidateSolution]:
    """Execute multi-path solving + verification with resumable JSONL checkpointing."""
    output_candidates_path.parent.mkdir(parents=True, exist_ok=True)
    existing: list[CandidateSolution] = []
    done_pairs: set[tuple[str, int]] = set()
    if resume and output_candidates_path.exists():
        for line in output_candidates_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            cand = CandidateSolution.from_dict(json.loads(line))
            existing.append(cand)
            done_pairs.add((cand.task_id, cand.path_id))

    solver = MultiPathSolver(llm=llm, timeout_s=timeout_s)
    results = list(existing)

    with output_candidates_path.open("a", encoding="utf-8", newline="\n") as fh:
        for task in tasks:
            missing_paths = [p for p in range(num_paths) if (task.task_id, p) not in done_pairs]
            if not missing_paths:
                continue
            if progress_cb:
                progress_cb(f"Solving {task.task_id} ({len(missing_paths)} paths)...")
            batch = solver.solve_task(task, num_paths=num_paths)
            for cand in batch:
                if (cand.task_id, cand.path_id) in done_pairs:
                    continue
                fh.write(json.dumps(cand.to_dict(), ensure_ascii=False) + "\n")
                fh.flush()
                results.append(cand)
                done_pairs.add((cand.task_id, cand.path_id))
    return results
