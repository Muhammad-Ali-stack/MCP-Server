# mcp_server.py
import sys
import json

def parse_natural_language(text):
    """Very simple natural language to tool parser."""
    text = text.lower().strip()

    if "hello" in text:
        return {"method": "tools/call", "params": {"name": "hello"}}
    elif "goodbye" in text or "bye" in text:
        return {"method": "tools/call", "params": {"name": "goodbye"}}
    elif "special" in text:
        return {"method": "tools/call", "params": {"name": "special"}}
    else:
        return None

def respond(request):
    method = request.get("method")
    params = request.get("params", {})
    tool_name = params.get("name")

    if method == "tools/call":
        if tool_name == "hello":
            return {"jsonrpc": "2.0", "id": request.get("id"), "result": {"message": "Hello Muhammad Ali! Welcome to MCP server."}}

        elif tool_name == "goodbye":
            return {"jsonrpc": "2.0", "id": request.get("id"), "result": {"message": "Goodbye Muhammad Ali! See you soon."}}

        elif tool_name == "special":
            return {"jsonrpc": "2.0", "id": request.get("id"), "result": {"message": "This is a special response just for Muhammad Ali 🎉"}}

        else:
            return {"jsonrpc": "2.0", "id": request.get("id"), "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}}

    return {"jsonrpc": "2.0", "id": request.get("id"), "error": {"code": -32600, "message": "Invalid Request"}}


# Main loop
for line in sys.stdin:
    try:
        raw = line.strip()

        # Try to parse JSON first
        try:
            request = json.loads(raw)
        except json.JSONDecodeError:
            # Not JSON? → Try natural language
            parsed = parse_natural_language(raw)
            if parsed:
                request = {"jsonrpc": "2.0", "id": 1, **parsed}
            else:
                raise ValueError(f"Could not understand input: {raw}")

        response = respond(request)
        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()

    except Exception as e:
        error = {"jsonrpc": "2.0", "id": None, "error": {"code": -32000, "message": str(e)}}
        sys.stdout.write(json.dumps(error) + "\n")
        sys.stdout.flush()
