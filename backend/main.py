"""FastAPI application for Egyptian Smart Legal Advisor."""

import json
import time
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse, FileResponse

from backend.models import (
    QuestionRequest,
    AnswerResponse,
    SystemStatus,
    LegalSource,
    SourceInfo,
)
from backend.config import (
    GROQ_MODEL,
    COHERE_EMBED_MODEL,
    COHERE_RERANK_MODEL,
    LEGAL_FILES,
)
from backend.vectorstore import get_or_build_vectorstore
from backend.retriever import build_retriever
from backend.rag_chain import build_rag_chain, build_retriever_only
from backend.ingestion import normalize_arabic


# Global state
class AppState:
    """Application state container."""
    vectorstore = None
    retriever = None
    rag_chain = None
    retriever_chain = None
    vectordb_status = "not_initialized"
    total_chunks = 0
    ready = False


state = AppState()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    
    All heavy initialization happens here once at startup.
    """
    print("\n" + "="*60)
    print("🏛️  Egyptian Smart Legal Advisor — Starting Up")
    print("="*60 + "\n")
    
    try:
        # Build or load vector store
        state.vectorstore, state.vectordb_status, state.total_chunks = get_or_build_vectorstore()
        
        # Build retriever with Cohere re-ranking
        state.retriever = build_retriever(state.vectorstore)
        
        # Build RAG chain
        state.rag_chain = build_rag_chain(state.retriever)
        
        # Build retriever-only chain for source extraction
        state.retriever_chain = build_retriever_only(state.retriever)
        
        # Mark as ready
        state.ready = True
        
        print("\n" + "="*60)
        print("✅ System Ready — All components initialized")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Startup failed: {e}")
        state.ready = False
        raise
    
    yield
    
    # Cleanup (if needed)
    print("\n👋 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="Egyptian Smart Legal Advisor API",
    description="RAG-based legal advisory system for Egyptian law",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for all origins (frontend can call API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/status", response_model=SystemStatus)
async def get_status():
    """Get system status and configuration."""
    return SystemStatus(
        ready=state.ready,
        vectordb_status=state.vectordb_status,
        embed_model=COHERE_EMBED_MODEL,
        rerank_model=COHERE_RERANK_MODEL,
        llm_model=GROQ_MODEL,
        total_chunks=state.total_chunks,
    )


@app.get("/api/sources", response_model=list[LegalSource])
async def get_sources():
    """Get list of loaded legal sources."""
    sources = []
    for filename, display_name in LEGAL_FILES:
        sources.append(
            LegalSource(
                name=display_name,
                filename=filename,
                loaded=True,  # All sources are loaded if system is ready
            )
        )
    return sources


@app.post("/api/ask")
async def ask_question(request: QuestionRequest):
    """
    Ask a legal question and stream the answer back.
    
    Returns a Server-Sent Events (SSE) stream with:
    - LLM tokens as they are generated
    - Source documents at the end
    - [DONE] signal when complete
    """
    if not state.ready:
        raise HTTPException(
            status_code=503,
            detail="النظام غير جاهز بعد. يرجى الانتظار حتى يكتمل التحميل."
        )
    
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="السؤال فارغ. يرجى إدخال سؤال قانوني."
        )
    
    async def event_stream() -> AsyncGenerator[str, None]:
        """Generate SSE stream with answer tokens and sources."""
        try:
            start_time = time.time()
            
            # Stream LLM tokens
            async for chunk in state.rag_chain.astream({"question": request.question}):
                if chunk:
                    # Escape newlines in JSON
                    chunk_escaped = chunk.replace("\n", "\\n")
                    yield f"data: {chunk_escaped}\n\n"
            
            # Get source documents
            normalized_question = normalize_arabic(request.question)
            docs = await state.retriever_chain.ainvoke(normalized_question)
            
            # Format sources
            sources = []
            for doc in docs:
                sources.append({
                    "source": doc.metadata.get("source", "مصدر غير معروف"),
                    "chunk_index": doc.metadata.get("chunk_index", 0),
                    "preview": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                })
            
            # Calculate processing time
            processing_time = (time.time() - start_time) * 1000
            
            # Send sources
            sources_json = json.dumps(sources, ensure_ascii=False)
            yield f"data: [SOURCES]:{sources_json}\n\n"
            
            # Send processing time
            yield f"data: [TIME]:{processing_time:.0f}\n\n"
            
            # Send done signal
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            error_msg = f"حدث خطأ أثناء معالجة السؤال: {str(e)}"
            error_json = json.dumps({"error": error_msg}, ensure_ascii=False)
            yield f"data: [ERROR]:{error_json}\n\n"
    
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


# Mount static files (frontend)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
