from sales_team.tools.email_tool.forward_email_mcp import forward_via_mcp
from sales_team.tools.email_tool.reply_email_mcp import reply_via_mcp
from sales_team.tools.email_tool.send_email_mcp import send_email_via_mcp
from sales_team.tools.human_approval.human_approval import call_mcp_with_approval
from sales_team.tools.auth_checker.auth import get_auth_credentials
from openai.types import Reasoning
import asyncio 
import os
from agents import MultiProvider, RunConfig, Agent , SQLiteSession, Runner, RunContextWrapper, ModelSettings, set_tracing_disabled
from agents.mcp import MCPServerStreamableHttp , create_static_tool_filter
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
import json





set_tracing_disabled(disabled=True)
load_dotenv(override=True)
# path variables 
base_uri = os.getenv("NIM_BASE_URL")
api_key = os.getenv("NIM_API_KEY")
base_uri = os.getenv("NIM_BASE_URL")
super_model_nim = os.getenv("model_super")
light_model_nim = os.getenv("model_lightning")
model_polar = os.getenv("model_polar")

session = SQLiteSession("convo", "db1")
console = Console()



# configs for different models 
model_config = MultiProvider(openai_api_key=api_key, openai_base_url=base_uri, openai_use_responses=False, unknown_prefix_mode="model_id")


client = RunConfig(model_provider=model_config)








async def main():
  token = await get_auth_credentials()
    
  async with MCPServerStreamableHttp(
    name="gmail",
    params={
      "url": "https://gmailmcp.googleapis.com/mcp/v1",
      "headers" : {"Authorization": f"Bearer {token}"},
      "timeout": 30,
    },
    cache_tools_list=True, 
    tool_filter=create_static_tool_filter(blocked_tool_names=["send_message", "reply", "forward"])
    ) as gmailServer:
    agent = Agent(
      name="Assistant",
      model=model_polar,
      instructions="You are a helpful Gmail assistant. For sending a new email use send_email_via_mcp. For replying use reply_via_mcp with the messageId of the message. For forwarding use forward_via_mcp. You have no other send, reply, or forward tool, never invent one.",
      mcp_servers=[gmailServer],
      tools=[send_email_via_mcp, reply_via_mcp, forward_via_mcp],
      model_settings=ModelSettings(
      reasoning=Reasoning(effort="high"),
      temperature=0.7
      )
    )
    while True: 
      user_query = str(input("ask me anything: "))
      if  user_query.lower() == "exist":
          break;
      res = await Runner.run(agent, user_query, session=session ,run_config=client)
      console.print(Markdown(res.final_output))
      console.print(Markdown(f"{res._tool_use_tracker_snapshot}"))




def run_file():
  asyncio.run(main())

if __name__ == "__main__":
  run_file()