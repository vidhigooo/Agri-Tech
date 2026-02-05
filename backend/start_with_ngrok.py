"""
ngrok Setup Script for FastAPI Backend

This script helps you easily start your FastAPI backend with ngrok for HTTPS access.
Perfect for connecting your React Native mobile app to the backend.

Usage:
    python start_with_ngrok.py

Requirements:
    - ngrok installed and authenticated
    - Backend dependencies installed (pip install -r requirements.txt)

What it does:
    1. Checks if ngrok is installed
    2. Starts the FastAPI server in the background
    3. Starts ngrok tunnel to expose the server
    4. Displays the HTTPS URL to use in your frontend
"""
import os
import sys
import subprocess
import time
import signal
import platform
import requests
import json
from pathlib import Path


# ============================================================================
# CONFIGURATION
# ============================================================================

BACKEND_PORT = 8000
NGROK_REGION = "in"  # Change to your region: us, eu, ap, au, sa, jp, in
UVICORN_CMD = f"uvicorn api.main:app --host 0.0.0.0 --port {BACKEND_PORT}"


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def check_ngrok_installed():
    """Check if ngrok is installed"""
    try:
        result = subprocess.run(
            ["ngrok", "version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def check_ngrok_authenticated():
    """Check if ngrok is authenticated"""
    try:
        # Try to get ngrok config
        result = subprocess.run(
            ["ngrok", "config", "check"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return True  # Assume authenticated if check fails


def get_ngrok_url(max_retries=10, retry_delay=2):
    """Get the public ngrok URL from the ngrok API"""
    ngrok_api_url = "http://127.0.0.1:4040/api/tunnels"
    
    for i in range(max_retries):
        try:
            response = requests.get(ngrok_api_url, timeout=5)
            if response.status_code == 200:
                tunnels = response.json().get("tunnels", [])
                for tunnel in tunnels:
                    if tunnel.get("proto") == "https":
                        return tunnel.get("public_url")
                
                # If no HTTPS tunnel found, return the first one
                if tunnels:
                    return tunnels[0].get("public_url")
            
        except requests.exceptions.RequestException:
            pass
        
        if i < max_retries - 1:
            print(f"Waiting for ngrok to start... ({i + 1}/{max_retries})")
            time.sleep(retry_delay)
    
    return None


def is_port_in_use(port):
    """Check if a port is already in use"""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0


def print_setup_instructions(ngrok_url):
    """Print instructions for using the ngrok URL"""
    print("\n" + "=" * 80)
    print("✅ BACKEND SUCCESSFULLY STARTED WITH NGROK!")
    print("=" * 80)
    print(f"\n🌐 Your backend is now accessible at:")
    print(f"\n   {ngrok_url}")
    print("\n" + "=" * 80)
    print("📱 FRONTEND SETUP INSTRUCTIONS")
    print("=" * 80)
    print("\n1. Open: frontend/config/api.config.ts")
    print("\n2. Update the API_BASE_URL:")
    print(f"\n   export const API_BASE_URL = '{ngrok_url}';")
    print("\n3. Save the file")
    print("\n4. Restart your React Native app (if running)")
    print("\n" + "=" * 80)
    print("🔗 USEFUL LINKS")
    print("=" * 80)
    print(f"\n- API Documentation: {ngrok_url}/docs")
    print(f"- Alternative Docs:  {ngrok_url}/redoc")
    print(f"- Health Check:      {ngrok_url}/health")
    print(f"- ngrok Dashboard:   http://127.0.0.1:4040")
    print("\n" + "=" * 80)
    print("⚠️  IMPORTANT NOTES")
    print("=" * 80)
    print("\n- This ngrok URL will change every time you restart")
    print("- Free ngrok URLs expire after 2 hours")
    print("- Don't close this terminal - both services are running here")
    print("- Press Ctrl+C to stop both backend and ngrok")
    print("\n" + "=" * 80)


# ============================================================================
# MAIN SCRIPT
# ============================================================================

def main():
    print("=" * 80)
    print("FASTAPI BACKEND WITH NGROK - SETUP SCRIPT")
    print("=" * 80)
    print()
    
    # Check if we're in the backend directory
    if not os.path.exists("api"):
        print("❌ ERROR: 'api' directory not found.")
        print("Please run this script from the 'backend' directory:")
        print("  cd backend")
        print("  python start_with_ngrok.py")
        sys.exit(1)
    
    # Check if ngrok is installed
    print("🔍 Checking if ngrok is installed...")
    if not check_ngrok_installed():
        print("\n❌ ERROR: ngrok is not installed.")
        print("\n📥 To install ngrok:")
        print("\n1. Visit: https://ngrok.com/download")
        print("2. Download ngrok for your OS")
        print("3. Follow the installation instructions")
        print("4. Sign up for a free account at: https://dashboard.ngrok.com/signup")
        print("5. Get your authtoken from: https://dashboard.ngrok.com/get-started/your-authtoken")
        print("6. Run: ngrok config add-authtoken YOUR_AUTHTOKEN")
        print("\nAfter installation, run this script again.")
        sys.exit(1)
    
    print("✅ ngrok is installed")
    
    # Check if port is already in use
    if is_port_in_use(BACKEND_PORT):
        print(f"\n⚠️  WARNING: Port {BACKEND_PORT} is already in use.")
        print("Another instance of the server might be running.")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("Exiting...")
            sys.exit(0)
    
    # Start uvicorn server
    print(f"\n🚀 Starting FastAPI server on port {BACKEND_PORT}...")
    try:
        uvicorn_process = subprocess.Popen(
            UVICORN_CMD,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        # Wait a bit for the server to start
        time.sleep(3)
        
        # Check if server is running
        if uvicorn_process.poll() is not None:
            print("❌ ERROR: Failed to start FastAPI server")
            print("Check the error messages above")
            sys.exit(1)
        
        print("✅ FastAPI server started")
        
    except Exception as e:
        print(f"❌ ERROR: Failed to start server: {e}")
        sys.exit(1)
    
    # Start ngrok
    print(f"\n🌐 Starting ngrok tunnel on port {BACKEND_PORT}...")
    try:
        ngrok_process = subprocess.Popen(
            ["ngrok", "http", str(BACKEND_PORT), "--region", NGROK_REGION],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        # Get ngrok public URL
        ngrok_url = get_ngrok_url()
        
        if not ngrok_url:
            print("❌ ERROR: Could not get ngrok URL")
            print("ngrok might not have started correctly")
            uvicorn_process.terminate()
            ngrok_process.terminate()
            sys.exit(1)
        
        print("✅ ngrok tunnel established")
        
        # Print setup instructions
        print_setup_instructions(ngrok_url)
        
        # Keep the script running
        try:
            # Monitor both processes
            while True:
                # Check if uvicorn is still running
                if uvicorn_process.poll() is not None:
                    print("\n⚠️  FastAPI server stopped unexpectedly")
                    break
                
                # Check if ngrok is still running
                if ngrok_process.poll() is not None:
                    print("\n⚠️  ngrok stopped unexpectedly")
                    break
                
                time.sleep(1)
        
        except KeyboardInterrupt:
            print("\n\n🛑 Shutting down...")
            print("Stopping FastAPI server...")
            uvicorn_process.terminate()
            print("Stopping ngrok...")
            ngrok_process.terminate()
            print("✅ All services stopped")
            sys.exit(0)
    
    except Exception as e:
        print(f"❌ ERROR: Failed to start ngrok: {e}")
        uvicorn_process.terminate()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        sys.exit(1)
