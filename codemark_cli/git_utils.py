#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeMark-CLI - Lightweight Terminal Code Bookmark & Navigation Engine
轻量级终端代码书签与导航引擎

Git integration module for extracting code snippets and Git information.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any


class GitIntegration:
    """
    Git integration for CodeMark-CLI.
    
    Provides Git context for bookmarks and code snippet extraction.
    """
    
    @staticmethod
    def is_git_repository(path: Path) -> bool:
        """Check if path is inside a Git repository"""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0 and result.stdout.strip() == "true"
        except Exception:
            return False
    
    @staticmethod
    def get_current_branch(path: Path) -> Optional[str]:
        """Get current Git branch name"""
        try:
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip() or None
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_current_commit(path: Path) -> Optional[str]:
        """Get current Git commit hash"""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()[:8]  # Short hash
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_repository_root(path: Path) -> Optional[Path]:
        """Get Git repository root directory"""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--show-toplevel"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return Path(result.stdout.strip())
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_remote_url(path: Path) -> Optional[str]:
        """Get Git remote URL"""
        try:
            result = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_file_status(path: Path, file_path: str) -> Optional[str]:
        """Get Git status for a specific file"""
        try:
            result = subprocess.run(
                ["git", "status", "--porcelain", file_path],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                status = result.stdout.strip()
                if status:
                    return status[:2]
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_blame_info(path: Path, file_path: str, line_number: int) -> Optional[Dict[str, Any]]:
        """Get Git blame information for a specific line"""
        try:
            result = subprocess.run(
                ["git", "blame", "-L", f"{line_number},{line_number}", 
                 "--line-porcelain", file_path],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode != 0:
                return None
            
            lines = result.stdout.strip().split('\n')
            info = {}
            
            for line in lines:
                if line.startswith('author '):
                    info['author'] = line[7:]
                elif line.startswith('author-mail '):
                    info['author_email'] = line[12:]
                elif line.startswith('author-time '):
                    info['author_time'] = line[12:]
                elif line.startswith('summary '):
                    info['summary'] = line[8:]
            
            return info if info else None
        except Exception:
            return None


class CodeSnippetExtractor:
    """
    Extracts code snippets from files for bookmarks.
    """
    
    DEFAULT_CONTEXT_LINES = 3
    
    @classmethod
    def extract_snippet(cls, file_path: Path, line_number: int,
                        context_lines: int = DEFAULT_CONTEXT_LINES) -> Tuple[str, int, int]:
        """
        Extract code snippet around a specific line.
        
        Args:
            file_path: Path to the file
            line_number: Target line number (1-indexed)
            context_lines: Number of context lines before and after
            
        Returns:
            Tuple of (snippet, start_line, end_line)
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            
            total_lines = len(lines)
            
            # Calculate range
            start = max(1, line_number - context_lines)
            end = min(total_lines, line_number + context_lines)
            
            # Extract snippet
            snippet_lines = lines[start-1:end]
            snippet = ''.join(snippet_lines)
            
            return snippet, start, end
        except Exception:
            return "", line_number, line_number
    
    @classmethod
    def extract_function(cls, file_path: Path, line_number: int) -> Optional[str]:
        """
        Try to extract the complete function/class containing the line.
        
        Args:
            file_path: Path to the file
            line_number: Target line number (1-indexed)
            
        Returns:
            Function/class code or None
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            
            # Try to find function/class definition
            # This is a simple heuristic - works for Python-like indentation
            target_indent = None
            start_line = None
            
            # Find the start of the function/class
            for i in range(line_number - 1, -1, -1):
                line = lines[i]
                stripped = line.lstrip()
                
                # Check for function/class definition
                if stripped.startswith(('def ', 'class ', 'function ', 'public ', 
                                        'private ', 'protected ', 'async def ')):
                    start_line = i
                    target_indent = len(line) - len(stripped)
                    break
            
            if start_line is None:
                return None
            
            # Find the end of the function/class
            end_line = len(lines)
            for i in range(start_line + 1, len(lines)):
                line = lines[i]
                stripped = line.lstrip()
                
                # Empty line or comment - continue
                if not stripped or stripped.startswith('#'):
                    continue
                
                current_indent = len(line) - len(stripped)
                
                # If we hit a line with same or less indentation that's not empty
                if current_indent <= target_indent:
                    end_line = i
                    break
            
            # Extract the function
            snippet = ''.join(lines[start_line:end_line])
            return snippet
        except Exception:
            return None
    
    @classmethod
    def get_line_content(cls, file_path: Path, line_number: int) -> Optional[str]:
        """Get content of a specific line"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            
            if 1 <= line_number <= len(lines):
                return lines[line_number - 1].rstrip('\n\r')
            return None
        except Exception:
            return None


class FileAnalyzer:
    """
    Analyzes files for bookmark-related information.
    """
    
    # Common TODO patterns
    TODO_PATTERNS = [
        'TODO:', 'FIXME:', 'HACK:', 'XXX:', 'NOTE:', 'BUG:',
        'todo:', 'fixme:', 'hack:', 'note:', 'bug:',
    ]
    
    @classmethod
    def find_todos(cls, file_path: Path) -> List[Dict[str, Any]]:
        """
        Find all TODO markers in a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            List of TODO markers with line numbers and content
        """
        todos = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            
            for i, line in enumerate(lines, 1):
                for pattern in cls.TODO_PATTERNS:
                    if pattern in line:
                        # Extract the TODO content
                        idx = line.find(pattern)
                        content = line[idx:].strip()
                        
                        todos.append({
                            'line_number': i,
                            'pattern': pattern,
                            'content': content,
                            'file_path': str(file_path),
                        })
                        break
        except Exception:
            pass
        
        return todos
    
    @classmethod
    def detect_language(cls, file_path: Path) -> Optional[str]:
        """Detect programming language from file extension"""
        extension_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.jsx': 'JavaScript (React)',
            '.tsx': 'TypeScript (React)',
            '.java': 'Java',
            '.c': 'C',
            '.cpp': 'C++',
            '.h': 'C/C++ Header',
            '.hpp': 'C++ Header',
            '.cs': 'C#',
            '.go': 'Go',
            '.rs': 'Rust',
            '.rb': 'Ruby',
            '.php': 'PHP',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
            '.scala': 'Scala',
            '.r': 'R',
            '.m': 'MATLAB/Objective-C',
            '.sh': 'Shell',
            '.bash': 'Bash',
            '.zsh': 'Zsh',
            '.ps1': 'PowerShell',
            '.sql': 'SQL',
            '.html': 'HTML',
            '.css': 'CSS',
            '.scss': 'SCSS',
            '.less': 'Less',
            '.json': 'JSON',
            '.yaml': 'YAML',
            '.yml': 'YAML',
            '.xml': 'XML',
            '.toml': 'TOML',
            '.ini': 'INI',
            '.cfg': 'Config',
            '.md': 'Markdown',
            '.rst': 'reStructuredText',
            '.vue': 'Vue',
            '.svelte': 'Svelte',
        }
        
        ext = file_path.suffix.lower()
        return extension_map.get(ext)
    
    @classmethod
    def count_lines(cls, file_path: Path) -> int:
        """Count lines in a file"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                return sum(1 for _ in f)
        except Exception:
            return 0
    
    @classmethod
    def is_binary_file(cls, file_path: Path) -> bool:
        """Check if file is binary"""
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(8192)
                return b'\x00' in chunk
        except Exception:
            return True
