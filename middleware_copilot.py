# middleware_copilot.py
import subprocess
import json

# Start MCP server
mcp = subprocess.Popen(
    ["python", "mcp_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)

def call_mcp(request):
    mcp.stdin.write(json.dumps(request) + "\n")
    mcp.stdin.flush()
    return json.loads(mcp.stdout.readline())

while True:
    user = input("Copilot says (simulate): ")
    if user == "exit":
        break

    if "use_tool:" in user:
        parts = user.split("use_tool:")[1].strip().split()
        tool_name = parts[0]
        args = {}

        for arg in parts[1:]:
            k, v = arg.split("=")
            args[k] = int(v)

        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool_name, "arguments": args}}
        result = call_mcp(request)
        print("MCP Result:", result)
    else:
        print("Copilot:", user)
