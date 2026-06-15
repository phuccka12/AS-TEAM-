import os
import json
import logging
from typing import List, Dict, Any
import google.generativeai as genai

from backend import config
from backend.agents.base import cosine_similarity

logger = logging.getLogger("Agents.Research")

# Configure Google GenAI SDK (for embedding model support)
if config.GEMINI_API_KEY:
    genai.configure(api_key=config.GEMINI_API_KEY)

class ResearchAgent:
    def __init__(self):
        self.use_real_llm = bool(config.GEMINI_API_KEY)
        self.reviews_database = self._load_local_reviews()

    def _load_local_reviews(self) -> List[Dict[str, Any]]:
        """Loads local_kb.json dataset containing competitor reviews."""
        try:
            # local_kb.json is in /backend, parent of /backend/agents
            kb_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "local_kb.json")
            if os.path.exists(kb_path):
                with open(kb_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                # Flatten into list of dicts with category/industry labels
                flat_list = []
                for industry, reviews in data.items():
                    for rev in reviews:
                        rev["industry"] = industry
                        flat_list.append(rev)
                return flat_list
            else:
                logger.warning(f"local_kb.json not found at {kb_path}")
        except Exception as e:
            logger.error(f"Error loading competitor reviews database: {e}")
        return []

    def retrieve_relevant_reviews(self, product_pitch: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Calculates cosine similarity of Gemini Embeddings to pull matching reviews.
        Falls back to keyword overlap (Jaccard similarity) if no API key is available.
        """
        if not self.reviews_database:
            return []

        if self.use_real_llm:
            try:
                # 1. Generate embedding for the product pitch
                pitch_emb_res = genai.embed_content(
                    model="models/text-embedding-004",
                    content=product_pitch
                )
                pitch_vector = pitch_emb_res["embedding"]

                # 2. Generate embeddings for each competitor review text
                review_texts = [f"{r['competitor']} {r['category']}: {r['content']}" for r in self.reviews_database]
                reviews_emb_res = genai.embed_content(
                    model="models/text-embedding-004",
                    content=review_texts
                )
                
                # 3. Calculate similarities
                scored_reviews = []
                for idx, rev in enumerate(self.reviews_database):
                    rev_vector = reviews_emb_res["embedding"][idx]
                    score = cosine_similarity(pitch_vector, rev_vector)
                    scored_reviews.append((score, rev))
                
                # Sort by score descending
                scored_reviews.sort(key=lambda x: x[0], reverse=True)
                return [item[1] for item in scored_reviews[:top_k]]
            except Exception as e:
                logger.error(f"Embedding search failed, using fallback Jaccard search: {e}")

        # Jaccard / Token Overlap Fallback
        pitch_tokens = set(product_pitch.lower().split())
        scored_reviews = []
        for rev in self.reviews_database:
            content_tokens = set(rev["content"].lower().split())
            intersection = pitch_tokens.intersection(content_tokens)
            union = pitch_tokens.union(content_tokens)
            score = len(intersection) / len(union) if union else 0.0
            scored_reviews.append((score, rev))
            
        scored_reviews.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_reviews[:top_k]]
