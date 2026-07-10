"""RAG chain assembly using LangChain Expression Language (LCEL)."""

from typing import List
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_groq import ChatGroq
from langchain_classic.retrievers import ContextualCompressionRetriever

from backend.config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    TEMPERATURE,
    MAX_TOKENS,
    SYSTEM_PROMPT,
)
from backend.ingestion import normalize_arabic


def format_docs(docs: List[Document]) -> str:
    """
    Format retrieved documents into a single context string.
    
    Each document is formatted with its source metadata.
    """
    formatted = []
    for doc in docs:
        source = doc.metadata.get("source", "مصدر غير معروف")
        content = doc.page_content
        formatted.append(f"【المصدر: {source}】\n{content}")
    return "\n\n---\n\n".join(formatted)


def build_rag_chain(retriever: ContextualCompressionRetriever):
    """
    Build the complete RAG chain using LCEL.
    
    Pipeline:
    question → normalize → retriever → format_docs → prompt → llm → parser
    
    Args:
        retriever: ContextualCompressionRetriever instance
        
    Returns:
        Runnable LCEL chain
    """
    print(f"🤖 Initializing Groq LLM: {GROQ_MODEL}...")
    
    # Initialize LLM
    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS,
    )
    
    # Create prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}"),
    ])
    
    # Build LCEL chain
    rag_chain = (
        RunnablePassthrough.assign(
            context=(
                RunnableLambda(lambda x: normalize_arabic(x["question"]))
                | retriever
                | RunnableLambda(format_docs)
            )
        )
        | prompt
        | llm
        | StrOutputParser()
    )
    
    print("✅ RAG chain ready")
    
    return rag_chain


def build_retriever_only(retriever: ContextualCompressionRetriever):
    """
    Build a retriever-only chain for getting source documents.
    
    Args:
        retriever: ContextualCompressionRetriever instance
        
    Returns:
        Runnable chain that returns documents
    """
    return (
        RunnableLambda(lambda x: normalize_arabic(x))
        | retriever
    )
