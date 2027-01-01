"""Pytest tests for the analyzer module."""

import sys
from pathlib import Path

# Add the project root to the path so we can import the module
sys.path.insert(0, str(Path(__file__).parent.parent))

from codebase_intelligence.analyzer import (
    extract_imports,
    build_dependency_graph,
    detect_issues,
)
import tempfile


def test_extract_imports_basic():
    """Test basic import extraction from a Python file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test_module.py"
        file_path.write_text(
            "import os\nimport sys\nimport json\nimport requests\n"
        )
        imports = extract_imports(str(file_path))
        assert "os" in imports
        assert "sys" in imports
        assert "json" in imports
        # requests should be captured as its top-level name
        assert "requests" in imports


def test_extract_imports_from_import():
    """Test from...import statements."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "from_import.py"
        file_path.write_text("from os import path\nfrom sys import argv\n")
        imports = extract_imports(str(file_path))
        assert "os" in imports
        assert "sys" in imports


def test_extract_imports_nested():
    """Test nested module imports (import x.y.z)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "nested.py"
        file_path.write_text("import os.path\nimport sys\nimport typing\n")
        imports = extract_imports(str(file_path))
        assert "os" in imports  # takes top-level
        assert "sys" in imports
        assert "typing" in imports


def test_extract_imports_syntax_error():
    """Test that syntax errors return empty list."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "bad_syntax.py"
        file_path.write_text("this is not valid python {{{")
        imports = extract_imports(str(file_path))
        assert imports == []


def test_extract_imports_empty_file():
    """Test empty file returns empty list."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "empty.py"
        file_path.write_text("")
        imports = extract_imports(str(file_path))
        assert imports == []


def test_extract_imports_nonexistent():
    """Test nonexistent file returns empty list."""
    imports = extract_imports("/nonexistent/path/file.py")
    assert imports == []


def test_detect_issues_basic():
    """Test basic TODO/FIXME/HACK detection."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "issues.py"
        file_path.write_text(
            "x = 1  # TODO: fix this later\n"
            "y = 2\n"
            "# FIXME: this needs refactoring\n"
            "z = 3\n"
            "# hack: improve performance\n"
            "w = 4\n"
            "# random comment\n"
        )
        issues = detect_issues(str(file_path))
        # Both standalone and trailing comments are valid Python comments.
        assert len(issues) == 3
        issue_types = [i["type"] for i in issues]
        assert "FIXME" in issue_types
        assert "HACK" in issue_types


def test_detect_issues_case_insensitive():
    """Test that detection is case-insensitive."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "case_issues.py"
        file_path.write_text(
            "# todo: lowercase todo\n"
            "# FixMe: mixed case FixMe\n"
            "# HaCk: mixed case HaCk\n"
        )
        issues = detect_issues(str(file_path))
        # Our implementation uppercases the type
        issue_types = [i["type"] for i in issues]
        assert "TODO" in issue_types
        assert "FIXME" in issue_types
        assert "HACK" in issue_types


def test_detect_issues_line_numbers():
    """Test that line numbers are correct."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "line_issues.py"
        file_path.write_text(
            "# Line 1 comment\n"
            "x = 1\n"
            "# TODO: line 3 issue\n"
            "y = 2\n"
        )
        issues = detect_issues(str(file_path))
        assert len(issues) == 1
        assert issues[0]["line"] == 3  # The TODO is on line 3


def test_detect_issues_only_relevant_comments():
    """Test that only TODO/FIXME/HACK are detected, not other comments."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "other_comments.py"
        file_path.write_text(
            "# This is just a regular comment\n"
            "# NOTA TODO: this should not match\n"
            "x = 1\n"
            "# TODO: this should match\n"
        )
        issues = detect_issues(str(file_path))
        assert len(issues) == 1  # Only the actual TODO
        assert "TODO" in [i["type"] for i in issues]


def test_build_dependency_graph_basic():
    """Test basic dependency graph building."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create module files with imports
        module_a = Path(tmpdir) / "module_a.py"
        module_a.write_text("import os\nimport sys\n")

        module_b = Path(tmpdir) / "module_b.py"
        module_b.write_text("import module_a\nfrom os import path\n")

        module_c = Path(tmpdir) / "module_c.py"
        module_c.write_text("")  # No imports

        module_files = {
            "module_a": str(module_a),
            "module_b": str(module_b),
            "module_c": str(module_c),
        }

        graph = build_dependency_graph(module_files)
        # module_a depends on os and sys (but only os and sys if they're in module_files)
        # module_b depends on module_a and os
        assert "module_a" in graph
        assert "module_b" in graph
        assert "module_c" in graph

        # module_b should import module_a
        assert "module_a" in graph["module_b"]

        # module_a imports os and sys, but they're not in module_files so they shouldn't appear
        # as dependencies in the graph (only modules within module_files count)


def test_build_dependency_graph_isolated():
    """Test dependency graph with no cross-module imports."""
    with tempfile.TemporaryDirectory() as tmpdir:
        module_a = Path(tmpdir) / "module_a.py"
        module_a.write_text("import os\n")

        module_b = Path(tmpdir) / "module_b.py"
        module_b.write_text("import sys\n")

        module_files = {
            "module_a": str(module_a),
            "module_b": str(module_b),
        }

        graph = build_dependency_graph(module_files)
        # Neither os nor sys are in module_files, so graph should have empty lists
        assert graph["module_a"] == []
        assert graph["module_b"] == []


def test_build_dependency_graph_cycle():
    """Test dependency graph with circular dependencies."""
    with tempfile.TemporaryDirectory() as tmpdir:
        module_a = Path(tmpdir) / "module_a.py"
        module_a.write_text("import module_b\n")

        module_b = Path(tmpdir) / "module_b.py"
        module_b.write_text("import module_a\n")

        module_files = {
            "module_a": str(module_a),
            "module_b": str(module_b),
        }

        graph = build_dependency_graph(module_files)
        assert "module_b" in graph["module_a"]
        assert "module_a" in graph["module_b"]


def test_build_dependency_graph_nonexistent():
    """Test build_dependency_graph with nonexistent file paths."""
    module_files = {
        "module_a": "/nonexistent/path/a.py",
        "module_b": "/another/nonexistent/path/b.py",
    }
    graph = build_dependency_graph(module_files)
    # Should still return a graph, just with empty import lists since
    # extract_imports will fail gracefully on nonexistent files
    assert "module_a" in graph
    assert "module_b" in graph


if __name__ == "__main__":
    # Run a quick manual check
    import tempfile
    from pathlib import Path
    from codebase_intelligence.analyzer import (
        extract_imports,
        build_dependency_graph,
        detect_issues,
    )

    # Test extract_imports
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test.py"
        file_path.write_text("import os\nimport json\n")
        imports = extract_imports(str(file_path))
        print(f"extract_imports: {imports}")

    # Test detect_issues
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test.py"
        file_path.write_text("# TODO: fix this\nx = 1\n# FIXME: that\n")
        issues = detect_issues(str(file_path))
        print(f"detect_issues: {issues}")

    # Test build_dependency_graph
    with tempfile.TemporaryDirectory() as tmpdir:
        a = Path(tmpdir) / "a.py"
        a.write_text("import b\n")
        b = Path(tmpdir) / "b.py"
        b.write_text("import a\n")
        graph = build_dependency_graph({"a": str(a), "b": str(b)})
        print(f"build_dependency_graph: {graph}")


def test_detect_issues_inline_comment_but_not_string():
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "inline.py"
        file_path.write_text('message = "# TODO: not a comment"\nx = 1  # TODO: real comment\n')
        issues = detect_issues(str(file_path))
        assert issues == [{"type": "TODO", "line": 2, "text": ": real comment"}]

def test_detect_issues_respects_python_encoding_cookie():
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "latin1.py"

        content = "# -*- coding: latin-1 -*-\n# TODO: café\n"
        file_path.write_bytes(content.encode("latin-1"))

        issues = detect_issues(str(file_path))

        assert issues == [
            {"type": "TODO", "line": 2, "text": ": café"}
        ]
