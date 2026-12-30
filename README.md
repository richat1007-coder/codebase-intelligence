# Codebase Intelligence

A lightweight Python tool that scans a local Python project, extracts import relationships, detects TODO/FIXME/HACK comments, and exports a structured JSON report.

## Features

- Recursively discovers Python files while excluding common generated and dependency directories.
- Records relative file paths, file counts, total size, and scan errors.
- Extracts imports with Python's AST parser and builds a simple module dependency graph.
- Detects TODO, FIXME, and HACK markers in standalone and inline Python comments (without matching marker text inside strings).
- Produces a JSON-serializable report with summary statistics.

## Requirements

- Python 3.10 or newer
- `pytest` to run the test suite

## Installation

```bash
git clone https://github.com/richat1007-coder/codebase-intelligence.git
cd codebase-intelligence
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run tests

```bash
python -m pytest -q
```

## Usage

The scanner returns a `ScanResult`. The analyzer's graph builder accepts a mapping of module names to file paths. This MVP uses each file's stem as its module name, so projects with duplicate filenames in different directories should use unique module keys when building the mapping.

```python
from pathlib import Path
from codebase_intelligence import analyzer, reporter, scanner

project_root = Path("/path/to/your/python-project")  # Replace with your project path.
scan = scanner.scan_directory(project_root)

module_files = {
    path.stem: str(project_root / path)
    for path in scan.python_files
}
dependency_graph = analyzer.build_dependency_graph(module_files)

issues = []
for file_path in scan.python_files:
    issues.extend(analyzer.detect_issues(str(project_root / file_path)))

file_inventory = {
    "python_files": [path.as_posix() for path in scan.python_files],
    "total_files": scan.total_files,
    "total_bytes": scan.total_bytes,
    "errors": scan.errors,
}
report = reporter.generate_report(file_inventory, dependency_graph, issues)
print(reporter.serialize_report(report))
```

## Current scope and limitations

- Import extraction records top-level package names. Relative-import resolution and full package-aware module identity are not yet implemented.
- Syntax errors and unreadable source files are skipped by import extraction; scanner errors are available on `ScanResult.errors`.
- This is a lightweight static-analysis MVP, not a replacement for tools such as Ruff, mypy, or a full dependency resolver.

## Development

Pull requests should include tests for behavior changes. GitHub Actions runs the test suite on pushes and pull requests.

## License

MIT
