import ast
from pathlib import Path
from typing import Any
from .models import FunctionInfo

SUPPORTED_SIMPLE_VALUES = {
    "int": 2,
    "float": 2.5,
    "str": "sample",
    "bool": True,
}

class CodeAnalyzer:
    """Analyze Python source files and extract testable functions/methods."""

    def analyze_project(self, project_path: str | Path) -> list[FunctionInfo]:
        project = Path(project_path)
        infos: list[FunctionInfo] = []
        for py_file in project.rglob("*.py"):
            if "generated_tests" in py_file.parts or py_file.name.startswith("test_"):
                continue
            infos.extend(self.analyze_file(py_file))
        return infos

    def analyze_file(self, file_path: str | Path) -> list[FunctionInfo]:
        path = Path(file_path)
        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source)
        except Exception:
            return []

        infos: list[FunctionInfo] = []
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                infos.append(self._function_info(path, node, None))
            elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and not item.name.startswith("_") and item.name != "__init__":
                        infos.append(self._function_info(path, item, node.name))
        return infos

    def _function_info(self, path: Path, node: ast.FunctionDef, class_name: str | None) -> FunctionInfo:
        args = [arg.arg for arg in node.args.args]
        if class_name and args and args[0] == "self":
            args = args[1:]
        defaults_count = len(node.args.defaults)
        has_return_value = self._has_return_value(node)
        returns_bool_like = node.name.startswith(("is_", "has_", "can_", "should_"))
        sample_values = self._sample_args(args)
        expected, can_compute = self._try_compute_expected(node, sample_values)
        return FunctionInfo(
            name=node.name,
            module_path=path,
            class_name=class_name,
            args=args,
            defaults_count=defaults_count,
            has_return_value=has_return_value,
            returns_bool_like=returns_bool_like,
            expected_value=expected,
            can_compute_expected=can_compute,
            lineno=getattr(node, "lineno", 0),
        )

    def _has_return_value(self, node: ast.FunctionDef) -> bool:
        for child in ast.walk(node):
            if isinstance(child, ast.Return) and child.value is not None:
                return True
        return False

    def _sample_args(self, args: list[str]) -> dict[str, Any]:
        values: dict[str, Any] = {}
        for arg in args:
            low = arg.lower()
            if low.startswith(("is_", "has_", "can_")) or low in {"flag", "active", "enabled"}:
                values[arg] = True
            elif "name" in low or "text" in low or "message" in low:
                values[arg] = "sample"
            elif "price" in low or "rate" in low or "amount" in low:
                values[arg] = 2.5
            else:
                values[arg] = 2
        return values

    def _try_compute_expected(self, node: ast.FunctionDef, sample_values: dict[str, Any]) -> tuple[Any, bool]:
        for child in ast.walk(node):
            if isinstance(child, ast.Return) and child.value is not None:
                try:
                    return self._safe_eval(child.value, sample_values), True
                except Exception:
                    return None, False
        return None, False

    def _safe_eval(self, node: ast.AST, names: dict[str, Any]) -> Any:
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            return names[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -self._safe_eval(node.operand, names)
        if isinstance(node, ast.BinOp):
            left = self._safe_eval(node.left, names)
            right = self._safe_eval(node.right, names)
            if isinstance(node.op, ast.Add): return left + right
            if isinstance(node.op, ast.Sub): return left - right
            if isinstance(node.op, ast.Mult): return left * right
            if isinstance(node.op, ast.Div): return left / right
            if isinstance(node.op, ast.FloorDiv): return left // right
            if isinstance(node.op, ast.Mod): return left % right
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and len(node.comparators) == 1:
            left = self._safe_eval(node.left, names)
            right = self._safe_eval(node.comparators[0], names)
            op = node.ops[0]
            if isinstance(op, ast.Gt): return left > right
            if isinstance(op, ast.GtE): return left >= right
            if isinstance(op, ast.Lt): return left < right
            if isinstance(op, ast.LtE): return left <= right
            if isinstance(op, ast.Eq): return left == right
            if isinstance(op, ast.NotEq): return left != right
        raise ValueError("Unsupported expression")
