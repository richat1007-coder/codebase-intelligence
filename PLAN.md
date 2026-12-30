# Codebase Intelligence — Project Plan

## Goal
Analyze a local Python repository and produce a file inventory, a lightweight import dependency graph, code-marker findings, and a machine-readable JSON report.

## Implemented MVP
- [x] Recursively scan Python files and return relative paths, file counts, byte totals, and scan errors.
- [x] Exclude common generated/dependency directories and hidden paths.
- [x] Extract imports using Python's `ast` module.
- [x] Build a basic dependency graph from a caller-provided module-name-to-file-path mapping.
- [x] Detect TODO/FIXME/HACK markers in Python comments.
- [x] Generate and serialize structured JSON reports.
- [x] Cover core behavior with unit and end-to-end tests.
- [x] Run tests automatically with GitHub Actions.

## Known limitations
- Import extraction currently records top-level package names; it does not resolve relative imports.
- The graph builder relies on caller-provided module names. Package-aware identity and duplicate-filename handling need a future design.
- The scanner focuses on `.py` files rather than producing a complete inventory of every file and folder.
- Marker detection is intentionally limited to TODO, FIXME, and HACK comments; it is not a general linter.

## Next improvements
1. Introduce package-aware module names and resolve relative imports.
2. Add a stable public API/CLI entry point and configurable JSON output path.
3. Add report schema/version metadata and validation.
4. Add optional severity configuration and richer issue categories.
5. Add type checking and linting once project configuration is established.
