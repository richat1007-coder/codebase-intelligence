# Codebase Intelligence & Issue Triage

A Python tool for analyzing local Python repositories.

## MVP Features

1. Scan a selected Python project directory
2. Generate a file and folder inventory
3. Extract Python imports and build a module dependency graph
4. Detect TODO/FIXME comments and common code-quality issues
5. Generate a structured JSON analysis report
6. pytest tests for core functionality

## Project Structure

```text
codebase-intelligence/
├── codebase_intelligence/   # Core source code
│   ├── __init__.py
│   ├── scanner.py         # Directory scanning and file discovery
│   ├── analyzer.py        # AST-based import parsing and issue detection
│   └── reporter.py        # JSON report generation
├── tests/                 # Test suite
│   ├── __init__.py
│   ├── test_scanner.py
│   ├── test_analyzer.py
│   ├── test_reporter.py
│   └── test_integration.py
├── PLAN.md
├── requirements.txt
└── .gitignore
```

## Installation

```bash
pip install -r requirements.txt
```

## Running Tests

```bash
pytest tests/
```

## Usage

```python
from codebase_intelligence import scanner, analyzer, reporter

# Scan a directory
files_inventory = scanner.discover_python_files("/path/to/project")

# Extract imports for a module
imports = analyzer.extract_imports("/path/to/project/module.py")

# Detect TODO/FIXME/HACK issues
issues = analyzer.detect_issues("/path/to/project/module.py")

# Generate report
# Note: dep_graph requires a map of module names to file paths
report = reporter.generate_report(files_inventory, dependency_graph, issues)
json_report = reporter.serialize_report(report)
print(json_report)
```

## Requirements

- Python 3.12+
- Dependencies: `pytest` (for running tests)

## License

MIT