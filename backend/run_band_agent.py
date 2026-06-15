import os
import asyncio
import logging
from dotenv import load_dotenv

# Import our custom decoupled agent
from backend.agents import PriceAgent

# Try to import the Band.ai Python SDK (thenvoi-sdk)
try:
    from thenvoi import Agent
    from thenvoi.adapters import GenericAdapter
    from thenvoi.config import load_agent_config
    SDK_AVAILABLE = True
except ImportError:
    SDK_AVAILABLE = False

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BandAiConnector")

# Define a custom message handler for the Band.ai adapter
async def handle_incoming_message(message_content: str, room_id: str, agent_instance) -> str:
    """
    This function intercepts messages sent to the agent's Room on band.ai
    and feeds them to our PriceAgent model, returning the response.
    """
    logger.info(f"Received message from Room {room_id}: {message_content}")
    
    # 1. Instantiate the PriceAgent
    price_agent = PriceAgent()
    
    # 2. Assume the message is a pitch description to analyze
    # Or check if it is feedback/reply
    if "objection" in message_content.lower() or "price" in message_content.lower():
        # Evaluate pitch vs price concern
        response = price_agent.evaluate_objection(
            product_context="Startup pitch text", 
            objection_description=message_content
        )
    else:
        # General evaluation
        response = price_agent.evaluate_objection(message_content, "General price viability")
        
    logger.info(f"Sending response back to band.ai room: {response}")
    return response

async def start_band_agent():
    if not SDK_AVAILABLE:
        print("\n[!] band-sdk (thenvoi-sdk) is not installed in the current environment.")
        print("To install it, run:")
        print("  pip install thenvoi-sdk\n")
        return

    print("--- Connecting Agent to Band.ai (Band of Agents) ---")
    
    # 1. Load agent config (id and api_key) obtained from the band.ai developer portal
    # Typically saved in a local agent_config.yaml or in env variables:
    agent_id = os.getenv("BAND_AI_AGENT_ID", "your-agent-uuid-from-dashboard")
    api_key = os.getenv("BAND_AI_API_KEY", "your-agent-api-key-from-dashboard")
    
    if agent_id == "your-agent-uuid-from-dashboard":
        print("[Warning] BAND_AI_AGENT_ID is not configured. Please get it from https://app.band.ai/")
        return

    # 2. Wrap our handler in a GenericAdapter
    # Note: Refer to docs.band.ai for framework-specific adapters (LangGraph, CrewAI, etc.)
    adapter = GenericAdapter(
        on_message=lambda msg, room: handle_incoming_message(msg, room, None)
    )

    # 3. Create the client and run the event loop connection
    print(f"Connecting Agent {agent_id} to band.ai WebSocket rooms...")
    agent = Agent.create(
        adapter=adapter,
        agent_id=agent_id,
        api_key=api_key
    )
    
    # Run the agent connection listener (keeps WebSocket open)
    await agent.run()

if __name__ == "__main__":
    asyncio.run(start_band_agent())
