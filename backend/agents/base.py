import json
import logging
import requests
from typing import List
import google.generativeai as genai

from backend import config

logger = logging.getLogger("Agents.Base")

# Configure Google GenAI SDK (for embedding model support)
if config.GEMINI_API_KEY:
    genai.configure(api_key=config.GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY not found in config.py.")

def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """Pure-Python Cosine Similarity calculation to avoid numpy dependencies."""
    dot = sum(a * b for a, b in zip(v1, v2))
    mag1 = sum(a * a for a in v1) ** 0.5
    mag2 = sum(b * b for b in v2) ** 0.5
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)

class BaseAgent:
    def __init__(self, name: str, system_instruction: str):
        self.name = name
        self.system_instruction = system_instruction
        self.use_real_llm = bool(config.GEMINI_API_KEY) or bool(config.GROQ_API_KEY)
        self.model_name = "gemini-1.5-flash"
        self.groq_model = "llama-3.3-70b-versatile"


    def _call_llm(self, prompt: str, json_mode: bool = False) -> str:
        """Invokes the Groq API if GROQ_API_KEY is present; otherwise falls back to Gemini API."""
        if not self.use_real_llm:
            raise ValueError(f"LLM API key missing for {self.name}.")

        # 1. Groq Execution Path
        if config.GROQ_API_KEY:
            headers = {
                "Authorization": f"Bearer {config.GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.groq_model,
                "messages": [
                    {"role": "system", "content": self.system_instruction},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2
            }
            if json_mode:
                payload["response_format"] = {"type": "json_object"}
            try:
                response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=20)
                if response.status_code == 200:
                    res_data = response.json()
                    return res_data["choices"][0]["message"]["content"].strip()
                else:
                    logger.error(f"Groq API returned status code {response.status_code}: {response.text}")
            except Exception as e:
                logger.error(f"Error calling Groq API for agent {self.name}: {e}")
            logger.info("Falling back to Gemini API due to Groq failure.")

        # 2. Gemini Fallback Execution Path
        if not config.GEMINI_API_KEY:
            raise ValueError(f"Gemini API key missing and Groq failed for {self.name}.")
        
        try:
            generation_config = {}
            if json_mode:
                generation_config = {"response_mime_type": "application/json"}
                
            model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=self.system_instruction,
                generation_config=generation_config
            )
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error calling Gemini LLM for agent {self.name}: {e}")
            raise e
