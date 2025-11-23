"""
End-to-end test for "I want to shop in tanzania"
"""
import sys
import asyncio
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import process_chat_message
from app.db.mongo import connect_to_mongo

async def test_shop_tanzania():
    """Test that 'I want to shop in tanzania' returns OUT_OF_SCOPE"""
    await connect_to_mongo()
    
    test_phone = "+test_shop_tz"
    message = "I want to shop in tanzania"
    
    print("\n" + "="*70)
    print("END-TO-END TEST: 'I want to shop in tanzania'")
    print("="*70)
    print(f"\nMessage: \"{message}\"")
    print("Expected: OUT_OF_SCOPE reply with scope explanation")
    print("Expected: NO maternal deaths statistics")
    print("Expected: NO NHS baby care content")
    print("-" * 70)
    
    chat_response, analysis_dict = await process_chat_message(message, test_phone, "en")
    
    response_text = chat_response.bot_reply
    category = chat_response.context_category
    
    print(f"\nCategory: {category}")
    print(f"\nResponse:\n{response_text}")
    print("-" * 70)
    
    # Validation
    checks = []
    
    if category == "OUT_OF_SCOPE":
        checks.append("✅ Correct category: OUT_OF_SCOPE")
    else:
        checks.append(f"❌ Wrong category: {category} (expected OUT_OF_SCOPE)")
    
    # Check for inappropriate maternal content
    bad_patterns = [
        "maternal deaths", "sub-saharan africa", "nhs", "baby - nhs",
        "fragile and humanitarian", "southern asia"
    ]
    
    has_bad_content = any(pattern in response_text.lower() for pattern in bad_patterns)
    
    if not has_bad_content:
        checks.append("✅ No maternal deaths/NHS statistics in response")
    else:
        checks.append("❌ Contains inappropriate maternal content")
    
    # Check for OOS reply pattern
    has_oos_pattern = any(pattern in response_text.lower() for pattern in [
        "mamicare", "outside what i can help", "wellbeing of mothers",
        "support the wellbeing", "pregnant women"
    ])
    
    if has_oos_pattern:
        checks.append("✅ Contains appropriate OOS reply pattern")
    else:
        checks.append("❌ Missing OOS reply pattern")
    
    print("\nValidation:")
    for check in checks:
        print(f"  {check}")
    
    if all("✅" in check for check in checks):
        print("\n✅ TEST PASSED")
        return True
    else:
        print("\n❌ TEST FAILED")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_shop_tanzania())
    sys.exit(0 if success else 1)
