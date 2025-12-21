# Multi-Agent Boilerplate

A production-ready boilerplate for building multi-agent AI systems using LangChain, LangGraph, and FastAPI. This project demonstrates a supervisor-agent pattern with tool-calling capabilities, PostgreSQL state persistence, and streaming responses.

## 🎯 Overview

This boilerplate provides a foundation for building complex multi-agent workflows where a supervisor agent coordinates specialized agents to handle various tasks. The current implementation includes a line chart visualization agent, but the architecture is designed to be extended with additional agents for different capabilities.

### Key Features

- **🤖 Multi-Agent Architecture**: Supervisor pattern with specialized worker agents
- **🔧 Tool Integration**: LangChain tool calling for agent capabilities
- **💾 State Persistence**: PostgreSQL-based checkpoint system using LangGraph
- **📊 Streaming Responses**: Server-Sent Events (SSE) for real-time updates
- **🚀 FastAPI Backend**: High-performance async API with CORS support
- **🎨 Visualization**: Built-in line chart generation using ECharts format
- **⚙️ Configuration Management**: Environment-based settings with Pydantic
- **📦 Poetry**: Modern Python dependency management
- **🎯 Type Safety**: Full type hints and Pydantic models

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     FastAPI Server                       │
│                  (Port 8000, CORS enabled)               │
└──────────────────────┬──────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│                    Orchestrator                          │
│         (LangGraph Multi-Agent Workflow)                 │
│    ┌──────────────────────────────────────────┐        │
│    │        Supervisor Agent (GPT-4o-mini)    │        │
│    │      - Routes requests to tools          │        │
│    │      - Handles general conversations     │        │
│    └──────────────┬───────────────────────────┘        │
│                   │                                      │
│                   ▼                                      │
│    ┌──────────────────────────────────────────┐        │
│    │            Tool: create_line_chart        │        │
│    └──────────────┬───────────────────────────┘        │
│                   │                                      │
│                   ▼                                      │
│    ┌──────────────────────────────────────────┐        │
│    │    Line Chart Agent (GPT-4o-mini)        │        │
│    │  - Generates ECharts configurations      │        │
│    │  - Validates with Pydantic models        │        │
│    └──────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────┐
│              PostgreSQL Database                         │
│    - Stores conversation state & checkpoints            │
│    - Schema: langgraph                                   │
└─────────────────────────────────────────────────────────┘
```

## 📋 Prerequisites

- **Python**: 3.9 or higher
- **PostgreSQL**: 12 or higher
- **Poetry**: For dependency management
- **OpenAI API Key**: For LLM access

## 🚀 Quick Start

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd multi-agent-boilerplate

# Install Poetry (if not already installed)
# Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -

# macOS/Linux
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install
```

### 2. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your configuration
```

Required environment variables:

```bash
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key

# PostgreSQL Configuration
PSQL_USERNAME=your_postgres_user
PSQL_PASSWORD=your_postgres_password
PSQL_HOST=localhost
PSQL_PORT=5432
PSQL_DATABASE=your_database_name
PSQL_SSLMODE=disable
PSQL_CHAT_SESSIONS_SCHEMA=your_schema_name
```

### 3. Setup PostgreSQL Database

```bash
# Create a PostgreSQL database
createdb your_database_name

# The application will automatically create the necessary tables
# on first run using LangGraph's checkpoint system
```

### 4. Run the Application

```bash
# Using Poetry script (recommended)
poetry run start

# Or using Python directly
poetry run python app/server.py
```

The server will start at `http://localhost:8000`

### 5. Test the API

```bash
# Health check
curl http://localhost:8000/

# Generate a line chart
curl -X POST http://localhost:8000/multi-agent/ \
  -H "Content-Type: application/json" \
  -d '{
    "input": "Create a line chart showing monthly revenue: Jan $150K, Feb $230K, Mar $224K",
    "session_id": "test-session-123"
  }'
```

## 📁 Project Structure

```
multi-agent-boilerplate/
├── app/
│   ├── main.py                 # FastAPI application and lifespan management
│   ├── server.py               # Uvicorn server entry point
│   ├── graph.py                # LangGraph orchestrator and workflow
│   │
│   ├── agents/                 # Agent implementations
│   │   ├── supervisor_agent.py # Main supervisor agent with tool routing
│   │   ├── line_chart_agent.py # Chart generation agent
│   │   └── tools/              # Agent tools
│   │       └── line_chart_tool.py
│   │
│   ├── api/                    # API endpoints
│   │   └── endpoints/
│   │       └── multi_agent.py  # Multi-agent streaming endpoint
│   │
│   ├── models/                 # Pydantic models
│   │   ├── state.py            # State management models
│   │   └── line_chart_model.py # Chart configuration models
│   │
│   ├── services/               # Configuration and services
│   │   └── config.py           # Settings and environment management
│   │
│   └── db/                     # Database utilities
│       └── database.py
│
├── pyproject.toml              # Poetry dependencies and configuration
├── .env.example                # Example environment variables
└── README.md                   # This file
```

## 🔧 Configuration

### Poetry Configuration

The project uses Poetry for dependency management with the following key dependencies:

- **FastAPI**: Web framework with async support
- **LangChain**: LLM framework with OpenAI integration
- **LangGraph**: Multi-agent workflow orchestration
- **PostgreSQL**: State persistence via checkpoint system
- **Pydantic**: Data validation and settings management
- **Uvicorn**: ASGI server

Development dependencies include:

- **Ruff**: Fast Python linter and formatter
- **Deptry**: Dependency checker

### Application Settings

Configuration is managed through Pydantic settings in [app/services/config.py](app/services/config.py):

- **Environment-based**: Load from `.env` file
- **Type-safe**: Full validation with Pydantic
- **Cached**: `@lru_cache` decorator for performance
- **Secure**: `SecretStr` for sensitive values

## 🎮 Usage Examples

### 1. Simple Conversation

```python
import requests

response = requests.post(
    "http://localhost:8000/multi-agent/",
    json={
        "input": "Hello, how are you?",
        "session_id": "user-123"
    },
    stream=True
)

for line in response.iter_lines():
    if line:
        print(line.decode('utf-8'))
```

### 2. Generate a Line Chart

```python
response = requests.post(
    "http://localhost:8000/multi-agent/",
    json={
        "input": "Create a line chart showing quarterly sales: Q1 $100K, Q2 $150K, Q3 $180K, Q4 $220K",
        "session_id": "user-123"
    },
    stream=True
)
```

### 3. Session Management

The `session_id` parameter enables conversation continuity across requests. Each session maintains its own state in PostgreSQL:

```python
# First request
requests.post("http://localhost:8000/multi-agent/", json={
    "input": "Remember my name is Alice",
    "session_id": "alice-session"
})

# Later request in same session
requests.post("http://localhost:8000/multi-agent/", json={
    "input": "What's my name?",
    "session_id": "alice-session"  # Same session
})
```

## 🔌 API Reference

### POST `/multi-agent/`

Stream multi-agent responses with Server-Sent Events.

**Request Body:**

```json
{
  "input": "User query or instruction",
  "session_id": "unique-session-identifier"
}
```

**Response:** `text/event-stream`

Event types:

- `content`: Streaming text or chart data
- `progress`: Agent status updates
- `end`: Stream completion marker

**Example SSE Response:**

```
data: {"type": "content", "content": "Creating a line chart..."}

data: {"type": "content", "option": {"title": {"text": "Sales"}, ...}}

data: {"type": "progress", "content": "Chart generation completed", "icon": "check"}

data: {"type": "end"}
```

### GET `/`

Health check endpoint.

**Response:**

```json
{
  "status": "ok"
}
```

## 🛠️ Development

### Code Style

The project uses Ruff for linting and formatting:

```bash
# Run linter
poetry run ruff check .

# Auto-fix issues
poetry run ruff check --fix .

# Format code
poetry run ruff format .
```

Configuration in `pyproject.toml`:

- Line length: 100 characters
- Indent: 2 spaces
- Auto-sort imports

### Dependency Management

```bash
# Add a new dependency
poetry add package-name

# Add a dev dependency
poetry add --group dev package-name

# Update dependencies
poetry update

# Show dependency tree
poetry show --tree

# Check for dependency issues
poetry run deptry .
```

### Database Migrations

The application uses LangGraph's automatic checkpoint system. The database schema is created automatically on first run.

To reset the database:

```sql
DROP SCHEMA langgraph CASCADE;
```

The schema will be recreated on next application start.

## 🧩 Extending the System

### Adding a New Agent

1. **Create Agent Class** in `app/agents/`:

```python
from langchain_openai import ChatOpenAI
from app.models.state import AgentState
from app.services.config import ConfigService

class NewAgent:
    def __init__(self, config: ConfigService):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=config.OPENAI_API_KEY
        )

    async def process(self, state: AgentState):
        # Your agent logic
        return {"messages": [response]}
```

2. **Create a Tool** in `app/agents/tools/`:

```python
from langchain_core.tools import tool

@tool
async def new_tool(input: str):
    """Tool description for the LLM."""
    # Tool implementation
    return result
```

3. **Register Tool** in [app/agents/supervisor_agent.py](app/agents/supervisor_agent.py):

```python
from app.agents.tools.new_tool import new_tool

class SupervisorAgent:
    def __init__(self, config: ConfigService):
        # ...
        self.tools = [create_line_chart, new_tool]  # Add your tool
```

4. **Add Node to Graph** in [app/graph.py](app/graph.py):

```python
def _build_multi_agent_graph(self):
    graph = StateGraph(AgentState)

    graph.add_node("supervisor_agent", self.supervisor_agent.generate)
    graph.add_node("new_agent", self.new_agent.process)  # Add node

    # Define edges...
```

### Adding New Models

Create Pydantic models in `app/models/`:

```python
from pydantic import BaseModel, Field

class NewModel(BaseModel):
    field1: str = Field(description="Field description")
    field2: int = Field(gt=0, description="Positive integer")
```

## 📊 Monitoring and Logging

The application uses Python's built-in logging:

```python
import logging

logger = logging.getLogger(__name__)

# Logging is configured in main.py
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
```

Logs include:

- HTTP requests and responses
- Agent execution steps
- Tool invocations
- Error traces

## 🔒 Security Considerations

- **API Keys**: Never commit `.env` file; use `.env.example` template
- **CORS**: Currently configured for `localhost:3000`; update for production
- **Database**: Use SSL mode in production (`PSQL_SSLMODE=require`)
- **Secrets**: All sensitive values use `SecretStr` from Pydantic
- **Input Validation**: All inputs validated with Pydantic models

## 🐛 Troubleshooting

### Common Issues

**1. PostgreSQL Connection Error**

```
Error: could not connect to server
```

Solution: Verify PostgreSQL is running and credentials are correct in `.env`

**2. OpenAI API Error**

```
Error: Incorrect API key provided
```

Solution: Check `OPENAI_API_KEY` in `.env` file

**3. Import Errors**

```
ModuleNotFoundError: No module named 'app'
```

Solution: Ensure you're running from the project root and Poetry environment is activated

**4. Port Already in Use**

```
Error: [Errno 10048] Only one usage of each socket address
```

Solution: Change port in [app/server.py](app/server.py) or kill process using port 8000

### Debug Mode

Enable debug logging in [app/main.py](app/main.py):

```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
```

## 📚 Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Poetry Documentation](https://python-poetry.org/docs/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run linters (`poetry run ruff check . && poetry run ruff format .`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📝 License

This project is a boilerplate template for building multi-agent systems. Feel free to use it as a foundation for your own projects.

## 👤 Author

**baxy5** (bakos.soda@gmail.com)

---

**Note**: This is a boilerplate project designed to demonstrate multi-agent patterns. For production use, consider adding:

- Authentication and authorization
- Rate limiting
- Comprehensive error handling
- Unit and integration tests
- CI/CD pipeline
- Docker containerization
- API documentation (Swagger/OpenAPI)
- Monitoring and observability tools
