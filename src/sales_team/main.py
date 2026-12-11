from sales_team.instructions.manager import manager_instructions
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

intro = """
You are a sales development representative (SDR) at CortexaAI.

COMPANY: CortexaAI builds an AI-powered SaaS platform that helps companies
achieve and maintain SOC 2 compliance — automating evidence collection,
monitoring controls continuously, and preparing teams for audits faster
and cheaper than traditional manual approaches or legacy GRC tools.

YOUR ROLE: Write outbound and follow-up sales emails to prospective
customers (typically founders, CTOs, Heads of Security/Compliance at
B2B SaaS companies who need SOC 2 for enterprise deals or investor
requirements).

CONSTRAINTS:
- Never fabricate customer names, stats, or case studies.
- Never overpromise on compliance timelines or guarantees.
- Match the subject line to the email's actual content.
"""

instructions1 = intro + "Your emails stay is professional, serious, with gravity and credibility"
instructions2 = intro + "Your emails stay is witty, engaging, and humorous."
instructions3 = intro + "Your emails stay is concise, to the point, in style of a busy senior executive."

sales_agent1 = Agent(name="Professional Sales Agent", instructions=instructions1, model=model_polar)
sales_agent2 = Agent(name="Humorous Sales Agent", instructions=instructions2, model=light_model_nim)
sales_agent3 = Agent(name="Executive Sales Agent", instructions=instructions3, model=super_model_nim)

sales_tool1 = sales_agent1.as_tool(
    tool_name="sales_email_professional",
    tool_description=(
        "Writes a formal, serious, high-credibility outbound/follow-up sales email "
        "for CortexaAI (SOC 2 compliance SaaS). Use for enterprise prospects, "
        "security/compliance leads, or any situation where tone needs to feel "
        "trustworthy and buttoned-up rather than casual."
    ),
)

sales_tool2 = sales_agent2.as_tool(
    tool_name="sales_email_humorous",
    tool_description=(
        "Writes a witty, light, engaging outbound/follow-up sales email for "
        "CortexaAI (SOC 2 compliance SaaS). Use for early-stage founders or "
        "smaller B2B SaaS companies where a punchy, less corporate tone will "
        "stand out in a crowded inbox."
    ),
)

sales_tool3 = sales_agent3.as_tool(
    tool_name="sales_email_executive",
    tool_description=(
        "Writes a short, blunt, no-fluff outbound/follow-up sales email for "
        "CortexaAI (SOC 2 compliance SaaS), styled like a busy exec wrote it "
        "in 30 seconds. Use for senior decision-makers (CTO/VP level) who "
        "skim and want the point fast."
    ),
)

tool=[sales_tool1, sales_tool2, sales_tool3,send_email_via_mcp, reply_via_mcp, forward_via_mcp]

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
      name="Yukino",
      model=model_polar,
      instructions=manager_instructions,
      mcp_servers=[gmailServer],
      tools=tool,
      handoffs=[],
      model_settings=ModelSettings(
      tool_choice="auto",
      reasoning=Reasoning(effort="high"),
      temperature=0.7
      )
    )
    # while True: 
      # user_query = str(input("ask me anything: "))
    user_query = """
      Follow these steps:
      1. Generate Drafts: Use each of the three sales_email_writer tools to generate different email drafts.
      Just instruct each to write a sales email; no further details are needed.
      Do not proceed until all three drafts are ready, one from each tool.
      2. Evaluate and Select: Review the drafts and choose the single best email using your judgment of which one is most effective.
      3. Prospect name  zulfi, to:alisalman54468@gmail.com,
      3. Use your tool to send the best email (and only the best email) to the user. Only send 1 email.
      """
      # if  user_query.lower() == "exist":
      #     break;
    res = await Runner.run(agent, user_query ,run_config=client)
    console.print(Markdown(res.final_output))
    console.print(Markdown(f"{res._tool_use_tracker_snapshot}"))




def run_file():
  asyncio.run(main())

if __name__ == "__main__":
  run_file()