# Data Model: Simple Llama Chat Application

**Date**: 2025-09-14
**Feature**: 001-llama-chat-llama

## Entity Relationship Diagram

```mermaid
erDiagram
    ServerSettings ||--|| Application : configures
    ChatMessage }|--|| Application : stores

    ServerSettings {
        int id PK
        string endpoint_url
        string selected_model
        text system_prompt
        timestamp updated_at
    }

    ChatMessage {
        int id PK
        text user_input
        text ai_response
        timestamp created_at
    }
```

## Entity Definitions

### 1. ServerSettings

**Purpose**: Stores Ollama server configuration and chat parameters

**Fields**:
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, Auto-increment | Primary key |
| endpoint_url | String(255) | NOT NULL, Default: 'http://localhost:11434' | Ollama server URL |
| selected_model | String(50) | NOT NULL, CHECK IN ('llama3.2:3b', 'qwen3:8b') | Active model |
| system_prompt | Text | NULLABLE | System prompt for chat context |
| updated_at | Timestamp | NOT NULL, Auto-update | Last modification time |

**Validation Rules**:
- endpoint_url must be valid HTTP/HTTPS URL
- selected_model must be one of predefined options
- system_prompt can be empty string (NULL treated as empty)
- Only one record should exist (singleton pattern)

**SQLAlchemy Model**:
```python
class ServerSettings(Base):
    __tablename__ = "server_settings"

    id = Column(Integer, primary_key=True)
    endpoint_url = Column(String(255), nullable=False, default="http://localhost:11434")
    selected_model = Column(String(50), nullable=False, default="llama3.2:3b")
    system_prompt = Column(Text, nullable=True, default="")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        CheckConstraint(selected_model.in_(['llama3.2:3b', 'qwen3:8b'])),
    )
```

### 2. ChatMessage

**Purpose**: Stores conversation history between user and AI

**Fields**:
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | Integer | PK, Auto-increment | Primary key |
| user_input | Text | NOT NULL | User's message |
| ai_response | Text | NOT NULL | AI's response |
| created_at | Timestamp | NOT NULL, Auto-create | Message timestamp |

**Validation Rules**:
- user_input cannot be empty
- ai_response can be empty (for error cases)
- Maximum length 10000 characters for both fields
- Messages ordered by created_at DESC for display

**SQLAlchemy Model**:
```python
class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True)
    user_input = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    __table_args__ = (
        CheckConstraint(func.length(user_input) <= 10000),
        CheckConstraint(func.length(ai_response) <= 10000),
    )
```

## Database Schema

### PostgreSQL DDL

```sql
-- Create database
CREATE DATABASE llamachat;

-- Server settings table (singleton)
CREATE TABLE server_settings (
    id SERIAL PRIMARY KEY,
    endpoint_url VARCHAR(255) NOT NULL DEFAULT 'http://localhost:11434',
    selected_model VARCHAR(50) NOT NULL DEFAULT 'llama3.2:3b',
    system_prompt TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT model_check CHECK (selected_model IN ('llama3.2:3b', 'qwen3:8b'))
);

-- Insert default settings
INSERT INTO server_settings (endpoint_url, selected_model, system_prompt)
VALUES ('http://localhost:11434', 'llama3.2:3b', '');

-- Chat messages table
CREATE TABLE chat_messages (
    id SERIAL PRIMARY KEY,
    user_input TEXT NOT NULL CHECK (LENGTH(user_input) <= 10000),
    ai_response TEXT NOT NULL CHECK (LENGTH(ai_response) <= 10000),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Index for efficient sorting
CREATE INDEX idx_messages_created_at ON chat_messages(created_at DESC);
```

## State Transitions

### ServerSettings State

```
[Initial Empty] --> [Default Created] --> [User Configured] --> [Updated]
                            ^                    |
                            |____________________|
```

- Initial: No records exist
- Default Created: First access creates default record
- User Configured: Admin updates settings
- Updated: Any subsequent changes

### ChatMessage State

```
[User Input] --> [Processing] --> [AI Response Stored]
                      |
                      v
                 [Error Stored]
```

- User Input: Message received from user
- Processing: Sending to Ollama API
- AI Response Stored: Successful response saved
- Error Stored: Error message saved as ai_response

## Data Access Patterns

### Common Queries

1. **Get current settings** (singleton):
```sql
SELECT * FROM server_settings LIMIT 1;
```

2. **Update settings**:
```sql
UPDATE server_settings
SET endpoint_url = $1, selected_model = $2, system_prompt = $3, updated_at = NOW()
WHERE id = 1;
```

3. **Get recent messages** (for chat display):
```sql
SELECT * FROM chat_messages
ORDER BY created_at DESC
LIMIT 1000;
```

4. **Get all messages** (for admin history):
```sql
SELECT * FROM chat_messages
ORDER BY created_at DESC;
```

5. **Save new message**:
```sql
INSERT INTO chat_messages (user_input, ai_response)
VALUES ($1, $2);
```

## Migration Strategy

### Alembic Migration

```python
"""initial schema

Revision ID: 001
Create Date: 2025-09-14
"""

def upgrade():
    op.create_table('server_settings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('endpoint_url', sa.String(255), nullable=False),
        sa.Column('selected_model', sa.String(50), nullable=False),
        sa.Column('system_prompt', sa.Text(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint("selected_model IN ('llama3.2:3b', 'qwen3:8b')")
    )

    op.create_table('chat_messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_input', sa.Text(), nullable=False),
        sa.Column('ai_response', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index('idx_messages_created_at', 'chat_messages', ['created_at'])

def downgrade():
    op.drop_index('idx_messages_created_at')
    op.drop_table('chat_messages')
    op.drop_table('server_settings')
```

## Performance Considerations

### Indexes
- `created_at DESC` index on chat_messages for efficient sorting
- Primary key indexes created automatically

### Query Optimization
- LIMIT 1000 for recent messages prevents memory issues
- Single record for settings (no table scans)
- Prepared statements via SQLAlchemy prevent re-parsing

### Connection Pooling
- SQLAlchemy default pool size: 5
- Overflow: 10
- Suitable for single-user local application

## Data Constraints Summary

| Constraint | Implementation | Reason |
|------------|---------------|---------|
| Model validation | CHECK constraint | Prevent invalid model selection |
| Message length | CHECK constraint | Prevent excessive storage |
| Singleton settings | Application logic | Only one configuration |
| Timestamp ordering | Index | Fast retrieval of recent messages |
| NOT NULL fields | Database constraint | Data integrity |

---
*Data model designed for simplicity and minimal code while maintaining data integrity*