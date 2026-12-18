import json
import os
import sys
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_ollama import ChatOllama
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.types import CallToolResult, Tool

llm = ChatOllama(model="qwen3:0.6b")
app = FastAPI()

MAX_TOOL_ROUNDS = 5
MCP_SERVER_PATH = Path(__file__).parent / "MCPServer" / "index.py"
SRC_PATH = Path(__file__).parents[1]
PROJECT_PATH = Path(__file__).parents[2]


def _tool_schema(tool: Tool) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.input_schema,
        },
    }


def _tool_result_text(result: CallToolResult) -> str:
    if result.structured_content is not None:
        return json.dumps(result.structured_content, ensure_ascii=False)

    content = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text is not None:
            content.append(text)
        else:
            content.append(json.dumps(block.model_dump(mode="json"), ensure_ascii=False))
    return "\n".join(content)


async def _run_chat(msg: str, session: ClientSession) -> str:
    available_tools = (await session.list_tools()).tools
    model = llm.bind_tools([_tool_schema(tool) for tool in available_tools])
    messages = [HumanMessage(content=msg)]

    for tool_round in range(MAX_TOOL_ROUNDS + 1):
        response = await model.ainvoke(messages)
        messages.append(response)

        if not response.tool_calls:
            return response.text

        if tool_round == MAX_TOOL_ROUNDS:
            raise HTTPException(
                status_code=502,
                detail=f"The model exceeded the limit of {MAX_TOOL_ROUNDS} tool rounds.",
            )

        for tool_call in response.tool_calls:
            result = await session.call_tool(
                tool_call["name"],
                arguments=tool_call["args"],
            )
            messages.append(
                ToolMessage(
                    content=_tool_result_text(result),
                    name=tool_call["name"],
                    tool_call_id=tool_call["id"],
                    status="error" if result.is_error else "success",
                )
            )

    raise HTTPException(status_code=502, detail="The model did not return a final response.")


@app.get("/chat")
async def get_response(msg: str) -> dict[str, str]:
    server_env = os.environ.copy()
    existing_pythonpath = server_env.get("PYTHONPATH")
    server_env["PYTHONPATH"] = os.pathsep.join(
        path for path in (str(SRC_PATH), existing_pythonpath) if path
    )
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(MCP_SERVER_PATH)],
        env=server_env,
        cwd=str(PROJECT_PATH),
    )

    async with stdio_client(server) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            return {"response": await _run_chat(msg, session)}
