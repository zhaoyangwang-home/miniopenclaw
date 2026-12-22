"""The LiteLLM-powered agent loop and tool-call dispatcher."""

from __future__ import annotations

import asyncio
import json
import os
from typing import Any

import litellm

MAX_ITERATIONS = 20


async def _completion(**kwargs: Any) -> Any:
    """Run LiteLLM without blocking the CLI event loop."""
    return await asyncio.to_thread(litellm.completion, **kwargs)


async def run_agent(
    user_message: str,
    tools: list[Any],
    history: list[dict[str, Any]] | None = None,
    system_prompt: str | None = None,
    model: str = "openrouter/anthropic/claude-sonnet-4-5",
) -> tuple[str, list[dict[str, Any]]]:
    """Send a request to the model, execute requested tools, and return the reply."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Set OPENROUTER_API_KEY before starting MiniOpenClaw.")

    messages: list[dict[str, Any]] = list(history or [])
    if system_prompt:
        messages.insert(0, {"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_message})
    new_messages: list[dict[str, Any]] = [messages[-1]]
    tool_map = {tool.name: tool for tool in tools}
    tool_specs = [tool.definition for tool in tools]

    for _ in range(MAX_ITERATIONS):
        response = await _completion(
            model=model,
            messages=messages,
            tools=tool_specs,
            api_key=api_key,
            api_base="https://openrouter.ai/api/v1",
        )
        choice = response.choices[0]
        message = choice.message
        assistant_message: dict[str, Any] = {"role": "assistant", "content": message.content}
        calls = getattr(message, "tool_calls", None)
        if calls:
            assistant_message["tool_calls"] = [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {"name": call.function.name, "arguments": call.function.arguments},
                }
                for call in calls
            ]
        messages.append(assistant_message)
        new_messages.append(assistant_message)

        if not calls:
            return (message.content or "").strip(), new_messages

        for call in calls:
            name = call.function.name
            try:
                arguments = json.loads(call.function.arguments or "{}")
                tool = tool_map.get(name)
                result = tool.execute(**arguments) if tool else f"Unknown tool: {name}"
            except Exception as exc:  # Return tool errors to the model for recovery.
                result = f"Tool error ({name}): {exc}"
            tool_message = {"role": "tool", "tool_call_id": call.id, "content": str(result)}
            messages.append(tool_message)
            new_messages.append(tool_message)

    return "I reached the tool-call limit before finishing. Please try a smaller request.", new_messages
