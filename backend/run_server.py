"""
Quick server starter script

Run this script to start the FastAPI server with recommended settings.

Usage:
    python run_server.py
"""
import os
import sys
import subprocess

def check_requirements():
    """Check if required files exist"""
    print("Checking requirements...")
    
    # Check model file
    model_path = os.path.join("ML", "Models", "plant_disease_model.keras")
    if not os.path.exists(model_path):
        print(f"❌ ERROR: Model file not found: {model_path}")
        print("Please ensure the trained model file exists.")
        return False
    print(f"✓ Model file found: {model_path}")
    
    # Check class names file
    class_names_path = os.path.join("ML", "Models", "class_names.json")
    if not os.path.exists(class_names_path):
        print(f"⚠ WARNING: Class names file not found: {class_names_path}")
        print("Run: python ../create_class_names.py")
        print("Or: python ../sample_class_names.py")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            return False
    else:
        print(f"✓ Class names file found: {class_names_path}")
    
    return True

def main():
    print("=" * 80)
    print("PLANT DISEASE CLASSIFIER - SERVER STARTUP")
    print("=" * 80)
    print()
    
    # Check if we're in the backend directory
    if not os.path.exists("api"):
        print("❌ ERROR: 'api' directory not found.")
        print("Please run this script from the 'backend' directory:")
        print("  cd backend")
        print("  python run_server.py")
        sys.exit(1)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed. Please fix the issues above.")
        sys.exit(1)
    
    print()
    print("=" * 80)
    print("Starting FastAPI server...")
    print("=" * 80)
    print()
    print("Server will be available at:")
    print("  - Local:   http://localhost:8000")
    print("  - Network: http://0.0.0.0:8000")
    print()
    print("API Documentation:")
    print("  - Swagger UI: http://localhost:8000/docs")
    print("  - ReDoc:      http://localhost:8000/redoc")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 80)
    print()
    
    # Start uvicorn
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "api.main:app",
            "--reload",
            "--host", "0.0.0.0",
            "--port", "8000"
        ])
    except KeyboardInterrupt:
        print("\n\n" + "=" * 80)
        print("Server stopped")
        print("=" * 80)
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        print("\nTry installing uvicorn:")
        print("  pip install uvicorn")
        sys.exit(1)

if __name__ == "__main__":
    main()
