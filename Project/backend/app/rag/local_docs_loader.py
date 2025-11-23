"""
Local docs loader for manually curated maternal health content.

Use this for sources that block web scraping (UNICEF, Tommy's, LLLI, etc.)
Supports PDF, HTML, TXT, and Markdown files.
"""

from pathlib import Path
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

LOCAL_DOCS_DIR = Path(__file__).resolve().parent / "local_docs"


def extract_text_from_pdf(filepath: Path) -> Optional[str]:
    """Extract text from PDF file."""
    try:
        import PyPDF2
        
        with filepath.open("rb") as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
        return text.strip()
    
    except ImportError:
        logger.warning("[local_docs] PyPDF2 not installed - cannot read PDF files")
        return None
    except Exception as e:
        logger.warning(f"[local_docs] Failed to extract PDF {filepath}: {e}")
        return None


def extract_text_from_html(filepath: Path) -> Optional[str]:
    """Extract text from HTML file."""
    try:
        from bs4 import BeautifulSoup
        
        html = filepath.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove unwanted elements
        for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
            tag.decompose()
        
        # Get clean text
        text = " ".join(soup.get_text(separator=" ").split())
        return text
    
    except Exception as e:
        logger.warning(f"[local_docs] Failed to extract HTML {filepath}: {e}")
        return None


def load_local_docs() -> List[Dict]:
    """
    Load all local documentation files from knowledge_base/local_docs/
    
    Supports:
    - .pdf - PDF documents (requires PyPDF2)
    - .html/.htm - HTML files
    - .txt - Plain text
    - .md - Markdown
    
    File naming convention: {id}___{title}.ext
    Example: unicef_pregnancy___UNICEF_Pregnancy_Guide.pdf
    
    Returns:
        List of dicts: {id, url, title, topic, text, source: "local_file"}
    """
    if not LOCAL_DOCS_DIR.exists():
        logger.info(f"[local_docs] Directory not found: {LOCAL_DOCS_DIR}")
        return []
    
    docs: List[Dict] = []
    supported_extensions = {".pdf", ".html", ".htm", ".txt", ".md"}
    
    for filepath in LOCAL_DOCS_DIR.iterdir():
        if not filepath.is_file() or filepath.suffix.lower() not in supported_extensions:
            continue
        
        # Parse filename: {id}___{title}.ext
        filename = filepath.stem  # Remove extension
        if "___" in filename:
            doc_id, title = filename.split("___", 1)
        else:
            doc_id = filename
            title = filename.replace("_", " ").title()
        
        # Extract text based on file type
        text = None
        if filepath.suffix.lower() == ".pdf":
            text = extract_text_from_pdf(filepath)
        elif filepath.suffix.lower() in {".html", ".htm"}:
            text = extract_text_from_html(filepath)
        elif filepath.suffix.lower() in {".txt", ".md"}:
            try:
                text = filepath.read_text(encoding="utf-8")
            except Exception as e:
                logger.warning(f"[local_docs] Failed to read {filepath}: {e}")
        
        if not text or len(text) < 100:
            logger.warning(f"[local_docs] Skipping {filepath.name} - too short or empty")
            continue
        
        docs.append({
            "id": doc_id,
            "url": f"local://{filepath.name}",
            "title": title.replace("_", " "),
            "topic": "maternal_health",  # Default topic
            "text": text,
            "source": "local_file",
        })
        
        logger.info(f"[local_docs] Loaded {doc_id} ({len(text)} chars) from {filepath.name}")
    
    logger.info(f"[local_docs] Total local docs loaded: {len(docs)}")
    return docs
