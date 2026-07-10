"""Vector store management with persistent Chroma database."""

import time
import shutil
from pathlib import Path
from typing import Tuple, List
from langchain_chroma import Chroma
from langchain_cohere import CohereEmbeddings
from langchain_core.documents import Document

from backend.config import CHROMA_DIR, COHERE_API_KEY, COHERE_EMBED_MODEL
from backend.ingestion import build_documents


def get_embeddings(input_type: str = "search_document") -> CohereEmbeddings:
    """
    Initialize Cohere embedding model.
    
    Args:
        input_type: Either "search_document" (for indexing) or "search_query" (for querying)
    """
    return CohereEmbeddings(
        cohere_api_key=COHERE_API_KEY,
        model=COHERE_EMBED_MODEL,
        user_agent="egyptian-legal-advisor",
    )


def build_vectorstore_in_batches(documents: List[Document], batch_size: int = 100) -> Chroma:
    """
    Build vector store in batches to avoid rate limits.
    
    Cohere trial has limits:
    - 100 requests per minute
    - 100,000 tokens per minute
    
    Using larger batches (100) with shorter delays (30s) for faster processing.
    
    Args:
        documents: List of documents to embed
        batch_size: Number of documents per batch (default: 100)
    
    Returns:
        Chroma vectorstore
    """
    embeddings = get_embeddings(input_type="search_document")
    
    total_batches = (len(documents) + batch_size - 1) // batch_size
    
    print(f"📦 Processing {len(documents)} documents in batches of {batch_size}...")
    print(f"⏱️  Total batches: {total_batches}")
    print(f"⏱️  Estimated time: {total_batches * 0.5:.0f} minutes (with 30s delays)")
    print(f"⚠️  Please be patient - this only happens once!\n")
    
    # Create initial vectorstore with first batch
    first_batch = documents[:batch_size]
    print(f"🔢 Batch 1/{total_batches}: Embedding {len(first_batch)} chunks...")
    
    try:
        vectorstore = Chroma.from_documents(
            documents=first_batch,
            embedding=embeddings,
            persist_directory=CHROMA_DIR,
        )
        print(f"✅ Batch 1/{total_batches} completed successfully")
    except Exception as e:
        print(f"❌ Error in batch 1: {e}")
        raise
    
    # Process remaining batches
    for i in range(batch_size, len(documents), batch_size):
        batch_num = (i // batch_size) + 1
        batch = documents[i:i + batch_size]
        
        # Wait 30 seconds between batches (faster but still safe)
        print(f"\n⏳ Waiting 30 seconds to avoid rate limits...")
        for remaining in range(30, 0, -5):
            print(f"   {remaining} seconds remaining...", end="\r")
            time.sleep(5)
        print("   Ready!                    ")
        
        print(f"🔢 Batch {batch_num}/{total_batches}: Embedding {len(batch)} chunks...")
        
        try:
            # Add batch to existing vectorstore
            vectorstore.add_documents(batch)
            print(f"✅ Batch {batch_num}/{total_batches} completed successfully")
        except Exception as e:
            print(f"❌ Error in batch {batch_num}: {e}")
            print(f"⚠️  Progress saved up to batch {batch_num - 1}")
            raise
    
    print(f"\n💾 Vector store saved to: {CHROMA_DIR}")
    print(f"✅ All {len(documents)} chunks embedded successfully!")
    return vectorstore


def get_or_build_vectorstore() -> Tuple[Chroma, str, int]:
    """
    Get or build the vector store.
    
    If chroma_db/ exists and has data → load from disk directly.
    If not → build from documents, embed with Cohere, persist to disk.
    
    The embedding/ingestion pipeline runs ONLY ONCE.
    
    Returns:
        Tuple of (vectorstore, status_message, total_chunks)
        status_message is either "loaded_from_disk" or "newly_built"
    """
    chroma_path = Path(CHROMA_DIR)
    
    # Check if vector store already exists
    if chroma_path.exists() and any(chroma_path.iterdir()):
        print(f"🔍 Checking existing vector store: {CHROMA_DIR}")
        embeddings = get_embeddings(input_type="search_query")
        
        try:
            vectorstore = Chroma(
                persist_directory=CHROMA_DIR,
                embedding_function=embeddings,
            )
            
            # Get collection count
            collection = vectorstore._collection
            total_chunks = collection.count()
            
            # Check if database actually has data
            # We expect around 870 chunks from 3 PDF files
            MIN_EXPECTED_CHUNKS = 800  # Minimum threshold
            
            if total_chunks >= MIN_EXPECTED_CHUNKS:
                print(f"✅ Loaded {total_chunks} chunks from disk")
                return vectorstore, "loaded_from_disk", total_chunks
            else:
                print(f"⚠️  Database has only {total_chunks} chunks (expected ~870)")
                print(f"🗑️  Deleting incomplete database and rebuilding...")
                shutil.rmtree(CHROMA_DIR)
                # Fall through to rebuild
        except Exception as e:
            print(f"⚠️  Error loading database: {e}")
            print(f"�️  Deleting corrupted database and rebuilding...")
            shutil.rmtree(CHROMA_DIR, ignore_errors=True)
            # Fall through to rebuild
    
    # If we reach here, we need to build the database
    print(f"�🔨 Building vector store for the first time...")
    print(f"📂 Loading PDFs and creating chunks...")
    
    # Build documents from PDFs
    documents = build_documents()
    
    if not documents:
        raise ValueError("No documents were loaded. Check PDF files in data/pdfs/")
    
    print(f"\n⚠️  IMPORTANT: Building vector store with {len(documents)} chunks")
    print(f"⚠️  Using batches of 100 chunks with 30-second delays")
    print(f"⚠️  Estimated time: ~{((len(documents) // 100) + 1) * 0.5:.0f} minutes\n")
    
    # Build vector store in batches to avoid rate limits
    # Using batch_size=100 with 30s delays for faster processing
    vectorstore = build_vectorstore_in_batches(documents, batch_size=100)
    
    print(f"✅ Vector store ready with {len(documents)} chunks")
    
    return vectorstore, "newly_built", len(documents)
