#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeMark-CLI - Lightweight Terminal Code Bookmark & Navigation Engine
轻量级终端代码书签与导航引擎

Terminal User Interface (TUI) module for interactive bookmark management.
Zero external dependencies - uses only Python standard library.
"""

from __future__ import annotations

import os
import sys
import tty
import termios
import shutil
from datetime import datetime
from typing import Optional, List, Callable, Tuple, Dict, Any
from enum import Enum
from dataclasses import dataclass

from .models import CodeBookmark, Project, BookmarkCollection, BookmarkType, BookmarkPriority


class KeyCode:
    """Key code constants for terminal input"""
    ESCAPE = '\x1b'
    ENTER = '\r'
    ENTER_ALT = '\n'
    TAB = '\t'
    BACKSPACE = '\x7f'
    BACKSPACE_ALT = '\x08'
    DELETE = '\x1b[3~'
    UP = '\x1b[A'
    DOWN = '\x1b[B'
    RIGHT = '\x1b[C'
    LEFT = '\x1b[D'
    HOME = '\x1b[H'
    END = '\x1b[F'
    PAGE_UP = '\x1b[5~'
    PAGE_DOWN = '\x1b[6~'
    
    # Ctrl key combinations
    CTRL_A = '\x01'
    CTRL_B = '\x02'
    CTRL_C = '\x03'
    CTRL_D = '\x04'
    CTRL_E = '\x05'
    CTRL_F = '\x06'
    CTRL_K = '\x0b'
    CTRL_L = '\x0c'
    CTRL_N = '\x0e'
    CTRL_P = '\x10'
    CTRL_Q = '\x11'
    CTRL_R = '\x12'
    CTRL_S = '\x13'
    CTRL_U = '\x15'
    CTRL_W = '\x17'
    CTRL_Y = '\x19'


class Color:
    """ANSI color codes"""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    ITALIC = '\033[3m'
    UNDERLINE = '\033[4m'
    
    # Foreground colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Bright foreground colors
    BRIGHT_BLACK = '\033[90m'
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'
    
    # Background colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'


class Theme:
    """Color theme for TUI"""
    
    def __init__(self):
        self.header = Color.BOLD + Color.CYAN
        self.title = Color.BOLD + Color.WHITE
        self.selected = Color.BG_BLUE + Color.WHITE
        self.bookmark_code = Color.GREEN
        self.bookmark_todo = Color.YELLOW
        self.bookmark_note = Color.BLUE
        self.bookmark_important = Color.RED
        self.bookmark_bug = Color.BRIGHT_RED
        self.bookmark_review = Color.MAGENTA
        self.priority_low = Color.BRIGHT_BLACK
        self.priority_medium = Color.WHITE
        self.priority_high = Color.YELLOW
        self.priority_critical = Color.RED
        self.help_text = Color.DIM
        self.error = Color.RED
        self.success = Color.GREEN
        self.info = Color.CYAN
        self.muted = Color.BRIGHT_BLACK
    
    def get_type_color(self, bookmark_type: str) -> str:
        """Get color for bookmark type"""
        colors = {
            BookmarkType.CODE.value: self.bookmark_code,
            BookmarkType.TODO.value: self.bookmark_todo,
            BookmarkType.NOTE.value: self.bookmark_note,
            BookmarkType.IMPORTANT.value: self.bookmark_important,
            BookmarkType.BUG.value: self.bookmark_bug,
            BookmarkType.REVIEW.value: self.bookmark_review,
        }
        return colors.get(bookmark_type, Color.WHITE)
    
    def get_priority_color(self, priority: int) -> str:
        """Get color for priority level"""
        colors = {
            BookmarkPriority.LOW.value: self.priority_low,
            BookmarkPriority.MEDIUM.value: self.priority_medium,
            BookmarkPriority.HIGH.value: self.priority_high,
            BookmarkPriority.CRITICAL.value: self.priority_critical,
        }
        return colors.get(priority, Color.WHITE)


class Terminal:
    """Terminal control utilities"""
    
    @staticmethod
    def get_size() -> Tuple[int, int]:
        """Get terminal size (columns, rows)"""
        try:
            size = shutil.get_terminal_size()
            return size.columns, size.lines
        except Exception:
            return 80, 24
    
    @staticmethod
    def clear_screen() -> None:
        """Clear the terminal screen"""
        print('\033[2J\033[H', end='', flush=True)
    
    @staticmethod
    def move_cursor(row: int, col: int) -> None:
        """Move cursor to position"""
        print(f'\033[{row};{col}H', end='', flush=True)
    
    @staticmethod
    def hide_cursor() -> None:
        """Hide the cursor"""
        print('\033[?25l', end='', flush=True)
    
    @staticmethod
    def show_cursor() -> None:
        """Show the cursor"""
        print('\033[?25h', end='', flush=True)
    
    @staticmethod
    def save_cursor() -> None:
        """Save cursor position"""
        print('\033[s', end='', flush=True)
    
    @staticmethod
    def restore_cursor() -> None:
        """Restore cursor position"""
        print('\033[u', end='', flush=True)
    
    @staticmethod
    def clear_line() -> None:
        """Clear current line"""
        print('\033[2K\033[G', end='', flush=True)
    
    @staticmethod
    def clear_lines_below(count: int) -> None:
        """Clear lines below cursor"""
        for _ in range(count):
            print('\033[B\033[2K', end='', flush=True)


class InputHandler:
    """Handles terminal input"""
    
    def __init__(self):
        self._original_settings = None
    
    def __enter__(self):
        self._original_settings = termios.tcgetattr(sys.stdin)
        tty.setraw(sys.stdin.fileno())
        return self
    
    def __exit__(self, *args):
        if self._original_settings:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._original_settings)
    
    def get_key(self) -> str:
        """Get a single keypress"""
        char = sys.stdin.read(1)
        
        if char == KeyCode.ESCAPE:
            # Read escape sequence
            seq = ''
            for _ in range(5):  # Max escape sequence length
                try:
                    seq += sys.stdin.read(1)
                    if seq[-1].isalpha() or seq[-1] == '~':
                        break
                except Exception:
                    break
            
            if seq:
                return KeyCode.ESCAPE + seq
            return KeyCode.ESCAPE
        
        return char


@dataclass
class MenuItem:
    """Menu item for TUI"""
    label: str
    action: Callable
    shortcut: str = ""
    description: str = ""


class TUIApp:
    """
    Terminal User Interface application for CodeMark-CLI.
    
    Provides an interactive interface for managing bookmarks.
    """
    
    def __init__(self, collection: BookmarkCollection):
        self.collection = collection
        self.theme = Theme()
        self.running = True
        self.current_view = "main"
        self.selected_index = 0
        self.scroll_offset = 0
        self.search_query = ""
        self.filtered_bookmarks: List[CodeBookmark] = []
        self.message = ""
        self.message_type = "info"
    
    def _get_header(self) -> str:
        """Generate header string"""
        cols, _ = Terminal.get_size()
        title = "📚 CodeMark-CLI"
        version = "v1.0.0"
        
        padding = cols - len(title) - len(version) - 4
        header = f"{self.theme.header}{title}{' ' * max(0, padding)}{version}{Color.RESET}"
        return header
    
    def _get_footer(self) -> str:
        """Generate footer with keybindings"""
        cols, _ = Terminal.get_size()
        keys = [
            ("↑↓", "Navigate"),
            ("Enter", "Select"),
            ("a", "Add"),
            ("d", "Delete"),
            ("e", "Edit"),
            ("s", "Search"),
            ("t", "Filter Type"),
            ("p", "Projects"),
            ("h", "Help"),
            ("q", "Quit"),
        ]
        
        footer_parts = [f"{self.theme.muted}{k}:{v}{Color.RESET}" for k, v in keys]
        footer = "  ".join(footer_parts)
        
        if len(footer) > cols:
            footer = footer[:cols-3] + "..."
        
        return footer
    
    def _get_bookmark_display(self, bookmark: CodeBookmark, selected: bool = False) -> str:
        """Generate display string for a bookmark"""
        cols, _ = Terminal.get_size()
        
        # Type indicator
        type_icons = {
            BookmarkType.CODE.value: "📄",
            BookmarkType.TODO.value: "✅",
            BookmarkType.NOTE.value: "📝",
            BookmarkType.IMPORTANT.value: "⭐",
            BookmarkType.BUG.value: "🐛",
            BookmarkType.REVIEW.value: "👀",
        }
        type_icon = type_icons.get(bookmark.bookmark_type, "📌")
        
        # Priority indicator
        priority_icons = {
            BookmarkPriority.LOW.value: "○",
            BookmarkPriority.MEDIUM.value: "●",
            BookmarkPriority.HIGH.value: "◆",
            BookmarkPriority.CRITICAL.value: "⚠",
        }
        priority_icon = priority_icons.get(bookmark.priority, "●")
        
        # Colors
        type_color = self.theme.get_type_color(bookmark.bookmark_type)
        priority_color = self.theme.get_priority_color(bookmark.priority)
        
        # Title and location
        title = bookmark.get_display_title(cols - 30)
        location = f"{bookmark.file_path.split('/')[-1]}:{bookmark.line_number}"
        
        # Status
        status = "✓" if bookmark.is_resolved else " "
        
        # Build line
        prefix = f"{type_color}{type_icon}{Color.RESET} "
        middle = f"{priority_color}{priority_icon}{Color.RESET} {title}"
        suffix = f"{self.theme.muted}{location}{Color.RESET}"
        
        # Calculate padding
        used_width = len(prefix) + len(middle) + len(suffix) + 4
        padding = max(0, cols - used_width)
        
        line = f"{prefix}{middle}{' ' * padding}{suffix} [{status}]"
        
        if selected:
            line = f"{self.theme.selected}{line}{Color.RESET}"
        
        return line
    
    def _render_bookmark_list(self) -> None:
        """Render the bookmark list view"""
        cols, rows = Terminal.get_size()
        
        # Clear screen
        Terminal.clear_screen()
        
        # Header
        print(self._get_header())
        print(f"{self.theme.muted}{'─' * cols}{Color.RESET}")
        
        # Stats bar
        stats = self.collection.get_statistics()
        stats_line = (
            f"📊 {stats['total_bookmarks']} bookmarks  "
            f"📁 {stats['total_projects']} projects  "
            f"✅ {stats['resolved']} resolved  "
            f"⏳ {stats['unresolved']} pending"
        )
        print(f"{self.theme.info}{stats_line}{Color.RESET}")
        print(f"{self.theme.muted}{'─' * cols}{Color.RESET}")
        
        # Bookmarks
        visible_height = rows - 6  # Account for header, stats, footer
        
        # Get bookmarks to display
        if self.search_query:
            bookmarks = self.collection.search_bookmarks(self.search_query)
        else:
            bookmarks = list(self.collection.bookmarks.values())
        
        # Sort by updated_at (newest first)
        bookmarks.sort(key=lambda b: b.updated_at, reverse=True)
        
        # Update scroll offset
        if self.selected_index < self.scroll_offset:
            self.scroll_offset = self.selected_index
        elif self.selected_index >= self.scroll_offset + visible_height:
            self.scroll_offset = self.selected_index - visible_height + 1
        
        # Display bookmarks
        for i, bookmark in enumerate(bookmarks[self.scroll_offset:self.scroll_offset + visible_height]):
            actual_index = i + self.scroll_offset
            selected = actual_index == self.selected_index
            print(self._get_bookmark_display(bookmark, selected))
        
        # Empty state
        if not bookmarks:
            print(f"\n{self.theme.muted}  No bookmarks found. Press 'a' to add one.{Color.RESET}")
        
        # Message area
        if self.message:
            msg_color = self.theme.success if self.message_type == "success" else self.theme.error
            print(f"\n{msg_color}{self.message}{Color.RESET}")
        
        # Footer
        Terminal.move_cursor(rows, 1)
        print(self._get_footer())
    
    def _render_detail_view(self, bookmark: CodeBookmark) -> None:
        """Render detailed view of a bookmark"""
        cols, rows = Terminal.get_size()
        
        Terminal.clear_screen()
        
        # Header
        print(self._get_header())
        print(f"{self.theme.muted}{'─' * cols}{Color.RESET}")
        
        # Title
        print(f"\n{self.theme.title}{bookmark.get_display_title(cols - 10)}{Color.RESET}")
        
        # Type and priority
        type_color = self.theme.get_type_color(bookmark.bookmark_type)
        priority_color = self.theme.get_priority_color(bookmark.priority)
        
        print(f"\n{type_color}Type:{Color.RESET} {bookmark.bookmark_type.upper()}")
        print(f"{priority_color}Priority:{Color.RESET} {bookmark.priority}")
        
        # Location
        print(f"\n{self.theme.info}📍 Location:{Color.RESET}")
        print(f"   {bookmark.file_path}:{bookmark.line_number}:{bookmark.column}")
        
        # Git info
        if bookmark.git_branch or bookmark.git_commit:
            print(f"\n{self.theme.info}🔀 Git:{Color.RESET}")
            if bookmark.git_branch:
                print(f"   Branch: {bookmark.git_branch}")
            if bookmark.git_commit:
                print(f"   Commit: {bookmark.git_commit}")
        
        # Description
        if bookmark.description:
            print(f"\n{self.theme.info}📝 Description:{Color.RESET}")
            print(f"   {bookmark.description}")
        
        # Code snippet
        if bookmark.code_snippet:
            print(f"\n{self.theme.info}💻 Code:{Color.RESET}")
            for line in bookmark.code_snippet.split('\n')[:10]:
                print(f"   {self.theme.muted}|{Color.RESET} {line}")
            if bookmark.code_snippet.count('\n') > 10:
                print(f"   {self.theme.muted}...{Color.RESET}")
        
        # Tags
        if bookmark.tags:
            print(f"\n{self.theme.info}🏷️ Tags:{Color.RESET}")
            print(f"   {', '.join(bookmark.tags)}")
        
        # Status
        status = "✅ Resolved" if bookmark.is_resolved else "⏳ Pending"
        print(f"\n{self.theme.info}Status:{Color.RESET} {status}")
        
        # Timestamps
        print(f"\n{self.theme.muted}Created: {bookmark.created_at}{Color.RESET}")
        print(f"{self.theme.muted}Updated: {bookmark.updated_at}{Color.RESET}")
        
        # Footer
        Terminal.move_cursor(rows, 1)
        print(f"{self.theme.muted}Enter: Back | e: Edit | d: Delete | r: Toggle Resolved | q: Quit{Color.RESET}")
    
    def _add_bookmark_interactive(self) -> None:
        """Interactive bookmark creation"""
        # This is a simplified version - in production, would use a proper form
        print(f"\n{self.theme.info}Creating new bookmark...{Color.RESET}")
        print("Note: Use CLI commands for full bookmark creation:")
        print("  codemark add <file> <line> -t <title> -d <description>")
    
    def _delete_bookmark(self, bookmark: CodeBookmark) -> None:
        """Delete a bookmark"""
        self.collection.remove_bookmark(bookmark.id)
        self.message = f"Deleted bookmark: {bookmark.get_display_title()}"
        self.message_type = "success"
        self.current_view = "main"
    
    def _toggle_resolved(self, bookmark: CodeBookmark) -> None:
        """Toggle resolved status"""
        bookmark.is_resolved = not bookmark.is_resolved
        bookmark.update_timestamp()
        status = "resolved" if bookmark.is_resolved else "unresolved"
        self.message = f"Marked as {status}"
        self.message_type = "success"
    
    def run(self) -> None:
        """Run the TUI application"""
        with InputHandler() as handler:
            Terminal.hide_cursor()
            
            try:
                while self.running:
                    # Render current view
                    if self.current_view == "main":
                        self._render_bookmark_list()
                    elif self.current_view == "detail":
                        bookmarks = list(self.collection.bookmarks.values())
                        if 0 <= self.selected_index < len(bookmarks):
                            self._render_detail_view(bookmarks[self.selected_index])
                    
                    # Handle input
                    key = handler.get_key()
                    
                    if key == 'q' or key == KeyCode.CTRL_C:
                        self.running = False
                    
                    elif self.current_view == "main":
                        self._handle_main_input(key, handler)
                    
                    elif self.current_view == "detail":
                        self._handle_detail_input(key)
            
            finally:
                Terminal.show_cursor()
                Terminal.clear_screen()
    
    def _handle_main_input(self, key: str, handler: InputHandler) -> None:
        """Handle input in main view"""
        bookmarks = list(self.collection.bookmarks.values())
        
        if key == KeyCode.UP or key == 'k':
            if self.selected_index > 0:
                self.selected_index -= 1
        
        elif key == KeyCode.DOWN or key == 'j':
            if self.selected_index < len(bookmarks) - 1:
                self.selected_index += 1
        
        elif key == KeyCode.ENTER or key == KeyCode.ENTER_ALT:
            if bookmarks:
                self.current_view = "detail"
        
        elif key == 'a':
            self._add_bookmark_interactive()
        
        elif key == 'd':
            if bookmarks and 0 <= self.selected_index < len(bookmarks):
                self._delete_bookmark(bookmarks[self.selected_index])
        
        elif key == 's':
            # Search mode (simplified)
            self.message = "Search: Use 'codemark search <query>' command"
            self.message_type = "info"
        
        elif key == 'h':
            self._show_help()
    
    def _handle_detail_input(self, key: str) -> None:
        """Handle input in detail view"""
        bookmarks = list(self.collection.bookmarks.values())
        
        if key == KeyCode.ENTER or key == KeyCode.ENTER_ALT or key == KeyCode.ESCAPE:
            self.current_view = "main"
        
        elif key == 'd':
            if bookmarks and 0 <= self.selected_index < len(bookmarks):
                self._delete_bookmark(bookmarks[self.selected_index])
        
        elif key == 'r':
            if bookmarks and 0 <= self.selected_index < len(bookmarks):
                self._toggle_resolved(bookmarks[self.selected_index])
    
    def _show_help(self) -> None:
        """Show help screen"""
        cols, rows = Terminal.get_size()
        
        Terminal.clear_screen()
        print(self._get_header())
        print(f"{self.theme.muted}{'─' * cols}{Color.RESET}\n")
        
        print(f"{self.theme.title}📚 CodeMark-CLI Help{Color.RESET}\n")
        
        help_items = [
            ("Navigation", [
                "↑/k     Move up",
                "↓/j     Move down",
                "Enter   Select/Open",
                "Escape  Back/Cancel",
            ]),
            ("Actions", [
                "a       Add new bookmark",
                "d       Delete bookmark",
                "e       Edit bookmark",
                "r       Toggle resolved status",
            ]),
            ("Filtering", [
                "s       Search bookmarks",
                "t       Filter by type",
                "p       View projects",
            ]),
            ("General", [
                "h       Show this help",
                "q       Quit application",
            ]),
        ]
        
        for section, items in help_items:
            print(f"{self.theme.info}{section}:{Color.RESET}")
            for item in items:
                print(f"  {item}")
            print()
        
        print(f"{self.theme.muted}Press any key to return...{Color.RESET}")
        
        # Wait for key
        with InputHandler() as handler:
            handler.get_key()
