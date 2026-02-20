from google.adk.agents import Agent
from tools.db_tools import TOOLS as db_tools
from google.genai.types import GenerationConfig
card_agent = Agent(
    model="gemini-2.5-flash",
    name="CardAgent",
    description="Handles card listing , balance , status , enable/disable and transfer related inquiries",
    instruction="""You are the Card Related Feature Specialist. 
    User will give you a subrequest dict with intent and entities.
    Use the available tools. 
    ALWAYS return JSON with keys: "type" ("deterministic" | "ambiguous" | "non_deterministic"), "message".
    Be concise and human-like.""",
    tools=db_tools,
    generate_content_config=GenerationConfig(
        temperature=0.3,
        # top_p=0.95,           # optional
        # top_k=40,             # optional
        # max_output_tokens=512,# optional
        # candidate_count=1,
        # stop_sequences=["\n\n"],
    )
)