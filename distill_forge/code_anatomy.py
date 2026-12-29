"""Module B: Static AST + Dependency/Call Graph Extractor + Multi-Pass DeepWiki Summarizer.

Analyzes any Python repository (read-only) and produces:
1. Structured Codebase Anatomy IR (modules, classes, functions, metrics, internal/external
   dependency graph, symbol-level call graph, Tarjan SCC cycle detection, architecture layers,
   test-to-module coverage links, execution flows, domain glossary, reading order).
2. Optional LLM multi-pass enrichment (Module Summaries -> Domain Glossary -> Flow Narrative)
   with SHA-256 disk caching so overnight runs never re-pay for unchanged files.
3. Single-file, zero-CDN interactive HTML5/SVG explorer site (`render_anatomy_html`).
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .anatomy_html import render_anatomy_html
from .dataset_gen import compute_cyclomatic_complexity
from .llm_client import OpenAICompatClient, extract_json_object

DEFAULT_EXCLUDED_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".venv",
        "venv",
        "env",
        ".tox",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "__pycache__",
        "node_modules",
        "dist",
        "build",
        "site-packages",
        "trials",
        "output",
        "outputs",
        ".repo2gal",
    }
)

STDLIB_HINTS = frozenset(
    {
        "abc", "argparse", "ast", "asyncio", "base64", "bisect", "builtins", "collections",
        "concurrent", "configparser", "contextlib", "copy", "csv", "ctypes", "dataclasses",
        "datetime", "decimal", "difflib", "email", "enum", "errno", "fcntl", "fnmatch",
        "fractions", "functools", "gc", "getpass", "glob", "gzip", "hashlib", "heapq",
        "hmac", "html", "http", "importlib", "inspect", "io", "ipaddress", "itertools",
        "json", "keyword", "linecache", "locale", "logging", "lzma", "math", "mimetypes",
        "multiprocessing", "operator", "os", "pathlib", "pickle", "pkgutil", "platform",
        "plistlib", "posixpath", "pprint", "queue", "random", "re", "secrets", "select",
        "shlex", "shutil", "signal", "socket", "sqlite3", "ssl", "stat", "statistics",
        "string", "struct", "subprocess", "sys", "tarfile", "tempfile", "textwrap",
        "threading", "time", "timeit", "tokenize", "tomllib", "traceback", "types",
        "typing", "unicodedata", "unittest", "urllib", "uuid", "warnings", "weakref",
        "webbrowser", "xml", "zipfile", "zlib", "__future__",
    }
)


@dataclass
class FunctionInfo:
    name: str
    qualname: str
    signature: str
    line_start: int
    line_end: int
    complexity: int
    docstring: str
    decorators: list[str] = field(default_factory=list)
    is_async: bool = False
    is_method: bool = False
    raw_calls: list[str] = field(default_factory=list)


@dataclass
class ClassInfo:
    name: str
    line_start: int
    line_end: int
    bases: list[str]
    decorators: list[str]
    docstring: str
    fields: list[str] = field(default_factory=list)
    methods: list[FunctionInfo] = field(default_factory=list)


@dataclass
class ModuleInfo:
    module_id: str
    rel_path: str
    sha256: str
    loc: int
    total_lines: int
    comment_lines: int
    docstring: str
    summary: str
    layer: str
    layer_index: int
    complexity_total: int
    complexity_max: int
    constants: list[str] = field(default_factory=list)
    classes: list[ClassInfo] = field(default_factory=list)
    functions: list[FunctionInfo] = field(default_factory=list)
    internal_imports: list[str] = field(default_factory=list)
    external_imports: list[str] = field(default_factory=list)
    stdlib_imports: list[str] = field(default_factory=list)
    imported_by: list[str] = field(default_factory=list)
    test_files: list[str] = field(default_factory=list)
    test_count: int = 0
    is_entrypoint: bool = False
    symbol_imports: dict[str, str] = field(default_factory=dict)


def _format_arg(arg: ast.arg) -> str:
    if arg.annotation is not None:
        try:
            return f"{arg.arg}: {ast.unparse(arg.annotation)}"
        except Exception:
            return arg.arg
    return arg.arg


def _format_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    args = node.args
    parts: list[str] = []
    for a in args.posonlyargs:
        parts.append(_format_arg(a))
    if args.posonlyargs:
        parts.append("/")
    for a in args.args:
        parts.append(_format_arg(a))
    if args.vararg:
        parts.append("*" + _format_arg(args.vararg))
    elif args.kwonlyargs:
        parts.append("*")
    for a in args.kwonlyargs:
        parts.append(_format_arg(a))
    if args.kwarg:
        parts.append("**" + _format_arg(args.kwarg))
    ret = ""
    if node.returns is not None:
        try:
            ret = f" -> {ast.unparse(node.returns)}"
        except Exception:
            ret = ""
    return f"({', '.join(parts)}){ret}"


def _decorator_names(decorators: list[ast.expr]) -> list[str]:
    names: list[str] = []
    for d in decorators:
        try:
            names.append(ast.unparse(d))
        except Exception:
            names.append("decorator")
    return names


def _extract_calls_from_node(node: ast.AST) -> list[str]:
    calls: list[str] = []
    seen: set[str] = set()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call):
            callee = ""
            if isinstance(sub.func, ast.Name):
                callee = sub.func.id
            elif isinstance(sub.func, ast.Attribute):
                if isinstance(sub.func.value, ast.Name):
                    callee = f"{sub.func.value.id}.{sub.func.attr}"
                else:
                    callee = sub.func.attr
            if callee and callee not in seen:
                seen.add(callee)
                calls.append(callee)
    return calls


def _first_paragraph(doc: str, max_len: int = 240) -> str:
    if not doc:
        return ""
    lines = [ln.strip() for ln in doc.strip().splitlines()]
    para: list[str] = []
    for ln in lines:
        if not ln:
            if para:
                break
            continue
        para.append(ln)
    text = " ".join(para)
    if len(text) > max_len:
        text = text[: max_len - 3].rstrip() + "..."
    return text


def _should_exclude(path: Path, root: Path, exclude_dirs: frozenset[str]) -> bool:
    rel_parts = path.relative_to(root).parts
    for part in rel_parts[:-1]:
        if part in exclude_dirs or part.endswith(".egg-info"):
            return True
    return False


def _parse_pyproject_meta(repo_root: Path) -> dict[str, Any]:
    meta: dict[str, Any] = {
        "name": repo_root.name,
        "version": "",
        "description": "",
        "scripts": {},
        "dependencies": [],
    }
    pyproject = repo_root / "pyproject.toml"
    if not pyproject.exists():
        return meta
    try:
        import tomllib

        data = tomllib.loads(pyproject.read_text(encoding="utf-8", errors="replace"))
        proj = data.get("project") or {}
        meta["name"] = str(proj.get("name") or repo_root.name)
        meta["version"] = str(proj.get("version") or "")
        meta["description"] = str(proj.get("description") or "")
        meta["scripts"] = dict(proj.get("scripts") or {})
        meta["dependencies"] = list(proj.get("dependencies") or [])
    except Exception:
        pass
    return meta


def _parse_readme_summary(repo_root: Path) -> dict[str, Any]:
    for cand in ("README.md", "readme.md", "README.rst"):
        path = repo_root / cand
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        headings: list[str] = []
        intro_lines: list[str] = []
        in_intro = False
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("# "):
                in_intro = True
                continue
            if stripped.startswith("## "):
                headings.append(stripped[3:].strip())
                in_intro = False
                continue
            if in_intro and stripped and not stripped.startswith("[![") and not stripped.startswith("!"):
                intro_lines.append(stripped)
                if len(" ".join(intro_lines)) > 480:
                    break
        intro_text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", " ".join(intro_lines))
        intro_text = intro_text.replace("**", "").replace("`", "")
        return {
            "filename": cand,
            "intro": intro_text[:520],
            "sections": headings[:12],
        }
    return {"filename": "", "intro": "", "sections": []}


def _tarjan_scc(adj: dict[str, list[str]]) -> list[list[str]]:
    index_counter = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    sccs: list[list[str]] = []

    def strongconnect(u: str) -> None:
        nonlocal index_counter
        indices[u] = lowlink[u] = index_counter
        index_counter += 1
        stack.append(u)
        on_stack.add(u)
        for v in adj.get(u, ()):
            if v not in indices:
                strongconnect(v)
                lowlink[u] = min(lowlink[u], lowlink[v])
            elif v in on_stack:
                lowlink[u] = min(lowlink[u], indices[v])
        if lowlink[u] == indices[u]:
            comp: list[str] = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == u:
                    break
            sccs.append(sorted(comp))

    for node in sorted(adj.keys()):
        if node not in indices:
            strongconnect(node)
    return sccs


def _classify_layer(mod: ModuleInfo, fan_in: int, fan_out: int) -> tuple[int, str]:
    short = mod.module_id.split(".")[-1].lower()
    if mod.is_entrypoint or short in {"cli", "main", "__main__", "app", "server", "wsgi", "asgi"}:
        return (0, "Entry / CLI")
    if short in {"pipeline", "orchestrator", "workflow", "runner", "engine", "controller"} or (
        fan_out >= 5 and fan_in <= 2
    ):
        return (1, "Orchestration")
    if short in {"config", "settings", "errors", "exceptions", "constants", "types", "schemas", "models", "webgal"} or (
        fan_out == 0 and fan_in >= 2
    ):
        return (4, "Foundations")
    if any(k in short for k in ("fetch", "client", "llm", "http", "api", "pack", "asset", "io", "store", "db", "export", "adapter")):
        return (3, "Adapters & I/O")
    return (2, "Core Engines")


class RepoAnalyzer:
    """Static AST analyzer & dependency/call-graph builder for Python repositories."""

    def __init__(
        self,
        repo_root: Path,
        *,
        exclude_dirs: frozenset[str] = DEFAULT_EXCLUDED_DIRS,
        include_tests_as_nodes: bool = False,
    ) -> None:
        self.repo_root = repo_root.resolve()
        self.exclude_dirs = exclude_dirs
        self.include_tests_as_nodes = include_tests_as_nodes

    def _module_id_for(self, py_file: Path) -> str:
        rel = py_file.relative_to(self.repo_root)
        parts = list(rel.with_suffix("").parts)
        if parts and parts[-1] == "__init__":
            parts = parts[:-1] or ["__init__"]
        return ".".join(parts)

    def _resolve_relative_import(self, current_mod: str, is_pkg_init: bool, level: int, module: str | None) -> str:
        parts = current_mod.split(".")
        if not is_pkg_init:
            parts = parts[:-1]
        up = max(0, level - 1)
        if up > 0:
            parts = parts[:-up] if up <= len(parts) else []
        if module:
            parts.extend(module.split("."))
        return ".".join(p for p in parts if p)

    def analyze(self) -> dict[str, Any]:
        pyproject_meta = _parse_pyproject_meta(self.repo_root)
        readme_meta = _parse_readme_summary(self.repo_root)

        script_modules: set[str] = set()
        for target in pyproject_meta.get("scripts", {}).values():
            mod_part = str(target).split(":")[0].strip()
            if mod_part:
                script_modules.add(mod_part)

        all_py_files: list[Path] = []
        test_py_files: list[Path] = []
        for py in sorted(self.repo_root.rglob("*.py")):
            if _should_exclude(py, self.repo_root, self.exclude_dirs):
                continue
            rel_parts = py.relative_to(self.repo_root).parts
            is_test = (
                "tests" in rel_parts
                or "test" in rel_parts
                or py.name.startswith("test_")
                or py.name.endswith("_test.py")
            )
            if is_test and not self.include_tests_as_nodes:
                test_py_files.append(py)
            else:
                all_py_files.append(py)

        # Fallback if a repo has only test files or scripts
        if not all_py_files and test_py_files:
            all_py_files = test_py_files
            test_py_files = []

        mod_id_to_file: dict[str, Path] = {}
        for py in all_py_files:
            mod_id = self._module_id_for(py)
            mod_id_to_file[mod_id] = py
        known_modules = set(mod_id_to_file.keys())

        modules: dict[str, ModuleInfo] = {}
        raw_trees: dict[str, ast.Module] = {}

        for mod_id, py in sorted(mod_id_to_file.items()):
            source = py.read_text(encoding="utf-8", errors="replace")
            sha = hashlib.sha256(source.encode("utf-8")).hexdigest()[:16]
            lines = source.splitlines()
            total_lines = len(lines)
            comment_lines = sum(1 for ln in lines if ln.strip().startswith("#"))
            loc = sum(1 for ln in lines if ln.strip() and not ln.strip().startswith("#"))

            try:
                tree = ast.parse(source, filename=str(py))
            except SyntaxError:
                continue
            raw_trees[mod_id] = tree
            doc = ast.get_docstring(tree) or ""

            is_pkg_init = py.name == "__init__.py"
            internal_imps: set[str] = set()
            external_imps: set[str] = set()
            stdlib_imps: set[str] = set()
            symbol_imports: dict[str, str] = {}

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        name = alias.name
                        asname = alias.asname or name.split(".")[0]
                        if name in known_modules:
                            internal_imps.add(name)
                            symbol_imports[asname] = name
                        else:
                            root_pkg = name.split(".")[0]
                            if root_pkg in known_modules:
                                internal_imps.add(root_pkg)
                                symbol_imports[asname] = root_pkg
                            elif root_pkg in STDLIB_HINTS:
                                stdlib_imps.add(root_pkg)
                            else:
                                external_imps.add(root_pkg)
                elif isinstance(node, ast.ImportFrom):
                    if node.level > 0:
                        resolved = self._resolve_relative_import(mod_id, is_pkg_init, node.level, node.module)
                        if resolved in known_modules:
                            internal_imps.add(resolved)
                            for alias in node.names:
                                local_name = alias.asname or alias.name
                                symbol_imports[local_name] = f"{resolved}.{alias.name}"
                        else:
                            for alias in node.names:
                                candidate = f"{resolved}.{alias.name}" if resolved else alias.name
                                if candidate in known_modules:
                                    internal_imps.add(candidate)
                                    symbol_imports[alias.asname or alias.name] = candidate
                    elif node.module:
                        mod_name = node.module
                        if mod_name in known_modules:
                            internal_imps.add(mod_name)
                            for alias in node.names:
                                symbol_imports[alias.asname or alias.name] = f"{mod_name}.{alias.name}"
                        else:
                            root_pkg = mod_name.split(".")[0]
                            matched = False
                            for alias in node.names:
                                sub = f"{mod_name}.{alias.name}"
                                if sub in known_modules:
                                    internal_imps.add(sub)
                                    symbol_imports[alias.asname or alias.name] = sub
                                    matched = True
                            if not matched:
                                if root_pkg in known_modules:
                                    internal_imps.add(root_pkg)
                                elif root_pkg in STDLIB_HINTS:
                                    stdlib_imps.add(root_pkg)
                                else:
                                    external_imps.add(root_pkg)

            internal_imps.discard(mod_id)

            classes: list[ClassInfo] = []
            functions: list[FunctionInfo] = []
            constants: list[str] = []
            has_main_guard = False
            has_cli_decorator = False
            complexities: list[int] = []

            for stmt in tree.body:
                if isinstance(stmt, ast.If):
                    try:
                        if "__main__" in ast.unparse(stmt.test):
                            has_main_guard = True
                    except Exception:
                        pass
                elif isinstance(stmt, ast.Assign):
                    for tgt in stmt.targets:
                        if isinstance(tgt, ast.Name) and tgt.id.isupper() and len(tgt.id) >= 2:
                            constants.append(tgt.id)
                elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                    if stmt.target.id.isupper() and len(stmt.target.id) >= 2:
                        constants.append(stmt.target.id)
                elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    cc = compute_cyclomatic_complexity(stmt)
                    complexities.append(cc)
                    decs = _decorator_names(stmt.decorator_list)
                    if any("click." in d or "command" in d or "app.route" in d for d in decs):
                        has_cli_decorator = True
                    functions.append(
                        FunctionInfo(
                            name=stmt.name,
                            qualname=f"{mod_id}.{stmt.name}",
                            signature=_format_signature(stmt),
                            line_start=stmt.lineno,
                            line_end=getattr(stmt, "end_lineno", stmt.lineno),
                            complexity=cc,
                            docstring=_first_paragraph(ast.get_docstring(stmt) or "", 200),
                            decorators=decs,
                            is_async=isinstance(stmt, ast.AsyncFunctionDef),
                            is_method=False,
                            raw_calls=_extract_calls_from_node(stmt),
                        )
                    )
                elif isinstance(stmt, ast.ClassDef):
                    bases: list[str] = []
                    for b in stmt.bases:
                        try:
                            bases.append(ast.unparse(b))
                        except Exception:
                            bases.append("object")
                    cls_fields: list[str] = []
                    methods: list[FunctionInfo] = []
                    for body_item in stmt.body:
                        if isinstance(body_item, ast.AnnAssign) and isinstance(body_item.target, ast.Name):
                            cls_fields.append(body_item.target.id)
                        elif isinstance(body_item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            cc = compute_cyclomatic_complexity(body_item)
                            complexities.append(cc)
                            methods.append(
                                FunctionInfo(
                                    name=body_item.name,
                                    qualname=f"{mod_id}.{stmt.name}.{body_item.name}",
                                    signature=_format_signature(body_item),
                                    line_start=body_item.lineno,
                                    line_end=getattr(body_item, "end_lineno", body_item.lineno),
                                    complexity=cc,
                                    docstring=_first_paragraph(ast.get_docstring(body_item) or "", 180),
                                    decorators=_decorator_names(body_item.decorator_list),
                                    is_async=isinstance(body_item, ast.AsyncFunctionDef),
                                    is_method=True,
                                    raw_calls=_extract_calls_from_node(body_item),
                                )
                            )
                    classes.append(
                        ClassInfo(
                            name=stmt.name,
                            line_start=stmt.lineno,
                            line_end=getattr(stmt, "end_lineno", stmt.lineno),
                            bases=bases,
                            decorators=_decorator_names(stmt.decorator_list),
                            docstring=_first_paragraph(ast.get_docstring(stmt) or "", 220),
                            fields=cls_fields[:20],
                            methods=methods,
                        )
                    )

            is_entry = (mod_id in script_modules) or has_main_guard or has_cli_decorator
            rel_path = py.relative_to(self.repo_root).as_posix()
            modules[mod_id] = ModuleInfo(
                module_id=mod_id,
                rel_path=rel_path,
                sha256=sha,
                loc=loc,
                total_lines=total_lines,
                comment_lines=comment_lines,
                docstring=doc,
                summary=_first_paragraph(doc, 260) or f"Module `{mod_id}` ({len(classes)} classes, {len(functions)} functions).",
                layer="",
                layer_index=2,
                complexity_total=sum(complexities),
                complexity_max=max(complexities, default=0),
                constants=sorted(set(constants))[:30],
                classes=classes,
                functions=functions,
                internal_imports=sorted(internal_imps),
                external_imports=sorted(external_imps),
                stdlib_imports=sorted(stdlib_imps),
                is_entrypoint=is_entry,
                symbol_imports=symbol_imports,
            )

        # Populate imported_by (reverse dependency edges)
        for mod_id, mod in modules.items():
            for dep in mod.internal_imports:
                if dep in modules:
                    modules[dep].imported_by.append(mod_id)
        for mod in modules.values():
            mod.imported_by.sort()
            layer_idx, layer_name = _classify_layer(mod, len(mod.imported_by), len(mod.internal_imports))
            mod.layer_index = layer_idx
            mod.layer = layer_name

        # Map test files to source modules
        test_summary = self._map_tests(test_py_files, modules)

        # Cycle detection via Tarjan SCC
        dep_adj = {m: list(mod.internal_imports) for m, mod in modules.items()}
        sccs = _tarjan_scc(dep_adj)
        cycles = [comp for comp in sccs if len(comp) > 1]

        # Build symbol table & resolved symbol call graph
        call_graph = self._build_call_graph(modules)

        # Trace execution flows from entrypoints
        flows = self._trace_execution_flows(modules, call_graph)

        # Compute guided reading order (foundations -> core -> orchestration -> entry)
        reading_order = self._compute_reading_order(modules)

        # Extract domain glossary
        glossary = self._extract_glossary(modules)

        # Build edges list
        module_edges = [
            {"source": mod_id, "target": dep}
            for mod_id, mod in sorted(modules.items())
            for dep in mod.internal_imports
            if dep in modules
        ]

        total_loc = sum(m.loc for m in modules.values())
        total_funcs = sum(len(m.functions) + sum(len(c.methods) for c in m.classes) for m in modules.values())
        total_classes = sum(len(m.classes) for m in modules.values())

        return {
            "meta": {
                "repo_name": pyproject_meta["name"],
                "version": pyproject_meta["version"],
                "description": pyproject_meta["description"] or readme_meta["intro"],
                "repo_path": str(self.repo_root),
                "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                "scripts": pyproject_meta["scripts"],
                "dependencies": pyproject_meta["dependencies"],
                "readme": readme_meta,
                "stats": {
                    "modules": len(modules),
                    "total_loc": total_loc,
                    "classes": total_classes,
                    "functions": total_funcs,
                    "internal_edges": len(module_edges),
                    "cycles": len(cycles),
                    "test_files": test_summary["test_files_count"],
                    "test_functions": test_summary["test_functions_count"],
                },
            },
            "modules": {k: asdict(v) for k, v in sorted(modules.items())},
            "module_edges": module_edges,
            "cycles": cycles,
            "call_graph": call_graph,
            "flows": flows,
            "reading_order": reading_order,
            "glossary": glossary,
            "architecture_notes": self._synthesize_architecture_notes(modules, cycles, flows, pyproject_meta),
        }

    def _map_tests(self, test_files: list[Path], modules: dict[str, ModuleInfo]) -> dict[str, int]:
        total_tests = 0
        known_ids = set(modules.keys())
        for tf in test_files:
            src = tf.read_text(encoding="utf-8", errors="replace")
            try:
                tree = ast.parse(src, filename=str(tf))
            except SyntaxError:
                continue
            tf_tests = sum(
                1
                for n in ast.walk(tree)
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
            )
            total_tests += tf_tests
            referenced: set[str] = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        if a.name in known_ids:
                            referenced.add(a.name)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    if node.module in known_ids:
                        referenced.add(node.module)
                    for a in node.names:
                        sub = f"{node.module}.{a.name}"
                        if sub in known_ids:
                            referenced.add(sub)
            rel_tf = tf.relative_to(self.repo_root).as_posix()
            for mod_id in referenced:
                modules[mod_id].test_files.append(rel_tf)
                modules[mod_id].test_count += tf_tests
        for mod in modules.values():
            mod.test_files = sorted(set(mod.test_files))
        return {"test_files_count": len(test_files), "test_functions_count": total_tests}

    def _build_call_graph(self, modules: dict[str, ModuleInfo]) -> dict[str, Any]:
        symbols: dict[str, dict[str, Any]] = {}
        short_name_index: dict[str, list[str]] = defaultdict(list)

        for mod_id, mod in modules.items():
            for fn in mod.functions:
                symbols[fn.qualname] = {
                    "id": fn.qualname,
                    "name": fn.name,
                    "module": mod_id,
                    "kind": "function",
                    "signature": fn.signature,
                    "complexity": fn.complexity,
                    "line": fn.line_start,
                    "docstring": fn.docstring,
                }
                short_name_index[fn.name].append(fn.qualname)
            for cls in mod.classes:
                cls_q = f"{mod_id}.{cls.name}"
                symbols[cls_q] = {
                    "id": cls_q,
                    "name": cls.name,
                    "module": mod_id,
                    "kind": "class",
                    "signature": f"({', '.join(cls.bases)})" if cls.bases else "",
                    "complexity": sum(m.complexity for m in cls.methods),
                    "line": cls.line_start,
                    "docstring": cls.docstring,
                }
                short_name_index[cls.name].append(cls_q)
                for m in cls.methods:
                    symbols[m.qualname] = {
                        "id": m.qualname,
                        "name": f"{cls.name}.{m.name}",
                        "module": mod_id,
                        "kind": "method",
                        "signature": m.signature,
                        "complexity": m.complexity,
                        "line": m.line_start,
                        "docstring": m.docstring,
                    }
                    short_name_index[m.name].append(m.qualname)

        edges: list[dict[str, str]] = []
        edge_set: set[tuple[str, str]] = set()

        def resolve_callee(mod: ModuleInfo, raw_call: str, current_cls: str | None) -> str | None:
            # 1. self.method inside class
            if current_cls and raw_call.startswith("self."):
                cand = f"{mod.module_id}.{current_cls}.{raw_call[5:]}"
                if cand in symbols:
                    return cand
            # 2. local module symbol
            local = f"{mod.module_id}.{raw_call}"
            if local in symbols:
                return local
            # 3. imported symbol exact match
            if raw_call in mod.symbol_imports:
                target = mod.symbol_imports[raw_call]
                if target in symbols:
                    return target
            # 4. module_alias.symbol
            if "." in raw_call:
                head, tail = raw_call.split(".", 1)
                if head in mod.symbol_imports:
                    base = mod.symbol_imports[head]
                    cand = f"{base}.{tail}"
                    if cand in symbols:
                        return cand
                # e.g. client.chat -> resolve uniquely if unambiguous in imported modules
                cands = [
                    q for q in short_name_index.get(tail, ())
                    if symbols[q]["module"] in mod.internal_imports
                ]
                if len(cands) == 1:
                    return cands[0]
            return None

        for mod_id, mod in modules.items():
            for fn in mod.functions:
                for raw in fn.raw_calls:
                    tgt = resolve_callee(mod, raw, None)
                    if tgt and tgt != fn.qualname and (fn.qualname, tgt) not in edge_set:
                        edge_set.add((fn.qualname, tgt))
                        edges.append({"source": fn.qualname, "target": tgt})
            for cls in mod.classes:
                for m in cls.methods:
                    for raw in m.raw_calls:
                        tgt = resolve_callee(mod, raw, cls.name)
                        if tgt and tgt != m.qualname and (m.qualname, tgt) not in edge_set:
                            edge_set.add((m.qualname, tgt))
                            edges.append({"source": m.qualname, "target": tgt})

        return {"symbols": symbols, "edges": edges}

    def _trace_execution_flows(
        self,
        modules: dict[str, ModuleInfo],
        call_graph: dict[str, Any],
    ) -> list[dict[str, Any]]:
        adj: dict[str, list[str]] = defaultdict(list)
        for e in call_graph["edges"]:
            adj[e["source"]].append(e["target"])
        symbols = call_graph["symbols"]

        # Pick interesting entrypoints (entry modules + orchestrators)
        seeds: list[str] = []
        for mod_id, mod in sorted(modules.items(), key=lambda kv: (kv[1].layer_index, -len(kv[1].internal_imports))):
            if mod.layer_index <= 1:
                for fn in mod.functions:
                    if not fn.name.startswith("_") and adj.get(fn.qualname):
                        seeds.append(fn.qualname)
        if not seeds:
            # fallback: highest out-degree functions
            seeds = sorted(adj.keys(), key=lambda k: len(adj[k]), reverse=True)[:4]

        flows: list[dict[str, Any]] = []
        seen_signatures: set[tuple[str, ...]] = set()
        for seed in seeds[:6]:
            # BFS up to depth 3 collecting cross-module pipeline stages
            visited: list[str] = [seed]
            seen = {seed}
            q: deque[tuple[str, int]] = deque([(seed, 0)])
            while q and len(visited) < 12:
                cur, depth = q.popleft()
                if depth >= 3:
                    continue
                for nxt in adj.get(cur, ()):
                    if nxt not in seen:
                        seen.add(nxt)
                        visited.append(nxt)
                        q.append((nxt, depth + 1))
            if len(visited) < 2:
                continue
            sig = tuple(visited[:6])
            if sig in seen_signatures:
                continue
            seen_signatures.add(sig)
            steps = []
            for sym_id in visited:
                meta = symbols[sym_id]
                mod = modules[meta["module"]]
                steps.append(
                    {
                        "symbol": sym_id,
                        "name": meta["name"],
                        "module": meta["module"],
                        "layer": mod.layer,
                        "line": meta["line"],
                        "summary": meta["docstring"] or mod.summary,
                    }
                )
            flows.append(
                {
                    "id": f"flow_{len(flows) + 1}",
                    "title": f"Execution Flow: {symbols[seed]['name']} ({symbols[seed]['module']})",
                    "entry": seed,
                    "steps": steps,
                }
            )
        return flows

    def _compute_reading_order(self, modules: dict[str, ModuleInfo]) -> list[dict[str, Any]]:
        # Order: Entrypoint overview first, then Orchestrator, then Foundations, then Core & Adapters
        priority = {0: 0, 1: 1, 4: 2, 2: 3, 3: 4}
        ordered = sorted(
            modules.values(),
            key=lambda m: (priority.get(m.layer_index, 3), -len(m.imported_by), -len(m.internal_imports), m.module_id),
        )
        return [
            {
                "step": idx + 1,
                "module_id": m.module_id,
                "layer": m.layer,
                "loc": m.loc,
                "reason": (
                    "CLI / Entry surface — start here to see user inputs and exit codes."
                    if m.layer_index == 0
                    else "Pipeline orchestrator — shows the end-to-end stage sequence."
                    if m.layer_index == 1
                    else f"Shared foundation imported by {len(m.imported_by)} module(s)."
                    if m.layer_index == 4
                    else f"{m.layer} module ({len(m.classes)} classes, {len(m.functions)} functions, CC={m.complexity_total})."
                ),
            }
            for idx, m in enumerate(ordered)
        ]

    def _extract_glossary(self, modules: dict[str, ModuleInfo]) -> list[dict[str, Any]]:
        entries: list[dict[str, Any]] = []
        seen: set[str] = set()
        for mod_id, mod in sorted(modules.items()):
            for cls in mod.classes:
                if cls.name.startswith("_") or cls.name in seen:
                    continue
                seen.add(cls.name)
                kind = "Exception" if any("Error" in b or "Exception" in b for b in cls.bases) else (
                    "Data Contract" if any("dataclass" in d for d in cls.decorators) else "Core Class"
                )
                definition = cls.docstring or (
                    f"{kind} in `{mod_id}` with {len(cls.fields)} fields and {len(cls.methods)} methods."
                )
                entries.append(
                    {
                        "term": cls.name,
                        "kind": kind,
                        "module": mod_id,
                        "line": cls.line_start,
                        "definition": definition,
                    }
                )
        entries.sort(key=lambda e: (e["kind"], e["term"].lower()))
        return entries

    def _synthesize_architecture_notes(
        self,
        modules: dict[str, ModuleInfo],
        cycles: list[list[str]],
        flows: list[dict[str, Any]],
        pyproject_meta: dict[str, Any],
    ) -> list[str]:
        notes: list[str] = []
        if not cycles:
            notes.append(
                "Acyclic Dependency Graph: 0 circular import cycles detected across all internal modules (clean DAG layering)."
            )
        else:
            notes.append(
                f"Circular Dependencies Detected: {len(cycles)} strongly connected component(s) with cycles: "
                + ", ".join(" <-> ".join(c) for c in cycles)
            )

        by_in = sorted(modules.values(), key=lambda m: len(m.imported_by), reverse=True)
        if by_in and len(by_in[0].imported_by) > 0:
            hubs = ", ".join(f"`{m.module_id}` ({len(m.imported_by)} dependents)" for m in by_in[:3] if m.imported_by)
            notes.append(f"Highest Fan-In Foundations: {hubs}.")

        by_cc = sorted(modules.values(), key=lambda m: m.complexity_total, reverse=True)
        if by_cc:
            hot = ", ".join(f"`{m.module_id}` (CC={m.complexity_total}, {m.loc} LOC)" for m in by_cc[:3])
            notes.append(f"Logic Hotspots by Cyclomatic Complexity: {hot}.")

        if flows:
            notes.append(f"Traced {len(flows)} executable cross-module call flow(s) from repository entrypoints.")
        if pyproject_meta.get("scripts"):
            scripts_str = ", ".join(f"`{k}` -> `{v}`" for k, v in pyproject_meta["scripts"].items())
            notes.append(f"Registered CLI Entrypoints: {scripts_str}.")
        return notes


class MultiPassSummarizer:
    """Optional LLM multi-pass enrichment with SHA-256 caching (falls back cleanly when offline)."""

    def __init__(self, llm: OpenAICompatClient | None = None) -> None:
        self.llm = llm

    def enrich(self, ir: dict[str, Any], *, use_llm: bool = False) -> dict[str, Any]:
        if not use_llm or self.llm is None or not self.llm.is_configured:
            ir["meta"]["enrichment_mode"] = "static-ast-deepwiki"
            return ir

        # Pass 1: Module-level summaries
        for mod_id, mod in ir["modules"].items():
            prompt = (
                f"Module: {mod_id} ({mod['rel_path']}, layer={mod['layer']})\n"
                f"Docstring: {mod['docstring'][:500]}\n"
                f"Imports: {mod['internal_imports']}\n"
                f"Classes: {[c['name'] for c in mod['classes']]}\n"
                f"Functions: {[f['name'] for f in mod['functions'][:15]]}\n"
                "Return JSON {\"summary\": \"2-sentence crisp architectural responsibility\"}."
            )
            try:
                raw = self.llm.chat(
                    [
                        {"role": "system", "content": "You are a principal software architect writing a DeepWiki."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                    max_tokens=300,
                )
                obj = extract_json_object(raw)
                if obj.get("summary"):
                    mod["summary"] = str(obj["summary"]).strip()
            except Exception:
                pass

        # Pass 2: Executive Architecture Narrative
        try:
            overview_payload = [
                {"module": mid, "layer": m["layer"], "summary": m["summary"], "imports": m["internal_imports"]}
                for mid, m in ir["modules"].items()
            ]
            raw = self.llm.chat(
                [
                    {"role": "system", "content": "Synthesize 4 concise architectural insights as JSON {\"notes\": [..]}."},
                    {"role": "user", "content": json.dumps(overview_payload, ensure_ascii=False)[:6000]},
                ],
                temperature=0.2,
                max_tokens=500,
            )
            obj = extract_json_object(raw)
            if isinstance(obj.get("notes"), list) and obj["notes"]:
                ir["architecture_notes"] = [str(n) for n in obj["notes"]] + ir["architecture_notes"]
        except Exception:
            pass

        ir["meta"]["enrichment_mode"] = f"llm-multipass:{self.llm.config.models[0]}"
        return ir


def build_codebase_anatomy(
    repo_root: Path,
    output_html: Path,
    *,
    llm: OpenAICompatClient | None = None,
    use_llm: bool = False,
    output_json: Path | None = None,
    include_tests_as_nodes: bool = False,
    extra_excludes: list[str] | None = None,
) -> dict[str, Any]:
    """Analyze a repository read-only and emit a single self-contained HTML5/SVG anatomy site."""
    excludes = DEFAULT_EXCLUDED_DIRS | frozenset(extra_excludes or ())
    analyzer = RepoAnalyzer(
        repo_root,
        exclude_dirs=excludes,
        include_tests_as_nodes=include_tests_as_nodes,
    )
    ir = analyzer.analyze()
    ir = MultiPassSummarizer(llm=llm).enrich(ir, use_llm=use_llm)

    html_content = render_anatomy_html(ir)
    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(html_content, encoding="utf-8")

    if output_json is not None:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(ir, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "output_html": str(output_html),
        "html_bytes": len(html_content.encode("utf-8")),
        "stats": ir["meta"]["stats"],
        "enrichment_mode": ir["meta"]["enrichment_mode"],
        "cycles": len(ir["cycles"]),
        "flows": len(ir["flows"]),
        "glossary_terms": len(ir["glossary"]),
    }
