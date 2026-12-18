import json
import os
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")


def chat(messages, tools):
    converted = []
    for message in messages:
        role = message.get("role")
        content = message.get("content") or ""
        if role == "assistant" and message.get("tool_calls"):
            converted.append({
                "role": "assistant",
                "content": content,
                "tool_calls": [
                    {"function": {"name": call.get("name", ""), "arguments": call.get("arguments") or {}}}
                    for call in message["tool_calls"]
                ],
            })
        elif role == "tool":
            converted.append({"role": "tool", "content": content, "tool_name": message.get("name") or ""})
        else:
            converted.append({"role": role, "content": content})
    payload = {
        "model": MODEL,
        "messages": converted,
        "tools": tools,
        "stream": False,
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            data = json.loads(response.read().decode("utf-8"))
    except Exception as error:
        raise RuntimeError("Assistant is offline") from error
    message = data.get("message") or {}
    tool_calls = []
    for index, call in enumerate(message.get("tool_calls") or []):
        function = call.get("function") or {}
        arguments = function.get("arguments") or {}
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except Exception:
                arguments = {}
        if not isinstance(arguments, dict):
            arguments = {}
        tool_calls.append({
            "id": call.get("id") or f"call_{index}",
            "name": function.get("name") or "",
            "arguments": arguments,
        })
    return {
        "role": "assistant",
        "content": message.get("content") or "",
        "tool_calls": tool_calls,
    }
