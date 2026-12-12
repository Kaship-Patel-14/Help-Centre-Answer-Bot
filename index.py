"""Persistent vector search with explicit embedding inputs."""
from hashlib import sha256
import json
import os

import chromadb
import numpy as np
from chromadb.config import Settings

from kb import ROOT

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DISPUTED = {"A01", "A02", "A08", "A09", "A28", "A29", "A04", "A13"}

class Index:
    def __init__(self, articles, backend, directory=None):
        self.articles = articles
        self.backend = backend
        directory = directory or ROOT / "runtime" / "chroma"
        if backend == "onnx":
            from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
            self.model = ONNXMiniLM_L6_V2(preferred_providers=["CPUExecutionProvider"])
            model_ref = MODEL
        elif backend == "sentence-transformers":
            from sentence_transformers import SentenceTransformer
            model_ref = os.getenv("MINILM_PATH") or MODEL
            self.model = SentenceTransformer(model_ref, device="cpu")
        else:
            raise ValueError(f"Unknown embedding backend: {backend}")
        # Versioned namespaces keep different encoders and source snapshots separate.
        identity = [backend, model_ref, "whole-article-v1", [(k, a.hash) for k, a in sorted(articles.items())]]
        suffix = sha256(json.dumps(identity).encode()).hexdigest()[:20]
        self.client = chromadb.PersistentClient(path=str(directory), settings=Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(
            name=f"hearth-{suffix}", embedding_function=None,
            configuration={"hnsw": {"space": "cosine"}},
        )
        present = set(self.collection.get(include=[])["ids"])
        pending = [a for a in articles.values() if a.id not in present]
        self.embedded = len(pending)
        if pending:
            vectors = self.encode([a.text for a in pending])
            self.collection.upsert(
                ids=[a.id for a in pending], embeddings=vectors.tolist(),
                documents=[a.text for a in pending],
                metadatas=[{"article_id": a.id, "title": a.title, "updated": a.updated,
                            "source": f"articles/{a.id}.md", "hash": a.hash,
                            "conflict_review": a.id in DISPUTED} for a in pending],
            )
        if self.collection.count() != len(articles):
            raise RuntimeError("Persistent collection count does not match the corpus")

    def encode(self, texts):
        if self.backend == "onnx":
            vectors = self.model(texts)
        else:
            vectors = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        vectors = np.asarray(vectors, dtype=np.float32)
        if vectors.shape != (len(texts), 384) or not np.isfinite(vectors).all():
            raise ValueError("Expected a finite 384-dimensional MiniLM vector per item")
        return vectors

    def search(self, questions, k=8, where=None):
        extra = {"where": where} if where else {}
        result = self.collection.query(query_embeddings=self.encode(questions).tolist(),
                                       n_results=min(k, len(self.articles)), include=["distances"], **extra)
        return [[(aid, round(1.0 - float(distance), 5)) for aid, distance in zip(ids, distances)]
                for ids, distances in zip(result["ids"], result["distances"])]

    def fetch(self, ids):
        if not ids:
            return {}
        result = self.collection.get(ids=list(ids), include=["documents", "metadatas"])
        found = {}
        for aid, doc, meta in zip(result["ids"], result["documents"], result["metadatas"]):
            a = self.articles[aid]
            if doc != a.text or meta["hash"] != a.hash:
                raise RuntimeError(f"Stale evidence for {aid}")
            found[aid] = a
        if set(found) != set(ids):
            raise RuntimeError("Missing evidence in Chroma")
        return found
