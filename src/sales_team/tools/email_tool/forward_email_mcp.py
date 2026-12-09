import json
from sales_team.tools.human_approval.human_approval import call_mcp_with_approval
from sales_team.tools.auth_checker.auth import get_auth_credentials
from agents import function_tool


@function_tool
async def forward_via_mcp(message_id:str, to: str, note: str = "") ->str:
  """Forward an existing email message by its messageId to a new recipient. Asks the user for approval in the terminal."""
  token = await get_auth_credentials()
  args = {"messageId": message_id, "to": [to]}
  if note:
    args["forwardText"] = note
  result  = await call_mcp_with_approval(token=token, tool_name="reply", tool_args=args)
  return json.dumps(result)