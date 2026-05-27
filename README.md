# 📚 CodeMark-CLI

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-green.svg)]()

**[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english)**

---

<a name="english"></a>
## 🎉 English

### 📖 Project Introduction

**CodeMark-CLI** is a lightweight terminal code bookmark and navigation engine that helps developers efficiently manage code locations, TODO markers, and important notes. Zero external dependencies, pure Python standard library implementation.

**Core Value:**
- 🚀 **Zero Dependencies**: Pure Python standard library, no external packages required
- 📚 **Multi-Type Bookmarks**: Support for code, TODO, note, important, bug, review types
- 🔍 **Intelligent Search**: Full-text search across titles, descriptions, and code snippets
- 🎯 **Git Integration**: Automatic branch and commit tracking
- 💾 **Persistent Storage**: JSON-based local storage with automatic backup
- 🖥️ **Interactive TUI**: Beautiful terminal user interface dashboard

**Self-Developed Highlights:**
- ✨ Innovative code bookmark management concept for terminal users
- ✨ Project-level organization with tag support
- ✨ Automatic TODO detection and bookmark conversion
- ✨ Code snippet extraction with context

### ✨ Core Features

- 📄 **Code Bookmarks** - Mark important code locations with context snippets
- ✅ **TODO Management** - Track and convert TODOs to bookmarks
- 📝 **Notes** - Add contextual notes to any code location
- ⭐ **Important Markers** - Highlight critical code sections
- 🐛 **Bug Tracking** - Mark and track bug locations
- 👀 **Review Markers** - Mark code for review
- 🏷️ **Tag System** - Organize bookmarks with custom tags
- 📊 **Statistics Dashboard** - View bookmark statistics by type and priority
- 🔍 **Powerful Search** - Search across all bookmark content
- 💻 **Interactive TUI** - Full-featured terminal interface

### 🚀 Quick Start

#### Requirements
- Python 3.8 or higher
- No external dependencies required!

#### Installation

```bash
# Install from PyPI
pip install codemark-cli

# Or install from source
git clone https://github.com/gitstq/CodeMark-CLI.git
cd CodeMark-CLI
pip install -e .
```

#### Basic Usage

```bash
# Add a bookmark
codemark add main.py 42 -t "Important function" -d "Core authentication logic"

# List all bookmarks
codemark list

# Search bookmarks
codemark search "authentication"

# Show bookmark details
codemark show <bookmark-id>

# Launch interactive TUI
codemark tui

# View statistics
codemark stats
```

### 📖 Detailed Usage Guide

#### Adding Bookmarks

```bash
# Basic bookmark
codemark add app.py 100

# With title and description
codemark add app.py 100 -t "API endpoint" -d "User authentication endpoint"

# Specify type and priority
codemark add app.py 100 --type important --priority 4

# Add tags
codemark add app.py 100 --tags "api,auth,security"

# More context lines
codemark add app.py 100 --context 5
```

#### Listing and Filtering

```bash
# List all bookmarks
codemark list

# Filter by type
codemark list --type todo
codemark list --type bug --unresolved

# Filter by project
codemark list --project my-project

# Filter by tag
codemark list --tag api

# Sort options
codemark list --sort priority --ascending
codemark list --sort created

# JSON output
codemark list --format json
```

#### Managing Projects

```bash
# Create a project
codemark project create --name "My App" --path /path/to/project

# List projects
codemark project list

# Switch current project
codemark project switch <project-id>

# Delete project
codemark project delete <project-id>
```

#### TODO Scanning

```bash
# Scan file for TODOs
codemark todos main.py

# Scan and add as bookmarks
codemark todos main.py --add-bookmarks
```

### 💡 Design Philosophy

**Why CodeMark-CLI?**

As developers, we often find ourselves navigating between multiple important code locations - a critical function here, a TODO there, a bug fix location. IDE bookmarks are tied to specific editors, but CodeMark-CLI provides a universal, terminal-based solution that works anywhere.

**Technical Choices:**
- **Zero Dependencies**: Maximum portability and reliability
- **JSON Storage**: Human-readable, easy to backup and version control
- **Git Integration**: Context-aware bookmarking with branch tracking
- **TUI Interface**: Productive terminal-first experience

### 📦 Packaging & Deployment

```bash
# Build package
pip install build
python -m build

# Install locally
pip install dist/codemark_cli-1.0.0-py3-none-any.whl
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🎉 简体中文

### 📖 项目介绍

**CodeMark-CLI** 是一款轻量级终端代码书签与导航引擎，帮助开发者高效管理代码位置、TODO标记和重要笔记。零外部依赖，纯Python标准库实现。

**核心价值：**
- 🚀 **零依赖**：纯Python标准库实现，无需安装任何外部包
- 📚 **多类型书签**：支持代码、TODO、笔记、重要、Bug、审查等多种类型
- 🔍 **智能搜索**：标题、描述、代码片段全文搜索
- 🎯 **Git集成**：自动追踪分支和提交信息
- 💾 **持久化存储**：基于JSON的本地存储，支持自动备份
- 🖥️ **交互式TUI**：美观的终端用户界面仪表板

**自研差异化亮点：**
- ✨ 创新的代码书签管理理念，专为终端用户设计
- ✨ 项目级组织管理，支持标签分类
- ✨ 自动TODO检测与书签转换
- ✨ 智能代码片段提取，保留上下文

### ✨ 核心特性

- 📄 **代码书签** - 标记重要代码位置，自动提取上下文代码片段
- ✅ **TODO管理** - 追踪和转换TODO为书签
- 📝 **笔记** - 为任意代码位置添加上下文笔记
- ⭐ **重要标记** - 高亮关键代码区域
- 🐛 **Bug追踪** - 标记和追踪Bug位置
- 👀 **审查标记** - 标记待审查代码
- 🏷️ **标签系统** - 使用自定义标签组织书签
- 📊 **统计仪表板** - 按类型和优先级查看书签统计
- 🔍 **强大搜索** - 搜索所有书签内容
- 💻 **交互式TUI** - 功能完整的终端界面

### 🚀 快速开始

#### 环境要求
- Python 3.8 或更高版本
- 无需任何外部依赖！

#### 安装

```bash
# 从PyPI安装
pip install codemark-cli

# 或从源码安装
git clone https://github.com/gitstq/CodeMark-CLI.git
cd CodeMark-CLI
pip install -e .
```

#### 基本使用

```bash
# 添加书签
codemark add main.py 42 -t "重要函数" -d "核心认证逻辑"

# 列出所有书签
codemark list

# 搜索书签
codemark search "认证"

# 查看书签详情
codemark show <书签ID>

# 启动交互式TUI
codemark tui

# 查看统计
codemark stats
```

### 📖 详细使用指南

#### 添加书签

```bash
# 基本书签
codemark add app.py 100

# 带标题和描述
codemark add app.py 100 -t "API端点" -d "用户认证端点"

# 指定类型和优先级
codemark add app.py 100 --type important --priority 4

# 添加标签
codemark add app.py 100 --tags "api,auth,security"

# 更多上下文行数
codemark add app.py 100 --context 5
```

#### 列表与筛选

```bash
# 列出所有书签
codemark list

# 按类型筛选
codemark list --type todo
codemark list --type bug --unresolved

# 按项目筛选
codemark list --project my-project

# 按标签筛选
codemark list --tag api

# 排序选项
codemark list --sort priority --ascending
codemark list --sort created

# JSON输出
codemark list --format json
```

#### 项目管理

```bash
# 创建项目
codemark project create --name "我的应用" --path /path/to/project

# 列出项目
codemark project list

# 切换当前项目
codemark project switch <项目ID>

# 删除项目
codemark project delete <项目ID>
```

#### TODO扫描

```bash
# 扫描文件中的TODO
codemark todos main.py

# 扫描并添加为书签
codemark todos main.py --add-bookmarks
```

### 💡 设计思路

**为什么选择CodeMark-CLI？**

作为开发者，我们经常需要在多个重要代码位置之间导航——这里有一个关键函数，那里有个TODO，还有个Bug修复位置。IDE书签绑定特定编辑器，而CodeMark-CLI提供了一个通用的、基于终端的解决方案，可以在任何地方使用。

**技术选型原因：**
- **零依赖**：最大化可移植性和可靠性
- **JSON存储**：人类可读，易于备份和版本控制
- **Git集成**：上下文感知的书签，追踪分支信息
- **TUI界面**：高效的终端优先体验

### 📦 打包与部署

```bash
# 构建包
pip install build
python -m build

# 本地安装
pip install dist/codemark_cli-1.0.0-py3-none-any.whl
```

### 🤝 贡献指南

欢迎贡献代码！请随时提交Pull Request。

1. Fork本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开Pull Request

### 📄 开源协议

本项目采用MIT协议开源 - 详情请查看 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🎉 繁體中文

### 📖 專案介紹

**CodeMark-CLI** 是一款輕量級終端程式碼書籤與導航引擎，幫助開發者高效管理程式碼位置、TODO標記和重要筆記。零外部依賴，純Python標準庫實現。

**核心價值：**
- 🚀 **零依賴**：純Python標準庫實現，無需安裝任何外部套件
- 📚 **多類型書籤**：支援程式碼、TODO、筆記、重要、Bug、審查等多種類型
- 🔍 **智慧搜尋**：標題、描述、程式碼片段全文搜尋
- 🎯 **Git整合**：自動追蹤分支和提交資訊
- 💾 **持久化儲存**：基於JSON的本機儲存，支援自動備份
- 🖥️ **互動式TUI**：美觀的終端使用者介面儀表板

**自研差異化亮點：**
- ✨ 創新的程式碼書籤管理理念，專為終端使用者設計
- ✨ 專案級組織管理，支援標籤分類
- ✨ 自動TODO檢測與書籤轉換
- ✨ 智慧程式碼片段提取，保留上下文

### ✨ 核心特性

- 📄 **程式碼書籤** - 標記重要程式碼位置，自動提取上下文程式碼片段
- ✅ **TODO管理** - 追蹤和轉換TODO為書籤
- 📝 **筆記** - 為任意程式碼位置新增上下文筆記
- ⭐ **重要標記** - 高亮關鍵程式碼區域
- 🐛 **Bug追蹤** - 標記和追蹤Bug位置
- 👀 **審查標記** - 標記待審查程式碼
- 🏷️ **標籤系統** - 使用自訂標籤組織書籤
- 📊 **統計儀表板** - 按類型和優先級查看書籤統計
- 🔍 **強大搜尋** - 搜尋所有書籤內容
- 💻 **互動式TUI** - 功能完整的終端介面

### 🚀 快速開始

#### 環境要求
- Python 3.8 或更高版本
- 無需任何外部依賴！

#### 安裝

```bash
# 從PyPI安裝
pip install codemark-cli

# 或從原始碼安裝
git clone https://github.com/gitstq/CodeMark-CLI.git
cd CodeMark-CLI
pip install -e .
```

#### 基本使用

```bash
# 新增書籤
codemark add main.py 42 -t "重要函數" -d "核心認證邏輯"

# 列出所有書籤
codemark list

# 搜尋書籤
codemark search "認證"

# 查看書籤詳情
codemark show <書籤ID>

# 啟動互動式TUI
codemark tui

# 查看統計
codemark stats
```

### 📖 詳細使用指南

#### 新增書籤

```bash
# 基本書籤
codemark add app.py 100

# 帶標題和描述
codemark add app.py 100 -t "API端點" -d "使用者認證端點"

# 指定類型和優先級
codemark add app.py 100 --type important --priority 4

# 新增標籤
codemark add app.py 100 --tags "api,auth,security"

# 更多上下文行數
codemark add app.py 100 --context 5
```

#### 列表與篩選

```bash
# 列出所有書籤
codemark list

# 按類型篩選
codemark list --type todo
codemark list --type bug --unresolved

# 按專案篩選
codemark list --project my-project

# 按標籤篩選
codemark list --tag api

# 排序選項
codemark list --sort priority --ascending
codemark list --sort created

# JSON輸出
codemark list --format json
```

#### 專案管理

```bash
# 建立專案
codemark project create --name "我的應用" --path /path/to/project

# 列出專案
codemark project list

# 切換當前專案
codemark project switch <專案ID>

# 刪除專案
codemark project delete <專案ID>
```

#### TODO掃描

```bash
# 掃描檔案中的TODO
codemark todos main.py

# 掃描並新增為書籤
codemark todos main.py --add-bookmarks
```

### 💡 設計思路

**為什麼選擇CodeMark-CLI？**

作為開發者，我們經常需要在多個重要程式碼位置之間導航——這裡有個關鍵函數，那裡有個TODO，還有個Bug修復位置。IDE書籤綁定特定編輯器，而CodeMark-CLI提供了一個通用的、基於終端的解決方案，可以在任何地方使用。

**技術選型原因：**
- **零依賴**：最大化可移植性和可靠性
- **JSON儲存**：人類可讀，易於備份和版本控制
- **Git整合**：上下文感知的書籤，追蹤分支資訊
- **TUI介面**：高效的終端優先體驗

### 📦 打包與部署

```bash
# 建構套件
pip install build
python -m build

# 本機安裝
pip install dist/codemark_cli-1.0.0-py3-none-any.whl
```

### 🤝 貢獻指南

歡迎貢獻程式碼！請隨時提交Pull Request。

1. Fork本儲存庫
2. 建立功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟Pull Request

### 📄 開源協議

本專案採用MIT協議開源 - 詳情請查看 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
