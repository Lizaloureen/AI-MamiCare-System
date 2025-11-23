#!/usr/bin/env python3
"""Test RAG functionality directly."""

import asyncio
import sys
import os

# Add backend to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

async def test_rag_direct():
    """Test RAG system directly without MongoDB dependency."""
    
    try:
        from backend.app.services.rag_service import generate_empathetic_reply
        print("✅ RAG service imports successfully")
        
        # Test query
        test_query = "I feel anxious about pregnancy"
        print(f"🔍 Testing RAG query: '{test_query}'")
        
        try:
            # Call RAG service directly (will skip cached results without MongoDB)
            reply_text, sources, used_contents = await generate_empathetic_reply(
                user_text=test_query,
                language="en",
                intent="anxiety_pregnancy",
                sentiment="sad",
                risk_level="LOW_RISK",
                exclude_contents=[],
                top_k=2
            )
            
            print("📊 RAG Results:")
            print(f"  Reply: {reply_text}")
            print(f"  Sources: {sources}")
            print(f"  Used Contents: {len(used_contents) if used_contents else 0} passages")
            
            if reply_text and reply_text.strip():
                print("✅ RAG generated response successfully")
                
                # Check if response seems knowledge-based
                knowledge_indicators = ["WHO", "UNICEF", "health", "pregnancy", "support", "maternal", "anxiety"]
                has_knowledge = any(indicator.lower() in reply_text.lower() for indicator in knowledge_indicators)
                if has_knowledge:
                    print("✅ Response appears to include knowledge-based content")
                    print(f"   Knowledge indicators found: {[i for i in knowledge_indicators if i.lower() in reply_text.lower()]}")
                else:
                    print("⚠️ Response may be generic (no clear knowledge indicators)")
                    
                # Check sources
                if sources and len(sources) > 0:
                    print("✅ Sources provided by RAG system")
                    for i, source in enumerate(sources):
                        print(f"   Source {i+1}: {source}")
                else:
                    print("⚠️ No sources provided")
                    
            else:
                print("❌ RAG returned empty response")
                
        except Exception as e:
            print(f"❌ RAG service failed: {e}")
            import traceback
            traceback.print_exc()
            
    except ImportError as e:
        print(f"❌ RAG service import failed: {e}")

async def test_knowledge_base_exists():
    """Check if knowledge base files exist."""
    
    print("\n🗂️ Checking Knowledge Base Files:")
    
    kb_paths = [
        "backend/app/data/documents/test.txt",
        "backend/app/data/vector_store/knowledge_base_en.index",
    ]
    
    for path in kb_paths:
        if os.path.exists(path):
            size = os.path.getsize(path)
            print(f"  ✅ {path} (size: {size} bytes)")
        else:
            print(f"  ❌ {path} (missing)")

if __name__ == "__main__":
    asyncio.run(test_knowledge_base_exists())
    asyncio.run(test_rag_direct())