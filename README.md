# First MCP Project

A desktop and web assistant built with the Model Context Protocol (MCP), the OpenAI Agents SDK, and OpenRouter.

The agent can inspect basic local system information and search the web or recent news through separate MCP servers.

## Features

- System information: operating system, version, host name, and Python version.
- Current working directory and a limited list of running processes.
- Web and news search through DuckDuckGo.
- Interactive terminal chat with conversation context.
- Configurable OpenRouter endpoint and model.
- Input validation and bounded result counts for search tools.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- An OpenRouter API key
- Internet access for model and search requests

## Installation

```bash
git clone https://github.com/amirhd4/first_agent.git
cd first_agent
uv sync
```

## Configuration

Set the API key in your shell. Do not commit credentials or put them in source files.

**Linux / macOS**
```bash
export OPENROUTER_API_KEY="your_api_key"
```

**Windows PowerShell**
```powershell
$env:OPENROUTER_API_KEY = "your_api_key"
```

Optional settings:

- `OPENROUTER_MODEL`: model identifier (default: `nvidia/nemotron-3-ultra-550b-a55b:free`)
- `OPENROUTER_BASE_URL`: API base URL (default: `https://openrouter.ai/api/v1`)

## Run the agent

From the repository root:

```bash
uv run python src/agent/runner.py
```

Enter requests in the terminal. Type `exit` or `quit` to stop. The conversation context is retained during the current run.

## Run an MCP server independently

System tools:

```bash
uv run python src/mcp_servers/system/server.py
```

Web search tools:

```bash
uv run python src/mcp_servers/web_search/server.py
```

Both servers use stdio and are normally started automatically by the agent.

### Available tools

| Server | Tool | Purpose |
|---|---|---|
| System | `get_system_info` | Basic OS and Python details |
| System | `get_current_directory` | Server process working directory |
| System | `list_processes` | Up to 10 process names and PIDs |
| Web | `search_web` | General web search |
| Web | `search_news` | Recent news search |

Search tools accept between 1 and 10 results per request.

**Security note:** Process names and PIDs are not sufficient to determine whether a process is malicious. The process listing is informational, not an antivirus scan.

## Test

```bash
uv run --with pytest pytest
```

## Project layout

```text
src/
  agent/
    runner.py
  mcp_servers/
    system/
      server.py
    web_search/
      server.py
tests/
  test_web_search.py
pyproject.toml
```

## Architecture

The agent connects to the system and web-search MCP servers over stdio. The model selects tools based on the user's request; tool results are returned to the agent to formulate a response.
