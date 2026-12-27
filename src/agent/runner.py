import asyncio
import os
import sys
from pathlib import Path
from  dotenv import load_dotenv
from agents import (
    Agent,
    ModelSettings,
    OpenAIChatCompletionsModel,
    Runner,
    set_tracing_disabled,
)
from agents.mcp import MCPServerStdio
from openai import AsyncOpenAI

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

SYSTEM_SERVER_FILE = PROJECT_ROOT / "src" / "mcp_servers" / "system" / "server.py"
SEARCH_SERVER_FILE = PROJECT_ROOT / "src" / "mcp_servers" / "web_search" / "server.py"
DEFAULT_MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"


async def main() -> None:
    api_key = os.getenv("OPENROUTER_API_KEY")
    print(api_key)
    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set. Configure it before starting the agent."
        )

    model_name = os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL)
    client = AsyncOpenAI(
        api_key=api_key,
        base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
    )
    set_tracing_disabled(True)

    model = OpenAIChatCompletionsModel(model=model_name, openai_client=client)

    try:
        async with (
            MCPServerStdio(
                name="System MCP",
                params={
                    "command": sys.executable,
                    "args": [str(SYSTEM_SERVER_FILE)],
                    "cwd": str(PROJECT_ROOT),
                },
            ) as system_server,
            MCPServerStdio(
                name="Web Search MCP",
                params={
                    "command": sys.executable,
                    "args": [str(SEARCH_SERVER_FILE)],
                    "cwd": str(PROJECT_ROOT),
                },
            ) as search_server,
        ):
            agent = Agent(
                name="Desktop & Web Assistant",
                instructions=(
                    "You are a helpful assistant with system information and web search tools. "
                    "Use web search for current or online information and system tools for "
                    "questions about the local computer. Never claim that a process is safe "
                    "or malicious based only on its name; explain the limits of the available "
                    "process metadata. Do not invent tool results. Cite source URLs when "
                    "summarizing web results. Reply in the language used by the user."
                ),
                model=model,
                model_settings=ModelSettings(max_tokens=4000),
                mcp_servers=[system_server, search_server],
            )

            conversation: list[dict] = []
            print(f"Assistant ready (model: {model_name}). Type 'exit' or 'quit' to stop.")
            while True:
                try:
                    prompt = input("\nYou: ").strip()
                except EOFError:
                    break

                if prompt.lower() in {"exit", "quit"}:
                    break
                if not prompt:
                    continue

                try:
                    result = await Runner.run(agent, input=conversation + [
                        {"role": "user", "content": prompt}
                    ])
                    conversation = result.to_input_list()
                    print(f"\nAssistant: {result.final_output}")
                except Exception as exc:
                    # Keep the conversation usable after an individual request fails.
                    print(f"\nRequest failed: {exc}", file=sys.stderr)
    finally:
        await client.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nGoodbye.")
