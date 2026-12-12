"""mini-diff: a line diff tool built on Myers' algorithm."""
from .myers import diff_lines, edit_distance
from .unified import unified_diff

__all__ = ["diff_lines", "edit_distance", "unified_diff"]
