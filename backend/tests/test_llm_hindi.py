"""
Test script for LLM with Hindi language support

Tests the Gemma model's Hindi language capabilities through llama-cpp-python.

Usage:
    python test_llm_hindi.py

Requirements:
    - Server running at http://localhost:8000
    - requests library installed
"""
import requests
import json


# API base URL
BASE_URL = "http://localhost:8000"
LLM_ENDPOINT = f"{BASE_URL}/llm/generate"


def test_hindi_simple():
    """Test LLM with simple Hindi question"""
    print("\n" + "=" * 80)
    print("TEST 1: Simple Hindi Question")
    print("=" * 80)
    
    data = {
        "text": "फसल की देखभाल कैसे करें?",  # "How to take care of crops?"
        "max_tokens": 256,
        "temperature": 0.7
    }
    
    try:
        print("\nSending Hindi text to LLM...")
        print(f"Input (Hindi): {data['text']}")
        print(f"Translation: 'How to take care of crops?'")
        
        response = requests.post(LLM_ENDPOINT, data=data)
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(f"  - Success: {result.get('success')}")
            print(f"  - Tokens Generated: {result.get('tokens_generated')}")
            print(f"  - Finish Reason: {result.get('finish_reason')}")
            print(f"\n  - Generated Text (Hindi):\n{result.get('text')}")
            
            if result.get('error'):
                print(f"  - Error: {result.get('error')}")
            return True
        else:
            print(f"\n✗ FAILED!")
            print(f"Response: {response.text}")
            return False
    
    except requests.exceptions.ConnectionError:
        print("\n✗ CONNECTION ERROR!")
        print("Make sure the server is running at http://localhost:8000")
        return False
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return False


def test_hindi_with_system_prompt():
    """Test LLM with Hindi system prompt"""
    print("\n" + "=" * 80)
    print("TEST 2: Hindi with System Prompt")
    print("=" * 80)
    
    data = {
        "text": "टमाटर में रोग के लक्षण क्या हैं?",  # "What are the symptoms of disease in tomatoes?"
        "max_tokens": 300,
        "temperature": 0.8,
        "system_prompt": "आप एक सहायक कृषि विशेषज्ञ हैं।"  # "You are a helpful agricultural expert."
    }
    
    try:
        print("\nSending Hindi text with Hindi system prompt...")
        print(f"Input (Hindi): {data['text']}")
        print(f"Translation: 'What are the symptoms of disease in tomatoes?'")
        print(f"System Prompt (Hindi): {data['system_prompt']}")
        print(f"Translation: 'You are a helpful agricultural expert.'")
        
        response = requests.post(LLM_ENDPOINT, data=data)
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(f"  - Success: {result.get('success')}")
            print(f"  - Tokens Generated: {result.get('tokens_generated')}")
            print(f"  - Finish Reason: {result.get('finish_reason')}")
            print(f"\n  - Generated Text (Hindi):\n{result.get('text')}")
            
            if result.get('error'):
                print(f"  - Error: {result.get('error')}")
            return True
        else:
            print(f"\n✗ FAILED!")
            print(f"Response: {response.text}")
            return False
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return False


def test_hindi_agriculture_questions():
    """Test various Hindi agriculture-related questions"""
    print("\n" + "=" * 80)
    print("TEST 3: Multiple Hindi Agriculture Questions")
    print("=" * 80)
    
    questions = [
        {
            "hindi": "धान की खेती कैसे करें?",
            "english": "How to cultivate rice?"
        },
        {
            "hindi": "मिट्टी की उर्वरता कैसे बढ़ाएं?",
            "english": "How to increase soil fertility?"
        },
        {
            "hindi": "कीटों से फसल की रक्षा कैसे करें?",
            "english": "How to protect crops from pests?"
        },
        {
            "hindi": "गेहूं के लिए सबसे अच्छा मौसम कौन सा है?",
            "english": "What is the best season for wheat?"
        }
    ]
    
    results = []
    
    for i, q in enumerate(questions, 1):
        print(f"\n--- Question {i}/4 ---")
        print(f"Hindi: {q['hindi']}")
        print(f"English: {q['english']}")
        
        data = {
            "text": q['hindi'],
            "max_tokens": 200,
            "temperature": 0.7
        }
        
        try:
            response = requests.post(LLM_ENDPOINT, data=data)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Generated ({result.get('tokens_generated')} tokens)")
                print(f"Response: {result.get('text')[:100]}...")  # First 100 chars
                results.append(True)
            else:
                print(f"✗ Failed: {response.status_code}")
                results.append(False)
        
        except Exception as e:
            print(f"✗ Error: {e}")
            results.append(False)
    
    print(f"\n{'=' * 80}")
    print(f"Results: {sum(results)}/{len(results)} questions successful")
    print(f"{'=' * 80}")
    
    return all(results)


def test_mixed_language():
    """Test with mixed Hindi and English"""
    print("\n" + "=" * 80)
    print("TEST 4: Mixed Hindi-English (Code-Switching)")
    print("=" * 80)
    
    data = {
        "text": "मेरे tomato plants में late blight का लक्षण है। मुझे क्या करना चाहिए?",
        # "My tomato plants have late blight symptoms. What should I do?"
        "max_tokens": 256,
        "temperature": 0.7,
        "system_prompt": "You can respond in Hindi, English, or both as appropriate."
    }
    
    try:
        print("\nSending mixed Hindi-English text...")
        print(f"Input: {data['text']}")
        print(f"Translation: 'My tomato plants have late blight symptoms. What should I do?'")
        
        response = requests.post(LLM_ENDPOINT, data=data)
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✓ SUCCESS!")
            print(f"\nResponse:")
            print(f"  - Tokens Generated: {result.get('tokens_generated')}")
            print(f"\n  - Generated Text:\n{result.get('text')}")
            return True
        else:
            print(f"\n✗ FAILED!")
            return False
    
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        return False


def test_health_check():
    """Check if LLM endpoint is available"""
    print("\n" + "=" * 80)
    print("PRE-TEST: Health Check")
    print("=" * 80)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            health = response.json()
            print("\n✓ Server is running")
            print(f"Status: {health.get('status')}")
            print(f"Disease Model Loaded: {health.get('model_loaded')}")
            
            # Check LLM health
            try:
                llm_response = requests.get(f"{BASE_URL}/llm/health")
                if llm_response.status_code == 200:
                    llm_health = llm_response.json()
                    print(f"LLM Loaded: {llm_health.get('model_loaded')}")
                    print(f"LLM Model: {llm_health.get('model_name')}")
                    return True
                else:
                    print("⚠ LLM endpoint not available")
                    return False
            except:
                print("⚠ LLM endpoint not available")
                return False
        else:
            print("✗ Server not responding properly")
            return False
    except Exception as e:
        print(f"✗ Cannot connect to server: {e}")
        return False


def main():
    """Run all Hindi LLM tests"""
    print("=" * 80)
    print("HINDI LLM TESTING WITH LLAMA-CPP-PYTHON")
    print("=" * 80)
    print("\nTesting Gemma model's Hindi language capabilities...")
    
    # Health check first
    if not test_health_check():
        print("\n❌ Server not ready. Please start the server first:")
        print("   cd backend")
        print("   python run_server.py")
        return
    
    # Run tests
    print("\n" + "=" * 80)
    print("RUNNING HINDI TESTS")
    print("=" * 80)
    
    test_results = []
    
    # Test 1: Simple Hindi
    test_results.append(("Simple Hindi", test_hindi_simple()))
    
    # Test 2: Hindi with system prompt
    test_results.append(("Hindi with System Prompt", test_hindi_with_system_prompt()))
    
    # Test 3: Multiple questions
    test_results.append(("Multiple Questions", test_hindi_agriculture_questions()))
    
    # Test 4: Mixed language
    test_results.append(("Mixed Language", test_mixed_language()))
    
    # Summary
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    
    for test_name, result in test_results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)
    
    print("\n" + "=" * 80)
    print(f"OVERALL: {passed}/{total} tests passed")
    print("=" * 80)
    
    if passed == total:
        print("\n🎉 All Hindi tests passed! The model supports Hindi well.")
    elif passed > 0:
        print(f"\n⚠ {total - passed} test(s) failed. Check the output above.")
    else:
        print("\n❌ All tests failed. Check server and model configuration.")


if __name__ == "__main__":
    main()
