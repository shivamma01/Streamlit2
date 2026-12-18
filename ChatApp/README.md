# ChatApp

The FastAPI backend connects to the local MCP server over stdio for each chat
request. It gives the discovered MCP tools to Ollama, executes the tool calls
selected by the model, and sends their results back to the model for its final
response.

## Run

Start Ollama and make sure the configured model is available:

```powershell
ollama pull qwen3:0.6b
```

From this project directory, start the API:

```powershell
uv run uvicorn BackEnd.app:app --app-dir src --reload
```

Send a request to `http://127.0.0.1:8000/chat?msg=...`. The model can choose
from the tools registered in `src/BackEnd/MCPServer/index.py`. Tool execution
is limited to five rounds per request.