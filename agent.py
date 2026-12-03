import json
import sys
from groq import Groq
from tools import TOOL_SCHEMAS, run_tool

MODEL = "openai/gpt-oss-120b"
MAX_STEPS = 8

SYSTEM = """You are a procurement assistant for an SAP MM team.
Use the tools to answer questions about purchase orders, goods receipts and invoices.
Rules:
- Only use facts returned by the tools. Never guess. If data is missing, say so.
- Report days late, vendor and quantities clearly.
- You are read-only. You cannot change any data. When action is needed, suggest it and let a human decide.
- Keep answers short."""

client = Groq()

GROQ_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": t["name"],
            "description": t.get("description", ""),
            "parameters": t.get("input_schema", {"type": "object", "properties": {}}),
        },
    }
    for t in TOOL_SCHEMAS
]


def ask(question):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": question},
    ]
    for step in range(MAX_STEPS):
        resp = client.chat.completions.create(
            model=MODEL,
            max_tokens=1024,
            tools=GROQ_TOOLS,
            messages=messages,
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return msg.content or ""

        messages.append(
            {
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            }
        )

        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments) if tc.function.arguments else {}
            print(f"  [tool] {tc.function.name}({json.dumps(args)})")
            out = run_tool(tc.function.name, args)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(out, default=str),
                }
            )
    return "Stopped: too many steps."


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(ask(" ".join(sys.argv[1:])))
    else:
        print("Procurement agent. Type a question, or 'quit'.")
        while True:
            q = input("\nYou: ").strip()
            if q.lower() in ("quit", "exit", ""):
                break
            print("\nAgent:", ask(q))