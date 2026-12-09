import json
import aiohttp
import copy




# google approval for send,reply, forward 


# ---------- PART A: APPROVAL MACHINE ----------

GMAIL_MCP_URL = "https://gmailmcp.googleapis.com/mcp/v1"

def build_base_meta():
    return {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientInfo": {"name": "Salman CLI Agent", "version": "1.0.0"},
        "io.modelcontextprotocol/clientCapabilities": {"elicitation": {"form": {}}},
    }
async def send_rpc(token, payload):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2026-07-28",
        "Mcp-Method": payload.get("method", ""),
    }
    tool_name = payload.get("params", {}).get("name")
    if tool_name:
        headers["Mcp-Name"] = tool_name

    async with aiohttp.ClientSession() as session:
        async with session.post(GMAIL_MCP_URL, headers=headers, json=payload) as resp:
            text = await resp.text()
            if "data:" in text:
                lines = [l[5:].strip() for l in text.splitlines() if l.startswith("data:")]
                return json.loads(lines[-1])
            return json.loads(text)

def ask_user(elicitation_req):
    params = elicitation_req.get("params", {})
    print("\n=== Google asks for approval ===")
    print(params.get("message", "Confirm this action?"))

    schema = params.get("requestedSchema", {}).get("properties", {})
    if not schema:
        return {"action": "cancel"}
    field_key, field_schema = next(iter(schema.items()))

    if "enum" in field_schema:
        values = field_schema["enum"]
        names = field_schema.get("enumNames", values)
    else:
        values = [o["const"] for o in field_schema.get("oneOf", [])]
        names = [o.get("title", o["const"]) for o in field_schema.get("oneOf", [])]

    for i, name in enumerate(names, start=1):
        print(f"  [{i}] {name}")
    choice = input("Type the number, or c to cancel: ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(values):
        return {"action": "accept", "content": {field_key: values[int(choice) - 1]}}
    return {"action": "cancel"}

async def call_mcp_with_approval(token, tool_name, tool_args):
    base_params = {"name": tool_name, "arguments": copy.deepcopy(tool_args), "_meta": build_base_meta()}
    response = await send_rpc(token, {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": copy.deepcopy(base_params)})

    for round_no in range(2, 5):
        result = response.get("result", {})
        if result.get("resultType") != "input_required":
            return response

        input_responses = {}
        for req_key, req in result.get("inputRequests", {}).items():
            if req.get("method") == "elicitation/create":
                input_responses[req_key] = ask_user(req)
        if not input_responses:
            return response

        retry_params = copy.deepcopy(base_params)
        retry_params["requestState"] = result.get("requestState")
        retry_params["inputResponses"] = input_responses
        response = await send_rpc(token, {"jsonrpc": "2.0", "id": round_no, "method": "tools/call", "params": retry_params})

    return response
# ---------- END PART A ----------

