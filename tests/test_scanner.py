"""Pytest tests for the scanner module."""

import sys
from pathlib import Path

# Add the project root to the path so we can import the module
sys.path.insert(0, str(Path(__file__).parent.parent))

from codebase_intelligence.scanner import (
    scan_directory,
    discover_python_files,
    ScanResult,
    DEFAULT_EXCLUDE_DIRS,
)
import tempfile


def test_scan_directory_basic():
    """Test basic scanning of a directory with Python files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create some Python files
        (Path(tmpdir) / "foo.py").write_text("x = 1\n")
        (Path(tmpdir) / "bar.py").write_text("y = 2\n")
        # Create a nested Python file
        nested_dir = Path(tmpdir) / "subdir"
        nested_dir.mkdir()
        (nested_dir / "baz.py").write_text("z = 3\n")

        result = scan_directory(tmpdir)
        assert result.total_files == 3, f"Expected 3 files, got {result.total_files}"
        assert len(result.python_files) == 3
        # Check that we have file paths
        assert all(f.suffix == ".py" for f in result.python_files)


def test_scan_directory_nested():
    """Test scanning nested directories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        nested = Path(tmpdir) / "a" / "b" / "c"
        nested.mkdir(parents=True)
        (nested / "deep.py").write_text("deep = True\n")

        result = scan_directory(tmpdir)
        assert result.total_files == 1
        # The relative path should reflect the nested structure
        assert any("a" in str(f) for f in result.python_files)


def test_scan_directory_ignored_dirs():
    """Test that ignored directories are skipped."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a .git directory with a Python file inside
        git_dir = Path(tmpdir) / ".git"
        git_dir.mkdir()
        (git_dir / "secret.py").write_text("secret = True\n")

        # Create a regular Python file
        (Path(tmpdir) / "open.py").write_text("open = True\n")

        result = scan_directory(tmpdir)
        # .git should be excluded, so we should only find open.py
        assert result.total_files == 1, (
            f"Expected 1 file (ignoring .git), got {result.total_files}"
        )
        file_names = [f.name for f in result.python_files]
        assert "open.py" in file_names


def test_scan_directory_hidden_dirs():
    """Test that hidden directories are skipped."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a .venv directory with a Python file inside
        venv_dir = Path(tmpdir) / ".venv"
        venv_dir.mkdir()
        (venv_dir / "hidden.py").write_text("hidden = True\n")

        # Create a regular Python file
        (Path(tmpdir) / "visible.py").write_text("visible = True\n")

        result = scan_directory(tmpdir)
        # .venv should be excluded
        assert result.total_files == 1, (
            f"Expected 1 file (ignoring .venv), got {result.total_files}"
        )
        file_names = [f.name for f in result.python_files]
        assert "visible.py" in file_names


def test_scan_directory_node_modules():
    """Test that node_modules directories are skipped."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a node_modules directory with a Python file inside
        nm_dir = Path(tmpdir) / "node_modules"
        nm_dir.mkdir()
        (nm_dir / "mod.py").write_text("mod = True\n")

        # Create a regular Python file
        (Path(tmpdir) / "main.py").write_text("main = True\n")

        result = scan_directory(tmpdir, exclude_dirs=frozenset({"node_modules"}))
        # node_modules should be excluded
        assert result.total_files == 1, (
            f"Expected 1 file (ignoring node_modules), got {result.total_files}"
        )


def test_scan_directory_file_sizes():
    """Test that file sizes are correctly counted."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create Python files with known content
        long_content = "x = " + "1" * 100 + "\n"
        (Path(tmpdir) / "small.py").write_text("small\n")
        (Path(tmpdir) / "large.py").write_text(long_content)

        result = scan_directory(tmpdir)
        assert result.total_files == 2
        # total_bytes should be > 0
        assert result.total_bytes > 0
        # The large file should contribute more bytes
        assert result.total_bytes > 50  # minimum threshold


def test_scan_directory_empty_repo():
    """Test scanning a directory with no Python files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a non-Python file
        (Path(tmpdir) / "readme.txt").write_text("Hello\n")

        result = scan_directory(tmpdir)
        assert result.total_files == 0
        assert len(result.python_files) == 0
        assert result.total_bytes == 0


def test_scan_directory_invalid_root():
    """Test scanning with an invalid root directory."""
    result = scan_directory("/nonexistent/path/that/does/not/exist")
    assert result.total_files == 0
    assert result.total_bytes == 0
    assert len(result.errors) > 0
    # Error message should mention the path
    assert any("/nonexistent" in err for err in result.errors)


def test_scan_directory_extra_excludes():
    """Test with additional exclusion directories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a dir to exclude
        extra_dir = Path(tmpdir) / "temp"
        extra_dir.mkdir()
        (extra_dir / "temp.py").write_text("temp = True\n")

        # Create a regular Python file
        (Path(tmpdir) / "main.py").write_text("main = True\n")

        result = scan_directory(tmpdir, exclude_dirs=frozenset({"temp"}))
        assert result.total_files == 1, (
            f"Expected 1 file (ignoring temp), got {result.total_files}"
        )


def test_discover_python_files_returns_tuple():
    """Test the convenience function discover_python_files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        (Path(tmpdir) / "test.py").write_text("test = 1\n")
        files, count, bytes_count = discover_python_files(tmpdir)
        assert count == 1
        assert len(files) == 1
        assert isinstance(files[0], Path)
        assert bytes_count > 0


def test_scan_result_has_errors():
    """Test that ScanResult captures errors gracefully."""
    # Test with invalid path
    result = scan_directory("/this/path/definitely/does/not/exist.xyz")
    assert result.total_files == 0
    assert len(result.errors) > 0


def test_default_excludes_defined():
    """Test that DEFAULT_EXCLUDE_DIRS contains expected directories."""
    assert ".git" in DEFAULT_EXCLUDE_DIRS
    assert "__pycache__" in DEFAULT_EXCLUDE_DIRS
    assert "node_modules" in DEFAULT_EXCLUDE_DIRS


if __name__ == "__main__":
    # Run a quick manual check
    import tempfile
    from pathlib import Path
    from codebase_intelligence.scanner import scan_directory

    with tempfile.TemporaryDirectory() as tmpdir:
        (Path(tmpdir) / "a.py").write_text("a = 1\n")
        result = scan_directory(tmpdir)
        print(f"Files: {result.total_files}, Bytes: {result.total_bytes}")
        print(f"Errors: {result.errors}")


def test_custom_excludes_keep_default_exclusions():
    """Custom exclusions are additive to the built-in exclusions."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        (root / "main.py").write_text("pass\n")
        for name in (".git", "custom"):
            folder = root / name
            folder.mkdir()
            (folder / "hidden.py").write_text("pass\n")
        result = scan_directory(root, exclude_dirs=frozenset({"custom"}))
        assert [path.as_posix() for path in result.python_files] == ["main.py"]


def test_empty_custom_excludes_keep_defaults():
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        (root / "main.py").write_text("pass\n")
        ignored = root / "__pycache__"
        ignored.mkdir()
        (ignored / "cached.py").write_text("pass\n")
        result = scan_directory(root, exclude_dirs=frozenset())
        assert [path.as_posix() for path in result.python_files] == ["main.py"]
