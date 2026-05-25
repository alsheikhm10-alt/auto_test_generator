# Automatic Test Case Generator - Python Version

This is a Python implementation of the graduation project idea: automatic generation of test cases for a system under development.

The application opens a Python project, analyzes source files, detects classes/functions/methods, generates Python `unittest` test cases, saves them in SQLite, checks syntax, and runs generated tests.

## Features

- Desktop GUI using Tkinter
- Opens a Python project folder
- Parses `.py` files using Python AST
- Detects public module functions and class methods
- Generates `unittest` test files automatically
- Saves generated cases into SQLite
- Displays saved cases
- Performs syntax/compile check using `py_compile`
- Runs generated tests using Python `unittest`

## How to Run

```bash
python run_app.py
```

## Suggested Demo

1. Run the app.
2. Click **Open Project**.
3. Select the included `sample_project` folder.
4. Click **Generate Test Cases**.
5. Click **Save Test Cases**.
6. Click **Compile / Syntax Check**.
7. Click **Run Tests**.

## Project Structure

```text
auto_test_generator_python/
├── app/
│   ├── analyzer.py
│   ├── compiler.py
│   ├── generator.py
│   ├── models.py
│   ├── runner.py
│   ├── storage.py
│   └── ui.py
├── database/
├── generated_tests/
├── sample_project/
│   └── calculator.py
├── run_app.py
├── requirements.txt
└── README.md
```

## Limitations

This first version is intentionally simple for academic demonstration. It supports simple functions and methods, simple arguments, simple return expressions, and smoke assertions when exact expected results cannot be safely inferred.

Future improvements could include branch coverage, AI-assisted expected result prediction, pytest support, mocking, coverage reports, and IDE plugin integration.
