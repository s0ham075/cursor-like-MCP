from typing import Any, Optional
import logging
from pathlib import Path
from mcp.server.fastmcp import FastMCP
import asyncio

from codebase_tools.indexer import CodebaseIndexer
from codebase_tools.file_ops import FileOperations
from codebase_tools.searcher import CodebaseSearcher
from codebase_tools.symbol_extractor import SymbolExtractor
from codebase_tools.semantic_search import SemanticSearchEngine

# Configure logging to stderr (CRITICAL for STDIO-based MCP servers)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]  # Writes to stderr by default
)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP("codebase-assistant")

# Initialize components
indexer = CodebaseIndexer()
file_ops = FileOperations()
searcher = CodebaseSearcher()
symbol_extractor = SymbolExtractor()
semantic_engine = SemanticSearchEngine()


@mcp.tool()
async def index_codebase(
    directory_path: str,
    include_extensions: Optional[list[str]] = None,
    exclude_patterns: Optional[list[str]] = None,
    max_file_size_mb: float = 10.0
) -> str:
    """
    Recursively scan and index a codebase directory.
    
    Scans the directory, detects programming languages, extracts metadata,
    and prepares code for semantic search by chunking and creating embeddings.
    
    Args:
        directory_path: Root directory path to index
        include_extensions: List of file extensions to include (e.g., [".py", ".js"])
        exclude_patterns: List of patterns to exclude (e.g., ["node_modules", ".git"])
        max_file_size_mb: Maximum file size to process in megabytes
    
    Returns:
        Summary of indexed codebase with statistics
    """
    try:
        logger.info(f"Starting codebase indexing for: {directory_path}")
        
        result = await indexer.index_directory(
            directory_path=directory_path,
            include_extensions=include_extensions,
            exclude_patterns=exclude_patterns,
            max_file_size_mb=max_file_size_mb
        )
        
        logger.info(f"Indexing complete: {result['files_indexed']} files processed")
        return result['summary']
        
    except Exception as e:
        logger.error(f"Error indexing codebase: {str(e)}")
        return f"Error indexing codebase: {str(e)}"


@mcp.tool()
async def list_files(
    directory_path: str,
    file_type: Optional[str] = None,
    max_depth: Optional[int] = None,
    include_metadata: bool = False,
    min_size_kb: Optional[float] = None,
    max_size_kb: Optional[float] = None
) -> str:
    """
    List files in a directory with optional filtering.
    
    Returns a structured view of the directory tree or filtered file list
    with optional metadata like size, modification time, and language.
    
    Args:
        directory_path: Directory path to list
        file_type: Filter by file extension (e.g., ".py", ".js")
        max_depth: Maximum directory depth to traverse
        include_metadata: Include file metadata (size, modified time, language)
        min_size_kb: Minimum file size in kilobytes
        max_size_kb: Maximum file size in kilobytes
    
    Returns:
        Formatted directory tree or file list
    """
    try:
        logger.info(f"Listing files in: {directory_path}")
        
        result = await file_ops.list_files(
            directory_path=directory_path,
            file_type=file_type,
            max_depth=max_depth,
            include_metadata=include_metadata,
            min_size_kb=min_size_kb,
            max_size_kb=max_size_kb
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error listing files: {str(e)}")
        return f"Error listing files: {str(e)}"


@mcp.tool()
async def read_file(
    file_path: str,
    start_line: Optional[int] = None,
    end_line: Optional[int] = None,
    max_tokens: Optional[int] = 4000
) -> str:
    """
    Read and return file contents with optional line range.
    
    Retrieves file content with smart chunking to respect token limits.
    Can return specific line ranges or the entire file.
    
    Args:
        file_path: Path to the file to read
        start_line: Starting line number (1-indexed, optional)
        end_line: Ending line number (inclusive, optional)
        max_tokens: Maximum tokens to return (approximated)
    
    Returns:
        File contents or specified line range
    """
    try:
        logger.info(f"Reading file: {file_path}")
        
        result = await file_ops.read_file(
            file_path=file_path,
            start_line=start_line,
            end_line=end_line,
            max_tokens=max_tokens
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error reading file: {str(e)}")
        return f"Error reading file: {str(e)}"


@mcp.tool()
async def search_in_codebase(
    query: str,
    directory_path: str,
    file_path: Optional[str] = None,
    use_regex: bool = False,
    case_sensitive: bool = False,
    file_extensions: Optional[list[str]] = None,
    max_results: int = 50
) -> str:
    """
    Fast keyword or regex search across the codebase.
    
    Performs grep-like text search with optional regex support.
    Can search entire codebase or a specific file.
    
    Args:
        query: Search query (text or regex pattern)
        directory_path: Root directory to search (optional if file_path provided)
        file_path: Specific file to search (optional, takes precedence)
        use_regex: Use regex pattern matching
        case_sensitive: Enable case-sensitive search
        file_extensions: Filter by file extensions (e.g., [".py", ".js"])
        max_results: Maximum number of results to return
    
    Returns:
        Search results with file paths, line numbers, and context
    """
    try:
        logger.info(f"Searching for: {query}")
        
        result = await searcher.search(
            query=query,
            directory_path=directory_path,
            file_path=file_path,
            use_regex=use_regex,
            case_sensitive=case_sensitive,
            file_extensions=file_extensions,
            max_results=max_results
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error searching codebase: {str(e)}")
        return f"Error searching codebase: {str(e)}"


@mcp.tool()
async def extract_symbols(
    file_path: str,
    symbol_types: Optional[list[str]] = None
) -> str:
    """
    Extract structural symbols from a source file using AST parsing.
    
    Uses Abstract Syntax Tree parsing to extract functions, classes,
    methods, imports, and docstrings for symbol navigation.
    
    Args:
        file_path: Path to the source file
        symbol_types: Types to extract: ["function", "class", "method", "import", "variable"]
                     If None, extracts all types
    
    Returns:
        Structured list of symbols with their locations and signatures
    """
    try:
        logger.info(f"Extracting symbols from: {file_path}")
        
        result = await symbol_extractor.extract(
            file_path=file_path,
            symbol_types=symbol_types
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error extracting symbols: {str(e)}")
        return f"Error extracting symbols: {str(e)}"


@mcp.tool()
async def build_embeddings_index(directory_path: str):
    """
    📦 Build both the structural and embedding indexes for a codebase.
    This prepares the project for semantic and symbol search tools.
    """
    try:
        print(f"Starting full indexing for: {directory_path}")

        # 1️⃣ Step 1: Build structural metadata
    

        # 2️⃣ Step 2: Build embeddings + FAISS index
        await semantic_engine.build_index(
            directory_path=directory_path,
        )
        print("Embeddings + FAISS index built successfully.")

        return {
            "status": "success",
            "message": f"Index built for {directory_path}",
        }

    except Exception as e:
        print(" Indexing failed:", e)
        return {"status": "error", "error": str(e)}



@mcp.tool()
async def semantic_search(
    query: str,
    directory_path: str,
    top_k: int = 10,
    min_similarity: float = 0.5,
    file_extensions: Optional[list[str]] = None
) -> str:
    """
    Perform semantic search to find code similar in meaning to the query.
    
    Uses embeddings and vector similarity (FAISS) to find semantically
    similar code snippets, going beyond keyword matching.
    
    Args:
        query: Natural language or code description
        directory_path: Root directory to search (must be indexed first)
        top_k: Number of top results to return
        min_similarity: Minimum similarity score (0.0 to 1.0)
        file_extensions: Filter results by file extensions
    
    Returns:
        Semantically similar code snippets ranked by relevance
    """
    try:
        logger.info(f"Semantic search for: {query}")
        
        result = await semantic_engine.search(
            query=query,
            directory_path=directory_path,
            top_k=top_k,
            min_similarity=min_similarity,
            file_extensions=file_extensions
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error performing semantic search: {str(e)}")
        return f"Error performing semantic search: {str(e)}"


def main():
    """Initialize and run the MCP server."""
    logger.info("Starting MCP Codebase Server...")
    # Run server with STDIO transport
    mcp.run(transport='stdio')
   


if __name__ == "__main__":
    main()

   