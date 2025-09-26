# middleware_gemini.py
import subprocess
import json
import google.generativeai as genai

# Setup Gemini
genai.configure(api_key="")
model = genai.GenerativeModel("gemini-1.5-flash")

# Start MCP server
mcp = subprocess.Popen(
    ["python", "mcp_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)

def call_mcp(request):
    """Send a JSON-RPC request to the MCP server and return its response."""
    mcp.stdin.write(json.dumps(request) + "\n")
    mcp.stdin.flush()
    return json.loads(mcp.stdout.readline())

def ask_gemini(prompt):
    """Send user query to Gemini and return text response."""
    response = model.generate_content(prompt)
    return response.text.strip()

while True:
    user = input("You: ")
    if user.lower() == "exit":
        break

    # Send query to Gemini
    reply = ask_gemini(
        f"You are connected to an MCP server. "
        f"If the question requires using a tool, respond in the format:\n"
        f"use_tool: <toolname> arg1=val1 arg2=val2\n"
        f"Otherwise, just answer normally.\n\n"
        f"User query: {user}"
    )

    print("Gemini:", reply)

    # Detect tool usage
    if "use_tool:" in reply:
        try:
            tool_call = reply.split("use_tool:")[1].strip()
            parts = tool_call.split()
            tool_name = parts[0]
            args = {}

            for arg in parts[1:]:
                if "=" in arg:
                    k, v = arg.split("=")
                    # Try to parse numbers, otherwise keep as string
                    try:
                        v = int(v)
                    except ValueError:
                        pass
                    args[k] = v

            request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": args}
            }

            result = call_mcp(request)
            print("MCP Result:", result)

        except Exception as e:
            print("⚠️ Error parsing tool call:", e)
