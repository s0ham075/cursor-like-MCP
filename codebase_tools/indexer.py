import logging
from pathlib import Path
from typing import Optional
import mimetypes
from datetime import datetime

logger = logging.getLogger(__name__)

# Language detection mappings
LANGUAGE_MAP = {
    '.py': 'Python',
    '.js': 'JavaScript',
    '.ts': 'TypeScript',
    '.jsx': 'React JSX',
    '.tsx': 'React TSX',
    '.java': 'Java',
    '.c': 'C',
    '.cpp': 'C++',
    '.cc': 'C++',
    '.h': 'C/C++ Header',
    '.hpp': 'C++ Header',
    '.cs': 'C#',
    '.go': 'Go',
    '.rs': 'Rust',
    '.rb': 'Ruby',
    '.php': 'PHP',
    '.swift': 'Swift',
    '.kt': 'Kotlin',
    '.m': 'Objective-C',
    '.scala': 'Scala',
    '.sh': 'Shell',
    '.bash': 'Bash',
    '.sql': 'SQL',
    '.html': 'HTML',
    '.css': 'CSS',
    '.scss': 'SCSS',
    '.json': 'JSON',
    '.xml': 'XML',
    '.yaml': 'YAML',
    '.yml': 'YAML',
    '.md': 'Markdown',
    '.txt': 'Text',
}

DEFAULT_EXCLUDE_PATTERNS = [
    'node_modules', '.git', '__pycache__', '.pytest_cache',
    'venv', 'env', '.venv', 'dist', 'build', '.next',
    'coverage', '.coverage', '.tox', '.mypy_cache',
    'target', 'bin', 'obj', '.idea', '.vscode'
]


class CodebaseIndexer:
    """Indexes codebases by scanning directories and extracting metadata."""
    
    def __init__(self):
        self.index = {}
        self.stats = {
            'total_files': 0,
            'total_lines': 0,
            'total_size_bytes': 0,
            'languages': {},
            'indexed_at': None
        }
    
    async def index_directory(
        self,
        directory_path: str,
        include_extensions: Optional[list[str]] = None,
        exclude_patterns: Optional[list[str]] = None,
        max_file_size_mb: float = 10.0
    ) -> dict:
        """
        Index a directory recursively.
        
        Returns a dictionary with index data and summary.
        """
        root_path = Path(directory_path).resolve()
        
        if not root_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        if not root_path.is_dir():
            raise NotADirectoryError(f"Not a directory: {directory_path}")
        
        # Setup exclusion patterns
        exclude = set(DEFAULT_EXCLUDE_PATTERNS)
        if exclude_patterns:
            exclude.update(exclude_patterns)
        
        # Reset stats
        self.stats = {
            'total_files': 0,
            'total_lines': 0,
            'total_size_bytes': 0,
            'languages': {},
            'indexed_at': datetime.now().isoformat()
        }
        self.index = {}
        
        max_size_bytes = max_file_size_mb * 1024 * 1024
        
        # Walk directory tree
        for file_path in root_path.rglob('*'):
            # Skip if in excluded patterns
            if any(pattern in file_path.parts for pattern in exclude):
                continue
            
            if not file_path.is_file():
                continue
            
            # Check extension filter
            if include_extensions and file_path.suffix not in include_extensions:
                continue
            
            # Check file size
            try:
                file_size = file_path.stat().st_size
                if file_size > max_size_bytes:
                    logger.warning(f"Skipping large file: {file_path} ({file_size / 1024 / 1024:.2f} MB)")
                    continue
            except Exception as e:
                logger.warning(f"Could not stat file {file_path}: {e}")
                continue
            
            # Index the file
            try:
                await self._index_file(file_path, root_path)
            except Exception as e:
                logger.error(f"Error indexing {file_path}: {e}")
        
        return {
            'index': self.index,
            'stats': self.stats,
            'summary': self._generate_summary(),
            'files_indexed': self.stats['total_files']
        }
    
    async def _index_file(self, file_path: Path, root_path: Path):
        """Index a single file."""
        relative_path = str(file_path.relative_to(root_path))
        
        # Detect language
        language = LANGUAGE_MAP.get(file_path.suffix, 'Unknown')
        
        # Get file stats
        stat = file_path.stat()
        file_size = stat.st_size
        modified_time = datetime.fromtimestamp(stat.st_mtime).isoformat()
        
        # Count lines if text file
        line_count = 0
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                line_count = sum(1 for _ in f)
        except Exception as e:
            logger.warning(f"Could not count lines in {file_path}: {e}")
        
        # Store in index
        self.index[relative_path] = {
            'path': str(file_path),
            'relative_path': relative_path,
            'language': language,
            'size_bytes': file_size,
            'lines': line_count,
            'modified': modified_time,
            'extension': file_path.suffix
        }
        
        # Update stats
        self.stats['total_files'] += 1
        self.stats['total_lines'] += line_count
        self.stats['total_size_bytes'] += file_size
        
        # Update language stats
        if language not in self.stats['languages']:
            self.stats['languages'][language] = {'files': 0, 'lines': 0}
        self.stats['languages'][language]['files'] += 1
        self.stats['languages'][language]['lines'] += line_count
    
    def _generate_summary(self) -> str:
        """Generate a human-readable summary of the index."""
        summary_lines = [
            f"📊 Codebase Index Summary",
            f"═" * 50,
            f"Total Files: {self.stats['total_files']}",
            f"Total Lines: {self.stats['total_lines']:,}",
            f"Total Size: {self.stats['total_size_bytes'] / 1024 / 1024:.2f} MB",
            f"Indexed At: {self.stats['indexed_at']}",
            f"",
            f"Languages Detected:",
            f"─" * 50
        ]
        
        # Sort languages by file count
        sorted_langs = sorted(
            self.stats['languages'].items(),
            key=lambda x: x[1]['files'],
            reverse=True
        )
        
        for lang, data in sorted_langs:
            summary_lines.append(
                f"  {lang:20} {data['files']:4} files  {data['lines']:8,} lines"
            )
        
        return "\n".join(summary_lines)
    
    def get_index(self) -> dict:
        """Return the current index."""
        return self.index
    
    def get_stats(self) -> dict:
        """Return indexing statistics."""
        return self.stats