"""
<<<<<<< HEAD
rag/embedder.py
Embedding models using SentenceTransformers wrapper.
"""
from sentence_transformers import SentenceTransformer
from typing import List

class EmbeddingModel:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        # Lazy loading to avoid long startup times untriggered
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            # Runs locally on CPU/GPU depending on environment
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of strings to float arrays."""
        if not texts:
            return []
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def embed_text(self, text: str) -> List[float]:
        """Embed a single string."""
        return self.embed_texts([text])[0]

# Singleton instance
embedder = EmbeddingModel()
=======
Embedder for RAG System.

This module provides functionalities to chunk text into manageable pieces
and embed them using the HuggingFace 'all-MiniLM-L6-v2' model entirely locally.
"""

from sentence_transformers import SentenceTransformer
from langchain_text_splitters import TokenTextSplitter
import logging

logger = logging.getLogger(__name__)

# Initialize the model globally to avoid reloading
try:
    _embedder_model = SentenceTransformer("all-MiniLM-L6-v2")
except Exception as e:
    logger.error(f"Failed to load sentence-transformers model: {e}")
    _embedder_model = None

# Using TokenTextSplitter for 200-token chunks with 20-token overlap
_text_splitter = TokenTextSplitter(chunk_size=200, chunk_overlap=20)

def chunk_text(text: str) -> list[str]:
    """
    Chunks text into 200-token chunks with a 20-token overlap.

    Args:
        text: The text to chunk.

    Returns:
        A list of string chunks.
    """
    if not text:
        return []
    try:
        return _text_splitter.split_text(text)
    except Exception as e:
        logger.error(f"Error splitting text: {e}")
        return [text]

def embed_text(text: str) -> list[float]:
    """
    Embeds a single string into a vector using all-MiniLM-L6-v2.

    Args:
        text: The string to embed.

    Returns:
        A list of floats representing the embedding.
    """
    if not _embedder_model:
        raise RuntimeError("Embedder model is not initialized.")
    if not text:
        return []
    
    # encode() returns a numpy array, we convert to list of floats
    embedding = _embedder_model.encode(text)
    return embedding.tolist()

def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Embeds multiple strings into vectors.

    Args:
        texts: A list of strings.

    Returns:
        A list of embeddings (list of lists of floats).
    """
    if not _embedder_model:
        raise RuntimeError("Embedder model is not initialized.")
    if not texts:
        return []
    
    embeddings = _embedder_model.encode(texts)
    return [emb.tolist() for emb in embeddings]
>>>>>>> 0fb448ea (Research Agent)
