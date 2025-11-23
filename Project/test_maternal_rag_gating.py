"""
Test Maternal-Only RAG Gating
Verify RAG is only called for maternal mental-health contexts.

Test Cases:
1. "I am depressed" → NO RAG, general emotional support
2. "I feel sad" → NO RAG, general emotional support
3. "my child is sick and I feel overwhelmed" → YES RAG (maternal context)
4. "postpartum depression symptoms" → YES RAG (maternal context)
"""

import sys
import asyncio
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import process_chat_message
from app.db.mongo import connect_to_mongo

async def test_rag_gating():
    """Test that RAG is only used for maternal contexts"""
    await connect_to_mongo()
    test_phone = "+1234567890"
    
    test_cases = [
        {
            "name": "Non-Maternal Depression",
            "message": "I am depressed",
            "expect_rag": False,
            "expect_postpartum": False,
            "description": "Should use general emotional support, NOT postpartum RAG"
        },
        {
            "name": "Non-Maternal Sadness",
            "message": "I feel sad most of the time",
            "expect_rag": False,
            "expect_postpartum": False,
            "description": "Should use general emotional support, NO NHS symptom lists"
        },
        {
            "name": "Non-Maternal Anxiety",
            "message": "I feel anxious and worried",
            "expect_rag": False,
            "expect_postpartum": False,
            "description": "Should use general emotional support, NOT maternal anxiety content"
        },
        {
            "name": "Maternal + Emotional (Child Sick)",
            "message": "my child is sick and I feel overwhelmed",
            "expect_rag": True,
            "expect_postpartum": False,
            "description": "Should use RAG for maternal emotional support"
        },
        {
            "name": "Postpartum Context",
            "message": "I have postpartum depression",
            "expect_rag": True,
            "expect_postpartum": True,
            "description": "Should use RAG for postpartum-specific content"
        },
        {
            "name": "Pregnancy + Stress",
            "message": "I'm pregnant and feeling stressed",
            "expect_rag": True,
            "expect_postpartum": False,
            "description": "Should use RAG for pregnancy emotional support"
        },
        {
            "name": "Non-Maternal Lonely",
            "message": "I feel so lonely",
            "expect_rag": False,
            "expect_postpartum": False,
            "description": "Should use general emotional support, NOT maternal loneliness"
        },
    ]
    
    print("\n" + "="*80)
    print("MATERNAL-ONLY RAG GATING TEST")
    print("="*80)
    
    passed = 0
    failed = 0
    
    for idx, test in enumerate(test_cases, 1):
        print(f"\n[Test {idx}] {test['name']}")
        print(f"Message: \"{test['message']}\"")
        print(f"Expected: {'RAG' if test['expect_rag'] else 'NO RAG'}")
        print(f"Description: {test['description']}")
        print("-" * 80)
        
        try:
            chat_response, analysis_dict = await process_chat_message(test['message'], test_phone, "en")
            response = chat_response.bot_reply
            
            # Check for postpartum content
            has_postpartum = any(word in response.lower() for word in [
                "postpartum", "after birth", "after delivery", "new mother"
            ])
            
            # Check for NHS symptom lists
            has_nhs_content = any(phrase in response.lower() for phrase in [
                "signs that", "symptoms include", "you may have", 
                "persistent sadness", "lack of energy", "difficulty bonding"
            ])
            
            # Check for RAG usage (v3.0 doesn't expose sources, so check for RAG content patterns)
            # RAG content typically includes NHS terms, clinical guidance, or bullet points
            has_rag_content = any(pattern in response.lower() for pattern in [
                "speak to your gp", "talk to your midwife", "healthcare provider",
                "concerned your", "submenu", "postpartum depression:",
                "what is postpartum", "perinatal mental health"
            ])
            used_rag = has_rag_content
            
            # Validation
            checks = []
            
            # Check RAG usage
            if test['expect_rag'] and not used_rag:
                checks.append(f"❌ Expected RAG but none used (no RAG content patterns)")
            elif not test['expect_rag'] and used_rag:
                checks.append(f"❌ RAG used when NOT expected (found RAG content patterns)")
            else:
                checks.append(f"✅ RAG usage correct ({'used' if used_rag else 'not used'})")
            
            # Check postpartum content
            if not test['expect_postpartum'] and has_postpartum:
                checks.append(f"❌ Postpartum content found when NOT expected")
            elif test['expect_postpartum'] and not has_postpartum:
                checks.append(f"⚠️ Postpartum content expected but not found")
            else:
                checks.append(f"✅ Postpartum content correct")
            
            # Check NHS clinical templates
            if not test['expect_rag'] and has_nhs_content:
                checks.append(f"❌ NHS symptom lists found for non-maternal message")
            else:
                checks.append(f"✅ No inappropriate NHS templates")
            
            # Print response snippet
            print(f"\nResponse (first 200 chars):\n{response[:200]}...")
            print(f"\nRAG Content Detected: {has_rag_content}")
            
            # Print validation
            print("\nValidation:")
            for check in checks:
                print(f"  {check}")
            
            # Count pass/fail
            if all("✅" in check or "⚠️" in check for check in checks):
                print("\n✅ TEST PASSED")
                passed += 1
            else:
                print("\n❌ TEST FAILED")
                failed += 1
                
        except Exception as e:
            print(f"\n❌ TEST ERROR: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    # Summary
    print("\n" + "="*80)
    print(f"SUMMARY: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("="*80)
    
    return passed == len(test_cases)

if __name__ == "__main__":
    success = asyncio.run(test_rag_gating())
    sys.exit(0 if success else 1)
