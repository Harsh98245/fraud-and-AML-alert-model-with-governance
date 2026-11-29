"""Fail if a public source or script function is absent from the architecture explainer."""

from __future__ import annotations

import ast
from pathlib import Path


def public_symbols(path: str) -> list[str]:
    """Collect public function and class-method names from one Python file."""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    symbols = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            symbols.append(node.name)
        if isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) and not child.name.startswith("_"):
                    symbols.append(f"{node.name}.{child.name}")
    return symbols


def main() -> int:
    """Scan src and scripts and report every undocumented public symbol."""
    explainer = Path("docs/ARCHITECTURE_EXPLAINED.md")
    text = explainer.read_text(encoding="utf-8") if explainer.exists() else ""
    missing = []
    for root in (Path("src"), Path("scripts")):
        for path in sorted(root.rglob("*.py")):
            for symbol in public_symbols(str(path)):
                if symbol not in text:
                    missing.append(f"{path}: {symbol}")
    if missing:
        print("Missing architecture documentation for:")
        print("\n".join(missing))
        return 1
    print("Architecture documentation covers all public functions and class methods.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
