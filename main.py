import asyncio
import os
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from agents.supervisor import supervisor_agent
from google.genai import types as genai_types
import uuid
load_dotenv()

async def main():
    USER_ID = "john_doe"
    APP_NAME = "banking_assistant"
    session_service = InMemorySessionService()
    runner = Runner(
        agent=supervisor_agent,
        app_name="banking_assistant",
        session_service=session_service
    )
    session_id = f"cli-{uuid.uuid4().hex[:12]}"
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id
        # Optional: initial_state={}, state_context=None if you need them
    )

    print(f"New session created: {session_id}")

    print("🤖 Banking Assistant (ADK + Gemini Flash) ready!")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("👋 Goodbye!")
            break
        if not user_input:
            continue

        print("Assistant: ", end="", flush=True)

        # Create proper Content object
        user_message = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=user_input)]
        )

        async for event in runner.run_async(
                user_id=USER_ID,
                session_id=session_id,
                new_message=user_message  # ← pass the Content object here
        ):
            # Your existing event printing logic
            if hasattr(event, 'content') and event.content:
                # Usually event.content is already a Content object or has .parts
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        print(part.text, end="", flush=True)
                    # You can also handle function_call / other part types if needed later
            elif hasattr(event, 'payload') and isinstance(event.payload, dict):
                print(event.payload.get("content", ""), end="", flush=True)

        print("\n")

if __name__ == "__main__":
    asyncio.run(main())
    '''
      "Show me my accounts for John Doe"
"What's the balance of acc001 and acc002?"
"Transfer 500 from acc001 to acc002"
"I want to transfer 1000 dollars please"
"What cards do I have and their status?"
https: // aistudio.google.com / app / api - keys
    '''
