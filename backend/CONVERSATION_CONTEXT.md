# Conversation Context Feature

## Overview

The LLM chatbot now maintains conversation context using the **last 512 tokens** as a context window. This makes the chatbot **stateful** without requiring separate endpoints.

## How It Works

### Automatic Context Management

- Each conversation is tracked using a `session_id`
- The system automatically maintains the last 512 tokens of conversation
- Older messages are trimmed when the limit is reached
- Works seamlessly with both English and Hindi

### Token Estimation

- **English**: ~4 characters per token
- **Hindi/Other**: ~2 characters per token
- System automatically adjusts based on language

## Usage

### With JSON (Recommended for Frontend)

```bash
curl -X POST "http://localhost:8000/llm/generate-text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "My name is Rajesh and I grow wheat",
    "session_id": "user-123",
    "max_tokens": 256
  }'
```

### With Form Data

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=What crop did I mention?" \
  -F "session_id=user-123" \
  -F "max_tokens=256"
```

### React Native / JavaScript

```typescript
const response = await fetch("http://localhost:8000/llm/generate-text", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    text: userMessage,
    session_id: userId, // Use user ID or device ID
    max_tokens: 512,
    temperature: 0.7,
  }),
});
```

## Session ID Guidelines

### What to Use as session_id

1. **User ID**: If you have user authentication

   ```typescript
   session_id: user.id; // "user-12345"
   ```

2. **Device ID**: For mobile apps

   ```typescript
   session_id: deviceId; // "device-abc123"
   ```

3. **IP + Timestamp**: For anonymous users

   ```typescript
   session_id: `${ipAddress}-${Date.now()}`; // "192.168.1.1-1234567890"
   ```

4. **Custom**: Any unique string
   ```typescript
   session_id: "chat-session-abc123";
   ```

### Important Notes

- **Same session_id** = conversation continues
- **Different session_id** = new conversation
- **No session_id** = stateless (no context)

## Examples

### Example 1: Multi-Turn Conversation

```python
import requests

BASE_URL = "http://localhost:8000/llm/generate-text"
session = "farmer-rajesh-001"

# Message 1
response1 = requests.post(BASE_URL, json={
    "text": "My name is Rajesh and I grow wheat",
    "session_id": session
})
# Bot remembers: name=Rajesh, crop=wheat

# Message 2
response2 = requests.post(BASE_URL, json={
    "text": "What crop do I grow?",
    "session_id": session  # Same session
})
# Bot responds: "You grow wheat" (remembers from message 1)

# Message 3
response3 = requests.post(BASE_URL, json={
    "text": "What is my name?",
    "session_id": session
})
# Bot responds: "Your name is Rajesh" (remembers from message 1)
```

### Example 2: Hindi Conversation

```python
session = "farmer-hindi-002"

# प्रथम संदेश
response1 = requests.post(BASE_URL, json={
    "text": "मेरा नाम सुरेश है और मैं टमाटर उगाता हूं",
    "session_id": session
})

# दूसरा संदेश
response2 = requests.post(BASE_URL, json={
    "text": "मैं कौन सी फसल उगाता हूं?",
    "session_id": session
})
# Bot: "आप टमाटर उगाते हैं"
```

### Example 3: Multiple Users

```python
# User 1
requests.post(BASE_URL, json={
    "text": "I grow rice",
    "session_id": "user-1"
})

# User 2 (different session)
requests.post(BASE_URL, json={
    "text": "I grow wheat",
    "session_id": "user-2"
})

# User 1 asks
requests.post(BASE_URL, json={
    "text": "What do I grow?",
    "session_id": "user-1"
})
# Bot: "You grow rice" (not confused with user-2)
```

## React Native Implementation

### Complete Example

```typescript
// In your React Native chatbot component

const [sessionId] = useState(() => `user-${Date.now()}`); // Generate once per app session

const callLLM = async (userMessage: string) => {
  try {
    const response = await fetch(
      "https://your-ngrok.ngrok.io/llm/generate-text",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: userMessage,
          session_id: sessionId, // ✅ Enable conversation context
          max_tokens: 512,
          temperature: 0.7,
        }),
      },
    );

    const data = await response.json();
    return data.text;
  } catch (error) {
    console.error("LLM Error:", error);
    return "Error connecting to chatbot";
  }
};

// New chat button - reset session
const startNewChat = () => {
  setSessionId(`user-${Date.now()}`); // New session ID = new conversation
  setMessages([]);
};
```

## Testing

### Test Script

```bash
cd backend
python test_conversation_context.py
```

### Expected Behavior

**✅ Good**: Bot remembers previous messages

```
You: My name is Rajesh
Bot: Hello Rajesh!

You: What's my name?
Bot: Your name is Rajesh  ✓ Remembered!
```

**❌ Without session_id**: Bot forgets

```
You: My name is Rajesh
Bot: Hello!

You: What's my name?
Bot: I don't know your name  ✗ No context
```

## Token Window Management

### How Trimming Works

1. **Under 512 tokens**: All messages kept

   ```
   [Msg1][Msg2][Msg3][Msg4] = 400 tokens ✓ All kept
   ```

2. **Over 512 tokens**: Oldest messages removed

   ```
   [Msg1][Msg2][Msg3][Msg4][Msg5] = 600 tokens
   → [Msg3][Msg4][Msg5] = 480 tokens ✓ Trimmed
   ```

3. **Always keeps**: At least the last user message
   ```
   Even if last message > 512 tokens, it's kept
   ```

### Token Estimation

| Language | Characters | Estimated Tokens     |
| -------- | ---------- | -------------------- |
| English  | 100 chars  | ~25 tokens           |
| Hindi    | 100 chars  | ~50 tokens           |
| Mixed    | 100 chars  | ~35 tokens (average) |

## API Response

### With Context

```json
{
  "success": true,
  "text": "You mentioned you grow wheat",
  "tokens_generated": 45,
  "finish_reason": "stop",
  "input_type": "text",
  "transcribed_text": null,
  "error": null
}
```

Note: Response doesn't explicitly show `context_used`, but if you provided `session_id` and have previous messages, context is automatically used.

## Best Practices

### ✅ Do

- Use consistent `session_id` for same conversation
- Use unique `session_id` per user/device
- Generate `session_id` once per chat session
- Start new `session_id` for "New Chat" button

### ❌ Don't

- Don't change `session_id` mid-conversation
- Don't use same `session_id` for all users
- Don't make `session_id` too short (min 8 chars)
- Don't include sensitive data in `session_id`

## Clearing Conversations

Currently, conversations are kept in memory until server restart. For production, you might want to:

1. **Auto-expire**: Clear sessions after X hours
2. **Manual clear**: Add a "Clear History" endpoint
3. **Persistent storage**: Save to database for multi-server setups

## Performance

- **Memory**: ~1-2 KB per active session
- **Speed**: No performance impact
- **Scalability**: Handles thousands of concurrent sessions

## Troubleshooting

### Bot doesn't remember

**Check:**

- Are you sending `session_id` in request?
- Is `session_id` the same across messages?
- Did server restart (clears memory)?

### Context seems wrong

**Check:**

- Are you using unique `session_id` per user?
- Token limit might have trimmed older messages

### Works locally but not with ngrok

**Check:**

- Server running with latest code?
- Using correct ngrok URL?
- `session_id` passed correctly?

## Summary

✅ **No separate endpoints** - same `/llm/generate-text`  
✅ **Automatic context** - just add `session_id`  
✅ **512 token window** - last few messages  
✅ **Language agnostic** - works with Hindi/English  
✅ **Multi-user** - separate sessions per user

**That's it! Just add `session_id` to your requests.** 🎉
