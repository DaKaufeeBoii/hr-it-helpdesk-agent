"""RAG ingestion and retrieval for HR/IT policy documents using Qdrant."""

from __future__ import annotations

import hashlib
import re
import uuid
from dataclasses import dataclass
from pathlib import Path

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from src.config import get_settings

EMBEDDING_DIM = 1536


@dataclass
class PolicyChunk:
    source: str
    section: str
    text: str


def chunk_markdown_policies(policies_dir: Path) -> list[PolicyChunk]:
    """Split markdown policy files into section-level chunks with source metadata."""
    chunks: list[PolicyChunk] = []
    if not policies_dir.exists():
        return chunks

    for md_file in sorted(policies_dir.glob("*.md")):
        content = md_file.read_text(encoding="utf-8")
        # Split on level-2 headings (## ...)
        parts = re.split(r"(?m)^##\s+", content)
        doc_title = parts[0].strip().lstrip("# ").strip() or md_file.stem

        if len(parts) == 1:
            chunks.append(
                PolicyChunk(
                    source=md_file.name,
                    section=doc_title,
                    text=content.strip(),
                )
            )
            continue

        for raw_section in parts[1:]:
            lines = raw_section.strip().splitlines()
            if not lines:
                continue
            section_title = lines[0].strip()
            body = "\n".join(lines[1:]).strip()
            if body:
                chunks.append(
                    PolicyChunk(
                        source=md_file.name,
                        section=section_title,
                        text=f"{doc_title} — {section_title}\n{body}",
                    )
                )
    return chunks


class PolicyVectorStore:
    """Manages Qdrant indexing and semantic search over HR/IT policy chunks."""

    def __init__(self, client: QdrantClient | None = None) -> None:
        self.settings = get_settings()
        self.collection = self.settings.qdrant_collection
        self.client = client or self._create_client()
        self._openai: OpenAI | None = None
        if self.settings.openai_api_key:
            self._openai = OpenAI(
                api_key=self.settings.openai_api_key,
                base_url=self.settings.openai_base_url,
            )

    def _create_client(self) -> QdrantClient:
        if self.settings.qdrant_url:
            try:
                client = QdrantClient(url=self.settings.qdrant_url, timeout=3.0)
                client.get_collections()
                return client
            except Exception:
                pass
        # Fallback to local disk storage when Qdrant server is not running
        local_path = Path("qdrant_storage")
        local_path.mkdir(exist_ok=True)
        return QdrantClient(path=str(local_path))

    def _embed(self, texts: list[str]) -> list[list[float]]:
        # Groq does not provide an embeddings endpoint; use local n-gram hashing for non-OpenAI hosts
        use_remote_embeddings = (
            self._openai is not None
            and (not self.settings.openai_base_url or "openai.com" in self.settings.openai_base_url)
        )
        if use_remote_embeddings and self._openai is not None:
            try:
                resp = self._openai.embeddings.create(
                    model=self.settings.openai_embedding_model,
                    input=texts,
                )
                return [item.embedding for item in resp.data]
            except Exception:
                pass
        return [self._fallback_embedding(t) for t in texts]

    @staticmethod
    def _fallback_embedding(text: str) -> list[float]:
        vec = [0.0] * EMBEDDING_DIM
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        features = list(tokens) + [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]
        for tok in tokens:
            if len(tok) >= 4:
                features.extend(tok[i : i + 3] for i in range(len(tok) - 2))
        for feat in features:
            digest = hashlib.sha256(feat.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:2], "big") % EMBEDDING_DIM
            vec[idx] += 1.0
        norm = sum(v * v for v in vec) ** 0.5 or 1.0
        return [v / norm for v in vec]

    def ensure_indexed(self, force: bool = False) -> int:
        """Index policy documents into Qdrant if collection is missing or empty."""
        exists = self.client.collection_exists(self.collection)
        if exists and not force:
            info = self.client.get_collection(self.collection)
            if (info.points_count or 0) > 0:
                return info.points_count or 0

        chunks = chunk_markdown_policies(self.settings.policies_dir)
        if not chunks:
            return 0

        if exists:
            self.client.delete_collection(self.collection)

        self.client.create_collection(
            collection_name=self.collection,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
        )

        vectors = self._embed([c.text for c in chunks])
        points = [
            PointStruct(
                id=str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{c.source}:{c.section}")),
                vector=vec,
                payload={"source": c.source, "section": c.section, "text": c.text},
            )
            for c, vec in zip(chunks, vectors)
        ]
        self.client.upsert(collection_name=self.collection, points=points)
        return len(points)

    def search(self, query: str, top_k: int = 4) -> list[dict]:
        """Search policy chunks and return text with source citations."""
        self.ensure_indexed()
        query_vec = self._embed([query])[0]
        results = self.client.query_points(
            collection_name=self.collection,
            query=query_vec,
            limit=top_k,
        )
        return [
            {
                "source": hit.payload.get("source", "unknown"),
                "section": hit.payload.get("section", "unknown"),
                "text": hit.payload.get("text", ""),
                "score": round(float(hit.score), 4),
            }
            for hit in results.points
            if hit.payload
        ]


if __name__ == "__main__":
    store = PolicyVectorStore()
    count = store.ensure_indexed(force=True)
    print(f"Indexed {count} policy chunks into Qdrant collection '{store.collection}'.")
