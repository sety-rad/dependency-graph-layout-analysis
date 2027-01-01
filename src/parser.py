import ast
from pathlib import Path

DEFAULT_EXCLUDE_DIRS = {
    "__pycache__",
    ".git",
    ".venv",
    "venv",
    "tests",
    "test",
    "docs",
    "examples",
}
DEFAULT_EXCLUDE_FILES = {"setup.py", "conftest.py"}


def _is_excluded(path: Path, root_dir: Path) -> bool:
    rel_parts = path.relative_to(root_dir).parts
    if any(part in DEFAULT_EXCLUDE_DIRS for part in rel_parts[:-1]):
        return True
    if path.name in DEFAULT_EXCLUDE_FILES:
        return True
    return False


def discover_modules(root_dir: Path) -> dict[str, tuple[Path, list[str]]]:
    """
    هر فایل پایتون را به نام ماژول و مسیر پکیج والدش نگاشت می‌کند.
    خروجی: {module_name: (file_path, package_context_parts)}
    """
    root_dir = root_dir.resolve()
    is_package = (root_dir / "__init__.py").exists()
    pkg_prefix = [root_dir.name] if is_package else []

    modules: dict[str, tuple[Path, list[str]]] = {}

    for py_file in sorted(root_dir.rglob("*.py")):
        if _is_excluded(py_file, root_dir):
            continue

        rel = py_file.relative_to(root_dir)
        if py_file.name == "__init__.py":
            parent_parts = [] if rel.parent == Path(".") else list(rel.parent.parts)
            parts = pkg_prefix + parent_parts
            if not parts:
                continue
            mod_name = ".".join(parts)
            pkg_context = parts
        else:
            parts = pkg_prefix + list(rel.with_suffix("").parts)
            mod_name = ".".join(parts)
            pkg_context = parts[:-1]

        modules[mod_name] = (py_file, pkg_context)

    return modules


def _match_known_module(candidate: str, known_modules: set[str]) -> str | None:
    parts = [p for p in candidate.split(".") if p]
    while parts:
        mod = ".".join(parts)
        if mod in known_modules:
            return mod
        parts.pop()
    return None


def extract_dependencies(
    root_dir: str | Path,
) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """
    وابستگی‌های داخلی بین ماژول‌ها را با AST استخراج می‌کند.
    """
    root_path = Path(root_dir)
    module_map = discover_modules(root_path)
    known_modules = set(module_map.keys())

    edges_set: set[tuple[str, str]] = set()
    syntax_errors: list[str] = []

    for src_mod, (py_file, pkg_context) in module_map.items():
        source_code = py_file.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(source_code, filename=str(py_file))
        except SyntaxError:
            syntax_errors.append(str(py_file))
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    target = _match_known_module(alias.name, known_modules)
                    if target and target != src_mod:
                        edges_set.add((src_mod, target))

            elif isinstance(node, ast.ImportFrom):
                if node.level > 0:
                    up = node.level - 1
                    if up == 0:
                        base_parts = list(pkg_context)
                    elif up <= len(pkg_context):
                        base_parts = pkg_context[:-up]
                    else:
                        continue

                    if node.module:
                        base_parts = base_parts + node.module.split(".")
                else:
                    if not node.module:
                        continue
                    base_parts = node.module.split(".")

                for alias in node.names:
                    if alias.name == "*":
                        candidate = ".".join(base_parts)
                    else:
                        candidate = ".".join(base_parts + [alias.name])

                    target = _match_known_module(candidate, known_modules)
                    if target and target != src_mod:
                        edges_set.add((src_mod, target))

    return sorted(known_modules), sorted(edges_set), syntax_errors
