"""Test sanitize_rag_text function directly"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.rag_service import sanitize_rag_text

# Test cases
test_strings = [
    "I hear you—that heaviness is real.",
    "I hear you - that heaviness is real.",
    "Some text. I hear you—that heaviness is real. More text.",
    "Speak to your GP. I hear you—that heaviness is real. If you need help.",
]

print("Testing sanitize_rag_text():\n")
for i, test in enumerate(test_strings, 1):
    result = sanitize_rag_text(test)
    print(f"Test {i}:")
    print(f"  Input:  {repr(test)}")
    print(f"  Output: {repr(result)}")
    print(f"  Removed: {test != result}\n")
