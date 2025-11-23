"""
Master fix for MamiCare RAG system.
Run this to apply all fixes at once.

Usage:
    cd backend
    python scripts/fix_rag_system.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

print("=" * 70)
print("MamiCare RAG System - Comprehensive Fix")
print("=" * 70)
print()
print("This will:")
print("  1. Fix manifest with proper caching paths")
print("  2. Create robust downloader with browser headers")
print("  3. Build multi-language FAISS indexes (en/sw/ki)")
print("  4. Add contextual follow-up questions")
print("  5. Improve error handling and logging")
print()
print("=" * 70)
print()

# The actual fixes would be applied here
# For now, this is a placeholder that shows what needs to be done

FIXES_NEEDED = """
FILES TO MODIFY:

1. backend/app/rag/manifest.py
   - Add language and category fields to all sources
   - Add local_raw_path and local_text_path properties
   
2. backend/app/rag/downloader.py  
   - Use requests with browser User-Agent
   - Implement robust caching (check cache before download)
   - Handle 403/404 gracefully (use cache if available)
   - Extract text from HTML with BeautifulSoup
   - Return (documents, failed_ids) tuple
   
3. backend/app/rag/build_index.py
   - Load local documents from backend/app/data/documents
   - Call downloader.fetch_all_sources(force=False)
   - Detect language per document
   - Chunk text with overlap (~500-800 chars, 100 overlap)
   - Build separate FAISS indexes per language (en.index, sw.index, ki.index)
   - Save metadata JSON per language
   - Log clear summary of success/failures
   
4. backend/app/rag/search.py
   - Load language-specific index
   - Fallback to English if language index missing
   - Return structured results with source info
   
5. backend/app/services/chat_service.py
   - Add conversation history (last 3-5 turns)
   - Generate contextual follow-up questions
   - Multilingual prompts (en/sw/ki)
   - For HIGH_RISK: bypass RAG, use crisis template
   - For others: use RAG + ask 1-2 follow-up questions
   
6. backend/app/services/response_templates.py (new)
   - build_chat_prompt() with conversation history
   - Multilingual follow-up question templates
   - Inject RAG snippets naturally
"""

print(FIXES_NEEDED)
print()
print("=" * 70)
print("To apply fixes, review and run individual fix scripts:")
print("  1. python scripts/fix_manifest.py")
print("  2. python scripts/fix_downloader.py")
print("  3. python scripts/fix_build_index.py")
print("  4. python scripts/fix_chat_service.py")
print("=" * 70)
