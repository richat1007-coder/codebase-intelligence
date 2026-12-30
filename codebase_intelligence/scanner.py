# scanner.py - Directory scanning and file discovery.

# Scans a selected Python project directory and generates a file and folder inventory.
# Uses pathlib and os for robust path handling across platforms.

import os
import pathlib
from typing import List, Tuple, Optional, AbstractSet

# Common directories to ignore during scanning
DEFAULT_EXCLUDE_DIRS = frozenset({".git", ".venv", "venv", "__pycache__", "node_modules"})


class ScanResult:
    """Holds the results of a directory scan."""

    def __init__(self) -> None:
        self.python_files: List[pathlib.Path] = []
        self.total_files: int = 0
        self.total_bytes: int = 0
        self.errors: List[str] = []

    def add_file(self, file_path: pathlib.Path, file_size: int) -> None:
        """Add a Python file to the scan results."""
        self.python_files.append(file_path)
        self.total_files += 1
        self.total_bytes += file_size

    def add_error(self, error_msg: str) -> None:
        """Record an error encountered during scanning."""
        self.errors.append(error_msg)

    def __len__(self) -> int:
        return self.total_files

    def __bool__(self) -> bool:
        return bool(self.python_files)


def _is_hidden(path: pathlib.Path) -> bool:
    """Return whether the final path component is hidden."""
    return path.name.startswith(".")


def _should_exclude_dir(dir_name: str, exclude_dirs: Optional[AbstractSet[str]]) -> bool:
    """Determine if a directory should be excluded from scanning."""
    if exclude_dirs is None:
        return False
    return dir_name in exclude_dirs


def scan_directory(
    root_path: str,
    exclude_dirs: Optional[AbstractSet[str]] = None,
) -> ScanResult:
    """Scan a directory recursively for Python files.

    Walks the directory tree rooted at root_path, collecting all .py files.
    Supports exclusion of common directories (e.g., .git, __pycache__, venv)
    and hidden directories.

    Uses os.walk for efficient traversal with directory pruning.

    Args:
        root_path: The directory path to scan (string or path-like).
        exclude_dirs: Additional directory names to exclude. Defaults to
                      DEFAULT_EXCLUDE_DIRS.

    Returns:
        A ScanResult object containing:
            - python_files: List of pathlib.Path objects for .py files found
            - total_files: Total count of Python files
            - total_bytes: Total size of all Python files in bytes
            - errors: List of error messages encountered during scanning
    """
    result = ScanResult()
    root = pathlib.Path(root_path)

    # Validate root directory
    if not root.exists():
        result.add_error(f"Root directory does not exist: {root_path}")
        return result

    if not root.is_dir():
        result.add_error(f"Path is not a directory: {root_path}")
        return result

    exclude = DEFAULT_EXCLUDE_DIRS | frozenset(exclude_dirs or ())

    try:
        # Use os.walk for controlled directory traversal
        for dirpath, dirnames, filenames in os.walk(
            root, topdown=True, onerror=lambda error: result.add_error(str(error))
        ):
            try:
                # Prune excluded/hidden directories from traversal
                # Modify dirnames in-place to prevent os.walk from recursing
                dirs_to_remove = []
                for d in dirnames:
                    full_dir_path = pathlib.Path(dirpath) / d
                    # Check if directory should be excluded
                    if _should_exclude_dir(d, exclude):
                        dirs_to_remove.append(d)
                    # Check if directory is hidden
                    elif _is_hidden(full_dir_path):
                        dirs_to_remove.append(d)

                # Remove directories to prune traversal
                for d in dirs_to_remove:
                    dirnames.remove(d)

                # Process files in the current directory
                for filename in filenames:
                    try:
                        file_path = pathlib.Path(dirpath) / filename

                        # Skip hidden files
                        if _is_hidden(file_path):
                            continue

                        # Only process .py files
                        if file_path.suffix != ".py":
                            continue

                        # Get file size, handle gracefully
                        try:
                            file_size = file_path.stat().st_size
                            # Use relative path from root
                            rel_path = file_path.relative_to(root)
                            result.add_file(rel_path, file_size)
                        except (OSError, PermissionError) as e:
                            result.add_error(
                                f"Cannot access file: {file_path} - {e}"
                            )
                    except (OSError, PermissionError) as e:
                        result.add_error(f"Error processing file {file_path}: {e}")
                        continue
            except (OSError, PermissionError) as e:
                result.add_error(f"Error scanning directory {dirpath}: {e}")
                continue
    except (OSError, PermissionError) as e:
        result.add_error(f"Cannot scan directory {root_path}: {e}")

    return result


def discover_python_files(
    root_path: str,
    exclude_dirs: Optional[AbstractSet[str]] = None,
) -> Tuple[List[pathlib.Path], int, int]:
    """Discover Python files and return results.

    A convenience function that returns a tuple of:
        (list of Python file paths, total file count, total bytes)

    Args:
        root_path: The directory path to scan.
        exclude_dirs: Additional directory names to exclude.

    Returns:
        A tuple of (python_files, total_files, total_bytes)
    """
    result = scan_directory(root_path, exclude_dirs)
    return result.python_files, result.total_files, result.total_bytes
