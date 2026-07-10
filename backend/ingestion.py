"""PDF ingestion and text processing for Arabic legal documents."""

import re
import unicodedata
from typing import List
from pathlib import Path

import pdfplumber
import arabic_reshaper
from bidi.algorithm import get_display
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.config import CHUNK_SIZE, CHUNK_OVERLAP, PDF_DIR, LEGAL_FILES


def normalize_arabic(text: str) -> str:
    """
    Normalize Arabic text for consistent embedding and retrieval.
    
    Removes diacritics, unifies alef variants, strips kashida.
    Applied at both index time and query time.
    """
    # Remove diacritics (tashkeel)
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text)
    # Unify alef variants → bare alef
    text = re.sub(r"[إأآا]", "ا", text)
    # Unify teh marbuta and final yeh
    text = text.replace("ة", "ه").replace("ى", "ي")
    # Remove kashida (tatweel)
    text = text.replace("ـ", "")
    # Unicode normalization
    text = unicodedata.normalize("NFKC", text)
    return text.strip()


def load_pdf(pdf_path: str, source_name: str) -> str:
    """
    Extract and normalize text from an Arabic PDF.
    
    Uses pdfplumber for extraction, arabic_reshaper and bidi for RTL rendering,
    and normalize_arabic for text normalization.
    """
    pages = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                raw = page.extract_text() or ""
                reshaped = arabic_reshaper.reshape(raw)
                visual = get_display(reshaped)
                pages.append(normalize_arabic(visual))
    except Exception as exc:
        print(f"  ❌ Error reading '{source_name}': {exc}")
        return ""
    return "\n".join(pages)


def build_documents() -> List[Document]:
    """
    Load all PDFs, split into chunks, and return a flat list of
    LangChain Document objects with source metadata.
    
    Uses legal-structure-aware separators optimized for Arabic legal texts.
    """
    # Legal-structure-aware separators (Arabic hierarchy)
    optimal_separators = [
        r"\n(?=الباب)",
        r"\n(?=الفصل)",
        r"\n(?=الماده|ماده)",
        r"\n(?=[0-9]+-|\-[0-9]+)",
        r"\n\n",
        r"\n",
        r"\.",
        r"؟",
        r"،",
        " ",
        "",
    ]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=optimal_separators,
        is_separator_regex=True,
    )

    all_docs: List[Document] = []
    pdf_dir = Path(PDF_DIR)
    
    for filename, source_name in LEGAL_FILES:
        pdf_path = pdf_dir / filename
        print(f"📄 Loading: {source_name} …", end=" ")
        
        if not pdf_path.exists():
            print(f" ⚠️  File not found: {pdf_path}")
            continue
            
        text = load_pdf(str(pdf_path), source_name)
        if not text:
            print(" ⚠️  No text extracted")
            continue

        chunks = splitter.split_text(text)
        docs = [
            Document(
                page_content=chunk,
                metadata={"source": source_name, "chunk_index": i},
            )
            for i, chunk in enumerate(chunks)
        ]
        all_docs.extend(docs)
        print(f"✅ {len(docs)} chunks")

    print(f"\n📚 Total chunks: {len(all_docs)}")
    return all_docs
