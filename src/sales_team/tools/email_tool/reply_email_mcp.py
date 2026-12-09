import json
from sales_team.tools.human_approval.human_approval import call_mcp_with_approval
from sales_team.tools.auth_checker.auth import get_auth_credentials
from agents import function_tool


@function_tool
async def reply_via_mcp(message_id:str, body: str) ->str:
  """Reply to an existing email message by its messageId. Asks the user for approval in the terminal."""
  token = await get_auth_credentials()
  result  = await call_mcp_with_approval(token=token, tool_name="reply", tool_args= {"messageId": message_id,"body": body})
  return json.dumps(result)

