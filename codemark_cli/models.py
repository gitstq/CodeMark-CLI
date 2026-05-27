#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeMark-CLI - Lightweight Terminal Code Bookmark & Navigation Engine
轻量级终端代码书签与导航引擎

Core data models for bookmarks and projects.
"""

from __future__ import annotations

import json
import os
import hashlib
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional, List, Dict, Any
import uuid


class BookmarkType(Enum):
    """Bookmark type enumeration"""
    CODE = "code"           # Code location bookmark
    TODO = "todo"           # TODO marker
    NOTE = "note"           # General note
    IMPORTANT = "important" # Important section
    BUG = "bug"             # Bug marker
    REVIEW = "review"       # Code review marker


class BookmarkPriority(Enum):
    """Bookmark priority levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class CodeBookmark:
    """
    Code bookmark data model
    
    Represents a single bookmark in the codebase with location,
    metadata, and navigation information.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    file_path: str = ""
    line_number: int = 0
    column: int = 0
    bookmark_type: str = BookmarkType.CODE.value
    title: str = ""
    description: str = ""
    code_snippet: str = ""
    tags: List[str] = field(default_factory=list)
    priority: int = BookmarkPriority.MEDIUM.value
    project_id: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    git_branch: str = ""
    git_commit: str = ""
    is_resolved: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert bookmark to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> CodeBookmark:
        """Create bookmark from dictionary"""
        return cls(**data)
    
    def update_timestamp(self) -> None:
        """Update the updated_at timestamp"""
        self.updated_at = datetime.now().isoformat()
    
    def get_display_title(self, max_length: int = 50) -> str:
        """Get truncated display title"""
        if self.title:
            title = self.title
        else:
            title = f"{Path(self.file_path).name}:{self.line_number}"
        
        if len(title) > max_length:
            return title[:max_length-3] + "..."
        return title
    
    def get_location_string(self) -> str:
        """Get location string for display"""
        return f"{self.file_path}:{self.line_number}:{self.column}"


@dataclass
class Project:
    """
    Project data model
    
    Represents a project/workspace containing multiple bookmarks.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    path: str = ""
    description: str = ""
    bookmarks: List[str] = field(default_factory=list)  # List of bookmark IDs
    tags: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    is_active: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert project to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Project:
        """Create project from dictionary"""
        return cls(**data)
    
    def update_timestamp(self) -> None:
        """Update the updated_at timestamp"""
        self.updated_at = datetime.now().isoformat()


@dataclass
class BookmarkCollection:
    """
    Collection of bookmarks with storage and management capabilities.
    
    Handles persistence, search, and organization of bookmarks.
    """
    bookmarks: Dict[str, CodeBookmark] = field(default_factory=dict)
    projects: Dict[str, Project] = field(default_factory=dict)
    current_project_id: Optional[str] = None
    
    def add_bookmark(self, bookmark: CodeBookmark) -> None:
        """Add a bookmark to the collection"""
        self.bookmarks[bookmark.id] = bookmark
        
        # Add to project if specified
        if bookmark.project_id and bookmark.project_id in self.projects:
            project = self.projects[bookmark.project_id]
            if bookmark.id not in project.bookmarks:
                project.bookmarks.append(bookmark.id)
                project.update_timestamp()
    
    def remove_bookmark(self, bookmark_id: str) -> bool:
        """Remove a bookmark from the collection"""
        if bookmark_id in self.bookmarks:
            bookmark = self.bookmarks[bookmark_id]
            
            # Remove from project
            if bookmark.project_id and bookmark.project_id in self.projects:
                project = self.projects[bookmark.project_id]
                if bookmark_id in project.bookmarks:
                    project.bookmarks.remove(bookmark_id)
                    project.update_timestamp()
            
            del self.bookmarks[bookmark_id]
            return True
        return False
    
    def get_bookmark(self, bookmark_id: str) -> Optional[CodeBookmark]:
        """Get a bookmark by ID"""
        return self.bookmarks.get(bookmark_id)
    
    def get_bookmarks_by_project(self, project_id: str) -> List[CodeBookmark]:
        """Get all bookmarks for a project"""
        if project_id not in self.projects:
            return []
        
        project = self.projects[project_id]
        return [
            self.bookmarks[bid] 
            for bid in project.bookmarks 
            if bid in self.bookmarks
        ]
    
    def get_bookmarks_by_type(self, bookmark_type: str) -> List[CodeBookmark]:
        """Get all bookmarks of a specific type"""
        return [
            b for b in self.bookmarks.values() 
            if b.bookmark_type == bookmark_type
        ]
    
    def get_bookmarks_by_tag(self, tag: str) -> List[CodeBookmark]:
        """Get all bookmarks with a specific tag"""
        return [
            b for b in self.bookmarks.values() 
            if tag in b.tags
        ]
    
    def search_bookmarks(self, query: str) -> List[CodeBookmark]:
        """Search bookmarks by title, description, or code snippet"""
        query_lower = query.lower()
        results = []
        
        for bookmark in self.bookmarks.values():
            if (query_lower in bookmark.title.lower() or
                query_lower in bookmark.description.lower() or
                query_lower in bookmark.code_snippet.lower() or
                query_lower in bookmark.file_path.lower() or
                any(query_lower in tag.lower() for tag in bookmark.tags)):
                results.append(bookmark)
        
        return results
    
    def add_project(self, project: Project) -> None:
        """Add a project to the collection"""
        self.projects[project.id] = project
    
    def remove_project(self, project_id: str, delete_bookmarks: bool = False) -> bool:
        """Remove a project from the collection"""
        if project_id not in self.projects:
            return False
        
        if delete_bookmarks:
            # Remove all bookmarks in the project
            project = self.projects[project_id]
            for bookmark_id in project.bookmarks:
                if bookmark_id in self.bookmarks:
                    del self.bookmarks[bookmark_id]
        
        del self.projects[project_id]
        
        if self.current_project_id == project_id:
            self.current_project_id = None
        
        return True
    
    def get_current_project(self) -> Optional[Project]:
        """Get the current active project"""
        if self.current_project_id and self.current_project_id in self.projects:
            return self.projects[self.current_project_id]
        return None
    
    def set_current_project(self, project_id: str) -> bool:
        """Set the current active project"""
        if project_id in self.projects:
            self.current_project_id = project_id
            return True
        return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get collection statistics"""
        type_counts = {}
        for bookmark in self.bookmarks.values():
            btype = bookmark.bookmark_type
            type_counts[btype] = type_counts.get(btype, 0) + 1
        
        priority_counts = {}
        for bookmark in self.bookmarks.values():
            priority = bookmark.priority
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        
        resolved_count = sum(1 for b in self.bookmarks.values() if b.is_resolved)
        
        return {
            "total_bookmarks": len(self.bookmarks),
            "total_projects": len(self.projects),
            "by_type": type_counts,
            "by_priority": priority_counts,
            "resolved": resolved_count,
            "unresolved": len(self.bookmarks) - resolved_count,
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert collection to dictionary for serialization"""
        return {
            "bookmarks": {bid: b.to_dict() for bid, b in self.bookmarks.items()},
            "projects": {pid: p.to_dict() for pid, p in self.projects.items()},
            "current_project_id": self.current_project_id,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> BookmarkCollection:
        """Create collection from dictionary"""
        collection = cls()
        
        # Load bookmarks
        for bid, bdata in data.get("bookmarks", {}).items():
            collection.bookmarks[bid] = CodeBookmark.from_dict(bdata)
        
        # Load projects
        for pid, pdata in data.get("projects", {}).items():
            collection.projects[pid] = Project.from_dict(pdata)
        
        collection.current_project_id = data.get("current_project_id")
        
        return collection


# Type alias for convenience
BookmarkList = List[CodeBookmark]
ProjectList = List[Project]
