# Quickstart: Simple Llama Chat Application

**Date**: 2025-09-14
**Feature**: 001-llama-chat-llama

This quickstart guide validates the complete user journey from setup to successful chat interaction.

## Prerequisites

### System Requirements
- Python 3.11+
- PostgreSQL 12+
- Ollama installed and running
- Models downloaded: `llama3.2:3b`, `qwen3:8b`

### Initial Setup Commands
```bash
# 1. Install Ollama (if not installed)
curl -fsSL https://ollama.ai/install.sh | sh

# 2. Download required models
ollama pull llama3.2:3b
ollama pull qwen3:8b

# 3. Verify Ollama is running
curl http://localhost:11434/api/version

# 4. Start PostgreSQL
docker-compose up -d  # or systemctl start postgresql

# 5. Install Python dependencies
pip install -r backend/requirements.txt
```

## Application Startup

### 1. Database Initialization
```bash
cd backend
# Create database and run migrations
python -c "from src.database import create_tables; create_tables()"
# Should create: server_settings, chat_messages tables
```

### 2. Start Backend Server
```bash
cd backend
python -m uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
# Should show: Uvicorn running on http://0.0.0.0:8000
```

### 3. Serve Frontend
```bash
cd frontend
python -m http.server 3000
# Should show: Serving at http://localhost:3000
```

## User Journey Validation

### Journey 1: Admin Configuration (First Time Setup)

**Step 1**: Access admin panel
```bash
# Open browser to http://localhost:3000/admin.html
# Expected: Admin interface loads successfully
```

**Step 2**: Verify default settings
- Endpoint URL: `http://localhost:11434` (pre-filled)
- Selected Model: `llama3.2:3b` (default selection)
- System Prompt: (empty, as specified)

**Step 3**: Test Ollama connection
```bash
# Click "Test Connection" button
# Expected: "Connection successful" message
# If fails: Check Ollama is running on port 11434
```

**Step 4**: Configure system prompt (optional)
```
# Enter system prompt: "You are a helpful assistant."
# Click "Save Settings"
# Expected: "Settings saved successfully" message
```

### Journey 2: Chat Interaction

**Step 5**: Navigate to chat
```bash
# Click "Go to Chat" link or open http://localhost:3000/chat.html
# Expected: Chat interface loads with empty history
```

**Step 6**: Send first message
```
# Type: "Hello, can you help me?"
# Click "Send" or press Enter
# Expected:
# - Message appears in chat history
# - AI response appears within 5-10 seconds
# - Both messages saved to database
```

**Step 7**: Verify message persistence
```bash
# Refresh the page
# Expected: Previous conversation still visible
```

**Step 8**: Send follow-up message
```
# Type: "What is Python programming?"
# Expected:
# - New message and response appear
# - Messages shown in chronological order
# - No system prompt visible (it works behind the scenes)
```

### Journey 3: Admin History Review

**Step 9**: Return to admin panel
```bash
# Navigate to http://localhost:3000/admin.html
# Expected: Admin panel loads
```

**Step 10**: View message history
```bash
# Click "Message History" section
# Expected:
# - All sent messages and AI responses visible
# - Timestamps shown
# - Messages in reverse chronological order (newest first)
```

## Expected Results Verification

### Database State Check
```sql
-- Connect to PostgreSQL and run:
SELECT COUNT(*) FROM server_settings;
-- Expected: 1 row

SELECT COUNT(*) FROM chat_messages;
-- Expected: 2 rows (2 message pairs)

SELECT * FROM chat_messages ORDER BY created_at DESC LIMIT 1;
-- Expected: Latest message visible
```

### API Endpoint Testing
```bash
# Test settings endpoint
curl http://localhost:8000/api/settings
# Expected: JSON response with current settings

# Test recent messages endpoint
curl http://localhost:8000/api/messages/recent
# Expected: Array of recent messages

# Test status endpoint
curl http://localhost:8000/api/status
# Expected: {"ollama_connected": true, "configured": true}
```

## Error Scenarios Testing

### Test 1: Ollama Server Down
```bash
# Stop Ollama: pkill ollama
# Try to send chat message
# Expected: Error message "Unable to connect to Ollama server"
# Restart Ollama: ollama serve
```

### Test 2: Invalid Model Configuration
```bash
# In admin panel, try to manually set invalid model (through browser dev tools)
# Expected: Validation error prevents saving
```

### Test 3: Database Connection Issues
```bash
# Stop PostgreSQL: docker-compose down
# Try to access any page
# Expected: Database connection error displayed
```

### Test 4: Message Length Limit
```bash
# Try to send message longer than 10,000 characters
# Expected: Validation error prevents sending
```

## Performance Verification

### Test 1: Message Limit Enforcement
```bash
# Insert 1500 test messages into database
# Load chat interface
# Expected: Only latest 1000 messages displayed
```

### Test 2: Response Time
```bash
# Send a message
# Measure time from send click to response display
# Expected: Under 10 seconds for simple question
```

## Cleanup Commands

```bash
# Stop services
pkill -f uvicorn
pkill -f "python -m http.server"
docker-compose down

# Clean database (optional)
psql llamachat -c "TRUNCATE chat_messages;"
```

## Success Criteria

✅ **Must Pass All Items**:
- [ ] Admin panel loads and displays current settings
- [ ] Ollama connection test succeeds
- [ ] Settings can be updated and saved
- [ ] Chat interface loads without errors
- [ ] Messages can be sent and responses received
- [ ] Messages persist across browser refreshes
- [ ] Message history displays correctly in admin panel
- [ ] System prompt affects AI responses (if configured)
- [ ] Error handling works for Ollama server issues
- [ ] Latest 1000 messages limit is enforced
- [ ] Both HTML pages have navigation links between them
- [ ] No authentication is required for any functionality

## Troubleshooting

### Common Issues and Solutions

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| "Connection refused" error | Ollama not running | `ollama serve` |
| "Model not found" error | Model not downloaded | `ollama pull llama3.2:3b` |
| Database connection error | PostgreSQL not running | `docker-compose up -d` |
| CORS errors in browser | Backend not configured | Check FastAPI CORS settings |
| 404 on API calls | Backend not running | `uvicorn src.api:app --reload` |
| Frontend not loading | Wrong port/path | Check http://localhost:3000 |

### Validation Commands

```bash
# Quick system check
curl -f http://localhost:11434/api/version     # Ollama
curl -f http://localhost:8000/api/status       # Backend
curl -f http://localhost:3000/chat.html        # Frontend

# All should return success (exit code 0)
```

---
*Complete user journey validation ensures all functional requirements are met*