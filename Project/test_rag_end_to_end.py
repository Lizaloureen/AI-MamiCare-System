#!/usr/bin/env python3
"""Test complete end-to-end RAG integration via API."""

import asyncio
import aiohttp
import json

async def test_chat_endpoint():
    """Test the /chat/v2 endpoint with RAG functionality."""
    
    base_url = "http://localhost:8000"
    
    # Test data - pregnancy anxiety query
    test_data = {
        "user_id": "test_user_123",
        "message": "I feel very anxious about my pregnancy and I'm worried about my baby's health",
        "language": "en"
    }
    
    print("🔗 Testing Complete RAG Integration")
    print(f"📡 API Endpoint: {base_url}/chat/v2")
    print(f"💬 Test Query: {test_data['message']}")
    print()
    
    try:
        async with aiohttp.ClientSession() as session:
            # Test /chat/v2 endpoint
            async with session.post(
                f"{base_url}/chat/v2",
                json=test_data,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                print(f"📊 Response Status: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    print("✅ API call successful!")
                    print()
                    
                    # Analyze the response
                    reply = data.get("reply", "")
                    metadata = data.get("metadata", {})
                    
                    print("📝 Response Analysis:")
                    print(f"  Reply length: {len(reply)} characters")
                    print(f"  Used RAG: {metadata.get('used_rag', False)}")
                    print(f"  Sources count: {len(metadata.get('sources', []))}")
                    print(f"  Language: {metadata.get('language', 'unknown')}")
                    print(f"  Intent: {metadata.get('intent', 'unknown')}")
                    print(f"  Risk level: {metadata.get('risk_level', 'unknown')}")
                    print()
                    
                    if reply:
                        print("📄 Response Preview:")
                        print(f"{reply[:300]}...")
                        print()
                        
                        # Check for knowledge indicators
                        knowledge_indicators = [
                            "WHO", "UNICEF", "health", "pregnancy", "support", 
                            "maternal", "anxiety", "postpartum", "medical", "care"
                        ]
                        found_indicators = [i for i in knowledge_indicators if i.lower() in reply.lower()]
                        
                        if found_indicators:
                            print(f"✅ Knowledge-based content detected: {found_indicators}")
                        else:
                            print("⚠️ Response may be generic")
                        
                        # Check if RAG was used
                        if metadata.get('used_rag', False):
                            print("✅ RAG system was engaged")
                        else:
                            print("⚠️ RAG system was bypassed")
                        
                        # Check sources
                        sources = metadata.get('sources', [])
                        if sources:
                            print(f"✅ Knowledge sources provided: {len(sources)}")
                            for i, source in enumerate(sources[:2]):  # Show first 2
                                print(f"   Source {i+1}: {source}")
                        else:
                            print("⚠️ No knowledge sources provided")
                        
                        print()
                        print("🎯 RAG Integration Test Complete!")
                        
                        if (metadata.get('used_rag', False) and 
                            len(found_indicators) > 0 and 
                            len(sources) > 0):
                            print("✅ RAG system is fully functional!")
                        else:
                            print("⚠️ RAG system may need investigation")
                    else:
                        print("❌ Empty response received")
                else:
                    error_text = await response.text()
                    print(f"❌ API call failed: {response.status}")
                    print(f"Error: {error_text}")
                    
    except aiohttp.ClientError as e:
        print(f"❌ Connection error: {e}")
        print("💡 Make sure the FastAPI backend is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

async def test_health_endpoint():
    """Quick health check of the API."""
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("http://localhost:8000/health") as response:
                if response.status == 200:
                    print("✅ Backend health check passed")
                    return True
                else:
                    print(f"⚠️ Backend health check failed: {response.status}")
                    return False
    except:
        print("❌ Backend not reachable")
        return False

if __name__ == "__main__":
    async def main():
        print("🏥 MamiCare RAG Integration Test")
        print("=" * 50)
        
        # Health check first
        if await test_health_endpoint():
            print()
            await test_chat_endpoint()
        else:
            print("❌ Cannot proceed - backend not available")
    
    asyncio.run(main())