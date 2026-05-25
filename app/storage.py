import sqlite3
from pathlib import Path
from .models import GeneratedTestCase

class TestCaseRepository:
    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._connect() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS test_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_name TEXT,
                    module_path TEXT,
                    class_name TEXT,
                    method_name TEXT,
                    test_code TEXT,
                    generated_at TEXT,
                    status TEXT
                )
            ''')

    def save_cases(self, cases: list[GeneratedTestCase]) -> None:
        with self._connect() as conn:
            conn.executemany('''
                INSERT INTO test_cases(project_name, module_path, class_name, method_name, test_code, generated_at, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', [(c.project_name, c.module_path, c.class_name, c.method_name, c.test_code, c.generated_at, c.status) for c in cases])

    def list_cases(self, project_name: str | None = None) -> list[tuple]:
        with self._connect() as conn:
            if project_name:
                return conn.execute('SELECT id, project_name, class_name, method_name, generated_at, status FROM test_cases WHERE project_name=? ORDER BY id DESC', (project_name,)).fetchall()
            return conn.execute('SELECT id, project_name, class_name, method_name, generated_at, status FROM test_cases ORDER BY id DESC').fetchall()
