#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeMark-CLI - Lightweight Terminal Code Bookmark & Navigation Engine
轻量级终端代码书签与导航引擎

Storage module for persistent bookmark data.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
import hashlib

from .models import BookmarkCollection, CodeBookmark, Project


class StorageManager:
    """
    Manages persistent storage of bookmarks and projects.
    
    Uses JSON files for storage with automatic backup and recovery.
    """
    
    DEFAULT_STORAGE_DIR = Path.home() / ".codemark"
    DEFAULT_DATA_FILE = "bookmarks.json"
    BACKUP_SUFFIX = ".backup"
    MAX_BACKUPS = 5
    
    def __init__(self, storage_dir: Optional[Path] = None):
        """
        Initialize storage manager.
        
        Args:
            storage_dir: Custom storage directory. Uses default if None.
        """
        self.storage_dir = storage_dir or self.DEFAULT_STORAGE_DIR
        self.data_file = self.storage_dir / self.DEFAULT_DATA_FILE
        self._ensure_storage_dir()
    
    def _ensure_storage_dir(self) -> None:
        """Ensure storage directory exists"""
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_backup_files(self) -> list:
        """Get list of backup files sorted by modification time"""
        backups = list(self.storage_dir.glob(f"*{self.BACKUP_SUFFIX}"))
        backups.sort(key=lambda f: f.stat().st_mtime, reverse=True)
        return backups
    
    def _create_backup(self) -> None:
        """Create a backup of the current data file"""
        if not self.data_file.exists():
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = self.storage_dir / f"bookmarks_{timestamp}{self.BACKUP_SUFFIX}"
        
        shutil.copy2(self.data_file, backup_file)
        
        # Clean up old backups
        backups = self._get_backup_files()
        while len(backups) > self.MAX_BACKUPS:
            backups[-1].unlink()
            backups = self._get_backup_files()
    
    def _restore_from_backup(self) -> Optional[BookmarkCollection]:
        """Try to restore data from the most recent backup"""
        backups = self._get_backup_files()
        
        for backup_file in backups:
            try:
                with open(backup_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return BookmarkCollection.from_dict(data)
            except Exception:
                continue
        
        return None
    
    def save(self, collection: BookmarkCollection) -> bool:
        """
        Save bookmark collection to storage.
        
        Args:
            collection: BookmarkCollection to save
            
        Returns:
            True if save was successful
        """
        try:
            # Create backup before saving
            self._create_backup()
            
            # Write data
            data = collection.to_dict()
            
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error saving data: {e}")
            return False
    
    def load(self) -> BookmarkCollection:
        """
        Load bookmark collection from storage.
        
        Returns:
            BookmarkCollection (empty if no data exists)
        """
        try:
            if not self.data_file.exists():
                return BookmarkCollection()
            
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return BookmarkCollection.from_dict(data)
        except json.JSONDecodeError:
            # Try to restore from backup
            collection = self._restore_from_backup()
            if collection:
                print("Warning: Restored data from backup due to corruption.")
                return collection
            return BookmarkCollection()
        except Exception as e:
            print(f"Error loading data: {e}")
            return BookmarkCollection()
    
    def export_to_file(self, collection: BookmarkCollection, 
                       export_path: Path, format: str = "json") -> bool:
        """
        Export bookmarks to a file.
        
        Args:
            collection: BookmarkCollection to export
            export_path: Path to export file
            format: Export format (json, markdown)
            
        Returns:
            True if export was successful
        """
        try:
            if format == "json":
                data = collection.to_dict()
                with open(export_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            elif format == "markdown":
                content = self._generate_markdown_export(collection)
                with open(export_path, 'w', encoding='utf-8') as f:
                    f.write(content)
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            return True
        except Exception as e:
            print(f"Error exporting data: {e}")
            return False
    
    def _generate_markdown_export(self, collection: BookmarkCollection) -> str:
        """Generate markdown export of bookmarks"""
        lines = [
            "# CodeMark-CLI Bookmarks Export",
            f"\nExported: {datetime.now().isoformat()}",
            f"\n## Statistics\n",
            f"- Total Bookmarks: {len(collection.bookmarks)}",
            f"- Total Projects: {len(collection.projects)}",
            "\n## Bookmarks\n",
        ]
        
        for bookmark in collection.bookmarks.values():
            lines.append(f"### {bookmark.get_display_title()}")
            lines.append(f"\n- **Type:** {bookmark.bookmark_type}")
            lines.append(f"- **Location:** `{bookmark.get_location_string()}`")
            lines.append(f"- **Priority:** {bookmark.priority}")
            
            if bookmark.description:
                lines.append(f"\n**Description:**\n{bookmark.description}")
            
            if bookmark.code_snippet:
                lines.append(f"\n**Code:**\n```\n{bookmark.code_snippet}\n```")
            
            if bookmark.tags:
                lines.append(f"\n**Tags:** {', '.join(bookmark.tags)}")
            
            lines.append("\n---\n")
        
        return "\n".join(lines)
    
    def import_from_file(self, import_path: Path) -> Optional[BookmarkCollection]:
        """
        Import bookmarks from a file.
        
        Args:
            import_path: Path to import file
            
        Returns:
            BookmarkCollection if import was successful, None otherwise
        """
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return BookmarkCollection.from_dict(data)
        except Exception as e:
            print(f"Error importing data: {e}")
            return None
    
    def clear_all(self) -> bool:
        """
        Clear all stored data.
        
        Returns:
            True if clear was successful
        """
        try:
            if self.data_file.exists():
                self._create_backup()
                self.data_file.unlink()
            return True
        except Exception as e:
            print(f"Error clearing data: {e}")
            return False
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get storage information"""
        info = {
            "storage_dir": str(self.storage_dir),
            "data_file": str(self.data_file),
            "exists": self.data_file.exists(),
            "size_bytes": 0,
            "backup_count": 0,
        }
        
        if self.data_file.exists():
            info["size_bytes"] = self.data_file.stat().st_size
        
        info["backup_count"] = len(self._get_backup_files())
        
        return info


class ProjectStorage:
    """
    Project-specific storage for .codemark files in project directories.
    """
    
    CODEMARK_FILE = ".codemark"
    
    @classmethod
    def save_project_bookmarks(cls, project_path: Path, 
                               bookmarks: list) -> bool:
        """
        Save project-specific bookmarks to .codemark file.
        
        Args:
            project_path: Path to project directory
            bookmarks: List of bookmarks to save
            
        Returns:
            True if save was successful
        """
        try:
            codemark_file = project_path / cls.CODEMARK_FILE
            data = {
                "version": "1.0",
                "bookmarks": [b.to_dict() for b in bookmarks],
            }
            
            with open(codemark_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error saving project bookmarks: {e}")
            return False
    
    @classmethod
    def load_project_bookmarks(cls, project_path: Path) -> list:
        """
        Load project-specific bookmarks from .codemark file.
        
        Args:
            project_path: Path to project directory
            
        Returns:
            List of bookmarks
        """
        try:
            codemark_file = project_path / cls.CODEMARK_FILE
            
            if not codemark_file.exists():
                return []
            
            with open(codemark_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return [CodeBookmark.from_dict(b) for b in data.get("bookmarks", [])]
        except Exception as e:
            print(f"Error loading project bookmarks: {e}")
            return []
    
    @classmethod
    def has_codemark_file(cls, project_path: Path) -> bool:
        """Check if project has a .codemark file"""
        return (project_path / cls.CODEMARK_FILE).exists()
