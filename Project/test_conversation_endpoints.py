"""
Quick test script to verify conversation list endpoints work correctly.
Run this after starting the backend server.

Usage:
    python test_conversation_endpoints.py
"""

import requests
import json

BASE_URL = "http://localhost:8000/api"
TEST_USER_ID = "test_user_conv_list"

def test_create_new_session():
    """Test POST /api/chat/sessions/new"""
    print("\n=== Testing Create New Session ===")
    
    url = f"{BASE_URL}/chat/sessions/new"
    params = {
        "user_id": TEST_USER_ID,
        "language": "en"
    }
    
    response = requests.post(url, params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Created session: {data['id']}")
        print(f"   Title: {data['title']}")
        print(f"   Message count: {data['message_count']}")
        return data['id']
    else:
        print(f"❌ Failed: {response.text}")
        return None


def test_list_sessions(user_id):
    """Test GET /api/chat/sessions"""
    print("\n=== Testing List Sessions ===")
    
    url = f"{BASE_URL}/chat/sessions"
    params = {"user_id": user_id}
    
    response = requests.get(url, params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        sessions = response.json()
        print(f"✅ Found {len(sessions)} sessions")
        for session in sessions[:3]:  # Show first 3
            print(f"   - {session['id']}: {session['title']}")
        return sessions
    else:
        print(f"❌ Failed: {response.text}")
        return []


def test_get_session(session_id, user_id):
    """Test GET /api/chat/sessions/{session_id}"""
    print("\n=== Testing Get Session ===")
    
    url = f"{BASE_URL}/chat/sessions/{session_id}"
    params = {"user_id": user_id}
    
    response = requests.get(url, params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        session = response.json()
        print(f"✅ Retrieved session: {session['title']}")
        print(f"   Messages: {len(session['messages'])}")
        return True
    else:
        print(f"❌ Failed: {response.text}")
        return False


def test_delete_session(session_id, user_id):
    """Test DELETE /api/chat/sessions/{session_id}"""
    print("\n=== Testing Delete Session ===")
    
    url = f"{BASE_URL}/chat/sessions/{session_id}"
    params = {"user_id": user_id}
    
    response = requests.delete(url, params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Deleted: {data}")
        return True
    else:
        print(f"❌ Failed: {response.text}")
        return False


def main():
    print("🧪 Testing Conversation List Endpoints")
    print("=" * 60)
    
    # Test 1: Create new session
    session_id = test_create_new_session()
    if not session_id:
        print("\n❌ Cannot continue - failed to create session")
        return
    
    # Test 2: List sessions
    sessions = test_list_sessions(TEST_USER_ID)
    
    # Test 3: Get specific session
    if session_id:
        test_get_session(session_id, TEST_USER_ID)
    
    # Test 4: Delete session
    if session_id:
        test_delete_session(session_id, TEST_USER_ID)
    
    # Test 5: Verify deletion (should not appear in list)
    print("\n=== Verifying Deletion ===")
    sessions_after = test_list_sessions(TEST_USER_ID)
    
    if any(s['id'] == session_id for s in sessions_after):
        print(f"❌ Session {session_id} still appears in list after deletion!")
    else:
        print(f"✅ Session {session_id} successfully removed from list")
    
    print("\n" + "=" * 60)
    print("✅ All endpoint tests complete!")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to backend server")
        print("   Make sure the backend is running on http://localhost:8000")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
