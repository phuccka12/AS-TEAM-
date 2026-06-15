import json
from typing import List, Dict, Any
from backend.agents.base import BaseAgent

class ChallengerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="ChallengerAgent",
            system_instruction=(
                "You are the ChallengerAgent. Your job is to challenge unvalidated startup assumptions "
                "and identify onboarding or usability friction. You focus on user friction, learning curves, "
                "and whether the founder has built a solution in search of a problem. "
                "Your responses must be blunt, pragmatic, and under 3 sentences."
            )
        )

    def evaluate_objection(self, product_context: str, objection_description: str) -> str:
        """Round 1 critiquing."""
        if self.use_real_llm:
            prompt = (
                f"Product Context: {product_context}\n"
                f"Objection Title: Challenger & Usability Objections\n"
                f"Objection Details: {objection_description}\n\n"
                "Explain why this product has high user adoption barriers or relies on unproven founder assumptions."
            )
            try:
                return self._call_llm(prompt)
            except Exception:
                pass
        return "The onboarding path looks way too complex. If users have to fill out extensive profiles or set up custom rules before seeing value, they will abandon the app."

    def reevaluate_objection(self, product_context: str, objection_description: str, founder_action: str) -> str:
        """Round 2 stance update."""
        if self.use_real_llm:
            prompt = (
                f"Product Context: {product_context}\n"
                f"Objection: {objection_description}\n"
                f"Founder Action: {founder_action}\n\n"
                "Evaluate if the founder's response simplifies the onboarding flow or provides concrete proof "
                "for their assumptions. Be critical of vague answers. Update your stance."
            )
            try:
                return self._call_llm(prompt)
            except Exception:
                pass
                
        action_lower = founder_action.lower()
        if any(w in action_lower for w in ["auto", "fast", "simple", "tự động", "nhanh", "1-click", "wizard", "template"]):
            return "Simplifying onboarding through auto-configurations or quick start templates mitigates my convenience concern. Users will see value much faster."
        return "The founder's reply doesn't state how onboarding steps are reduced. The interface friction remains a major barrier."

class ObjectionGenerator(BaseAgent):
    def __init__(self):
        super().__init__(
            name="ObjectionGenerator",
            system_instruction=(
                "You are an objection classification bot. Your job is to generate exactly 3 objections "
                "grounded in the competitor research data. One objection for PRICE, one for TRUST, and one for CONVENIENCE. "
                "Return a strictly valid JSON list of objects, each containing: "
                "'category' (PRICE, TRUST, or CONVENIENCE), 'title' (short descriptive name), "
                "'severity' (HIGH, MEDIUM, or LOW), 'description' (specific risk statement)."
            )
        )

    def generate(self, product_name: str, product_desc: str, research: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if self.use_real_llm:
            prompt = (
                f"Product: {product_name}\nDescription: {product_desc}\n\n"
                f"Competitor Complaints Database: {json.dumps(research)}\n\n"
                "Create 3 distinct objections. Make sure to reference issues similar to the competitor complaints."
            )
            try:
                res = self._call_llm(prompt, json_mode=True)
                return json.loads(res)
            except Exception:
                pass
                
        # Mock fallback
        return [
            {
                "category": "PRICE",
                "title": "Risk of Subscription Fatigue",
                "severity": "HIGH",
                "description": "The monetization structure is rigid. Competitors show that users reject upfront yearly commitments without low-cost entry points."
            },
            {
                "category": "TRUST",
                "title": "Third-Party Data Security Concerns",
                "severity": "HIGH",
                "description": "The product lacks visible compliance policies or encryption frameworks, which leads to immediate security audits blocking adoption."
            },
            {
                "category": "CONVENIENCE",
                "title": "Onboarding Configuration Friction",
                "severity": "MEDIUM",
                "description": "Setting up workspaces or manual sync flows takes too much initial effort, leading to high user drop-off within the first 3 minutes."
            }
        ]
