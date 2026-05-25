from __future__ import annotations
from datetime import datetime
from pathlib import Path
import reprlib
from .models import FunctionInfo, GeneratedTestCase

class TestCaseGenerator:
    """Generate Python unittest test cases from FunctionInfo objects."""

    def generate_project_tests(self, project_path: str | Path, functions: list[FunctionInfo]) -> list[GeneratedTestCase]:
        project = Path(project_path)
        grouped: dict[Path, list[FunctionInfo]] = {}
        for info in functions:
            grouped.setdefault(info.module_path, []).append(info)

        cases: list[GeneratedTestCase] = []
        for module_path, infos in grouped.items():
            code = self._generate_file(project, module_path, infos)
            class_names = ", ".join(sorted({i.class_name or "module" for i in infos}))
            method_names = ", ".join(i.display_name for i in infos)
            cases.append(GeneratedTestCase(
                project_name=project.name,
                module_path=str(module_path),
                class_name=class_names,
                method_name=method_names,
                test_code=code,
                generated_at=datetime.now().isoformat(timespec="seconds"),
            ))
        return cases

    def _generate_file(self, project: Path, module_path: Path, infos: list[FunctionInfo]) -> str:
        test_class_name = "Generated" + "".join(part.title() for part in module_path.stem.split("_")) + "Test"
        module_alias = "module_under_test"
        imports = f'''# Auto-generated test cases. Review TODO assertions before production use.\nimport unittest\nimport importlib.util\nfrom pathlib import Path\n\nMODULE_PATH = Path(r"{module_path}")\nspec = importlib.util.spec_from_file_location("{module_path.stem}_under_test", MODULE_PATH)\n{module_alias} = importlib.util.module_from_spec(spec)\nspec.loader.exec_module({module_alias})\n\n'''
        body = [f"class {test_class_name}(unittest.TestCase):"]
        for info in infos:
            body.append(self._generate_test_method(info, module_alias))
        body.append('\n\nif __name__ == "__main__":\n    unittest.main()\n')
        return imports + "\n".join(body)

    def _sample_value_for_arg(self, arg: str):
        low = arg.lower()
        if low.startswith(("is_", "has_", "can_")) or low in {"flag", "active", "enabled"}:
            return True
        if "name" in low or "text" in low or "message" in low:
            return "sample"
        if "price" in low or "rate" in low or "amount" in low:
            return 2.5
        return 2

    def _generate_test_method(self, info: FunctionInfo, module_alias: str) -> str:
        test_name = f"test_{(info.class_name + '_' if info.class_name else '')}{info.name}"
        sample_args = [self._sample_value_for_arg(a) for a in info.args]
        args_code = ", ".join(reprlib.repr(v) for v in sample_args)
        lines = [f"\n    def {test_name}(self):"]
        lines.append(f"        # Auto-generated for {info.display_name} at line {info.lineno}")
        if info.class_name:
            lines.append(f"        obj = {module_alias}.{info.class_name}()")
            lines.append(f"        result = obj.{info.name}({args_code})")
        else:
            lines.append(f"        result = {module_alias}.{info.name}({args_code})")

        if info.can_compute_expected:
            lines.append(f"        self.assertEqual({repr(info.expected_value)}, result)")
        elif info.returns_bool_like:
            lines.append("        self.assertIsInstance(result, bool)")
        elif info.has_return_value:
            lines.append("        # TODO: Replace this smoke assertion with the exact expected result.")
            lines.append("        self.assertIsNotNone(result)")
        else:
            lines.append("        self.assertIsNone(result)")
        return "\n".join(lines)
