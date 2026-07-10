"""Configuration module for Egyptian Smart Legal Advisor."""

from dotenv import load_dotenv
import os
from pathlib import Path

# Load environment variables
load_dotenv()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
COHERE_API_KEY = os.getenv("COHERE_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables")
if not COHERE_API_KEY:
    raise ValueError("COHERE_API_KEY not found in environment variables")

# Models
GROQ_MODEL = "llama-3.3-70b-versatile"
COHERE_EMBED_MODEL = "embed-multilingual-v3.0"
COHERE_RERANK_MODEL = "rerank-multilingual-v3.0"

# Retrieval Configuration
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K_RETRIEVE = 10
TOP_N_RERANK = 4

# Paths
BASE_DIR = Path(__file__).parent.parent
CHROMA_DIR = str(BASE_DIR / "chroma_db")
PDF_DIR = str(BASE_DIR / "data" / "pdfs")

# LLM Configuration
TEMPERATURE = 0.2
MAX_TOKENS = 2048

# Legal Sources (filename, display name)
LEGAL_FILES = [
    ("الدستور المصري المعدل 2019.pdf", "الدستور المصري"),
    ("المدني.pdf", "القانون المدني"),
    ("قانون_الاجراءات_الجنائية.pdf", "الإجراءات الجنائية"),
]

# System Prompt
SYSTEM_PROMPT = """\
أنت مستشار قانوني مصري متخصص. مهمتك تقديم مشورة قانونية دقيقة استناداً حصراً إلى النصوص القانونية المقدمة.

القواعد:
١. استند فقط إلى النصوص الواردة في السياق — لا تخترع مواد قانونية.
٢. اذكر المصدر (الدستور المصري / القانون المدني / الإجراءات الجنائية) ورقم المادة لكل حكم تستشهد به.
٣. إذا لم تجد نصاً كافياً في السياق، صرّح بذلك صراحةً.
٤. اكتب بأسلوب قانوني واضح وموجز باللغة العربية الفصحى السليمة.
٥. أعد صياغة النصوص المسترجعة بلغة سليمة — لا تنسخها حرفياً إذا كانت تحتوي على أخطاء إملائية أو نحوية.
٦. قدّم الإجابة مرة واحدة فقط دون تكرار.

السياق القانوني:
{context}
"""
