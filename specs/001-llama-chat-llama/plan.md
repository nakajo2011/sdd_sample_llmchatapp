# Implementation Plan: Simple Llama Chat Application (FastHTML)

**Branch**: `001-llama-chat-llama` | **Date**: 2025-09-14 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-llama-chat-llama/spec.md`

## Execution Flow (/plan command scope)
```
1. Load feature spec from Input path
   → ✓ Loaded spec.md successfully
2. Fill Technical Context (scan for NEEDS CLARIFICATION)
   → Project Type detected: single (FastHTML unifies frontend+backend)
   → Structure Decision: Option 1 (Single project with FastHTML)
3. Evaluate Constitution Check section below
   → No violations found for simplified FastHTML approach
   → Update Progress Tracking: Initial Constitution Check
4. Execute Phase 0 → research.md
   → FastHTML + HTMX architecture researched
5. Execute Phase 1 → contracts, data-model.md, quickstart.md, CLAUDE.md
6. Re-evaluate Constitution Check section
   → No new violations - single project simplifies architecture
   → Update Progress Tracking: Post-Design Constitution Check
7. Plan Phase 2 → Describe task generation approach (DO NOT create tasks.md)
8. STOP - Ready for /tasks command
```

**IMPORTANT**: The /plan command STOPS at step 7. Phases 2-4 are executed by other commands:
- Phase 2: /tasks command creates tasks.md
- Phase 3-4: Implementation execution (manual or via tools)

## Summary
Simple Llama chat application built with FastHTML - a unified Python framework that handles both frontend and backend in a single application. Uses PostgreSQL for persistence, communicates with Ollama REST API, supports model selection (llama3.2:3b, qwen3:8b) and system prompt configuration. HTMX provides interactive features without JavaScript. Single-file architecture with separate routes for /admin and /chat functionality.

## Technical Context
**Language/Version**: Python 3.11
**Primary Dependencies**: FastHTML, SQLAlchemy, httpx, HTMX (embedded), Tailwind CSS (CDN), Alembic (from Stage 4)
**Storage**: PostgreSQL (specified in requirements)
**Testing**: pytest with FastHTML test utilities
**Target Platform**: Linux server (local deployment)
**Project Type**: single (FastHTML unifies frontend+backend)
**Performance Goals**: Display latest 100 messages (updated from 1000)
**Constraints**: Minimal complexity with proper separation (~195 lines total), simple structure
**Scale/Scope**: Single-user local deployment

### Database Migration Management (Alembic)

**Migration Strategy**: Manual execution by developers (no auto-migration)
**Version Control**: Alembic auto-generated revision IDs with descriptive messages
**Rollback Policy**: Forward-only migrations (no downgrades, mistakes are fixed with new migrations)

#### Development Environment Setup (Stage 4+)
```bash
# First-time setup (Stage 4)
alembic init alembic
alembic revision --autogenerate -m "Initial migration: ServerSettings table"
alembic upgrade head

# Subsequent stages
alembic revision --autogenerate -m "Add system_prompt column to ServerSettings"  # Stage 5
alembic upgrade head

alembic revision --autogenerate -m "Add selected_model column to ServerSettings"  # Stage 6
alembic upgrade head

alembic revision --autogenerate -m "Add ChatMessage table"  # Stage 7
alembic upgrade head
```

#### Migration File Naming Convention
- Alembic auto-generates: `{revision_id}_{message_slug}.py`
- Example: `a3b4c5d6e7f8_add_chatmessage_table.py`
- Revision IDs ensure uniqueness and ordering

#### Migration Message Format
- English, verb-first, descriptive
- Examples:
  - "Add ChatMessage table"
  - "Add system_prompt column to ServerSettings"
  - "Create initial ServerSettings table"

#### Database URL Configuration
```python
# alembic.ini or env.py
sqlalchemy.url = postgresql://user:password@localhost/llamachat
```

### FastHTML Architecture Benefits

#### **Unified Development Experience**
- **Single Language**: Python for both frontend and backend logic
- **Single File**: Complete application in ~150 lines
- **No Build Step**: Direct Python-to-HTML generation
- **No JavaScript**: HTMX handles all interactivity

#### **FastHTML + HTMX Feature Set**
```python
# Real-time chat updates without JavaScript
Div(id="messages", hx_get="/messages", hx_trigger="every 2s")

# Form submission without page reload
Form(hx_post="/send", hx_target="#messages", hx_swap="beforeend")

# Instant settings updates
Button("Save", hx_put="/settings", hx_target="#status")
```

### Comparison with Previous FastAPI Plan

| Aspect | FastAPI Plan | FastHTML Plan |
|--------|--------------|---------------|
| **Files** | 8+ files | 1-2 files |
| **Languages** | Python + HTML + JS | Python only |
| **Code Lines** | ~350 lines | ~150 lines |
| **Build Process** | Multiple steps | Single command |
| **Frontend Complexity** | Alpine.js + Tailwind | HTMX + Python components |
| **Learning Curve** | Medium | Minimal |

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Simplicity**:
- Projects: 1 (FastHTML app) ✓ (max 3)
- Using framework directly? Yes (FastHTML native components) ✓
- Single data model? Yes (SQLAlchemy models) ✓
- Avoiding patterns? Yes (no unnecessary abstractions) ✓

**Architecture**:
- EVERY feature as library? Simplified to single app for minimal code requirement
- Libraries listed: N/A (monolithic FastHTML app)
- CLI per library: Web-based admin interface
- Library docs: README.md planned

**Testing (NON-NEGOTIABLE)**:
- RED-GREEN-Refactor cycle enforced? Yes ✓
- Git commits show tests before implementation? Yes ✓
- Order: Contract→Integration→E2E→Unit strictly followed? Yes ✓
- Real dependencies used? Yes (PostgreSQL, Ollama) ✓
- Integration tests for: Routes, DB operations, HTMX interactions ✓
- FORBIDDEN: Implementation before test ✓

**Observability**:
- Structured logging included? Yes (Python logging) ✓
- Frontend logs → backend? Yes (server-side rendering) ✓
- Error context sufficient? Yes ✓

**Versioning**:
- Version number assigned? 0.1.0 ✓
- BUILD increments on every change? Yes ✓
- Breaking changes handled? N/A (initial version) ✓

## Project Structure

### Documentation (this feature)
```
specs/001-llama-chat-llama/
├── plan.md              # This file (/plan command output)
├── research.md          # Phase 0 output (/plan command)
├── data-model.md        # Phase 1 output (/plan command)
├── quickstart.md        # Phase 1 output (/plan command)
├── contracts/           # Phase 1 output (/plan command)
└── tasks.md             # Phase 2 output (/tasks command - NOT created by /plan)
```

### Source Code (repository root)
```
# Single Responsibility Principle based structure
src/
├── app.py              # FastHTML app initialization and startup (~25 lines)
├── routes.py           # Route handlers only (~40 lines)
├── components.py       # FastHTML UI components (~35 lines)
├── services.py         # Business logic layer (~30 lines)
├── models.py           # SQLAlchemy models (~25 lines)
├── database.py         # Database connection and setup (~20 lines)
└── ollama_client.py    # Ollama API integration (~20 lines)

tests/
├── test_routes.py      # Route testing (~30 lines)
├── test_components.py  # Component rendering tests (~25 lines)
├── test_services.py    # Business logic tests (~25 lines)
├── test_integration.py # End-to-end integration tests (~30 lines)
└── test_units.py       # Unit testing (~15 lines)

requirements.txt        # Dependencies (~6 items)
README.md              # Setup instructions
docker-compose.yml     # PostgreSQL setup
```

**Structure Decision**: Single project with Single Responsibility Principle
- Each file has one clear purpose and responsibility
- Total: ~195 lines (still minimal, but properly separated)
- Easy to test each layer independently
- Clear separation of concerns

## Phase 0: FastHTML Research & Decisions

### Research Tasks Completed:

1. **FastHTML Framework Evaluation**
   - Decision: FastHTML with HTMX
   - Rationale: Minimal code, unified Python development, no JavaScript needed
   - Alternatives: FastAPI+frontend (more complex), Django (overkill)

2. **Component Architecture Pattern**
   - Decision: Function-based components
   - Rationale: Python functions generate HTML naturally
   - Alternatives: Class-based (more verbose), Templates (separate files)

3. **Database Integration with FastHTML**
   - Decision: SQLAlchemy with FastHTML database utilities
   - Rationale: Familiar ORM, async support, FastHTML compatibility
   - Alternatives: Raw SQL (more code), ORM alternatives (less support)

4. **HTMX Integration Patterns**
   - Decision: Built-in HTMX attributes for interactivity
   - Rationale: No JavaScript required, declarative approach
   - Alternatives: Custom JavaScript (against minimal code goal)

5. **Route Organization**
   - Decision: Functional routing with decorators
   - Rationale: FastHTML standard, minimal boilerplate
   - Alternatives: Class-based views (more verbose)

**Output**: research.md with FastHTML-specific technology decisions

## Phase 1: FastHTML Design & Contracts
*Prerequisites: research.md complete*

### FastHTML Components to Create:

1. **ChatMessage Component**
```python
def ChatMessage(user_msg, ai_msg, timestamp):
    return Div(
        P(f"👤 {user_msg}", cls="user-message"),
        P(f"🤖 {ai_msg}", cls="ai-message"),
        P(timestamp.strftime("%H:%M"), cls="timestamp"),
        cls="message-pair border-b py-2"
    )
```

2. **AdminForm Component**
```python
def AdminForm(settings):
    return Form(
        Label("Ollama Endpoint:"),
        Input(name="endpoint", value=settings.endpoint_url),
        Label("Model:"),
        Select(
            Option("llama3.2:3b", selected=settings.selected_model=="llama3.2:3b"),
            Option("qwen3:8b", selected=settings.selected_model=="qwen3:8b"),
            name="model"
        ),
        Button("Save", type="submit"),
        hx_put="/api/settings",
        hx_target="#status"
    )
```

### FastHTML Routes to Implement:

1. **Page Routes**
   - GET `/` → Redirect to `/chat`
   - GET `/chat` → Chat interface page
   - GET `/admin` → Admin interface page

2. **API Routes (HTMX endpoints)**
   - GET `/api/messages` → HTML fragments for message list (latest 1000 messages)
   - POST `/api/chat` → HTML fragment for new message
   - GET `/api/settings` → HTML fragment for settings form
   - PUT `/api/settings` → HTML fragment for save confirmation
   - GET `/api/status` → HTML fragment for connection status

### Data Models (Same as before):
1. **ChatMessage**: id, user_input, ai_response, timestamp
2. **ServerSettings**: id, endpoint_url, selected_model, system_prompt

### FastHTML Testing Strategy:
- Route tests using FastHTML test client
- HTMX interaction tests
- Database integration tests
- Component rendering tests

**Output**: data-model.md, /contracts/*, failing tests, quickstart.md, CLAUDE.md

## Phase 2: Incremental Implementation Strategy
*This section describes what the /tasks command will do - DO NOT execute during /plan*

**Incremental Development Approach**:
Tasks will be generated to build the application incrementally, starting with the absolute minimum and gradually adding features.

### Stage 1: Docker Development Environment (1 hour)
**Application**: Docker Compose + FastHTML + Tailwind CSS environment setup

#### Stage 1 Complete Application Specification

**Functional Requirements (Stage 1)**:
- **S1-FR-001**: Docker Compose configuration with Python 3.11 container for FastHTML app
- **S1-FR-002**: PostgreSQL service container with persistent volume
- **S1-FR-003**: Environment variables configuration for database connection
- **S1-FR-004**: FastHTML application serving on port 8000 (mapped to host)
- **S1-FR-005**: Tailwind CSS via CDN included in base HTML template
- **S1-FR-006**: Hello World page at `/` route displaying "🦙 Llama Chat - Development Environment Ready"
- **S1-FR-007**: Hot reload enabled for development (volume mount for source code)

**User Stories (Stage 1)**:
- As a developer, I can run `docker compose up` to start the entire development environment
- As a developer, I can access http://localhost:8000 and see the Hello World page
- As a developer, I can modify code and see changes without rebuilding containers
- As a developer, I have PostgreSQL ready for future database operations

**Acceptance Criteria (Stage 1)**:
- `docker compose up` starts both app and database containers
- GET `/` returns 200 with styled Hello World page (Tailwind CSS working)
- PostgreSQL is accessible from app container
- Source code changes reflect immediately (hot reload)
- Containers restart automatically on failure
- Docker volumes persist database data

**Test Requirements (Stage 1)**:
- No tests required (environment setup only)
- Manual verification: `docker compose up` and browser check

**User Can**: Start complete development environment with single command
**Validation**: Browser shows styled Hello World page at localhost:8000

### Stage 2: Static Website (2 hours)
**Application**: Simple 2-page static website

#### Stage 3 Complete Application Specification

**Functional Requirements (Stage 2)**:
- **S2-FR-001**: System must serve `/` route that redirects to `/chat`
- **S2-FR-002**: System must serve `/chat` route with static chat interface mockup
- **S2-FR-003**: System must serve `/admin` route with static admin interface mockup
- **S2-FR-004**: Both pages must have navigation links to switch between `/chat` and `/admin`
- **S2-FR-005**: Chat page must display mockup showing: message input field, send button, message history area
- **S2-FR-006**: Admin page must display mockup showing: basic admin interface placeholder (no specific fields yet)
- **S2-FR-007**: All pages must have consistent HTML structure with Tailwind CSS classes

**User Stories (Stage 1)**:
- As a user, I can visit `/chat` and see a chat interface layout
- As a user, I can visit `/admin` and see an admin settings layout
- As a user, I can click navigation links to switch between pages
- As a user, I can see what the final application interface will look like

**Acceptance Criteria (Stage 1)**:
- GET `/` returns 302 redirect to `/chat`
- GET `/chat` returns 200 with HTML containing: input field, send button, messages area, admin link
- GET `/admin` returns 200 with HTML containing: admin interface placeholder, chat link
- Navigation links work bidirectionally
- All pages render without errors in browser
- HTML is valid and semantic

**Test Requirements (Stage 1)**:
- Route tests for all three endpoints
- HTML content validation tests
- Navigation link functionality tests
- Response status code tests
- No database or external API calls

**User Can**: Navigate between two pages and see the intended UI structure
**Validation**: Functional website that shows what the final app will look like

### Stage 3: Echo Chat App (2 hours)
**Application**: Simple echo chat (no persistence, no settings)

#### Stage 3 Complete Application Specification

**Functional Requirements (Stage 2)**:
- **S2-FR-001**: All Stage 1 requirements must continue to work
- **S2-FR-002**: Chat page must have working form with message input and submit button
- **S2-FR-003**: Form submission must echo user input back as AI response immediately
- **S2-FR-004**: Messages must display in chat format: "👤 [user message]" and "🤖 [echoed message]"
- **S2-FR-005**: Form must clear after submission
- **S2-FR-006**: Multiple messages must stack in chronological order on same page during session
- **S2-FR-007**: Page reload/refresh must clear all conversation history (no persistence)
- **S2-FR-008**: Admin page remains static mockup (no functionality yet)

**User Stories (Stage 2)**:
- As a user, I can type a message in the chat input field
- As a user, I can click send button or press enter to submit message
- As a user, I can see my message displayed as user message
- As a user, I can see the echoed response displayed as AI message
- As a user, I can send multiple messages and see conversation flow during same page session
- As a user, I understand that refreshing the page will start a new conversation

**Acceptance Criteria (Stage 2)**:
- POST `/chat` accepts form data with 'message' field
- Response displays both user input and echoed response on same page
- Messages display with correct user/AI formatting and icons
- Form clears after successful submission
- Multiple message exchanges stack visibly on same page
- Page refresh/reload clears all conversation history (starts fresh)
- Admin page functionality unchanged from Stage 1
- All navigation still works

**Test Requirements (Stage 2)**:
- Form submission tests (POST /chat)
- Message echo functionality tests
- Message formatting tests
- Multiple message conversation tests (same page session)
- Form clearing after submission tests
- Page refresh conversation reset tests
- No persistence verification tests
- Regression tests for Stage 2 functionality

**User Can**: Type messages and see them echoed back instantly
**Validation**: Working chat interface that responds to user input

### Stage 4: Basic AI Chat App (2 hours)
**Application**: Simple AI chat with fixed model

#### Stage 3 Complete Application Specification

**Functional Requirements (Stage 3)**:
- **S3-FR-001**: All Stage 1 navigation requirements must continue to work
- **S3-FR-002**: Admin page must have working form to save Ollama endpoint URL
- **S3-FR-003**: Admin page must display current saved endpoint URL when loaded
- **S3-FR-004**: Admin settings must persist in PostgreSQL database (ServerSettings table) with Alembic migration management
- **S3-FR-004-A**: Initialize Alembic configuration and create initial migration for ServerSettings table
- **S3-FR-005**: Chat page must check if endpoint is configured before displaying chat interface
- **S3-FR-006**: If no endpoint configured, chat page must show full-screen error: "Please configure Ollama endpoint in admin panel" (no chat form displayed)
- **S3-FR-007**: If endpoint configured, chat page must display normal chat interface with working form
- **S3-FR-008**: Chat form submission must connect to Ollama API using standard Ollama REST API format
- **S3-FR-009**: Ollama API calls must use fixed model "llama3.2:3b" and empty system prompt ""
- **S3-FR-010**: Chat must display real AI responses instead of echo
- **S3-FR-011**: If Ollama connection fails, must show error: "Cannot connect to Ollama server"
- **S3-FR-012**: Messages reset on page reload (no persistence yet)

**User Stories (Stage 3)**:
- As an admin, I can enter Ollama endpoint URL and save it to database
- As an admin, I can see my previously saved endpoint URL loaded from database
- As a user, I see a clear full-screen error message if endpoint not configured
- As a user, I can access chat interface only when endpoint is configured
- As a user, I can chat with real AI when endpoint is configured
- As a user, I get clear error if Ollama server is unreachable
- As a user, I see AI responses from llama3.2:3b model using standard Ollama API

**Acceptance Criteria (Stage 3)**:
- Database contains ServerSettings table with endpoint_url column
- POST `/admin` saves endpoint URL to database and returns success
- GET `/admin` loads and shows current saved endpoint from database in form
- GET `/chat` without configured endpoint shows full-screen error (no chat interface)
- GET `/chat` with configured endpoint shows normal chat interface
- POST `/chat` calls Ollama API using standard format: POST {endpoint}/api/generate
- Ollama API request format: {"model": "llama3.2:3b", "prompt": "user_message", "system": ""}
- Real AI responses display in chat (not echo)
- Connection failures show appropriate error messages
- Page reload clears chat history (messages still not persisted)

**Test Requirements (Stage 3)**:
- Database setup and ServerSettings table creation tests
- Admin endpoint configuration and database save tests
- Settings persistence and load tests from database
- Chat page conditional display tests (error vs normal interface)
- Full-screen error display tests for unconfigured endpoint
- Ollama API integration tests with standard API format
- AI response formatting tests
- Connection failure error handling tests
- Regression tests for Stage 2-3 functionality

**User Can**: Configure Ollama endpoint and chat with AI using llama3.2:3b
**Validation**: Real AI responses with basic endpoint configuration

### Stage 5: System Prompt Chat App (2 hours)
**Application**: AI chat with customizable behavior

#### Stage 4 Complete Application Specification

**Functional Requirements (Stage 4)**:
- **S4-FR-001**: All Stage 3 requirements must continue to work (including error handling)
- **S4-FR-002**: Database migration to add system_prompt column to existing ServerSettings table (TEXT type, NULL default, no character limit)
- **S4-FR-003**: Admin page must add system prompt text area field below endpoint URL field
- **S4-FR-004**: Admin page must always save both endpoint URL and system prompt together (overwrite existing record)
- **S4-FR-005**: Admin page must validate endpoint URL is not empty (required field)
- **S4-FR-006**: If endpoint URL is empty, show validation error: "Endpoint URL is required"
- **S4-FR-007**: Admin page must display current saved values when loaded from database
- **S4-FR-008**: Chat must use saved system prompt when calling Ollama API
- **S4-FR-009**: If system_prompt is NULL or empty, must use empty string "" in API call (no error)
- **S4-FR-010**: System prompt changes must affect immediately after save (next message)
- **S4-FR-011**: Messages still reset on page reload (no persistence yet)

**User Stories (Stage 4)**:
- As an admin, I can configure both endpoint and system prompt in same form
- As an admin, I can see my previously saved endpoint and system prompt loaded from database
- As an admin, I must provide endpoint URL (cannot save with empty endpoint)
- As an admin, I can leave system prompt empty and it will use default empty string
- As an admin, every save overwrites both fields even if only one changed
- As a user, I can see AI behaves differently with different system prompts
- As a user, I can have AI respond as different characters/roles
- As a user, I still see full-screen error if endpoint not configured (Stage 3 behavior)

**Acceptance Criteria (Stage 4)**:
- ServerSettings table has system_prompt column (TEXT type, NULL default, no length limit)
- Admin form has endpoint URL field (required) and system prompt text area (optional)
- Admin form shows both current values loaded from database
- POST `/admin` validates endpoint URL is not empty before saving
- If endpoint URL empty, returns validation error without saving
- POST `/admin` always updates both endpoint_url and system_prompt together
- GET `/admin` loads both values from same database record
- Ollama API calls use format: {"model": "llama3.2:3b", "prompt": "msg", "system": "saved_prompt_or_empty"}
- Empty/NULL system prompt results in system: "" in API call (no error)
- System prompt changes take effect immediately after save
- Chat page still shows full-screen error if endpoint not configured (Stage 3 behavior)

**Test Requirements (Stage 4)**:
- Database migration test (system_prompt TEXT column addition with NULL default)
- Admin form validation tests (endpoint URL required)
- Error message display test when endpoint URL is empty
- Combined endpoint + system prompt saving tests (always together)
- System prompt saving and loading tests with existing endpoint
- Empty/NULL system prompt handling tests (defaults to "")
- Very long system prompt test (no character limit)
- Ollama API call format tests with system prompt
- AI behavior variation tests with different prompts
- Stage 5 error handling regression tests (endpoint not configured)
- All Stage 4 functionality regression tests

**User Can**: Customize AI behavior and personality through system prompts
**Validation**: System prompt changes affect AI responses and behavior

### Stage 6: Multi-Model Chat App (2 hours)
**Application**: AI chat with model selection

#### Stage 5 Complete Application Specification

**Functional Requirements (Stage 5)**:
- **S5-FR-001**: All Stage 4 requirements must continue to work (including error handling)
- **S5-FR-002**: Database migration to add selected_model column to existing ServerSettings table (VARCHAR(255) type, default "llama3.2:3b") using Alembic migration tool
- **S5-FR-002-A**: Developer must run `alembic upgrade head` command when deploying Stage 5 application
- **S5-FR-002-B**: Migration must automatically populate existing records with "llama3.2:3b" as default value
- **S5-FR-003**: Admin page must add model selection dropdown below endpoint URL field, above system prompt field
- **S5-FR-004**: Model dropdown must have exactly 2 options: "llama3.2:3b" and "qwen3:8b" (no empty option)
- **S5-FR-005**: Admin page must always save all three fields together: endpoint URL, selected model, and system prompt
- **S5-FR-006**: Admin page must validate endpoint URL is not empty and selected_model is not empty (both required fields)
- **S5-FR-007**: Admin page must display current saved values when loaded from database (model dropdown shows saved selected_model)
- **S5-FR-008**: Chat must read selected_model from database on every message and use it in Ollama API call (no caching)
- **S5-FR-009**: If selected_model is NULL, must use default "llama3.2:3b" in API call
- **S5-FR-010**: Model changes take effect immediately after save (next message uses new model)
- **S5-FR-011**: Messages still reset on page reload (no persistence yet)
- **S5-FR-012**: If selected model does not exist on Ollama server, display standard Ollama error message (no special model validation)
- **S5-FR-013**: If endpoint URL or selected_model is empty during save, show validation error: "Endpoint URL and Model selection are required"

**User Stories (Stage 5)**:
- As an admin, I can configure endpoint, model selection, and system prompt in same form
- As an admin, I can see my previously saved endpoint, model, and system prompt loaded from database
- As an admin, I must provide endpoint URL and model selection (cannot save with empty required fields)
- As an admin, I see validation error if I try to save without endpoint URL or model selection
- As an admin, every save overwrites all three fields together
- As a user, I can see AI behaves differently with different models
- As a user, I can compare llama3.2:3b vs qwen3:8b responses
- As a user, I still see full-screen error if endpoint not configured (Stage 3 behavior)
- As a user, I see standard error message if selected model is not available on Ollama server

**Acceptance Criteria (Stage 5)**:
- ServerSettings table has selected_model column (VARCHAR(255) type, default "llama3.2:3b")
- Existing Stage 4 records have selected_model populated with "llama3.2:3b" after migration
- Admin form has 3 fields in order: endpoint URL (required), model dropdown (required), system prompt (optional)
- Model dropdown shows exactly 2 options with no empty/placeholder option
- Model dropdown shows current saved selected_model as selected option when form loads
- Admin form shows all three current values loaded from database
- POST `/admin` validates both endpoint URL and selected_model are not empty before saving
- If either endpoint URL or selected_model is empty, returns validation error without saving
- POST `/admin` always updates all three fields: endpoint_url, selected_model, system_prompt
- GET `/admin` loads all three values from same database record
- Ollama API calls use format: {"model": "saved_selected_model", "prompt": "msg", "system": "saved_prompt_or_empty"}
- NULL selected_model defaults to "llama3.2:3b" in API call
- Model changes take effect immediately after save (chat reads latest settings from DB)
- Chat page still shows full-screen error if endpoint not configured (Stage 3 behavior)
- Ollama API errors (including model not found) display as standard error messages without special handling

**Test Requirements (Stage 5)**:
- Alembic migration test (selected_model VARCHAR(255) column addition with default "llama3.2:3b")
- Migration test for existing records (all existing records have selected_model = "llama3.2:3b" after `alembic upgrade head`)
- Alembic configuration test (migration files are properly generated)
- Model dropdown UI tests (exactly 2 options, no empty option)
- All three fields saving and loading tests together
- Model selection persistence tests
- Ollama API call format tests with different selected models
- AI behavior variation tests between llama3.2:3b and qwen3:8b (immediate reflection after save)
- NULL selected_model handling tests (defaults to "llama3.2:3b")
- Ollama model availability error handling tests (standard error display)
- Admin form validation tests (both endpoint URL and selected_model required)
- Validation error message tests for empty endpoint URL or selected_model
- Stage 5 error handling regression tests (endpoint required validation)
- All Stage 4-5 functionality regression tests

### Stage 7: Persistent Chat App (2-3 hours)
**Application**: AI chat with conversation history and HTMX interactivity

#### Stage 6 Complete Application Specification

**Functional Requirements (Stage 6)**:
- **S6-FR-001**: All Stage 5 requirements must continue to work (model selection, system prompt, endpoint configuration)
- **S6-FR-002**: Database migration to add ChatMessage table with user_input (TEXT), ai_response (TEXT), created_at (TIMESTAMP)
- **S6-FR-003**: Chat form submission must use HTMX for non-blocking async communication with loading indicator
- **S6-FR-004**: Messages must be saved to database only after successful AI response reception
- **S6-FR-005**: If AI returns error or database save fails, show error message and allow chat continuation without saving
- **S6-FR-006**: Chat page must display latest 100 message pairs in standard chat format (old messages top, new messages bottom)
- **S6-FR-007**: Messages must persist across page reloads and application restarts
- **S6-FR-008**: Admin page must add message history section with 10 messages per page pagination (page numbers)
- **S6-FR-009**: Admin page pagination must start from oldest messages (page 1 = oldest 10 messages)
- **S6-FR-010**: Admin settings form must use HTMX for auto-save on input completion (no save button, visual feedback on save success)

**User Stories (Stage 6)**:
- As a user, I can send messages with visual loading feedback during AI processing
- As a user, I can see my conversation history preserved across browser sessions
- As a user, I can continue chatting even when errors occur (no conversation interruption)
- As a user, I see the latest 100 message pairs in familiar chat interface format
- As an admin, I can browse all message history with convenient pagination
- As an admin, I can modify settings seamlessly without manual saving

**Acceptance Criteria (Stage 6)**:
- ChatMessage table exists with user_input (TEXT), ai_response (TEXT), created_at (TIMESTAMP)
- Chat form shows loading indicator during AI request processing
- Messages save to database only after AI response success
- Error handling allows continued conversation without saving failed exchanges
- Chat page displays maximum 100 message pairs ordered by timestamp (oldest first in display)
- Page reload preserves all conversation history
- Admin page shows paginated message history (10 per page, numbered pages, starts with oldest)
- Admin settings auto-save on input blur/change with success feedback
- All Stage 5 functionality (model selection, system prompts) continues working

**Test Requirements (Stage 6)**:
- ChatMessage table creation and schema validation tests
- HTMX chat form submission with loading state tests
- Message persistence after successful AI response tests
- Error handling tests (AI failure, database failure, conversation continuation)
- 100-message limit enforcement and display order tests
- Message history survival across application restart tests
- Admin pagination functionality tests (navigation, page boundaries)
- Admin auto-save functionality and feedback tests
- Stage 6 regression tests (model selection, system prompts)

**User Can**: Chat with persistent history, seamless admin configuration, graceful error handling
**Validation**: Conversations persist indefinitely with excellent user experience

## PoC Completion - Stage 7 Final

**Stage 7 represents the complete PoC (Proof of Concept)**:
- All core functionality working (chat, settings, history)
- Database persistence with proper migration management
- HTMX interactivity for enhanced user experience
- Comprehensive feature set meeting all original requirements (FR-001 to FR-014)

**PoC Success Criteria Met**:
- ✅ FastHTML + Ollama + PostgreSQL integration proven
- ✅ Model selection and system prompt configuration working
- ✅ Message persistence and history management implemented
- ✅ Admin interface with auto-save and pagination functional
- ✅ Error handling for common failure scenarios
- ✅ Interactive chat experience with loading indicators

**Stage Design Principles**:
- **Complete Applications**: Each stage produces a fully functional standalone app
- **Clear User Value**: Each stage enables specific user capabilities
- **Replaceable Components**: Previous stage functionality can be completely replaced
- **Incremental Complexity**: Each stage adds one major capability
- **Independent Validation**: Each app can be tested and demonstrated separately

**Benefits of Application-Focused Approach**:
- **Working Software**: Always have a deployable application
- **Clear Progress**: Each stage represents a complete feature set
- **Flexible Development**: Can stop at any stage with working software
- **Easy Demonstration**: Each stage can be shown to stakeholders
- **Reduced Risk**: Always have a fallback working version

**Development Flow - PoC Feature Addition**:
1. **Docker Env** → **Static Website** → **Echo Chat** → **Basic AI** → **System Prompt** → **Multi-Model** → **Persistent PoC Complete**
2. Each stage adds ONE key capability to the previous stage
3. Previous functionality may be replaced (echo → AI, fixed model → selectable model)

**Key Feature Progression**:
- **Stage 1**: Docker environment (development setup)
- **Stage 2**: Static mockups (UI structure)
- **Stage 3**: Echo functionality (form handling)
- **Stage 4**: AI integration (Ollama API, Alembic init)
- **Stage 5**: Custom behavior (system prompts)
- **Stage 6**: Model flexibility (model selection)
- **Stage 7**: Data persistence (complete PoC with history)

**Each Stage Focus**:
- **Single Feature Addition**: Only one major capability per stage
- **Working Application**: Each stage is fully functional standalone
- **Incremental Complexity**: Minimal complexity increase per stage
- **TDD Implementation**: Every stage follows strict Test-Driven Development

## Test-Driven Development (TDD) Process

### TDD Methodology - RED-GREEN-REFACTOR Cycle

**MANDATORY for every task in every stage:**

#### 1. RED Phase (Write Failing Test)
- Write test first before any implementation code
- Test must fail initially (red state)
- Test describes exact behavior expected
- Use FastHTML TestClient for route testing
- Use pytest for unit testing

#### 2. GREEN Phase (Make Test Pass)
- Write minimal implementation to make test pass
- Focus only on making the test green
- No optimization or extra features
- Implementation can be "ugly" but functional

#### 3. REFACTOR Phase (Improve Code)
- Clean up implementation code
- Improve structure, naming, readability
- All tests must remain green during refactor
- No behavior changes, only code quality improvements

### TDD Implementation Per Stage Type

#### **Route Testing (FastHTML)**
```python
# RED: Write failing test first
def test_chat_page_displays():
    client = TestClient(app)
    response = client.get("/chat")
    assert response.status_code == 200
    assert "Chat Interface" in response.text

# GREEN: Implement minimal route
@rt("/chat")
def chat_page():
    return Html(Body(H1("Chat Interface")))

# REFACTOR: Improve structure
def chat_page():
    return Page("Chat", ChatInterface())
```

#### **Database Testing**
```python
# RED: Write failing test first
def test_save_message_to_database():
    message = save_chat_message("Hello", "Hi there!")
    assert message.id is not None
    assert message.user_input == "Hello"
    assert message.ai_response == "Hi there!"

# GREEN: Implement minimal function
def save_chat_message(user_input, ai_response):
    message = ChatMessage(user_input=user_input, ai_response=ai_response)
    db.session.add(message)
    db.session.commit()
    return message

# REFACTOR: Add error handling and validation
```

#### **Component Testing**
```python
# RED: Write failing test first
def test_chat_message_component():
    html = ChatMessage("Hello", "Hi!", datetime.now())
    html_str = str(html)
    assert "👤 Hello" in html_str
    assert "🤖 Hi!" in html_str

# GREEN: Implement minimal component
def ChatMessage(user_msg, ai_msg, timestamp):
    return Div(
        P(f"👤 {user_msg}"),
        P(f"🤖 {ai_msg}")
    )

# REFACTOR: Add styling and structure
```

### TDD Task Structure (Every Task)

**Each task MUST follow this exact order:**

1. **Write Test**: Create test that describes expected behavior (MUST fail initially)
2. **Confirm RED**: Verify test fails for correct reason
3. **Implement**: Write minimal code to pass the test
4. **Run All Tests**: Execute complete test suite
5. **Debug Failures**: If any test fails, investigate and fix
6. **Achieve GREEN**: All tests must pass before proceeding
7. **Refactor**: Clean up code while maintaining green state
8. **Final Validation**: Confirm all tests still pass after refactor

**CRITICAL**: Steps 4-6 may repeat multiple times until all tests pass

### TDD Fundamental Process (MANDATORY)

**STRICT ADHERENCE REQUIRED - NO EXCEPTIONS**

#### Step-by-Step TDD Process (Every Single Task)

1. **Write Test First**
   - Always write test before any implementation code
   - Test must describe exact expected behavior from specification
   - No implementation code exists yet

2. **Confirm Test Fails**
   - Run the new test and confirm it fails (RED state)
   - If test passes immediately, the test is invalid - rewrite it
   - Failure reason should be "implementation not found" or "expected behavior missing"

3. **Implement to Specification**
   - Write minimal code to make the new test pass
   - Follow specification requirements exactly
   - Focus only on making the test green

4. **Run ALL Tests**
   - Execute complete test suite (new test + all existing tests)
   - Every single test must pass (GREEN state for all)
   - No red tests allowed

5. **Investigate Test Failures**
   - If ANY test fails, immediately investigate root cause
   - Determine if issue is in:
     - **Test code** (incorrect test expectations)
     - **Implementation** (incorrect logic or bugs)
     - **Specification understanding** (misinterpretation)

6. **Fix All Issues**
   - Correct test code if test expectations were wrong
   - Fix implementation if logic errors exist
   - Clarify specification if requirements were misunderstood
   - Repeat until ALL tests pass

7. **Gate: 100% Test Success**
   - **BLOCKING REQUIREMENT**: All tests must pass before next task
   - No exceptions, no "temporary failures"
   - No proceeding to next task with failing tests

### TDD Enforcement Rules

- **NO implementation before tests** - 違反時は作業やり直し
- **Tests must fail first** - Red state confirmation required
- **Complete test suite must pass** - 100% pass rate before next task
- **One test at a time** - Focus on single behavior
- **Minimal implementation** - Just enough to pass
- **Investigation required for failures** - Root cause analysis mandatory
- **Real dependencies** - Use actual PostgreSQL and test Ollama connection

### Task Progression Rules

**TASK COMPLETION CRITERIA**:
```bash
# This command must return success (exit code 0) before next task:
pytest -v
# Expected output: "=== X passed, 0 failed in Y.YYs ==="
```

**INVALID PROGRESSION**:
- ❌ "Tests will be fixed later"
- ❌ "Implementation works, test needs adjustment"
- ❌ "Skip failing test for now"
- ❌ "Move to next task with known failures"

**VALID PROGRESSION**:
- ✅ All tests pass (green)
- ✅ New functionality works as specified
- ✅ No regression in existing features
- ✅ Implementation meets specification exactly

### Stage-Specific TDD Patterns

- **Stage 1-2**: Route and component tests
- **Stage 3**: API integration tests with Ollama
- **Stage 4-5**: Configuration and settings tests
- **Stage 6**: Database persistence tests
- **Stage 7**: Performance and query tests
- **Stage 8**: End-to-end user experience tests

**Estimated Output**: 18-24 numbered, ordered TDD-driven tasks in tasks.md organized by 8 application stages

**IMPORTANT**: This phase is executed by the /tasks command, NOT by /plan

## Phase 3+: Future Implementation
*These phases are beyond the scope of the /plan command*

**Phase 3**: Task execution (/tasks command creates tasks.md)
**Phase 4**: Implementation (execute tasks.md following constitutional principles)
**Phase 5**: Validation (run tests, execute quickstart.md, performance validation)

## Complexity Tracking
*No violations - FastHTML approach significantly simplifies architecture*

**Simplifications Achieved with FastHTML + Incremental Approach**:
- Eliminated frontend/backend separation complexity
- Removed JavaScript dependency
- Unified routing and component system
- Each development stage produces working software
- Minimal risk through incremental validation

## Progress Tracking
*This checklist is updated during execution flow*

**Phase Status**:
- [x] Phase 0: Research complete (/plan command)
- [x] Phase 1: Design complete (/plan command)
- [x] Phase 2: Task planning complete (/plan command - describe approach only)
- [ ] Phase 3: Tasks generated (/tasks command)
- [ ] Phase 4: Implementation complete
- [ ] Phase 5: Validation passed

**Gate Status**:
- [x] Initial Constitution Check: PASS
- [x] Post-Design Constitution Check: PASS
- [x] All NEEDS CLARIFICATION resolved
- [x] Complexity deviations documented (none)

---
*Based on Constitution v2.1.1 - See `/memory/constitution.md`*