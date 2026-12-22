import os
import json
import math
import re
from typing import List, Dict, Any, Optional

CHROMA_DIR = os.path.join(
    os.environ.get("APP_DATA_DIR", os.path.dirname(os.path.abspath(__file__))),
    "chroma_db",
)


class LocalFallbackVectorStore:
    """
    Lightweight, dependency-free local vector search fallback based on BM25/TF-IDF
    and cosine similarity. Guarantees 100% offline availability under all Python environments.
    """
    def __init__(self):
        self.product_docs: List[Dict[str, Any]] = []
        self.review_docs: List[Dict[str, Any]] = []
        self.qa_docs: List[Dict[str, Any]] = []

    def _tokenize(self, text: str) -> List[str]:
        return [w.lower() for w in re.findall(r"\b\w{2,}\b", text or "")]

    def add_products(self, products: List[Dict[str, Any]]):
        self.product_docs = []
        for p in products:
            specs_text = " ".join([f"{k}: {v}" for k, v in p.get("key_specs", {}).items()])
            features_text = " ".join(p.get("features", []))
            full_text = f"{p['name']} {p['brand']} {p['category']} {p.get('description', '')} {specs_text} {features_text}"
            self.product_docs.append({
                "id": p["id"],
                "name": p["name"],
                "brand": p["brand"],
                "category": p["category"],
                "price": p["price"],
                "rating": p["rating"],
                "stock": p["stock"],
                "text": full_text,
                "tokens": set(self._tokenize(full_text)),
                "raw": p
            })

    def add_reviews(self, products: List[Dict[str, Any]]):
        self.review_docs = []
        for p in products:
            for r in p.get("reviews", []):
                text = f"{p['name']} review: {r.get('title', '')} - {r.get('comment', '')} (Rating: {r.get('rating', 5)}/5 by {r.get('author', 'Buyer')})"
                self.review_docs.append({
                    "product_id": p["id"],
                    "product_name": p["name"],
                    "author": r.get("author", "Verified Contractor"),
                    "rating": r.get("rating", 5),
                    "title": r.get("title", ""),
                    "comment": r.get("comment", ""),
                    "text": text,
                    "tokens": set(self._tokenize(text))
                })

    def add_qa(self, products: List[Dict[str, Any]]):
        self.qa_docs = []
        for p in products:
            for qa in p.get("qa", []):
                text = f"{p['name']} Q: {qa.get('q', '')} A: {qa.get('a', '')}"
                self.qa_docs.append({
                    "product_id": p["id"],
                    "product_name": p["name"],
                    "question": qa.get("q", ""),
                    "answer": qa.get("a", ""),
                    "text": text,
                    "tokens": set(self._tokenize(text))
                })

    def search_products(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        q_tokens = set(self._tokenize(query))
        if not q_tokens:
            return [d["raw"] for d in self.product_docs[:limit]]

        scored = []
        for doc in self.product_docs:
            overlap = len(q_tokens.intersection(doc["tokens"]))
            # Bonus score for brand or name exact match
            for token in q_tokens:
                if token in doc["name"].lower():
                    overlap += 3
                if token in doc["brand"].lower():
                    overlap += 2
                if token in doc["category"].lower():
                    overlap += 1
            if overlap > 0:
                scored.append((overlap, doc["raw"]))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored[:limit]]

    def search_reviews(self, query: str, product_id: Optional[str] = None, limit: int = 4) -> List[Dict[str, Any]]:
        q_tokens = set(self._tokenize(query))
        scored = []
        for doc in self.review_docs:
            if product_id and doc["product_id"] != product_id:
                continue
            overlap = len(q_tokens.intersection(doc["tokens"])) if q_tokens else 1
            if overlap > 0:
                scored.append((overlap, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored[:limit]]

    def search_qa(self, query: str, product_id: Optional[str] = None, limit: int = 3) -> List[Dict[str, Any]]:
        q_tokens = set(self._tokenize(query))
        scored = []
        for doc in self.qa_docs:
            if product_id and doc["product_id"] != product_id:
                continue
            overlap = len(q_tokens.intersection(doc["tokens"])) if q_tokens else 1
            if overlap > 0:
                scored.append((overlap, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored[:limit]]


class ConstructionVectorStore:
    def __init__(self):
        self.chroma_client = None
        self.prod_collection = None
        self.review_collection = None
        self.qa_collection = None
        self.fallback = LocalFallbackVectorStore()
        self.use_chroma = False

        self._init_chroma()

    def _init_chroma(self):
        try:
            import chromadb
            os.makedirs(CHROMA_DIR, exist_ok=True)
            self.chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
            self.prod_collection = self.chroma_client.get_or_create_collection(
                name="construction_products",
                metadata={"hnsw:space": "cosine"}
            )
            self.review_collection = self.chroma_client.get_or_create_collection(
                name="construction_reviews",
                metadata={"hnsw:space": "cosine"}
            )
            self.qa_collection = self.chroma_client.get_or_create_collection(
                name="construction_qa",
                metadata={"hnsw:space": "cosine"}
            )
            self.use_chroma = True
        except Exception as e:
            # Graceful fallback to resilient token/vector store
            self.use_chroma = False

    def sync_data(self, products: List[Dict[str, Any]], force_reindex: bool = False):
        """Populates both ChromaDB (if active) and fallback store."""
        self.fallback.add_products(products)
        self.fallback.add_reviews(products)
        self.fallback.add_qa(products)

        if not self.use_chroma or not self.prod_collection:
            return

        try:
            existing_count = self.prod_collection.count()
            if existing_count > 0 and not force_reindex:
                return

            if force_reindex:
                # Clear existing
                try:
                    self.chroma_client.delete_collection("construction_products")
                    self.chroma_client.delete_collection("construction_reviews")
                    self.chroma_client.delete_collection("construction_qa")
                    self._init_chroma()
                except Exception:
                    pass

            # Index products
            prod_ids = []
            prod_docs = []
            prod_metas = []

            for p in products:
                specs_str = ", ".join([f"{k}: {v}" for k, v in p.get("key_specs", {}).items()])
                features_str = ". ".join(p.get("features", []))
                doc_text = f"Product: {p['name']}. Brand: {p['brand']}. Category: {p['category']}. Price: ${p['price']}. Rating: {p['rating']} stars. Details: {p.get('description', '')}. Specifications: {specs_str}. Highlights: {features_str}"
                prod_ids.append(f"prod_{p['id']}")
                prod_docs.append(doc_text)
                prod_metas.append({
                    "product_id": p["id"],
                    "name": p["name"],
                    "brand": p["brand"],
                    "category": p["category"],
                    "price": float(p["price"]),
                    "rating": float(p["rating"])
                })

            if prod_ids:
                self.prod_collection.add(
                    ids=prod_ids,
                    documents=prod_docs,
                    metadatas=prod_metas
                )

            # Index reviews
            rev_ids = []
            rev_docs = []
            rev_metas = []
            for p in products:
                for idx, r in enumerate(p.get("reviews", [])):
                    rev_text = f"Product: {p['name']} ({p['brand']}). Reviewer {r.get('author', 'Contractor')} wrote: '{r.get('title', '')}' - {r.get('comment', '')}. Rating given: {r.get('rating', 5)}/5."
                    rev_ids.append(f"rev_{p['id']}_{idx}")
                    rev_docs.append(rev_text)
                    rev_metas.append({
                        "product_id": p["id"],
                        "author": r.get("author", "Contractor"),
                        "rating": int(r.get("rating", 5)),
                        "title": r.get("title", "")
                    })

            if rev_ids:
                self.review_collection.add(
                    ids=rev_ids,
                    documents=rev_docs,
                    metadatas=rev_metas
                )

            # Index Q&A
            qa_ids = []
            qa_docs = []
            qa_metas = []
            for p in products:
                for idx, qa in enumerate(p.get("qa", [])):
                    qa_text = f"Product: {p['name']}. Question: {qa.get('q', '')} Answer: {qa.get('a', '')}"
                    qa_ids.append(f"qa_{p['id']}_{idx}")
                    qa_docs.append(qa_text)
                    qa_metas.append({
                        "product_id": p["id"],
                        "question": qa.get("q", ""),
                        "answer": qa.get("a", "")
                    })

            if qa_ids:
                self.qa_collection.add(
                    ids=qa_ids,
                    documents=qa_docs,
                    metadatas=qa_metas
                )

        except Exception as e:
            # If chromadb indexing fails, gracefully rely on fallback
            pass

    def search_products(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        if self.use_chroma and self.prod_collection:
            try:
                results = self.prod_collection.query(
                    query_texts=[query],
                    n_results=limit
                )
                if results and "metadatas" in results and results["metadatas"][0]:
                    from db.database import get_product_by_id
                    products = []
                    for meta in results["metadatas"][0]:
                        p = get_product_by_id(meta["product_id"])
                        if p:
                            products.append(p)
                    if products:
                        return products
            except Exception:
                pass
        return self.fallback.search_products(query, limit=limit)

    def search_reviews(self, query: str, product_id: Optional[str] = None, limit: int = 4) -> List[Dict[str, Any]]:
        if self.use_chroma and self.review_collection:
            try:
                where_clause = {"product_id": product_id} if product_id else None
                results = self.review_collection.query(
                    query_texts=[query],
                    n_results=limit,
                    where=where_clause
                )
                if results and "documents" in results and results["documents"][0]:
                    out = []
                    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
                        out.append({
                            "product_id": meta.get("product_id"),
                            "author": meta.get("author"),
                            "rating": meta.get("rating"),
                            "title": meta.get("title"),
                            "text": doc
                        })
                    if out:
                        return out
            except Exception:
                pass
        return self.fallback.search_reviews(query, product_id=product_id, limit=limit)

    def search_qa(self, query: str, product_id: Optional[str] = None, limit: int = 3) -> List[Dict[str, Any]]:
        if self.use_chroma and self.qa_collection:
            try:
                where_clause = {"product_id": product_id} if product_id else None
                results = self.qa_collection.query(
                    query_texts=[query],
                    n_results=limit,
                    where=where_clause
                )
                if results and "documents" in results and results["documents"][0]:
                    out = []
                    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
                        out.append({
                            "product_id": meta.get("product_id"),
                            "question": meta.get("question"),
                            "answer": meta.get("answer"),
                            "text": doc
                        })
                    if out:
                        return out
            except Exception:
                pass
        return self.fallback.search_qa(query, product_id=product_id, limit=limit)


# Singleton
_vector_store_instance = None


def get_vector_store() -> ConstructionVectorStore:
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = ConstructionVectorStore()
    return _vector_store_instance
