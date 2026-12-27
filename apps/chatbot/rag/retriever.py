import json
from pathlib import Path
from typing import Any
import math
from .build_embeddings import get_embed

class KnowledgeRetriever:
    """
    RAG Retriever for DSAI Club documentation and knowledge base.
    Features lexical scoring with keyword expansion and clean hooks
    for vector embedding models.
    """

    def __init__(self, data_path: Path | str | None = None):
        if data_path is None:
            data_path = Path(__file__).parent / "knowledge_base.json"
        self.data_path = Path(data_path)
        self.documents: list[dict[str, Any]] = []
        self._load_documents()

    def _load_documents(self) -> None:
        if self.data_path.exists():
            with open(self.data_path, "r", encoding="utf-8") as f:
                self.documents = json.load(f)
        else:
            self.documents = []

    def _embed_query(self, text: str) -> list[float]:
        content=[]
        content.append(text)
        embed_query=get_embed(content)
        return embed_query[0]

    def cosine_similarity(self, embedding, embed_query):
        dotp = sum(a * b for a, b in zip(embedding, embed_query))
        lena = math.sqrt(sum(a * a for a in embed_query))
        lenb = math.sqrt(sum(b * b for b in embedding))
        if lena == 0 or lenb == 0:
            return 0.0
        return dotp / (lena * lenb)
    
        



    def query(self, query_text: str, top_k: int = 3) -> list[dict[str, Any]]:
        """
        Retrieves the most relevant knowledge base chunks for a given query.
        """
        if not self.documents:
            return []

        embed_query=self._embed_query(query_text)
        scored_docs=[]
        for doc in self.documents:
            doc_vec=doc.get("vector")
            if not doc_vec:
                continue
            score = self.cosine_similarity(embed_query,doc.get("vector"))
            scored_docs.append(
                {
                    "score":score,
                    "id":doc.get("id"),
                    "topic":doc.get("topic"),
                    "keywords":doc.get("keywords"),
                    "content":doc.get("content")
                }
            )
            
        # Sort by score descending
        scored_docs.sort(key=lambda x: x["score"], reverse=True)
        return scored_docs[:top_k]


# Singleton instance for quick access
retriever = KnowledgeRetriever()
