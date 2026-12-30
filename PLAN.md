# Codebase Intelligence & Issue Triage - Project Plan

## Project Goal
Build a Python tool that analyzes local Python repositories to generate file inventories, dependency graphs, and detect code-quality issues.

## MVP Requirements

1. **Scan a selected Python project directory**
   - Accept a target directory path as input
   - Validate the directory exists and contains Python files

2. **Generate a file and folder inventory**
   - Walk the directory tree using `pathlib`
   - Record all files and folders with their paths
   - Support exclusion of common directories (`.git`, `__pycache__`, `venv`)

3. **Extract Python imports and build a module dependency graph**
   - Parse Python files using the `ast` module
   - Extract `import` and `from ... import` statements
   - Build a directed graph representing module dependencies

4. **Detect TODO/FIXME comments and common code-quality issues**
   - Scan Python source files for `TODO`, `FIXME`, `HACK` comments
   - Report line numbers and associated comments
   - Support configurable severity levels

5. **Generate a structured JSON analysis report**
   - Output comprehensive JSON with all findings
   - Include: file inventory, dependency graph, issues detected
   - Make the report machine-readable and extensible

6. **Include pytest tests for core functionality**
   - Test the scanner module
   - Test the AST parser/importer
   - Test the issue detector
   - Test report generation

## Architecture

```
codebase_intelligence/
├── __init__.py          # Package init
├── scanner.py           # Directory scanning and file discovery
├── analyzer.py          # AST-based import parsing and issue detection
├── reporter.py          # JSON report generation
├── tests/
│   ├── test_scanner.py
│   ├── test_analyzer.py
│   └── test_reporter.py
├── PLAN.md              # Project plan (this file)
└── README.md            # Project overview
```

## Technology Stack

- **Python 3.14.2** (available in environment)
- **pathlib** - Directory traversal and file path operations
- **ast** - Python source code parsing for import extraction
- **json** - Report serialization
- **pytest** - Test framework

## Project Structure Plan

1. Create package directory `codebase_intelligence/`
2. Create `__init__.py`
3. Implement `scanner.py` - directory walking and file discovery
4. Implement `analyzer.py` - AST import parsing and issue detection
5. Implement `reporter.py` - JSON report generation
6. Create test files in `tests/` directory
7. Create a main entry point script

## Next Steps

- [ ] Create package structure
- [ ] Implement scanner module
- [ ] Implement analyzer module
- [ ] Implement reporter module
- [ ] Write core tests
- [ ] Test with a sample Python project
