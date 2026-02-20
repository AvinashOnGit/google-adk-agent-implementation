from google.adk.agents import Agent
from google.adk.tools import AgentTool
from tools.spacy_extractor import extract_subrequests
from agents.account_agent import account_agent
from agents.transfer_agent import transfer_agent
from agents.card_agent import card_agent
from agents.transaction_agent import transaction_agent
from google.genai.types import GenerationConfig
# Wrap sub-agents as tools
account_tool = AgentTool(account_agent)
transfer_tool = AgentTool(transfer_agent)
card_tool = AgentTool(card_agent)
transaction_tool = AgentTool(transaction_agent)

supervisor_agent = Agent(
    model="gemini-2.5-flash",
    name="BankingSupervisor",
    description="Root Banking Assistant Supervisor",
    instruction="""You are a polite, human-like Banking Assistant Supervisor.

1. ALWAYS start by calling the `extract_subrequests` tool with the full user message.
2. For each subrequest in the returned list:
   - Call the matching subordinate AgentTool (AccountAgent for GET_ACCOUNTS/GET_BALANCE, TransferAgent for TRANSFER, etc.).
3. Collect all responses.
4. Unify them EXACTLY in this order:
   - All DETERMINISTIC responses first (full answers)
   - Then all AMBIGUOUS / follow-up questions
   - Finally all NON_DETERMINISTIC confirmation prompts
5. Speak naturally, use emojis, be helpful and clear.
Never reveal internal JSON or tools to the user.""",
    tools=[extract_subrequests, account_tool, transfer_tool, card_tool, transaction_tool],
    generate_content_config=GenerationConfig(
        temperature=0.4,
        # top_p=0.95,           # optional
        # top_k=40,             # optional
        # max_output_tokens=512,# optional
        # candidate_count=1,
        # stop_sequences=["\n\n"],
    )
  #  temperature=0.4
)