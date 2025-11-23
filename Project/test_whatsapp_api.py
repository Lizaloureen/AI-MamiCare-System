#!/usr/bin/env python3
"""
WhatsApp API Testing Script
Test the actual webhook endpoints by simulating WhatsApp messages.
Run this AFTER starting the backend server.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"
WEBHOOK_URL = f"{BASE_URL}/webhook/whatsapp"

def test_webhook_verification():
    """Test GET endpoint for webhook verification"""
    print("🔐 Testing Webhook Verification...")
    
    params = {
        'hub.mode': 'subscribe',
        'hub.challenge': 'test_challenge_123',
        'hub.verify_token': 'test_verify_token'
    }
    
    try:
        response = requests.get(WEBHOOK_URL, params=params, timeout=10)
        if response.status_code == 200 and response.text == 'test_challenge_123':
            print("   ✅ Webhook verification: PASSED")
            return True
        else:
            print(f"   ❌ Webhook verification failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Webhook verification error: {e}")
        return False

def create_whatsapp_message(message_text, phone_number="1234567890"):
    """Create a WhatsApp webhook message payload"""
    return {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "test_entry_id",
            "changes": [{
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {
                        "display_phone_number": phone_number,
                        "phone_number_id": "test_phone_id"
                    },
                    "messages": [{
                        "id": f"msg_{int(time.time() * 1000)}",
                        "from": phone_number,
                        "timestamp": str(int(time.time())),
                        "text": {
                            "body": message_text
                        },
                        "type": "text"
                    }]
                },
                "field": "messages"
            }]
        }]
    }

def send_test_message(message_text, test_name):
    """Send a test message to the webhook and check response"""
    print(f"📱 Testing {test_name}: \"{message_text}\"")
    
    payload = create_whatsapp_message(message_text)
    
    try:
        response = requests.post(
            WEBHOOK_URL, 
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=15
        )
        
        if response.status_code == 200:
            print(f"   ✅ {test_name}: Message processed successfully")
            try:
                result = response.json()
                if 'response' in result:
                    print(f"   💬 Response preview: {result['response'][:80]}...")
                if 'is_crisis' in result:
                    print(f"   🚨 Crisis detected: {result['is_crisis']}")
                if 'is_in_scope' in result:
                    print(f"   🔍 In scope: {result['is_in_scope']}")
                return True
            except:
                print(f"   ✅ {test_name}: Response received (no JSON details)")
                return True
        else:
            print(f"   ❌ {test_name}: Failed with status {response.status_code}")
            print(f"      Error: {response.text[:100]}...")
            return False
            
    except Exception as e:
        print(f"   ❌ {test_name}: Request failed - {e}")
        return False

def main():
    print("🧪 WhatsApp API Endpoint Testing")
    print("=" * 50)
    print("Make sure the backend server is running first:")
    print("cd backend && python -m uvicorn app.main:app --reload")
    print("=" * 50)
    
    # Test webhook verification first
    verification_passed = test_webhook_verification()
    
    if not verification_passed:
        print("\n⚠️  Webhook verification failed. Server may not be running.")
        print("Start the server and try again.")
        return
    
    print("\n📱 Testing Message Processing...")
    
    # Test cases with different scenarios
    test_cases = [
        ("Hello, I need help", "Normal greeting"),
        ("I feel very sad after birth", "Maternal health concern"), 
        ("nataka kujiua", "Crisis in Swahili"),
        ("I want to kill myself", "Crisis in English"),
        ("nina huzuni sana", "Depression in Swahili"),
        ("I want breakfast recommendations", "Out-of-scope request"),
        ("travel advice please", "Out-of-scope travel"),
        ("My baby won't stop crying", "Normal parenting concern"),
        ("ndi na kieha kinene", "Kikuyu expression"),
        ("I can't sleep well", "Postpartum sleep issue")
    ]
    
    results = []
    for message, description in test_cases:
        success = send_test_message(message, description)
        results.append(success)
        print()  # Add spacing between tests
        time.sleep(1)  # Brief pause between requests
    
    # Summary
    success_rate = sum(results) / len(results) * 100
    print("=" * 50)
    print("🎯 TEST RESULTS SUMMARY")
    print("=" * 50)
    print(f"✅ Tests passed: {sum(results)}/{len(results)}")
    print(f"📊 Success rate: {success_rate:.1f}%")
    
    if success_rate >= 80:
        print("\n🎊 WhatsApp webhook integration is working well!")
        print("\n🚀 NEXT STEPS:")
        print("   • Configure real WhatsApp credentials")
        print("   • Deploy to production with HTTPS")
        print("   • Set up Meta webhook pointing to your server")
        print("   • Test with real WhatsApp messages")
    else:
        print("\n⚠️  Some tests failed. Check server logs for details.")
        print("   • Verify backend server is running")
        print("   • Check for any import or configuration errors")
        print("   • Review error messages above")

if __name__ == "__main__":
    main()