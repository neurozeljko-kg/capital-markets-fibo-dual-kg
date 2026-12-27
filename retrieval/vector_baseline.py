from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent.parent
RAW_DOCS_DIR = ROOT / "ingestion" / "unstructured" / "raw_docs"
GOLDEN_ENTITIES_JSON = ROOT / "data" / "lakehouse" / "gold" / "golden_entities.json"


@dataclass(frozen=True)
class TextChunk:
    chunk_id: str
    source_uri: str
    text: str


def load_corpus_chunks(
    docs_dir: Path = RAW_DOCS_DIR,
    golden_json: Path = GOLDEN_ENTITIES_JSON,
) -> list[TextChunk]:
    """
    Build the flat text corpus available to a standard Vector-Only RAG baseline:
    raw credit agreement sections plus flat entity name/jurisdiction cards
    (no ownership edges, no SWRL risk classifications, no multi-hop aggregations).
    """
    chunks: list[TextChunk] = []

    for doc_path in sorted(docs_dir.glob("*.txt")):
        raw = doc_path.read_text(encoding="utf-8")
        m_uri = re.search(r"^Document URI:\s*(\S+)", raw, re.MULTILINE)
        doc_uri = m_uri.group(1) if m_uri else f"urn:cmkg:doc:{doc_path.name}"
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", raw) if p.strip()]
        for idx, para in enumerate(paragraphs, start=1):
            chunks.append(
                TextChunk(
                    chunk_id=f"{doc_path.name}#p{idx}",
                    source_uri=doc_uri,
                    text=para,
                )
            )

    if golden_json.exists():
        entities = json.loads(golden_json.read_text(encoding="utf-8"))
        for e in entities:
            card = (
                f"Entity {e['entity_id']}: {e['legal_name']} | "
                f"Jurisdiction: {e['jurisdiction_code']} | "
                f"Status: {e['entity_status_code']} | "
                f"LEI: {e['lei']}"
            )
            chunks.append(
                TextChunk(
                    chunk_id=f"flat_entity:{e['entity_id']}",
                    source_uri=f"urn:cmkg:flat:{e['entity_id']}",
                    text=card,
                )
            )

    return chunks


class VectorBaselineRetriever:
    """TF-IDF cosine-similarity retriever representing a non-graph Vector-Only RAG baseline."""

    def __init__(
        self,
        docs_dir: Path = RAW_DOCS_DIR,
        golden_json: Path = GOLDEN_ENTITIES_JSON,
    ) -> None:
        self.chunks = load_corpus_chunks(docs_dir=docs_dir, golden_json=golden_json)
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform([c.text for c in self.chunks])

    def retrieve(self, question: str, top_k: int = 3) -> dict[str, Any]:
        q_vec = self.vectorizer.transform([question])
        sims = cosine_similarity(q_vec, self.matrix).ravel()
        top_indices = sims.argsort()[::-1][:top_k]

        selected = [
            {
                "chunk_id": self.chunks[i].chunk_id,
                "source_uri": self.chunks[i].source_uri,
                "score": round(float(sims[i]), 4),
                "text": self.chunks[i].text,
            }
            for i in top_indices
            if sims[i] > 0
        ]
        citations = sorted({c["source_uri"] for c in selected if c["source_uri"].startswith("https://")})
        context_text = "\n\n".join(c["text"] for c in selected)
        return {
            "engine": "vector_only_tfidf",
            "top_k": top_k,
            "chunks": selected,
            "citations": citations,
            "context_text": context_text,
        }