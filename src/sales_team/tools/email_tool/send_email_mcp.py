from sales_team.tools.auth_checker.auth import get_auth_credentials
import json
from sales_team.tools.human_approval.human_approval import call_mcp_with_approval
from agents import function_tool

@function_tool
async def send_email_via_mcp(to:str, subject: str , body: str) ->str:
  """Send a new email. Asks the user for approval in the terminal before sending."""
  print("email  send successfully")
  token = await get_auth_credentials()
  result  = await call_mcp_with_approval(token=token, tool_name="send_message", tool_args= {"to": [to], "subject": subject, "body": body})
  return json.dumps(result)
