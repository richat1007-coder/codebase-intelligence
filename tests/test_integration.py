"""End-to-end integration test for the complete analysis pipeline.

This test creates a temporary Python project with:
- 3+ Python modules
- Inter-module imports
- TODO and FIXME comments

Then runs the complete scanner → analyzer → reporter → JSON pipeline
and verifies the output.
"""

import sys
import os
import tempfile
import json
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from codebase_intelligence import scanner, analyzer, reporter


def test_end_to_end_pipeline():
    """Test the complete analysis pipeline on a temporary project."""

    # Create a temporary test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Create 3 Python modules with inter-module imports
        # Module 1: main.py (imports utils and models)
        main_py = tmpdir / "main.py"
        main_py.write_text(
            "# Main application module\n"
            "import utils\n"
            "import models\n"
            "from os import path\n"
            "\n"
            "# TODO: Add main entry point\n"
            "def main():\n"
            "    pass\n"
        )

        # Module 2: utils.py (imports json, has a FIXME)
        utils_py = tmpdir / "utils.py"
        utils_py.write_text(
            "# Utility functions\n"
            "import json\n"
            "import sys\n"
            "\n"
            "# FIXME: Improve error handling\n"
            "def helper():\n"
            "    return None\n"
        )

        # Module 3: models.py (imports utils, creating a dependency cycle)
        models_py = tmpdir / "models.py"
        models_py.write_text(
            "# Data models\n"
            "import utils\n"
            "from typing import Optional\n"
            "\n"
            "class Model:\n"
            "    pass\n"
        )

        # Create a subdirectory with another module
        subdir = tmpdir / "subpkg"
        subdir.mkdir()
        helper_py = subdir / "helper.py"
        helper_py.write_text(
            "# Helper module in subpackage\n"
            "import os\n"
            "\n"
            "# HACK: Temporary workaround\n"
            "def assist():\n"
            "    pass\n"
        )

        print("=" * 60)
        print("END-TO-END INTEGRATION TEST")
        print("=" * 60)
        print(f"\nTest project created at: {tmpdir}")
        print(f"Modules: main.py, utils.py, models.py, subpkg/helper.py")

        # STEP 1: Run scanner
        print("\n--- STEP 1: SCANNER ---")
        scan_result = scanner.scan_directory(str(tmpdir))
        print(f"Files found: {scan_result.total_files}")
        print(f"Total bytes: {scan_result.total_bytes}")
        print(f"Python files: {[str(f) for f in scan_result.python_files]}")
        print(f"Errors: {scan_result.errors}")

        assert scan_result.total_files == 4, f"Expected 4 files, got {scan_result.total_files}"
        assert scan_result.total_bytes > 0
        assert len(scan_result.errors) == 0

        # STEP 2: Run analyzer (extract imports, build graph, detect issues)
        print("\n--- STEP 2: ANALYZER ---")

        # Build module_files mapping
        module_files = {}
        for py_file in scan_result.python_files:
            # Use the stem (filename without .py) as module name
            full_path = tmpdir / py_file
            module_name = py_file.stem
            module_files[module_name] = str(full_path)

        print(f"Module files: {module_files}")

        # Extract imports for each module
        all_imports = {}
        for module_name, file_path in module_files.items():
            imports = analyzer.extract_imports(file_path)
            all_imports[module_name] = imports
            print(f"  {module_name} imports: {imports}")

        # Verify imports were extracted correctly
        assert "utils" in all_imports["main"], "main.py should import utils"
        assert "models" in all_imports["main"], "main.py should import models"
        assert "json" in all_imports["utils"], "utils.py should import json"
        assert "utils" in all_imports["models"], "models.py should import utils"

        # Build dependency graph
        print("\nBuilding dependency graph...")
        dep_graph = analyzer.build_dependency_graph(module_files)
        print(f"Dependency graph: {dep_graph}")

        # Verify dependency graph
        assert "main" in dep_graph
        assert "utils" in dep_graph["main"], "main should depend on utils"
        assert "models" in dep_graph["main"], "main should depend on models"
        assert "utils" in dep_graph["models"], "models should depend on utils"

        # Detect issues in all files
        print("\nDetecting issues...")
        all_issues = []
        for module_name, file_path in module_files.items():
            issues = analyzer.detect_issues(file_path)
            all_issues.extend(issues)
            if issues:
                print(f"  {module_name}: {issues}")

        print(f"\nTotal issues found: {len(all_issues)}")
        print(f"Issues: {all_issues}")

        # Verify issues were detected
        assert len(all_issues) >= 3, f"Expected at least 3 issues (TODO, FIXME, HACK), got {len(all_issues)}"
        issue_types = [i["type"] for i in all_issues]
        assert "TODO" in issue_types, "Should detect TODO comment"
        assert "FIXME" in issue_types, "Should detect FIXME comment"
        assert "HACK" in issue_types, "Should detect HACK comment"

        # STEP 3: Generate report
        print("\n--- STEP 3: REPORTER (generate_report) ---")

        # Build file inventory dict from scan result
        file_inventory = {
            "total_files": scan_result.total_files,
            "total_bytes": scan_result.total_bytes,
            "python_files": [str(f) for f in scan_result.python_files],
        }

        report = reporter.generate_report(file_inventory, dep_graph, all_issues)
        print(f"Report keys: {report.keys()}")
        print(f"Summary: {report['summary']}")

        # Verify report structure
        assert "file_inventory" in report
        assert "dependency_graph" in report
        assert "issues" in report
        assert "summary" in report
        assert report["summary"]["total_files"] == 4
        assert report["summary"]["total_issues"] == len(all_issues)
        assert report["summary"]["total_modules"] == 4

        # STEP 4: Serialize report to JSON
        print("\n--- STEP 4: REPORTER (serialize_report) ---")
        json_str = reporter.serialize_report(report)
        print(f"JSON length: {len(json_str)} characters")
        print(f"\nJSON Report:\n{json_str}")

        # Verify JSON is valid and can be parsed back
        parsed = json.loads(json_str)
        assert parsed == report, "Round-trip should preserve data"

        # Verify JSON is readable (has indentation)
        assert "\n" in json_str, "JSON should be pretty-printed"
        assert "  " in json_str, "JSON should have indentation"

        print("\n" + "=" * 60)
        print("END-TO-END TEST PASSED!")
        print("=" * 60)
        print("\nPipeline verification:")
        print(f"  ✓ Scanner found {scan_result.total_files} Python files")
        print(f"  ✓ Analyzer extracted imports from {len(module_files)} modules")
        print(f"  ✓ Dependency graph built with {sum(len(v) for v in dep_graph.values())} edges")
        print(f"  ✓ Detected {len(all_issues)} code quality issues (TODO/FIXME/HACK)")
        print(f"  ✓ Report generated with summary statistics")
        print(f"  ✓ JSON serialization successful ({len(json_str)} bytes)")
        print(f"  ✓ Round-trip verification passed")

        # Test function should assert, not return boolean (pytest warning fix)
        assert True


if __name__ == "__main__":
    test_end_to_end_pipeline()
    print("\n✓ All integration tests passed!")
    sys.exit(0)
