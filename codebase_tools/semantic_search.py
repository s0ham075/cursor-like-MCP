import os
import json
import faiss
import numpy as np
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# --- Reuse language map and default excludes ---
LANGUAGE_MAP = {
    '.py': 'Python', '.js': 'JavaScript', '.ts': 'TypeScript',
    '.java': 'Java', '.cpp': 'C++', '.c': 'C', '.h': 'Header',
    '.html': 'HTML', '.css': 'CSS', '.json': 'JSON', '.md': 'Markdown',
    '.txt': 'Text'
}

DEFAULT_EXCLUDE_PATTERNS = [
    'node_modules', '.git', '__pycache__', 'venv', '.venv', 'build', 'dist'
]


class SemanticSearchEngine:
    """
    Unified class: scans codebase, builds FAISS embeddings, and performs semantic search.
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.metadata: List[Dict[str, Any]] = []
        self.index_loaded = False
        self.embeddings_dir = None

    # ----------------------------------------------------------------
    # 1️⃣ Index + Embed entire directory
    # ----------------------------------------------------------------
    async def build_index(
        self,
        directory_path: str,
        include_extensions: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None,
        max_file_size_mb: float = 10.0
    ):
        """
        Build both structural and embedding-based FAISS index.
        """
        root = Path(directory_path).resolve()
        logger.info(f"Starting full indexing for: {root}")
        exclude = set(DEFAULT_EXCLUDE_PATTERNS)
        if exclude_patterns:
            exclude.update(exclude_patterns)

        max_size_bytes = max_file_size_mb * 1024 * 1024
        snippets = []
        self.metadata = []

        # 1️⃣ Walk the directory
        for file_path in root.rglob("*"):
            if any(pattern in file_path.parts for pattern in exclude):
                continue
            if not file_path.is_file():
                continue
            if include_extensions and file_path.suffix not in include_extensions:
                continue
            if file_path.stat().st_size > max_size_bytes:
                continue

            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    code = f.read()
                if not code.strip():
                    continue

                # Split file into smaller chunks (optional)
                lines = code.split("\n")
                chunk_size = 40  # you can tune this
                for i in range(0, len(lines), chunk_size):
                    snippet = "\n".join(lines[i:i + chunk_size])
                    self.metadata.append({
                        "path": str(file_path),
                        "start_line": i + 1,
                        "end_line": min(i + chunk_size, len(lines)),
                        "text": snippet
                    })
                    snippets.append(snippet)

            except Exception as e:
                logger.warning(f"Error reading {file_path}: {e}")

        if not snippets:
            raise ValueError("No valid files found for embedding!")

        # 2️⃣ Compute embeddings
        embeddings = self.model.encode(snippets, convert_to_numpy=True).astype("float32")

        # 3️⃣ Build FAISS index
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings)
        self.index = index
        self.index_loaded = True

        # 4️⃣ Save index + metadata
        self.embeddings_dir = root / ".mcp_index"
        os.makedirs(self.embeddings_dir, exist_ok=True)
        faiss.write_index(index, str(self.embeddings_dir / "faiss.index"))
        with open(self.embeddings_dir / "metadata.json", "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, indent=2)

        logger.info(f"✅ Codebase indexing complete. {len(snippets)} snippets embedded.")
        return {
            "snippets_indexed": len(snippets),
            "output_dir": str(self.embeddings_dir)
        }

    # ----------------------------------------------------------------
    # 2️⃣ Load FAISS + metadata
    # ----------------------------------------------------------------
    async def _load_index(self, directory_path: str):
        embeddings_dir = Path(directory_path) / ".mcp_index"
        index_file = embeddings_dir / "faiss.index"
        meta_file = embeddings_dir / "metadata.json"

        if not index_file.exists() or not meta_file.exists():
            raise FileNotFoundError(f"No index found. Run build_index() first.")

        self.index = faiss.read_index(str(index_file))
        with open(meta_file, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        self.index_loaded = True
        self.embeddings_dir = embeddings_dir
        logger.info("✅ Loaded FAISS index and metadata.")

    # ----------------------------------------------------------------
    # 3️⃣ Semantic Search
    # ----------------------------------------------------------------
    async def search(
        self,
        query: str,
        directory_path: str,
        top_k: int = 10,
        min_similarity: float = 0.2,
        file_extensions: Optional[List[str]] = None,
    ) -> str:

        if not self.index_loaded:
            await self._load_index(directory_path)

        query_emb = self.model.encode([query], convert_to_numpy=True).astype("float32")
        distances, indices = self.index.search(query_emb, top_k)
        distances, indices = distances[0], indices[0]

        results = []
        for idx, score in zip(indices, distances):
            if idx == -1:
                continue
            meta = self.metadata[idx]
            sim = 1 - (score/2)  # Convert L2 → approx cosine
            if sim < min_similarity:
                continue
            if file_extensions and not any(meta["path"].endswith(ext) for ext in file_extensions):
                continue
            results.append({
                "similarity": round(sim, 3),
                "path": meta["path"],
                "lines": f"{meta['start_line']}–{meta['end_line']}",
                "text": meta["text"].strip()
            })

        if not results:
            return f"⚠️ No semantically similar results found above {min_similarity}."

        formatted = "\n\n".join(
            f"📄 {r['path']} (lines {r['lines']}) — similarity {r['similarity']}\n"
            f"{r['text'][:400]}{'...' if len(r['text']) > 400 else ''}"
            for r in sorted(results, key=lambda r: r["similarity"], reverse=True)
        )

        return f"✅ Found {len(results)} matches for: '{query}'\n\n{formatted}"
