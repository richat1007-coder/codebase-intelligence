# analyzer.py - AST-based import parsing and issue detection.

# Extracts Python imports and builds a module dependency graph using the ast module.
# Detects TODO/FIXME/HACK comments and common code-quality issues.

import ast
import re
import tokenize
from typing import Dict, List


def extract_imports(file_path: str) -> list:
    """Extract import statements from a Python file.

    Parses the given Python source file using the ast module
    and returns a list of imported module names.

    Args:
        file_path: Path to the Python file to parse.

    Returns:
        A list of imported module name strings.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            source_code = f.read()
    except (OSError, UnicodeDecodeError) as e:
        return []

    try:
        tree = ast.parse(source_code, filename=file_path)
    except SyntaxError:
        return []

    imported_modules = []

    for node in ast.walk(tree):
        # Handle import statements: import x, import x.y, import x as y
        if isinstance(node, ast.Import):
            for alias in node.names:
                module_name = alias.name.split(".")[0]
                imported_modules.append(module_name)
        # Handle from imports: from x import y, from x.y import z
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                module_name = node.module.split(".")[0]
                imported_modules.append(module_name)

    return imported_modules


def build_dependency_graph(module_files: dict) -> dict:
    """Build a module dependency graph from parsed imports.

    Takes a mapping of module names to their file paths and
    constructs a directed graph representing inter-module dependencies.

    Args:
        module_files: A dict mapping module names to file paths.

    Returns:
        A dict representing the dependency graph: {module: [dependent_modules]}.
    """
    dependency_graph: Dict[str, List[str]] = {}

    for module_name in module_files:
        dependency_graph[module_name] = []

    # For each module file, extract its imports and build edges
    for module_name, file_path in module_files.items():
        imports = extract_imports(file_path)
        for imported_module in imports:
            if imported_module in module_files:
                dependency_graph[module_name].append(imported_module)

    # Remove duplicates while preserving order
    for module in dependency_graph:
        dependency_graph[module] = list(dict.fromkeys(dependency_graph[module]))

    return dependency_graph


def detect_issues(file_path: str) -> list:
    """Detect TODO/FIXME/HACK comments and code-quality issues.

    Scans a Python source file for comments indicating pending work,
    fixes, or code smells. Reports the issue type, line number, and text.

    Args:
        file_path: Path to the Python file to scan.

    Returns:
        A list of dicts, each containing 'type', 'line', and 'text' keys.
        Example: [{'type': 'TODO', 'line': 5, 'text': 'Fix this bug'}]
    """
    issues = []

    try:
        with open(file_path, "r", encoding="utf-8") as source:
            tokens = tokenize.generate_tokens(source.readline)
            for token in tokens:
                if token.type != tokenize.COMMENT:
                    continue
                match = re.match(r"#\s*(TODO|FIXME|HACK)\b(.*)", token.string, re.IGNORECASE)
                if match:
                    issues.append({
                        "type": match.group(1).upper(),
                        "line": token.start[0],
                        "text": match.group(2).strip(),
                    })
    except (OSError, UnicodeDecodeError, tokenize.TokenError, IndentationError):
        return issues

    return issues
