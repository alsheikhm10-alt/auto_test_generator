import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from .analyzer import CodeAnalyzer
from .generator import TestCaseGenerator
from .storage import TestCaseRepository
from .compiler import ProjectCompiler
from .runner import TestRunner

APP_ROOT = Path(__file__).resolve().parents[1]

class TestGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Automatic Test Case Generator")
        self.geometry("1050x720")
        self.project_path: Path | None = None
        self.functions = []
        self.generated_cases = []
        self.analyzer = CodeAnalyzer()
        self.generator = TestCaseGenerator()
        self.repo = TestCaseRepository(APP_ROOT / "database" / "testcases.db")
        self.compiler = ProjectCompiler()
        self.runner = TestRunner()
        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self, padding=8)
        top.pack(fill=tk.X)
        ttk.Button(top, text="Open Project", command=self.open_project).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Generate Test Cases", command=self.generate_tests).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Save Test Cases", command=self.save_tests).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Display Saved Cases", command=self.display_saved).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Compile / Syntax Check", command=self.compile_project).pack(side=tk.LEFT, padx=4)
        ttk.Button(top, text="Run Tests", command=self.run_tests).pack(side=tk.LEFT, padx=4)

        self.project_label = ttk.Label(self, text="No project selected", padding=8)
        self.project_label.pack(fill=tk.X)

        middle = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        middle.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        left = ttk.Frame(middle)
        right = ttk.Frame(middle)
        middle.add(left, weight=1)
        middle.add(right, weight=3)

        ttk.Label(left, text="Detected Functions / Methods").pack(anchor=tk.W)
        self.tree = ttk.Treeview(left, columns=("file", "line"), show="tree headings")
        self.tree.heading("#0", text="Name")
        self.tree.heading("file", text="File")
        self.tree.heading("line", text="Line")
        self.tree.pack(fill=tk.BOTH, expand=True)

        ttk.Label(right, text="Output").pack(anchor=tk.W)
        self.output = tk.Text(right, wrap=tk.NONE)
        self.output.pack(fill=tk.BOTH, expand=True)

    def log(self, text: str):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)

    def open_project(self):
        path = filedialog.askdirectory(title="Select Python project folder")
        if not path:
            return
        self.project_path = Path(path)
        self.project_label.config(text=f"Project: {self.project_path}")
        self.functions = self.analyzer.analyze_project(self.project_path)
        self.tree.delete(*self.tree.get_children())
        for info in self.functions:
            self.tree.insert("", tk.END, text=info.display_name, values=(info.module_path.name, info.lineno))
        self.log(f"Loaded project: {self.project_path}\nDetected {len(self.functions)} testable functions/methods.")

    def generate_tests(self):
        if not self.project_path:
            messagebox.showwarning("Missing project", "Please open a project first.")
            return
        self.generated_cases = self.generator.generate_project_tests(self.project_path, self.functions)
        tests_dir = APP_ROOT / "generated_tests"
        tests_dir.mkdir(exist_ok=True)
        for idx, case in enumerate(self.generated_cases, start=1):
            module_stem = Path(case.module_path).stem
            output_path = tests_dir / f"test_{module_stem}_{idx}.py"
            output_path.write_text(case.test_code, encoding="utf-8")
        combined = "\n\n".join(c.test_code for c in self.generated_cases)
        self.log(combined or "No test cases generated.")

    def save_tests(self):
        if not self.generated_cases:
            messagebox.showwarning("No generated tests", "Generate test cases first.")
            return
        self.repo.save_cases(self.generated_cases)
        messagebox.showinfo("Saved", f"Saved {len(self.generated_cases)} generated test file(s) to SQLite database.")

    def display_saved(self):
        rows = self.repo.list_cases(self.project_path.name if self.project_path else None)
        text = "Saved test cases:\n\n" + "\n".join(str(row) for row in rows)
        self.log(text)

    def compile_project(self):
        if not self.project_path:
            messagebox.showwarning("Missing project", "Please open a project first.")
            return
        ok, output = self.compiler.compile_project(self.project_path)
        self.log(output)
        if ok:
            messagebox.showinfo("Compile", "Compilation/syntax check successful.")
        else:
            messagebox.showerror("Compile errors", "Compilation/syntax check failed. See output.")

    def run_tests(self):
        tests_dir = APP_ROOT / "generated_tests"
        ok, output = self.runner.run_tests(tests_dir)
        self.log(output)
        if ok:
            messagebox.showinfo("Tests", "All tests passed.")
        else:
            messagebox.showerror("Tests", "Some tests failed. See output.")
