import os
import aiofiles
import mimetypes
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
import humanize


class FileOperations:
    """Provides basic file management and metadata extraction utilities."""

    async def list_files(
        self,
        directory_path: str,
        file_type: Optional[str] = None,
        max_depth: Optional[int] = None,
        include_metadata: bool = False,
        min_size_kb: Optional[float] = None,
        max_size_kb: Optional[float] = None,
    ) -> str:
        """
        List files in a directory with filtering and optional metadata.
        """
        base_path = Path(directory_path)
        if not base_path.exists() or not base_path.is_dir():
            return f"❌ Directory not found: {directory_path}"

        files_list = []
        depth_limit = base_path.parts if max_depth is not None else None

        for root, dirs, files in os.walk(base_path):
            current_depth = len(Path(root).parts) - len(base_path.parts)
            if max_depth is not None and current_depth > max_depth:
                continue

            for filename in files:
                filepath = Path(root) / filename

                if file_type and not filename.endswith(file_type):
                    continue

                stat = filepath.stat()
                size_kb = stat.st_size / 1024

                if min_size_kb and size_kb < min_size_kb:
                    continue
                if max_size_kb and size_kb > max_size_kb:
                    continue

                file_info = {"path": str(filepath)}

                if include_metadata:
                    file_info.update(
                        {
                            "size": humanize.naturalsize(stat.st_size),
                            "modified": datetime.fromtimestamp(stat.st_mtime).strftime(
                                "%Y-%m-%d %H:%M:%S"
                            ),
                            "type": mimetypes.guess_type(filename)[0],
                        }
                    )

                files_list.append(file_info)

        if not files_list:
            return "⚠️ No files found matching criteria."

        formatted = "\n".join(
            [
                f"{f['path']} ({f.get('size', '')}, modified {f.get('modified', '')})"
                if include_metadata
                else f['path']
                for f in files_list
            ]
        )
        return formatted

    async def read_file(
        self,
        file_path: str,
        start_line: Optional[int] = None,
        end_line: Optional[int] = None,
        max_tokens: Optional[int] = 4000,
    ) -> str:
        """
        Read file contents safely and efficiently.
        Supports line slicing and approximate token limit.
        """

        print("something")
        path = Path(file_path)
        if not path.exists():
            return f"File not found: {file_path}"

        # Rough token approximation: 1 token ≈ 4 chars (English text average)
        max_chars = max_tokens * 4 if max_tokens else None

        try:
            async with aiofiles.open(path, mode="r", encoding="utf-8", errors="ignore") as f:
                lines = await f.readlines()

            total_lines = len(lines)
            start = start_line - 1 if start_line else 0
            end = end_line if end_line else total_lines

            selected = lines[start:end]
            content = "".join(selected)

            if max_chars and len(content) > max_chars:
                content = content[:max_chars] + "\n... [truncated for token limit]"

            header = f"📄 {path.name} (lines {start+1}-{end if end < total_lines else total_lines})"
            return f"{header}\n\n{content}"

        except Exception as e:
            return f"⚠️ Error reading file: {str(e)}"
