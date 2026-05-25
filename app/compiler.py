import py_compile
from pathlib import Path

class ProjectCompiler:
    """Checks Python syntax by compiling .py files."""

    def compile_project(self, project_path: str | Path) -> tuple[bool, str]:
        project = Path(project_path)
        errors = []
        count = 0
        for py_file in project.rglob("*.py"):
            if "generated_tests" in py_file.parts or py_file.name.startswith("test_"):
                continue
            count += 1
            try:
                py_compile.compile(str(py_file), doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"{py_file}: {exc.msg}")
        if errors:
            return False, "\n".join(errors)
        return True, f"Compilation/syntax check successful. {count} Python files checked."
