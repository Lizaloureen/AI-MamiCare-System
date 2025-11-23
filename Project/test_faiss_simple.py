#!/usr/bin/env python3
"""Simple test to check if FAISS knowledge base works."""

import sys
import os

# Add backend to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_faiss_search():
    """Test FAISS vector search directly."""
    
    try:
        from backend.app.rag.index_store import search
        print("✅ FAISS search imported successfully")
        
        # Test query
        test_query = "pregnancy anxiety support"
        print(f"🔍 Testing FAISS search: '{test_query}'")
        
        try:
            # Search the knowledge base
            results = search(test_query, language="en", top_k=2)
            
            print("📊 FAISS Results:")
            print(f"  Found: {len(results)} passages")
            
            for i, result in enumerate(results[:2]):  # Show first 2 results
                print(f"  Result {i+1}: {result[:100]}..." if len(result) > 100 else f"  Result {i+1}: {result}")
            
            if results and len(results) > 0:
                print("✅ FAISS knowledge base search working")
            else:
                print("❌ FAISS returned no results")
                
        except Exception as e:
            print(f"❌ FAISS search failed: {e}")
            import traceback
            traceback.print_exc()
            
    except ImportError as e:
        print(f"❌ FAISS import failed: {e}")

def check_knowledge_base_files():
    """Check if knowledge base files exist."""
    
    print("🗂️ Checking Knowledge Base Files:")
    
    kb_paths = [
        "backend/app/data/vector_store/knowledge_base_en.index",
        "backend/app/data/vector_store/knowledge_base_en.pkl",
    ]
    
    for path in kb_paths:
        if os.path.exists(path):
            size = os.path.getsize(path)
            print(f"  ✅ {path} (size: {size} bytes)")
        else:
            print(f"  ❌ {path} (missing)")

if __name__ == "__main__":
    check_knowledge_base_files()
    print()
    test_faiss_search()