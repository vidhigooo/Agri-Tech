"""
Quick verification script for LLM integration

This script checks if all LLM components are properly created and structured.
"""
import os
import sys
from pathlib import Path

def check_file_exists(file_path, description):
    """Check if a file exists and print result"""
    if os.path.exists(file_path):
        print(f"✓ {description}: FOUND")
        return True
    else:
        print(f"✗ {description}: NOT FOUND")
        print(f"  Expected at: {file_path}")
        return False

def check_directory_structure():
    """Verify the LLM module structure"""
    print("\n" + "=" * 80)
    print("LLM INTEGRATION VERIFICATION")
    print("=" * 80)
    
    backend_dir = Path(__file__).parent
    results = []
    
    print("\n1. Checking LLM Module Structure:")
    print("-" * 80)
    
    # Check LLM module files
    llm_dir = backend_dir / "api" / "llm"
    results.append(check_file_exists(llm_dir / "__init__.py", "LLM Module Init"))
    results.append(check_file_exists(llm_dir / "service.py", "LLM Service"))
    results.append(check_file_exists(llm_dir / "router.py", "LLM Router"))
    results.append(check_file_exists(llm_dir / "schemas.py", "LLM Schemas"))
    
    print("\n2. Checking Main API Files:")
    print("-" * 80)
    
    # Check main.py modifications
    main_py = backend_dir / "api" / "main.py"
    if check_file_exists(main_py, "Main API File"):
        with open(main_py, 'r', encoding='utf-8') as f:
            content = f.read()
            
        checks = [
            ("from .llm import initialize_llm" in content, "LLM import"),
            ("from .llm.router import router as llm_router" in content, "LLM router import"),
            ("LLM_MODEL_PATH" in content, "LLM model path config"),
            ("initialize_llm" in content, "LLM initialization call"),
            ("app.include_router(llm_router)" in content, "LLM router inclusion")
        ]
        
        for check, description in checks:
            if check:
                print(f"✓ {description}: PRESENT")
                results.append(True)
            else:
                print(f"✗ {description}: MISSING")
                results.append(False)
    
    print("\n3. Checking Test Files:")
    print("-" * 80)
    
    results.append(check_file_exists(backend_dir / "test_llm_api.py", "LLM Test Script"))
    
    print("\n4. Checking Documentation:")
    print("-" * 80)
    
    results.append(check_file_exists(backend_dir / "LLM_GUIDE.md", "LLM Integration Guide"))
    results.append(check_file_exists(backend_dir / "LLM_QUICK_START.md", "LLM Quick Start Guide"))
    
    print("\n5. Checking Model File:")
    print("-" * 80)
    
    model_path = backend_dir / "ML" / "Models" / "gemma-3-270m-it.Q4_K_M.gguf"
    model_exists = check_file_exists(model_path, "Gemma LLM Model")
    
    if not model_exists:
        print("\n  ⚠ WARNING: Model file not found!")
        print("  You need to download the Gemma model file:")
        print("  - File: gemma-3-270m-it.Q4_K_M.gguf")
        print("  - Location: backend/ML/Models/")
        print("  - The server will start but LLM endpoints will not work without it.")
    
    print("\n6. Checking Dependencies:")
    print("-" * 80)
    
    req_file = backend_dir / "requirements.txt"
    if check_file_exists(req_file, "Requirements File"):
        with open(req_file, 'r', encoding='utf-8') as f:
            req_content = f.read()
        
        if "llama-cpp-python" in req_content:
            print("✓ llama-cpp-python: PRESENT in requirements.txt")
            results.append(True)
        else:
            print("✗ llama-cpp-python: MISSING from requirements.txt")
            results.append(False)
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    total = len(results)
    passed = sum(results)
    failed = total - passed
    
    print(f"\nTotal Checks: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0 and not model_exists:
        print("\n✓ All code files are in place!")
        print("⚠ Model file needs to be downloaded")
        print("\nNext Steps:")
        print("1. Download gemma-3-270m-it.Q4_K_M.gguf model")
        print("2. Place it in backend/ML/Models/")
        print("3. Install dependencies: pip install -r requirements.txt")
        print("4. Start server: uvicorn api.main:app --reload")
        print("5. Test endpoints: python test_llm_api.py")
    elif failed == 0:
        print("\n✓ ALL CHECKS PASSED!")
        print("\nNext Steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Start server: uvicorn api.main:app --reload")
        print("3. Test endpoints: python test_llm_api.py")
    else:
        print("\n✗ Some checks failed. Please review the output above.")
        return False
    
    print("\n" + "=" * 80)
    return failed == 0

def print_api_endpoints():
    """Print the available API endpoints"""
    print("\nAvailable LLM Endpoints:")
    print("-" * 80)
    print("\n1. POST /llm/generate")
    print("   - Unified endpoint for text or voice input")
    print("   - Parameters: text OR audio, max_tokens, temperature, system_prompt")
    print("\n2. POST /llm/generate-text")
    print("   - JSON-based text-only endpoint")
    print("   - Body: {text, max_tokens, temperature, system_prompt}")
    print("\nInteractive Documentation:")
    print("   http://localhost:8000/docs")
    print("")

if __name__ == "__main__":
    success = check_directory_structure()
    if success:
        print_api_endpoints()
        print("✓ Verification complete! You're ready to go.\n")
    else:
        print("\n⚠ Please fix the issues above before proceeding.\n")
        sys.exit(1)
