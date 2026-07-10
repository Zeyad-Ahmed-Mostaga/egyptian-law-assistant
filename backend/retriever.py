"""Retriever with Cohere re-ranking."""

from langchain_cohere import CohereRerank
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_chroma import Chroma

from backend.config import (
    COHERE_API_KEY,
    COHERE_RERANK_MODEL,
    TOP_K_RETRIEVE,
    TOP_N_RERANK,
)


def build_retriever(vectorstore: Chroma) -> ContextualCompressionRetriever:
    """
    Build a retriever with Cohere re-ranking.
    
    Pipeline:
    1. Base retriever fetches TOP_K_RETRIEVE candidates from Chroma
    2. Cohere re-ranker selects TOP_N_RERANK best matches
    
    Args:
        vectorstore: Chroma vector store instance
        
    Returns:
        ContextualCompressionRetriever with Cohere re-ranking
    """
    print(f"🔍 Setting up retriever with Cohere {COHERE_RERANK_MODEL}...")
    
    # Base retriever: fetch more candidates than we need
    base_retriever = vectorstore.as_retriever(
        search_kwargs={"k": TOP_K_RETRIEVE}
    )
    
    # Cohere re-ranker
    compressor = CohereRerank(
        cohere_api_key=COHERE_API_KEY,
        model=COHERE_RERANK_MODEL,
        top_n=TOP_N_RERANK,
    )
    
    # Compression retriever = Chroma retrieval + re-ranking in one step
    compression_retriever = ContextualCompressionRetriever(
        base_compressor=compressor,
        base_retriever=base_retriever,
    )
    
    print(f"✅ Retriever ready (fetch top-{TOP_K_RETRIEVE} → rerank to top-{TOP_N_RERANK})")
    
    return compression_retriever
