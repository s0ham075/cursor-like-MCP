# 🚀 MCP Codebase Server

A comprehensive **Model Context Protocol (MCP)** server that empowers LLMs like Claude with advanced codebase interaction capabilities. Think of it as giving Claude "developer superpowers" to understand, search, and analyze your entire codebase.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP SDK](https://img.shields.io/badge/MCP-1.2.0+-green.svg)](https://modelcontextprotocol.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## ✨ Features

| Feature | Description | Status |
|---------|-------------|--------|
| 🔍 **Codebase Indexing** | Recursively scan directories, detect languages, extract metadata | ✅ Ready |
| 📂 **File Operations** | Smart listing with filters (type, size, depth, metadata) | ✅ Ready |
| 📄 **File Reading** | Read with line ranges, token limits, smart chunking | ✅ Ready |
| 🔤 **Fast Search** | Grep-like keyword/regex search with context | ✅ Ready |
| 🧱 **Symbol Extraction** | AST parsing for functions, classes, imports (Python) | ✅ Ready |
| 🧠 **Semantic Search** | AI-powered similarity search using embeddings | ✅ Ready |

## 🎯 What Can You Do?

```
👤 "Index my Django project and find all authentication-related code"
🤖 Claude uses index_codebase → semantic_search → extracts relevant files

👤 "Show me all TODO comments across the codebase"  
🤖 Claude uses search_in_codebase with pattern "TODO"

👤 "What's the structure of the main API file?"
🤖 Claude uses extract_symbols → shows all classes, functions, imports

👤 "Find files similar to database connection handling"
🤖 Claude uses semantic_search → finds semantically similar code
```

## 🛠️ Available Tools

### 1️⃣ index_codebase
Recursively scan and index a codebase.

```python
index_codebase(
    directory_path: str,                      # Root directory to scan
    include_extensions: Optional[List[str]],  # e.g., [".py", ".js"]
    exclude_patterns: Optional[List[str]],    # e.g., ["node_modules"]
    max_file_size_mb: float = 10.0           # Skip files larger than this
)
```

**Example:** `"Index my Python project at ~/code/myapp"`

### 2️⃣ list_files
List and filter files in a directory.

```python
list_files(
    directory_path: str,
    file_type: Optional[str] = None,          # e.g., ".py"
    max_depth: Optional[int] = None,          # Directory depth limit
    include_metadata: bool = False,           # Show size, date, language
    min_size_kb: Optional[float] = None,
    max_size_kb: Optional[float] = None
)
```

**Example:** `"List all Python files in src/ with metadata"`

### 3️⃣ read_file
Read file contents with optional line ranges.

```python
read_file(
    file_path: str,
    start_line: Optional[int] = None,         # 1-indexed
    end_line: Optional[int] = None,           # Inclusive
    max_tokens: Optional[int] = 4000          # Truncate if larger
)
```

**Example:** `"Show me lines 50-100 of auth.py"`

### 4️⃣ search_in_codebase
Fast keyword or regex search.

```python
search_in_codebase(
    query: str,                               # Search query or regex
    directory_path: Optional[str] = None,     # Search entire directory
    file_path: Optional[str] = None,          # Or search specific file
    use_regex: bool = False,                  # Enable regex matching
    case_sensitive: bool = False,
    file_extensions: Optional[List[str]] = None,
    max_results: int = 50
)
```

**Example:** `"Find all TODO comments in auth.py"` or `"Search for 'async def' in Python files"`

### 5️⃣ extract_symbols
Extract code structure using AST parsing.

```python
extract_symbols(
    file_path: str,
    symbol_types: Optional[List[str]] = None  # ["function", "class", "method", "import", "variable"]
)
```

**Example:** `"Show me all classes and functions in main.py"`

**Note:** Currently supports Python only. More languages coming soon!

### 6️⃣ semantic_search
Find semantically similar code using AI embeddings.

```python
semantic_search(
    query: str,                               # Natural language query
    directory_path: str,                      # Must be indexed first
    top_k: int = 10,                         # Number of results
    min_similarity: float = 0.5,             # Similarity threshold
    file_extensions: Optional[List[str]] = None
)
```

**Example:** `"Find code that handles database connections"`

**Note:** Requires `sentence-transformers` and `faiss-cpu` dependencies.

## 📚 Usage Examples

### Getting Started with a New Codebase

```
👤 Index my project at /home/user/myapp

🤖 [Indexes codebase]
   📊 Indexed 156 files, 12,450 lines
   Languages: Python (89 files), JavaScript (45 files), HTML (22 files)

👤 Show me the directory structure

🤖 [Lists files as tree]
   📂 myapp/
   ├── src/
   │   ├── api/
   │   ├── models/
   │   └── utils/
   ├── tests/
   └── config/

👤 What's in the main API file?

🤖 [Extracts symbols]
   Found 5 classes and 12 functions including:
   - AuthManager class with authenticate(), create_token() methods
   - validate_password() function
   - rate_limit decorator
```

### Finding and Understanding Code

```
👤 Find all database query functions

🤖 [Searches codebase]
   Found 12 matches:
   📄 models/user.py:45 - query_user_by_email()
   📄 models/posts.py:23 - query_posts()
   📄 utils/db.py:67 - execute_query()

👤 Show me the implementation of query_user_by_email

🤖 [Reads file with context]
   [Displays function code with line numbers]

👤 Are there any similar functions?

🤖 [Semantic search]
   Found semantically similar code:
   - query_user_by_id() (similarity: 0.89)
   - find_user() (similarity: 0.82)
```

## 🏗️ Project Structure

```
mcp-codebase-server/
├── server.py                    # Main MCP server
├── codebase_tools/
│   ├── __init__.py             # Package init
│   ├── indexer.py              # Codebase indexing
│   ├── file_ops.py             # File operations
│   ├── searcher.py             # Text/regex search
│   ├── symbol_extractor.py     # AST parsing
│   └── semantic_search.py      # Embedding-based search
├── requirements.txt            # Python dependencies
├── pyproject.toml             # Project config
├── README.md                  # This file
├── USAGE_EXAMPLES.md          # Detailed examples
└── INSTALL.sh                 # Quick install script
```


## 🙏 Acknowledgments

- Built with [Anthropic's MCP SDK](https://github.com/anthropics/mcp)
- Semantic search powered by [Sentence Transformers](https://www.sbert.net/)
- Vector similarity via [FAISS](https://github.com/facebookresearch/faiss)


**Built with ❤️ for developers who want their AI to truly understand their code**# cursor-like-MCP