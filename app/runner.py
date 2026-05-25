import subprocess
import sys
from pathlib import Path

class TestRunner:
    def run_tests(self, tests_dir: str | Path) -> tuple[bool, str]:
        tests = Path(tests_dir)
        tests.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, "-m", "unittest", "discover", "-s", str(tests), "-p", "test_*.py", "-v"]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        output = (proc.stdout or "") + (proc.stderr or "")
        return proc.returncode == 0, output
