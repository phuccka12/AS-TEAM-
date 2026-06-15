import os
from dotenv import load_dotenv

# Load environment variables from backend/.env or root .env
load_dotenv()

# LLM Providers
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Naver Band Mock / Live configuration
BAND_MODE = os.getenv("BAND_MODE", "mock")
BAND_ACCESS_TOKEN = os.getenv("BAND_ACCESS_TOKEN", "")
BAND_KEY = os.getenv("BAND_KEY", "")

# Band.ai SDK credentials
BAND_AI_AGENT_ID = os.getenv("BAND_AI_AGENT_ID", "")
BAND_AI_API_KEY = os.getenv("BAND_AI_API_KEY", "")

# Band.ai Webhook integration config
BAND_API_URL = os.getenv("BAND_API_URL", "https://api.band-of-agents.com/v1/messages")
PRICE_AGENT_TOKEN = os.getenv("PRICE_AGENT_TOKEN", "")
TRUST_AGENT_TOKEN = os.getenv("TRUST_AGENT_TOKEN", "")
CHALLENGER_AGENT_TOKEN = os.getenv("CHALLENGER_AGENT_TOKEN", "")
ANALYST_AGENT_TOKEN = os.getenv("ANALYST_AGENT_TOKEN", "")

