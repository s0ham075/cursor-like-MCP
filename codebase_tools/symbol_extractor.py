"""
Symbol Extraction Utility
Uses AST parsing to extract classes, functions, methods, imports, and variables from Python files.
"""

import ast
from pathlib import Path
from typing import Any, Dict, List, Optional


class SymbolExtractor:
    """Extracts code structure and symbols using Python's Abstract Syntax Tree (AST)."""

    async def extract(
        self,
        file_path: str,
        symbol_types: Optional[List[str]] = None
    ) -> str:
        """
        Extract structural symbols from a Python source file.
        
        Args:
            file_path: Path to the source code file.
            symbol_types: List of symbols to extract 
                (["function", "class", "method", "import", "variable"])
        
        Returns:
            String summary of extracted symbols with locations and signatures.
        """

        path = Path(file_path)
        if not path.exists():
            return f"❌ File not found: {file_path}"

        if not path.suffix == ".py":
            return f"⚠️ Symbol extraction currently supports only Python files."

        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source)
        except Exception as e:
            return f"⚠️ Error parsing file: {str(e)}"

        # Define extraction categories
        extract_all = symbol_types is None
        symbol_types = [s.lower() for s in symbol_types or []]

        symbols = []

        for node in ast.walk(tree):
            # Extract classes
            if isinstance(node, ast.ClassDef) and (extract_all or "class" in symbol_types):
                symbols.append(
                    {
                        "type": "class",
                        "name": node.name,
                        "lineno": node.lineno,
                        "doc": ast.get_docstring(node),
                    }
                )

            # Extract functions (top-level or inside classes)
            elif isinstance(node, ast.FunctionDef) and (extract_all or "function" in symbol_types or "method" in symbol_types):
                parent = self._find_parent_class(node, tree)
                kind = "method" if parent else "function"
                if extract_all or kind in symbol_types:
                    signature = self._format_signature(node)
                    symbols.append(
                        {
                            "type": kind,
                            "name": f"{parent + '.' if parent else ''}{node.name}",
                            "signature": signature,
                            "lineno": node.lineno,
                            "doc": ast.get_docstring(node),
                        }
                    )

            # Extract imports
            elif isinstance(node, ast.Import) and (extract_all or "import" in symbol_types):
                for alias in node.names:
                    symbols.append(
                        {
                            "type": "import",
                            "name": alias.name,
                            "asname": alias.asname,
                            "lineno": node.lineno,
                        }
                    )

            elif isinstance(node, ast.ImportFrom) and (extract_all or "import" in symbol_types):
                module = node.module or ""
                for alias in node.names:
                    symbols.append(
                        {
                            "type": "import",
                            "name": f"{module}.{alias.name}",
                            "asname": alias.asname,
                            "lineno": node.lineno,
                        }
                    )

            # Extract top-level variables
            elif isinstance(node, ast.Assign) and (extract_all or "variable" in symbol_types):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        symbols.append(
                            {
                                "type": "variable",
                                "name": target.id,
                                "lineno": node.lineno,
                            }
                        )

        if not symbols:
            return "⚠️ No symbols found."

        # Format into a readable output
        formatted = "\n".join(
            [
                self._format_symbol_entry(sym)
                for sym in sorted(symbols, key=lambda x: x["lineno"])
            ]
        )

        summary = f"✅ Extracted {len(symbols)} symbols from {path.name}"
        return f"{summary}\n\n{formatted}"

    # -------------------------------
    # Internal Helper Methods
    # -------------------------------

    def _find_parent_class(self, node: ast.AST, tree: ast.AST) -> Optional[str]:
        """Find if a function belongs to a class (method detection)."""
        for parent in ast.walk(tree):
            if isinstance(parent, ast.ClassDef):
                if node in parent.body:
                    return parent.name
        return None

    def _format_signature(self, func_node: ast.FunctionDef) -> str:
        """Format function arguments into a readable signature."""
        args = []
        for arg in func_node.args.args:
            args.append(arg.arg)
        if func_node.args.vararg:
            args.append(f"*{func_node.args.vararg.arg}")
        if func_node.args.kwarg:
            args.append(f"**{func_node.args.kwarg.arg}")
        return f"({', '.join(args)})"

    def _format_symbol_entry(self, sym: Dict[str, Any]) -> str:
        """Pretty-print a symbol with type, line number, and docstring snippet."""
        base = f"[{sym['type'].upper()}] {sym['name']}  (line {sym['lineno']})"
        if "signature" in sym:
            base += f" {sym['signature']}"
        if sym.get("doc"):
            base += f"\n    → {sym['doc'].splitlines()[0][:80]}"
        return base
