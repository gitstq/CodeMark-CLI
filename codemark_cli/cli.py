#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeMark-CLI - Lightweight Terminal Code Bookmark & Navigation Engine
轻量级终端代码书签与导航引擎

Main CLI entry point with command handlers.
"""

from __future__ import annotations

import argparse
import sys
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, List

from .models import (
    CodeBookmark, Project, BookmarkCollection,
    BookmarkType, BookmarkPriority
)
from .storage import StorageManager, ProjectStorage
from .git_utils import GitIntegration, CodeSnippetExtractor, FileAnalyzer
from .tui import TUIApp


# ANSI color codes for output
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    BRIGHT_BLACK = '\033[90m'


def print_success(msg: str) -> None:
    """Print success message"""
    print(f"{Colors.GREEN}✓{Colors.RESET} {msg}")


def print_error(msg: str) -> None:
    """Print error message"""
    print(f"{Colors.RED}✗{Colors.RESET} {msg}", file=sys.stderr)


def print_info(msg: str) -> None:
    """Print info message"""
    print(f"{Colors.CYAN}ℹ{Colors.RESET} {msg}")


def print_warning(msg: str) -> None:
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠{Colors.RESET} {msg}")


def get_type_icon(bookmark_type: str) -> str:
    """Get icon for bookmark type"""
    icons = {
        BookmarkType.CODE.value: "📄",
        BookmarkType.TODO.value: "✅",
        BookmarkType.NOTE.value: "📝",
        BookmarkType.IMPORTANT.value: "⭐",
        BookmarkType.BUG.value: "🐛",
        BookmarkType.REVIEW.value: "👀",
    }
    return icons.get(bookmark_type, "📌")


def get_priority_icon(priority: int) -> str:
    """Get icon for priority level"""
    icons = {
        BookmarkPriority.LOW.value: "○",
        BookmarkPriority.MEDIUM.value: "●",
        BookmarkPriority.HIGH.value: "◆",
        BookmarkPriority.CRITICAL.value: "⚠",
    }
    return icons.get(priority, "●")


class CodeMarkCLI:
    """
    Main CLI application class.
    
    Handles all command parsing and execution.
    """
    
    def __init__(self):
        self.storage = StorageManager()
        self.collection = self.storage.load()
    
    def save(self) -> None:
        """Save collection to storage"""
        self.storage.save(self.collection)
    
    def cmd_add(self, args) -> int:
        """Add a new bookmark"""
        # Validate file exists
        file_path = Path(args.file)
        if not file_path.exists():
            print_error(f"File not found: {args.file}")
            return 1
        
        # Resolve to absolute path
        file_path = file_path.resolve()
        
        # Validate line number
        try:
            line_number = int(args.line)
            if line_number < 1:
                raise ValueError("Line number must be positive")
        except ValueError as e:
            print_error(f"Invalid line number: {e}")
            return 1
        
        # Extract code snippet
        snippet, start, end = CodeSnippetExtractor.extract_snippet(
            file_path, line_number, context_lines=args.context
        )
        
        # Get Git info
        git_branch = None
        git_commit = None
        try:
            git_branch = GitIntegration.get_current_branch(file_path.parent)
            git_commit = GitIntegration.get_current_commit(file_path.parent)
        except Exception:
            pass
        
        # Create bookmark
        bookmark = CodeBookmark(
            file_path=str(file_path),
            line_number=line_number,
            column=args.column or 0,
            bookmark_type=args.type,
            title=args.title or "",
            description=args.description or "",
            code_snippet=snippet,
            tags=args.tags.split(',') if args.tags else [],
            priority=args.priority,
            project_id=args.project or "",
            git_branch=git_branch or "",
            git_commit=git_commit or "",
        )
        
        # Add to collection
        self.collection.add_bookmark(bookmark)
        self.save()
        
        print_success(f"Added bookmark: {bookmark.id}")
        print_info(f"  Location: {file_path.name}:{line_number}")
        if args.title:
            print_info(f"  Title: {args.title}")
        
        return 0
    
    def cmd_list(self, args) -> int:
        """List all bookmarks"""
        bookmarks = list(self.collection.bookmarks.values())
        
        # Filter by type
        if args.type:
            bookmarks = [b for b in bookmarks if b.bookmark_type == args.type]
        
        # Filter by project
        if args.project:
            bookmarks = self.collection.get_bookmarks_by_project(args.project)
        
        # Filter by tag
        if args.tag:
            bookmarks = [b for b in bookmarks if args.tag in b.tags]
        
        # Filter by status
        if args.resolved:
            bookmarks = [b for b in bookmarks if b.is_resolved]
        elif args.unresolved:
            bookmarks = [b for b in bookmarks if not b.is_resolved]
        
        # Sort
        sort_key = args.sort or "updated"
        reverse = not args.ascending
        
        if sort_key == "updated":
            bookmarks.sort(key=lambda b: b.updated_at, reverse=reverse)
        elif sort_key == "created":
            bookmarks.sort(key=lambda b: b.created_at, reverse=reverse)
        elif sort_key == "priority":
            bookmarks.sort(key=lambda b: b.priority, reverse=reverse)
        elif sort_key == "file":
            bookmarks.sort(key=lambda b: b.file_path, reverse=reverse)
        
        # Limit
        if args.limit:
            bookmarks = bookmarks[:args.limit]
        
        # Output
        if not bookmarks:
            print_info("No bookmarks found")
            return 0
        
        # Format output
        if args.format == "json":
            import json
            data = [b.to_dict() for b in bookmarks]
            print(json.dumps(data, indent=2, ensure_ascii=False))
        elif args.format == "simple":
            for b in bookmarks:
                print(f"{b.id} {b.file_path}:{b.line_number} {b.title}")
        else:
            # Table format
            print(f"\n{Colors.BOLD}📚 Bookmarks ({len(bookmarks)}){Colors.RESET}\n")
            
            for b in bookmarks:
                type_icon = get_type_icon(b.bookmark_type)
                priority_icon = get_priority_icon(b.priority)
                status = "✓" if b.is_resolved else " "
                
                print(f"  {type_icon} {Colors.CYAN}{b.id}{Colors.RESET} "
                      f"{priority_icon} {b.get_display_title(50)}")
                print(f"    {Colors.BRIGHT_BLACK}{b.file_path}:{b.line_number}{Colors.RESET} "
                      f"[{status}]")
                if b.description:
                    desc = b.description[:60] + "..." if len(b.description) > 60 else b.description
                    print(f"    {Colors.BRIGHT_BLACK}{desc}{Colors.RESET}")
                print()
        
        return 0
    
    def cmd_show(self, args) -> int:
        """Show bookmark details"""
        bookmark = self.collection.get_bookmark(args.id)
        
        if not bookmark:
            print_error(f"Bookmark not found: {args.id}")
            return 1
        
        print(f"\n{Colors.BOLD}📚 Bookmark: {bookmark.id}{Colors.RESET}\n")
        
        # Title
        if bookmark.title:
            print(f"{Colors.BOLD}Title:{Colors.RESET} {bookmark.title}")
        
        # Type and priority
        type_icon = get_type_icon(bookmark.bookmark_type)
        priority_icon = get_priority_icon(bookmark.priority)
        print(f"{Colors.BOLD}Type:{Colors.RESET} {type_icon} {bookmark.bookmark_type.upper()}")
        print(f"{Colors.BOLD}Priority:{Colors.RESET} {priority_icon} {bookmark.priority}")
        
        # Location
        print(f"\n{Colors.BOLD}📍 Location:{Colors.RESET}")
        print(f"   {bookmark.file_path}:{bookmark.line_number}:{bookmark.column}")
        
        # Git info
        if bookmark.git_branch or bookmark.git_commit:
            print(f"\n{Colors.BOLD}🔀 Git:{Colors.RESET}")
            if bookmark.git_branch:
                print(f"   Branch: {bookmark.git_branch}")
            if bookmark.git_commit:
                print(f"   Commit: {bookmark.git_commit}")
        
        # Description
        if bookmark.description:
            print(f"\n{Colors.BOLD}📝 Description:{Colors.RESET}")
            print(f"   {bookmark.description}")
        
        # Code snippet
        if bookmark.code_snippet:
            print(f"\n{Colors.BOLD}💻 Code:{Colors.RESET}")
            for line in bookmark.code_snippet.split('\n')[:15]:
                print(f"   {Colors.BRIGHT_BLACK}|{Colors.RESET} {line}")
            if bookmark.code_snippet.count('\n') > 15:
                print(f"   {Colors.BRIGHT_BLACK}...{Colors.RESET}")
        
        # Tags
        if bookmark.tags:
            print(f"\n{Colors.BOLD}🏷️ Tags:{Colors.RESET}")
            print(f"   {', '.join(bookmark.tags)}")
        
        # Status
        status = "✅ Resolved" if bookmark.is_resolved else "⏳ Pending"
        print(f"\n{Colors.BOLD}Status:{Colors.RESET} {status}")
        
        # Timestamps
        print(f"\n{Colors.BRIGHT_BLACK}Created: {bookmark.created_at}{Colors.RESET}")
        print(f"{Colors.BRIGHT_BLACK}Updated: {bookmark.updated_at}{Colors.RESET}")
        
        return 0
    
    def cmd_edit(self, args) -> int:
        """Edit a bookmark"""
        bookmark = self.collection.get_bookmark(args.id)
        
        if not bookmark:
            print_error(f"Bookmark not found: {args.id}")
            return 1
        
        # Update fields
        if args.title is not None:
            bookmark.title = args.title
        
        if args.description is not None:
            bookmark.description = args.description
        
        if args.type is not None:
            bookmark.bookmark_type = args.type
        
        if args.priority is not None:
            bookmark.priority = args.priority
        
        if args.tags is not None:
            bookmark.tags = args.tags.split(',')
        
        if args.add_tags:
            for tag in args.add_tags.split(','):
                if tag not in bookmark.tags:
                    bookmark.tags.append(tag)
        
        if args.remove_tags:
            for tag in args.remove_tags.split(','):
                if tag in bookmark.tags:
                    bookmark.tags.remove(tag)
        
        if args.resolve:
            bookmark.is_resolved = True
        elif args.unresolve:
            bookmark.is_resolved = False
        
        bookmark.update_timestamp()
        self.save()
        
        print_success(f"Updated bookmark: {args.id}")
        return 0
    
    def cmd_delete(self, args) -> int:
        """Delete a bookmark"""
        bookmark = self.collection.get_bookmark(args.id)
        
        if not bookmark:
            print_error(f"Bookmark not found: {args.id}")
            return 1
        
        # Confirm deletion
        if not args.force:
            print_warning(f"Will delete: {bookmark.get_display_title()}")
            response = input("Confirm? [y/N] ")
            if response.lower() != 'y':
                print_info("Cancelled")
                return 0
        
        self.collection.remove_bookmark(args.id)
        self.save()
        
        print_success(f"Deleted bookmark: {args.id}")
        return 0
    
    def cmd_search(self, args) -> int:
        """Search bookmarks"""
        bookmarks = self.collection.search_bookmarks(args.query)
        
        if not bookmarks:
            print_info(f"No bookmarks matching: {args.query}")
            return 0
        
        print(f"\n{Colors.BOLD}🔍 Results for: {args.query}{Colors.RESET}\n")
        
        for b in bookmarks[:args.limit]:
            type_icon = get_type_icon(b.bookmark_type)
            print(f"  {type_icon} {Colors.CYAN}{b.id}{Colors.RESET} {b.get_display_title(50)}")
            print(f"    {Colors.BRIGHT_BLACK}{b.file_path}:{b.line_number}{Colors.RESET}")
            print()
        
        if len(bookmarks) > args.limit:
            print_info(f"Showing {args.limit} of {len(bookmarks)} results")
        
        return 0
    
    def cmd_project(self, args) -> int:
        """Manage projects"""
        if args.project_action == "list":
            projects = list(self.collection.projects.values())
            
            if not projects:
                print_info("No projects found")
                return 0
            
            print(f"\n{Colors.BOLD}📁 Projects ({len(projects)}){Colors.RESET}\n")
            
            for p in projects:
                current = " (current)" if p.id == self.collection.current_project_id else ""
                bookmark_count = len(p.bookmarks)
                print(f"  {Colors.CYAN}{p.id}{Colors.RESET} {p.name}{current}")
                print(f"    {Colors.BRIGHT_BLACK}{p.path}{Colors.RESET}")
                print(f"    {bookmark_count} bookmarks")
                print()
        
        elif args.project_action == "create":
            project_path = Path(args.path).resolve()
            
            if not project_path.exists():
                print_error(f"Path not found: {args.path}")
                return 1
            
            project = Project(
                name=args.name or project_path.name,
                path=str(project_path),
                description=args.description or "",
            )
            
            self.collection.add_project(project)
            self.save()
            
            print_success(f"Created project: {project.id}")
            print_info(f"  Name: {project.name}")
            print_info(f"  Path: {project.path}")
        
        elif args.project_action == "switch":
            if self.collection.set_current_project(args.project_id):
                self.save()
                print_success(f"Switched to project: {args.project_id}")
            else:
                print_error(f"Project not found: {args.project_id}")
                return 1
        
        elif args.project_action == "delete":
            if self.collection.remove_project(args.project_id, delete_bookmarks=args.with_bookmarks):
                self.save()
                print_success(f"Deleted project: {args.project_id}")
            else:
                print_error(f"Project not found: {args.project_id}")
                return 1
        
        return 0
    
    def cmd_tui(self, args) -> int:
        """Launch TUI interface"""
        app = TUIApp(self.collection)
        try:
            app.run()
            # Save any changes made in TUI
            self.save()
        except KeyboardInterrupt:
            pass
        return 0
    
    def cmd_export(self, args) -> int:
        """Export bookmarks"""
        export_path = Path(args.output)
        
        if self.storage.export_to_file(self.collection, export_path, args.format):
            print_success(f"Exported to: {export_path}")
            return 0
        else:
            print_error(f"Failed to export to: {export_path}")
            return 1
    
    def cmd_import(self, args) -> int:
        """Import bookmarks"""
        import_path = Path(args.input)
        
        if not import_path.exists():
            print_error(f"File not found: {args.input}")
            return 1
        
        imported = self.storage.import_from_file(import_path)
        
        if imported:
            # Merge with existing collection
            for bookmark in imported.bookmarks.values():
                self.collection.add_bookmark(bookmark)
            
            for project in imported.projects.values():
                self.collection.add_project(project)
            
            self.save()
            print_success(f"Imported {len(imported.bookmarks)} bookmarks")
            return 0
        else:
            print_error("Failed to import bookmarks")
            return 1
    
    def cmd_stats(self, args) -> int:
        """Show statistics"""
        stats = self.collection.get_statistics()
        
        print(f"\n{Colors.BOLD}📊 CodeMark Statistics{Colors.RESET}\n")
        print(f"  Total Bookmarks: {stats['total_bookmarks']}")
        print(f"  Total Projects:  {stats['total_projects']}")
        print(f"  Resolved:        {stats['resolved']}")
        print(f"  Unresolved:      {stats['unresolved']}")
        
        print(f"\n{Colors.BOLD}By Type:{Colors.RESET}")
        for btype, count in stats['by_type'].items():
            type_icon = get_type_icon(btype)
            print(f"  {type_icon} {btype}: {count}")
        
        print(f"\n{Colors.BOLD}By Priority:{Colors.RESET}")
        for priority, count in stats['by_priority'].items():
            priority_icon = get_priority_icon(priority)
            print(f"  {priority_icon} Level {priority}: {count}")
        
        return 0
    
    def cmd_todos(self, args) -> int:
        """Scan file for TODOs"""
        file_path = Path(args.file)
        
        if not file_path.exists():
            print_error(f"File not found: {args.file}")
            return 1
        
        todos = FileAnalyzer.find_todos(file_path)
        
        if not todos:
            print_info("No TODOs found")
            return 0
        
        print(f"\n{Colors.BOLD}✅ TODOs in {file_path.name}{Colors.RESET}\n")
        
        for todo in todos:
            print(f"  Line {todo['line_number']}: {todo['content']}")
        
        print(f"\n{Colors.BRIGHT_BLACK}Found {len(todos)} TODOs{Colors.RESET}")
        
        if args.add_bookmarks:
            for todo in todos:
                bookmark = CodeBookmark(
                    file_path=str(file_path.resolve()),
                    line_number=todo['line_number'],
                    bookmark_type=BookmarkType.TODO.value,
                    title=todo['content'],
                )
                self.collection.add_bookmark(bookmark)
            
            self.save()
            print_success(f"Added {len(todos)} bookmarks")
        
        return 0


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="codemark",
        description="🚀 CodeMark-CLI - Lightweight Terminal Code Bookmark & Navigation Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  codemark add main.py 42 -t "Important function" -d "Core logic"
  codemark list --type todo --unresolved
  codemark show abc123
  codemark search "authentication"
  codemark tui
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new bookmark")
    add_parser.add_argument("file", help="File path")
    add_parser.add_argument("line", help="Line number")
    add_parser.add_argument("-t", "--title", help="Bookmark title")
    add_parser.add_argument("-d", "--description", help="Description")
    add_parser.add_argument("--type", default="code", 
                           choices=["code", "todo", "note", "important", "bug", "review"],
                           help="Bookmark type")
    add_parser.add_argument("--priority", type=int, default=2, choices=[1, 2, 3, 4],
                           help="Priority level (1-4)")
    add_parser.add_argument("--tags", help="Comma-separated tags")
    add_parser.add_argument("--column", type=int, default=0, help="Column number")
    add_parser.add_argument("--context", type=int, default=3, help="Context lines for snippet")
    add_parser.add_argument("--project", help="Project ID")
    
    # List command
    list_parser = subparsers.add_parser("list", aliases=["ls"], help="List bookmarks")
    list_parser.add_argument("--type", choices=["code", "todo", "note", "important", "bug", "review"])
    list_parser.add_argument("--project", help="Filter by project")
    list_parser.add_argument("--tag", help="Filter by tag")
    list_parser.add_argument("--resolved", action="store_true", help="Show resolved only")
    list_parser.add_argument("--unresolved", action="store_true", help="Show unresolved only")
    list_parser.add_argument("--sort", choices=["updated", "created", "priority", "file"],
                            default="updated", help="Sort by")
    list_parser.add_argument("--ascending", action="store_true", help="Sort ascending")
    list_parser.add_argument("--limit", type=int, default=50, help="Limit results")
    list_parser.add_argument("--format", choices=["table", "json", "simple"], default="table")
    
    # Show command
    show_parser = subparsers.add_parser("show", help="Show bookmark details")
    show_parser.add_argument("id", help="Bookmark ID")
    
    # Edit command
    edit_parser = subparsers.add_parser("edit", help="Edit a bookmark")
    edit_parser.add_argument("id", help="Bookmark ID")
    edit_parser.add_argument("-t", "--title", help="New title")
    edit_parser.add_argument("-d", "--description", help="New description")
    edit_parser.add_argument("--type", choices=["code", "todo", "note", "important", "bug", "review"])
    edit_parser.add_argument("--priority", type=int, choices=[1, 2, 3, 4])
    edit_parser.add_argument("--tags", help="Replace tags (comma-separated)")
    edit_parser.add_argument("--add-tags", help="Add tags (comma-separated)")
    edit_parser.add_argument("--remove-tags", help="Remove tags (comma-separated)")
    edit_parser.add_argument("--resolve", action="store_true", help="Mark as resolved")
    edit_parser.add_argument("--unresolve", action="store_true", help="Mark as unresolved")
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", aliases=["rm", "del"], help="Delete a bookmark")
    delete_parser.add_argument("id", help="Bookmark ID")
    delete_parser.add_argument("-f", "--force", action="store_true", help="Skip confirmation")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search bookmarks")
    search_parser.add_argument("query", help="Search query")
    search_parser.add_argument("--limit", type=int, default=20, help="Limit results")
    
    # Project command
    project_parser = subparsers.add_parser("project", aliases=["proj"], help="Manage projects")
    project_parser.add_argument("project_action", choices=["list", "create", "switch", "delete"])
    project_parser.add_argument("--name", help="Project name")
    project_parser.add_argument("--path", help="Project path")
    project_parser.add_argument("--description", help="Project description")
    project_parser.add_argument("--project-id", help="Project ID")
    project_parser.add_argument("--with-bookmarks", action="store_true", help="Delete bookmarks too")
    
    # TUI command
    tui_parser = subparsers.add_parser("tui", help="Launch interactive TUI")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export bookmarks")
    export_parser.add_argument("-o", "--output", required=True, help="Output file")
    export_parser.add_argument("--format", choices=["json", "markdown"], default="json")
    
    # Import command
    import_parser = subparsers.add_parser("import", help="Import bookmarks")
    import_parser.add_argument("-i", "--input", required=True, help="Input file")
    
    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show statistics")
    
    # TODOs command
    todos_parser = subparsers.add_parser("todos", help="Scan file for TODOs")
    todos_parser.add_argument("file", help="File to scan")
    todos_parser.add_argument("--add-bookmarks", action="store_true", help="Add as bookmarks")
    
    return parser


def main() -> int:
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    cli = CodeMarkCLI()
    
    # Map commands to handlers
    handlers = {
        "add": cli.cmd_add,
        "list": cli.cmd_list,
        "ls": cli.cmd_list,
        "show": cli.cmd_show,
        "edit": cli.cmd_edit,
        "delete": cli.cmd_delete,
        "rm": cli.cmd_delete,
        "del": cli.cmd_delete,
        "search": cli.cmd_search,
        "project": cli.cmd_project,
        "proj": cli.cmd_project,
        "tui": cli.cmd_tui,
        "export": cli.cmd_export,
        "import": cli.cmd_import,
        "stats": cli.cmd_stats,
        "todos": cli.cmd_todos,
    }
    
    handler = handlers.get(args.command)
    if handler:
        return handler(args)
    else:
        print_error(f"Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
