# codebase_intelligence - A tool for analyzing local Python repositories.
#
# Provides functionality to scan project directories, extract import dependencies,
# detect code-quality issues (TODO/FIXME), and generate structured JSON reports.

from . import scanner
from . import analyzer
from . import reporter

__all__ = ["scanner", "analyzer", "reporter"]
