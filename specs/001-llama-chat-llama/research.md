# Research: Simple Llama Chat Application (FastHTML)

**Date**: 2025-09-14
**Feature**: 001-llama-chat-llama
**Revision**: FastHTML-based architecture

## FastHTML Technology Stack Research

### 1. FastHTML Framework Evaluation

**Decision**: FastHTML with embedded HTMX
**Rationale**:
- **Unified Development**: Single Python file for entire application
- **Minimal Code**: ~150 lines vs ~350 lines with FastAPI approach
- **No JavaScript**: HTMX provides interactivity declaratively
- **Rapid Prototyping**: Perfect for "できるだけコード量がすくない" requirement
- **Learning Curve**: Minimal - just Python and basic HTML concepts

**Alternatives Considered**:
- **FastAPI + Frontend**: More complex setup, requires frontend framework knowledge
- **Django**: Too heavyweight, violates minimal code requirement
- **Flask**: Requires manual setup of frontend integration
- **Streamlit**: Limited routing capabilities, not suitable for multi-page app

**FastHTML Key Features**:
```python
# Component-based HTML generation
def ChatMessage(user_msg, ai_msg):
    return Div(
        P(f"👤 {user_msg}", cls="user-message"),
        P(f"🤖 {ai_msg}", cls="ai-message")
    )

# Built-in HTMX integration
Form(hx_post="/send", hx_target="#messages")

# Automatic route handling
@rt("/chat")
def chat_page():
    return Page("Chat", ChatInterface())
```

### 2. HTMX Integration Patterns

**Decision**: Native HTMX attributes for all interactivity
**Rationale**:
- **No JavaScript Required**: All interactions via HTML attributes
- **Real-time Updates**: `hx-trigger="every 2s"` for live chat
- **Form Handling**: `hx-post` for async form submission
- **Partial Updates**: `hx-target` for specific DOM updates

**HTMX Patterns for Chat Application**:
```python
# Auto-updating message list
Div(id="messages",
    hx_get="/api/messages",
    hx_trigger="every 2s")

# Chat message submission
Form(
    Input(name="message", placeholder="Type message..."),
    Button("Send"),
    hx_post="/api/chat",
    hx_target="#messages",
    hx_swap="beforeend",
    hx_on_submit="this.reset()"
)

# Settings form with instant feedback
Form(
    Select(name="model", ...),
    Button("Save"),
    hx_put="/api/settings",
    hx_target="#status"
)
```

**Alternatives Considered**:
- **WebSocket**: Too complex for simple chat, requires JavaScript
- **Server-Sent Events**: Not necessary with HTMX polling
- **Custom JavaScript**: Against minimal code goal

### 3. FastHTML Component Architecture

**Decision**: Function-based components with composition
**Rationale**:
- **Pythonic**: Natural function composition
- **Reusable**: Easy to compose complex layouts
- **Testable**: Functions can be unit tested
- **Type-Safe**: Python type hints work naturally

**Component Hierarchy**:
```python
# Base components
def ChatMessage(user_input, ai_response, timestamp):
    return Div(...)

def MessageList(messages):
    return Div(*[ChatMessage(**msg) for msg in messages])

# Page components
def ChatPage():
    return Page(
        "Chat",
        Container(
            MessageList(get_recent_messages()),
            ChatInput()
        )
    )

def AdminPage():
    return Page(
        "Admin",
        Container(
            AdminForm(),
            MessageHistory()
        )
    )
```

**Alternatives Considered**:
- **Class-based Components**: More verbose, unnecessary complexity
- **Template Files**: Separate files violate single-file goal
- **JSX-like Syntax**: Would require build step

### 4. Database Integration with FastHTML

**Decision**: SQLAlchemy with FastHTML database helpers
**Rationale**:
- **Familiar ORM**: Standard Python database interface
- **FastHTML Integration**: Built-in database utilities
- **Async Support**: Compatible with FastHTML's async nature
- **PostgreSQL Support**: Direct support for specified requirement

**Database Setup Pattern**:
```python
from fasthtml.common import *
from sqlalchemy import *

# FastHTML database setup
db = Database("postgresql://user:pass@localhost/llamachat")

# Model definition
class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True)
    user_input = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

# Usage in routes
@rt("/api/messages")
def get_messages():
    messages = db.query(ChatMessage).order_by(ChatMessage.created_at.desc()).limit(1000)
    return Div(*[ChatMessage(m.user_input, m.ai_response, m.created_at) for m in messages])
```

**Alternatives Considered**:
- **Raw SQL**: More code, less type safety
- **Other ORMs**: Less ecosystem support with FastHTML
- **SQLite**: Not specified in requirements (PostgreSQL required)

### 5. Ollama API Integration

**Decision**: httpx for async HTTP calls with FastHTML
**Rationale**:
- **Async Support**: Compatible with FastHTML's async nature
- **Simple API**: Similar to requests but async
- **Stream Support**: Can handle streaming responses if needed
- **Connection Pooling**: Built-in for performance

**Ollama Client Pattern**:
```python
import httpx

class OllamaClient:
    def __init__(self, base_url="http://localhost:11434"):
        self.base_url = base_url
        self.client = httpx.AsyncClient()

    async def generate(self, model, prompt, system_prompt=""):
        response = await self.client.post(
            f"{self.base_url}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "system": system_prompt
            }
        )
        return response.json()["response"]

# Usage in routes
ollama = OllamaClient()

@rt("/api/chat", methods=["POST"])
async def send_message(message: str):
    settings = get_settings()
    ai_response = await ollama.generate(
        settings.selected_model,
        message,
        settings.system_prompt
    )
    # Save to database and return HTML
    save_message(message, ai_response)
    return ChatMessage(message, ai_response, datetime.now())
```

### 6. Styling and CSS Strategy

**Decision**: Tailwind CSS via CDN
**Rationale**:
- **No Build Step**: CDN delivery keeps setup simple
- **Utility Classes**: Fast styling without custom CSS
- **FastHTML Compatible**: Classes work directly with `cls` parameter
- **Responsive**: Built-in responsive design

**Styling Pattern**:
```python
def ChatMessage(user_msg, ai_msg):
    return Div(
        P(f"👤 {user_msg}", cls="bg-blue-100 p-3 rounded-lg mb-2"),
        P(f"🤖 {ai_msg}", cls="bg-gray-100 p-3 rounded-lg mb-2"),
        cls="border-b border-gray-200 py-4"
    )

def Layout(title, content):
    return Html(
        Head(
            Title(title),
            Link(href="https://cdn.tailwindcss.com", rel="stylesheet")
        ),
        Body(content, cls="bg-gray-50 min-h-screen")
    )
```

**Alternatives Considered**:
- **Custom CSS**: More code, separate files
- **Bootstrap**: Heavier, requires more setup
- **No CSS**: Poor user experience

### 7. Testing Strategy for FastHTML

**Decision**: pytest with FastHTML TestClient
**Rationale**:
- **Native Support**: FastHTML provides test utilities
- **Route Testing**: Can test full request/response cycle
- **Component Testing**: Python functions are easily testable
- **Integration Testing**: Database + routes together

**Testing Patterns**:
```python
from fasthtml.testing import TestClient

def test_chat_page():
    client = TestClient(app)
    response = client.get("/chat")
    assert response.status_code == 200
    assert "Chat" in response.text

def test_send_message():
    client = TestClient(app)
    response = client.post("/api/chat", data={"message": "Hello"})
    assert response.status_code == 200
    assert "👤 Hello" in response.text
    assert "🤖" in response.text

def test_chat_message_component():
    html = ChatMessage("Hello", "Hi there!", datetime.now())
    assert "👤 Hello" in str(html)
    assert "🤖 Hi there!" in str(html)
```

### 8. Deployment and Development

**Decision**: Single-file deployment with minimal dependencies
**Rationale**:
- **Simplicity**: Single Python file can contain entire app
- **Fast Startup**: No build process required
- **Easy Development**: `python app.py` to start
- **Production Ready**: ASGI compatible with uvicorn

**Development Workflow**:
```bash
# Install dependencies
pip install fasthtml sqlalchemy asyncpg httpx

# Run development server
python app.py

# Run tests
pytest

# Production deployment
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Architecture Comparison

### FastHTML vs FastAPI Comparison

| Feature | FastAPI Approach | FastHTML Approach |
|---------|------------------|-------------------|
| **Total Files** | 8+ files | 2-3 files |
| **Code Lines** | ~350 lines | ~150 lines |
| **Languages** | Python + HTML + JS | Python only |
| **Build Process** | Frontend build + backend | Single command |
| **Learning Curve** | Medium (3 technologies) | Low (Python only) |
| **Real-time Features** | WebSocket/SSE setup | HTMX attributes |
| **Testing Complexity** | Separate frontend/backend | Unified testing |
| **Deployment** | Multiple artifacts | Single file |

### Performance Considerations

**FastHTML Performance Profile**:
- **Server-side Rendering**: Fast initial load, SEO friendly
- **HTMX Updates**: Minimal network traffic for updates
- **Database Queries**: Same as any Python app
- **Memory Usage**: Lower than separate frontend/backend

**Scaling Characteristics**:
- **Single User**: Perfect fit (requirement)
- **Local Deployment**: Optimal for local-only usage
- **Resource Usage**: Minimal (important for local development)

## Risk Assessment

### Potential Risks and Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| FastHTML Learning Curve | Low | Low | Extensive documentation available |
| HTMX Limitations | Low | Medium | Well-established patterns for chat apps |
| Single File Complexity | Medium | Low | Can split into modules if needed |
| Database Connection | Low | High | Standard SQLAlchemy patterns |
| Ollama Integration | Low | Medium | httpx is proven technology |

### Compatibility Considerations

**FastHTML Requirements**:
- Python 3.8+ (✓ using 3.11)
- Modern browsers (✓ HTMX support)
- PostgreSQL drivers (✓ asyncpg)

## Decision Summary

| Component | FastHTML Decision | Code Reduction |
|-----------|-------------------|----------------|
| **Framework** | FastHTML + HTMX | 60% fewer lines |
| **Frontend** | Python components | No JS/HTML files |
| **Database** | SQLAlchemy | Same as before |
| **HTTP Client** | httpx | Same as before |
| **Testing** | pytest + FastHTML | Unified testing |
| **Styling** | Tailwind CDN | No build step |
| **Total Reduction** | | ~57% less code |

## Implementation Readiness

**Phase 1 Deliverables Ready**:
- ✅ Component architecture defined
- ✅ Route structure planned
- ✅ Database integration pattern established
- ✅ HTMX interaction patterns documented
- ✅ Testing strategy defined

**Next Steps (Phase 1)**:
1. Create FastHTML-specific data model documentation
2. Define component contracts for HTMX interactions
3. Create FastHTML quickstart guide
4. Update CLAUDE.md with FastHTML context

---
*FastHTML architecture achieves minimal code requirement while maintaining full functionality*