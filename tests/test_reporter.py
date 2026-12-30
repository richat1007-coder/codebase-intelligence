"""Pytest tests for the reporter module."""

import sys
import os
from pathlib import Path

# Add the project root to the path so we can import the module
sys.path.insert(0, str(Path(__file__).parent.parent))

from codebase_intelligence.reporter import generate_report, serialize_report


def test_generate_report_normal():
    """Test generating a report with normal data."""
    file_inventory = {
        "total_files": 5,
        "total_bytes": 15320,
        "python_files": ["main.py", "utils.py", "models.py"],
    }
    dependency_graph = {
        "main": ["utils", "models"],
        "utils": [],
        "models": ["db"],
    }
    issues = [
        {"type": "TODO", "line": 5, "text": "fix this later"},
        {"type": "FIXME", "line": 12, "text": "refactor needed"},
    ]

    report = generate_report(file_inventory, dependency_graph, issues)

    assert "file_inventory" in report
    assert "dependency_graph" in report
    assert "issues" in report
    assert "summary" in report

    assert report["file_inventory"]["total_files"] == 5
    assert report["file_inventory"]["total_bytes"] == 15320
    assert report["summary"]["total_modules"] == 3
    assert report["summary"]["total_issues"] == 2


def test_generate_report_empty():
    """Test generating a report with empty data."""
    file_inventory = {}
    dependency_graph = {}
    issues = []

    report = generate_report(file_inventory, dependency_graph, issues)

    assert "file_inventory" in report
    assert "dependency_graph" in report
    assert "issues" in report
    assert "summary" in report

    assert report["file_inventory"] == {}
    assert report["dependency_graph"] == {}
    assert report["issues"] == []
    assert report["summary"]["total_files"] == 0
    assert report["summary"]["total_modules"] == 0
    assert report["summary"]["total_issues"] == 0


def test_generate_report_missing_keys():
    """Test generating a report with partial data (missing keys)."""
    file_inventory = {"total_files": 3}  # missing total_bytes
    dependency_graph = {"mod1": []}  # one module
    issues = []

    report = generate_report(file_inventory, dependency_graph, issues)

    assert report["file_inventory"]["total_files"] == 3
    # missing key should default to 0
    assert report["summary"]["total_bytes"] == 0
    assert report["summary"]["total_modules"] == 1
    assert report["summary"]["total_issues"] == 0


def test_serialize_report_normal():
    """Test serializing a normal report to JSON."""
    file_inventory = {"total_files": 2, "total_bytes": 512}
    dependency_graph = {"a": ["b"]}
    issues = [{"type": "TODO", "line": 1, "text": "fix me"}]

    report = generate_report(file_inventory, dependency_graph, issues)
    json_str = serialize_report(report)

    assert isinstance(json_str, str)
    # Verify it's valid JSON
    import json as json_module
    parsed = json_module.loads(json_str)
    assert parsed == report


def test_serialize_report_empty():
    """Test serializing an empty report to JSON."""
    file_inventory = {}
    dependency_graph = {}
    issues = []

    report = generate_report(file_inventory, dependency_graph, issues)
    json_str = serialize_report(report)

    assert isinstance(json_str, str)
    parsed = __import__("json").loads(json_str)
    assert parsed == report


def test_serialize_report_invalid_input():
    """Test that serialize_report raises TypeError for non-dict input."""
    try:
        serialize_report("not a dict")
        assert False, "Should have raised TypeError"
    except TypeError:
        pass


def test_serialize_report_with_summary():
    """Test that serialized JSON contains the summary section."""
    file_inventory = {"total_files": 10, "total_bytes": 102400}
    dependency_graph = {"mod": []}
    issues = []

    report = generate_report(file_inventory, dependency_graph, issues)
    json_str = serialize_report(report)

    parsed = __import__("json").loads(json_str)
    summary = parsed["summary"]
    assert summary["total_files"] == 10
    assert summary["total_bytes"] == 102400
    assert summary["total_modules"] == 1
    assert summary["total_issues"] == 0


if __name__ == "__main__":
    # Run a quick manual check
    import json

    # Test generate_report
    file_inventory = {"total_files": 5, "total_bytes": 2048}
    dependency_graph = {"main": ["utils"]}
    issues = [{"type": "TODO", "line": 3, "text": "optimize"}]

    report = __import__("codebase_intelligence.reporter").generate_report(
        file_inventory, dependency_graph, issues
    )
    print("Generated report:")
    print(report)

    # Test serialize_report
    json_str = __import__("codebase_intelligence.reporter").serialize_report(report)
    print("\nSerialized JSON:")
    print(json_str)

    # Verify round-trip
    parsed = json.loads(json_str)
    assert parsed == report
    print("\nRound-trip successful!")
