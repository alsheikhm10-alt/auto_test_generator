from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

@dataclass
class FunctionInfo:
    name: str
    module_path: Path
    class_name: Optional[str]
    args: list[str]
    defaults_count: int
    has_return_value: bool
    returns_bool_like: bool
    expected_value: Any = None
    can_compute_expected: bool = False
    lineno: int = 0

    @property
    def display_name(self) -> str:
        if self.class_name:
            return f"{self.class_name}.{self.name}"
        return self.name

@dataclass
class GeneratedTestCase:
    project_name: str
    module_path: str
    class_name: str
    method_name: str
    test_code: str
    generated_at: str
    status: str = "generated"
