import sys
import os
# Add the project root to sys.path to resolve 'backend' imports correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import asyncio
import logging
from dotenv import load_dotenv

# Load env variables and configure logger
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'), override=True)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BandWebSocketConnector")

# Import our modular agents
from backend.agents import PriceAgent, TrustAgent, ChallengerAgent, AnalystAgent

# Try importing Thenvoi SDK
try:
    from thenvoi import Agent
    from thenvoi.core.simple_adapter import SimpleAdapter
    SDK_AVAILABLE = True
except ImportError:
    SDK_AVAILABLE = False

# Instantiate local agents
price_agent = PriceAgent()
trust_agent = TrustAgent()
challenger_agent = ChallengerAgent()
analyst_agent = AnalystAgent()

def resolve_mentions_for_reply(msg, tools) -> list[str]:
    # 1. Try to match sender ID from current room participants
    for p in tools.participants:
        if p.get("id") == msg.sender_id:
            handle = p.get("handle") or p.get("name")
            if handle:
                return [handle]
    # 2. Fallback to sender name
    if msg.sender_name:
        return [msg.sender_name]
    # 3. Fallback to first non-agent participant
    for p in tools.participants:
        if p.get("type", "").lower() != "agent":
            handle = p.get("handle") or p.get("name")
            if handle:
                return [handle]
    # 4. Ultimate fallback: first participant in list
    if tools.participants:
        handle = tools.participants[0].get("handle") or tools.participants[0].get("name")
        if handle:
            return [handle]
    return []

if SDK_AVAILABLE:
    class PriceAgentAdapter(SimpleAdapter):
        async def on_message(
            self, msg, tools, history, participants_msg, contacts_msg, *, is_session_bootstrap, room_id
        ) -> None:
            if msg.sender_type == "agent":
                return
            logger.info(f"[PriceAgent] Received chat: '{msg.content}' in room {room_id}")
            reply = price_agent.evaluate_objection(
                product_context="Pre-Launch Product Analysis",
                objection_description=msg.content
            )
            await tools.send_message(reply, mentions=resolve_mentions_for_reply(msg, tools))

    class TrustAgentAdapter(SimpleAdapter):
        async def on_message(
            self, msg, tools, history, participants_msg, contacts_msg, *, is_session_bootstrap, room_id
        ) -> None:
            if msg.sender_type == "agent":
                return
            logger.info(f"[TrustAgent] Received chat: '{msg.content}' in room {room_id}")
            reply = trust_agent.evaluate_objection(
                product_context="Pre-Launch Product Analysis",
                objection_description=msg.content
            )
            await tools.send_message(reply, mentions=resolve_mentions_for_reply(msg, tools))

    class ChallengerAgentAdapter(SimpleAdapter):
        async def on_message(
            self, msg, tools, history, participants_msg, contacts_msg, *, is_session_bootstrap, room_id
        ) -> None:
            if msg.sender_type == "agent":
                return
            logger.info(f"[ChallengerAgent] Received chat: '{msg.content}' in room {room_id}")
            reply = challenger_agent.evaluate_objection(
                product_context="Pre-Launch Product Analysis",
                objection_description=msg.content
            )
            await tools.send_message(reply, mentions=resolve_mentions_for_reply(msg, tools))

    class AnalystAgentAdapter(SimpleAdapter):
        async def on_message(
            self, msg, tools, history, participants_msg, contacts_msg, *, is_session_bootstrap, room_id
        ) -> None:
            if msg.sender_type == "agent":
                return
            logger.info(f"[AnalystAgent] Received chat: '{msg.content}' in room {room_id}")
            analysis = analyst_agent.analyze(
                objection_title="General Concern Analysis",
                objection_desc=msg.content,
                conversation_history=[{"author_name": "Founder", "content": msg.content}]
            )
            reply = json.dumps(analysis, indent=2)
            await tools.send_message(reply, mentions=resolve_mentions_for_reply(msg, tools))


# Helper to start individual agent tasks
async def start_single_agent(name: str, agent_id: str, api_key: str, adapter_instance):
    if not agent_id or agent_id == f"your_{name.lower()}_id_here" or not api_key:
        logger.warning(f"[{name}] Missing ID or API Key in .env. Skipping connection.")
        return

    logger.info(f"[{name}] Connecting agent {agent_id} via WebSocket...")
    try:
        # Create client instance
        agent = Agent.create(
            adapter=adapter_instance,
            agent_id=agent_id,
            api_key=api_key
        )
        # Start connection loop
        await agent.run()
    except Exception as e:
        logger.error(f"[{name}] WebSocket connection error: {e}")

async def main():
    if not SDK_AVAILABLE:
        print("\n[!] 'thenvoi-sdk' is not installed in this environment.")
        print("To install it, run: pip install thenvoi-sdk\n")
        return

    # Load IDs and Tokens (API Keys) from environment
    price_id = os.getenv("PRICE_AGENT_ID", "your_price_id_here")
    price_token = os.getenv("PRICE_AGENT_TOKEN", "")

    trust_id = os.getenv("TRUST_AGENT_ID", "your_trust_id_here")
    trust_token = os.getenv("TRUST_AGENT_TOKEN", "")

    challenger_id = os.getenv("CHALLENGER_AGENT_ID", "your_challenger_id_here")
    challenger_token = os.getenv("CHALLENGER_AGENT_TOKEN", "")

    analyst_id = os.getenv("ANALYST_AGENT_ID", "your_analyst_id_here")
    analyst_token = os.getenv("ANALYST_AGENT_TOKEN", "")

    print("\n=======================================================")
    print("      STARTING MULTI-AGENT WEBSOCKET CLIENT (3.11)")
    print("=======================================================\n")

    # Run all 4 remote agents in parallel
    await asyncio.gather(
        start_single_agent("PriceAgent", price_id, price_token, PriceAgentAdapter()),
        start_single_agent("TrustAgent", trust_id, trust_token, TrustAgentAdapter()),
        start_single_agent("ChallengerAgent", challenger_id, challenger_token, ChallengerAgentAdapter()),
        start_single_agent("AnalystAgent", analyst_id, analyst_token, AnalystAgentAdapter()),
    )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Info] WebSocket connections terminated by user.")
