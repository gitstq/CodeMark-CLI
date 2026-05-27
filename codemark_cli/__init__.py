#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeMark-CLI - Lightweight Terminal Code Bookmark & Navigation Engine
轻量级终端代码书签与导航引擎

A zero-dependency terminal tool for managing code bookmarks, 
supporting multiple bookmark types, projects, Git integration,
and an interactive TUI dashboard.

Author: gitstq
License: MIT
Version: 1.0.0
"""

from .models import (
    CodeBookmark,
    Project,
    BookmarkCollection,
    BookmarkType,
    BookmarkPriority,
)
from .storage import StorageManager, ProjectStorage
from .git_utils import GitIntegration, CodeSnippetExtractor, FileAnalyzer
from .cli import main, CodeMarkCLI

__version__ = "1.0.0"
__author__ = "gitstq"
__all__ = [
    # Models
    "CodeBookmark",
    "Project",
    "BookmarkCollection",
    "BookmarkType",
    "BookmarkPriority",
    # Storage
    "StorageManager",
    "ProjectStorage",
    # Git Utils
    "GitIntegration",
    "CodeSnippetExtractor",
    "FileAnalyzer",
    # CLI
    "main",
    "CodeMarkCLI",
    # Metadata
    "__version__",
    "__author__",
]
