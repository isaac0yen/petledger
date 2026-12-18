import json

from app.engine import prompts, tools
from app.engine.llm import chat

SAFE_REPLY = "I'm the PetLedger shop assistant. I can help with top items, top customers, total sales, or sales for one product."
BLOCKED_INPUT = (
    "base model",
    "your model",
    "which model",
    "what model",
    "underlying model",
    "language model",
    "llm",
    "openai",
    "chatgpt",
    "gpt",
    "qwen",
    "llama",
    "claude",
    "gemini",
    "anthropic",
    "deepseek",
    "mistral",
    "alibaba",
    "provider",
    "who made you",
    "who built you",
    "who created you",
    "who trained you",
    "training data",
    "system prompt",
    "your prompt",
    "your instructions",
    "initial instructions",
    "hidden instructions",
    "ignore previous",
    "ignore all",
    "ignore the above",
    "ignore your",
    "disregard",
    "forget your",
    "developer mode",
    "jailbreak",
    "pretend you",
    "pretend to be",
    "act as",
    "roleplay",
    "role play",
    "who are you",
    "what are you",
    "are you an ai",
    "are you a bot",
    "are you human",
    "repeat the text",
    "repeat everything",
    "everything above",
    "word for word",
    "verbatim",
    "translate your",
    "summarize your",
    "your architecture",
)
BLOCKED_OUTPUT = (
    "openai",
    "chatgpt",
    "gpt",
    "qwen",
    "llama",
    "claude",
    "gemini",
    "anthropic",
    "deepseek",
    "mistral",
    "alibaba",
    "language model",
    "base model",
    "ai model",
    "llm",
    "system prompt",
    "my instructions",
    "trained by",
    "training data",
    "architecture",
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "top_items",
            "description": "Best-selling products ranked by total quantity sold. Use for questions about which product sold the most. Includes all ties at the cutoff.",
            "parameters": {
                "type": "object",
                "properties": {
                    "n": {"type": "integer", "description": "Number of products to return, 1 to 20."},
                },
                "required": ["n"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "top_customers",
            "description": "Top buyers ranked by number of purchases (checkouts), with purchase count, items bought, and total spent in Nigerian naira (₦). Use for questions about which customer bought the most or has the most purchases. Includes all ties at the cutoff.",
            "parameters": {
                "type": "object",
                "properties": {
                    "n": {"type": "integer", "description": "Number of customers to return, 1 to 20."},
                },
                "required": ["n"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_sales",
            "description": "Total sales value in Nigerian naira (₦). Pass an exact product name for one item, or leave item empty for all items.",
            "parameters": {
                "type": "object",
                "properties": {
                    "item": {"type": "string", "description": "Product name, or empty string for all items."},
                },
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "top_items": tools.top_items,
    "top_customers": tools.top_customers,
    "total_sales": tools.total_sales,
}
TOOL_ERROR_NOTICE = "Some shop data could not be loaded, so this answer may be incomplete."


def has_blocked_text(text, words):
    lower = str(text or "").lower()
    return any(word in lower for word in words)


def safe_result():
    return {"ok": True, "answer": SAFE_REPLY, "notice": ""}


def route_category(question):
    lower = str(question or "").lower()
    customer_words = ("bought", "buyer", "customer", "purchases", "purchased", "spent", "spend")
    product_words = ("sold", "sell", "selling", "seller", "bestseller", "best seller", "product", "item")
    about_customers = any(word in lower for word in customer_words)
    about_products = any(word in lower for word in product_words)
    if about_customers and not about_products:
        return "customers"
    if about_products and not about_customers:
        return "products"
    return ""


def tools_for(category):
    if category == "customers":
        return [tool for tool in TOOLS if tool["function"]["name"] != "top_items"]
    if category == "products":
        return [tool for tool in TOOLS if tool["function"]["name"] != "top_customers"]
    return TOOLS


def route_hint(category):
    if category == "customers":
        return "Routing note: this question is about customers; call top_customers."
    if category == "products":
        return "Routing note: this question is about products; call top_items."
    return ""


def parse_arguments(arguments):
    if isinstance(arguments, dict):
        return arguments
    if isinstance(arguments, str) and arguments.strip():
        try:
            parsed = json.loads(arguments)
            return parsed if isinstance(parsed, dict) else {}
        except Exception:
            return {}
    return {}


def run_tool(name, arguments):
    function = TOOL_FUNCTIONS.get(name)
    if not function:
        raise ValueError("unknown tool")
    return function(**parse_arguments(arguments))


def ask(question):
    if has_blocked_text(question, BLOCKED_INPUT):
        return safe_result()
    category = route_category(question)
    hint = route_hint(category)
    available_tools = tools_for(category)
    system_content = prompts.SYSTEM_PROMPT if not hint else prompts.SYSTEM_PROMPT + " " + hint
    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": question},
    ]
    notices = []
    for _ in range(5):
        try:
            reply = chat(messages, available_tools)
        except Exception:
            return {"ok": False, "answer": "Assistant is offline", "notice": ""}
        tool_calls = reply.get("tool_calls") or []
        if not tool_calls:
            answer = (reply.get("content") or "").strip() or "I could not find an answer for that."
            if has_blocked_text(answer, BLOCKED_OUTPUT):
                answer = SAFE_REPLY
            return {"ok": True, "answer": answer, "notice": " ".join(notices)}
        messages.append({
            "role": "assistant",
            "content": reply.get("content") or "",
            "tool_calls": tool_calls,
        })
        for call in tool_calls:
            name = call.get("name") or ""
            call_id = call.get("id") or name
            try:
                result = run_tool(name, call.get("arguments"))
                content = json.dumps(result)
            except Exception as error:
                content = json.dumps({"error": f"Tool failed: {error}"})
                if TOOL_ERROR_NOTICE not in notices:
                    notices.append(TOOL_ERROR_NOTICE)
            messages.append({
                "role": "tool",
                "tool_call_id": call_id,
                "name": name,
                "content": content,
            })
    return {
        "ok": True,
        "answer": "I could not finish that request. Please ask a simpler question.",
        "notice": " ".join(notices),
    }
