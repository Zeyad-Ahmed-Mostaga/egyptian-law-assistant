"""Pydantic models for request/response schemas."""

from pydantic import BaseModel, Field
from typing import List, Optional


class QuestionRequest(BaseModel):
    """Request model for asking a legal question."""
    question: str = Field(..., min_length=1, description="Legal question in Arabic")


class SourceInfo(BaseModel):
    """Information about a retrieved source document."""
    source: str = Field(..., description="Source document name")
    chunk_index: int = Field(..., description="Chunk index in the source")
    preview: str = Field(..., description="Preview of the chunk content")


class AnswerResponse(BaseModel):
    """Response model for a legal question answer."""
    answer: str = Field(..., description="Legal answer in Arabic")
    sources: List[SourceInfo] = Field(..., description="Retrieved source documents")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")


class SystemStatus(BaseModel):
    """System status information."""
    ready: bool = Field(..., description="Whether the system is ready")
    vectordb_status: str = Field(..., description="Vector database status")
    embed_model: str = Field(..., description="Embedding model name")
    rerank_model: str = Field(..., description="Re-ranking model name")
    llm_model: str = Field(..., description="LLM model name")
    total_chunks: int = Field(..., description="Total number of chunks in vector DB")


class LegalSource(BaseModel):
    """Information about a legal source document."""
    name: str = Field(..., description="Display name of the legal source")
    filename: str = Field(..., description="PDF filename")
    loaded: bool = Field(..., description="Whether the source was successfully loaded")
