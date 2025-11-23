#!/usr/bin/env python3
"""Test RAG integration by bypassing MongoDB caching."""

import asyncio
import sys
import os

# Add backend to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

async def test_rag_without_mongo():
    """Test RAG system by mocking MongoDB functions."""
    
    try:
        # Mock the MongoDB functions to avoid database dependency
        import backend.app.services.rag_service as rag_service
        
        # Mock the MongoDB-dependent functions
        async def mock_fetch_cached_reply(*args, **kwargs):
            return None  # No cached reply
        
        async def mock_store_cached_reply(*args, **kwargs):
            pass  # Don't store cache
        
        # Replace functions with mocks
        rag_service._fetch_cached_reply = mock_fetch_cached_reply
        rag_service._store_cached_reply = mock_store_cached_reply
        
        from backend.app.services.rag_service import generate_empathetic_reply
        print("✅ RAG service imported with MongoDB bypass")
        
        # Test query
        test_query = "I feel very anxious about my pregnancy"
        print(f"🔍 Testing RAG query: '{test_query}'")
        
        try:
            # Call RAG service directly
            reply_text, sources, used_contents = await generate_empathetic_reply(
                user_text=test_query,
                language="en",
                intent="anxiety_pregnancy",
                sentiment="negative",
                risk_level="moderate",
                exclude_contents=[],
                top_k=2
            )
            
            print("📊 RAG Results:")
            print(f"  Reply length: {len(reply_text) if reply_text else 0} characters")
            print(f"  Sources count: {len(sources) if sources else 0}")
            print(f"  Used contents: {len(used_contents) if used_contents else 0} passages")
            print()
            
            if reply_text and reply_text.strip():
                print("✅ RAG generated response successfully")
                print(f"📝 Response preview: {reply_text[:200]}...")
                print()
                
                # Check if response seems knowledge-based
                knowledge_indicators = ["WHO", "UNICEF", "health", "pregnancy", "support", "maternal", "anxiety", "postpartum"]
                found_indicators = [i for i in knowledge_indicators if i.lower() in reply_text.lower()]
                if found_indicators:
                    print(f"✅ Response includes knowledge indicators: {found_indicators}")
                else:
                    print("⚠️ Response may be generic (no clear knowledge indicators)")
                    
                # Check sources
                if sources and len(sources) > 0:
                    print(f"✅ Sources provided: {len(sources)}")
                    for i, source in enumerate(sources):
                        print(f"   Source {i+1}: {source}")
                else:
                    print("⚠️ No sources provided")
                    
                print()
                print("🎯 RAG system appears to be working correctly!")
                    
            else:
                print("❌ RAG returned empty response")
                
        except Exception as e:
            print(f"❌ RAG service failed: {e}")
            import traceback
            traceback.print_exc()
            
    except ImportError as e:
        print(f"❌ RAG service import failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_rag_without_mongo())