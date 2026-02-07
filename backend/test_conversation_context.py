"""
Test LLM conversation context with 512 token window

This script demonstrates the chatbot's ability to remember conversation history.
"""
import requests
import json

BASE_URL = "http://localhost:8000"
ENDPOINT = f"{BASE_URL}/llm/generate-text"

# Use a unique session ID for this conversation
SESSION_ID = "test-session-123"

def chat(message: str, session_id: str = SESSION_ID):
    """Send a message and get response with context"""
    payload = {
        "text": message,
        "max_tokens": 256,
        "temperature": 0.7,
        "session_id": session_id  # Enable conversation context
    }
    
    try:
        response = requests.post(
            ENDPOINT,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                return data.get("text", "")
            else:
                return f"Error: {data.get('error', 'Unknown error')}"
        else:
            return f"HTTP Error: {response.status_code}"
            
    except Exception as e:
        return f"Connection Error: {e}"

def main():
    print("=" * 80)
    print("LLM CONVERSATION CONTEXT TEST")
    print("Context Window: 512 tokens (last few messages)")
    print("=" * 80)
    print()
    
    # Conversation 1: Testing context in English
    print("🌟 Conversation 1: Context Memory Test (English)")
    print("-" * 80)
    
    conversations = [
        ("My name is Rajesh and I grow wheat.", "Introduction"),
        ("What crop did I say I grow?", "Testing if it remembers wheat"),
        ("What is my name?", "Testing if it remembers name"),
        ("How can I improve wheat yield?", "Follow-up on wheat")
    ]
    
    for i, (message, description) in enumerate(conversations, 1):
        print(f"\n[{i}] You ({description}):")
        print(f"    {message}")
        
        response = chat(message)
        
        print(f"\n    Bot:")
        print(f"    {response}")
        print()
    
    print("\n" + "=" * 80)
    
    # Conversation 2: Testing context in Hindi
    print("\n🌟 Conversation 2: Context Memory Test (Hindi)")
    print("-" * 80)
    
    # Use a different session for Hindi conversation
    hindi_session = "test-session-hindi-456"
    
    hindi_conversations = [
        ("मेरा नाम सुरेश है और मैं टमाटर उगाता हूं।", "Introduction"),
        ("मैं कौन सी फसल उगाता हूं?", "Testing if it remembers tomato"),
        ("मेरा नाम क्या है?", "Testing if it remembers name"),
        ("टमाटर में कीट से कैसे बचें?", "Follow-up on tomatoes")
    ]
    
    for i, (message, description) in enumerate(hindi_conversations, 1):
        print(f"\n[{i}] You ({description}):")
        print(f"    {message}")
        
        response = chat(message, session_id=hindi_session)
        
        print(f"\n    Bot:")
        print(f"    {response}")
        print()
    
    print("\n" + "=" * 80)
    print("\n✅ Conversation context test completed!")
    print("\nNote: The bot should remember information from previous messages")
    print("      within the 512 token context window.")

if __name__ == "__main__":
    main()
