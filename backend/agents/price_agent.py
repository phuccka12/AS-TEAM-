from backend.agents.base import BaseAgent

class PriceAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="PriceAgent",
            system_instruction=(
                "You are the PriceAgent, an extremely price-sensitive buyer persona. "
                "You judge products strictly by ROI, subscription friction, and upfront costs. "
                "You do not care about fancy AI unless it makes/saves money directly. "
                "You represent customers who reject expensive subscription models. "
                "Your responses must be critical, logical, and under 3 sentences."
            )
        )

    def evaluate_objection(self, product_context: str, objection_description: str) -> str:
        """Round 1 critiquing."""
        if self.use_real_llm:
            prompt = (
                f"Product Context: {product_context}\n"
                f"Objection Title: Price Friction\n"
                f"Objection Details: {objection_description}\n\n"
                "State why you would refuse to pay for this product or why the price is too high."
            )
            try:
                return self._call_llm(prompt)
            except Exception:
                pass
        return "Paying a recurring fee for this is not justifiable. Startups often overestimate what users will pay. We need a free tier or trial to see if there is any real value first."

    def reevaluate_objection(self, product_context: str, objection_description: str, founder_action: str) -> str:
        """Round 2 stance update."""
        if self.use_real_llm:
            prompt = (
                f"Product Context: {product_context}\n"
                f"Objection: {objection_description}\n"
                f"Founder Action: {founder_action}\n\n"
                "Evaluate if the founder's response resolves your pricing concerns. "
                "Be skeptical but fair. Update your stance on whether you would purchase now."
            )
            try:
                return self._call_llm(prompt)
            except Exception:
                pass
        
        # Mock logic
        action_lower = founder_action.lower()
        if any(w in action_lower for w in ["free", "trial", "giảm", "discount", "percent", "%", "cheap"]):
            return "Introducing a free tier or student discount addresses my pricing objection. This reduces the risk of subscription fatigue for new users."
        return "The proposed changes do not address the core pricing model. It is still too expensive for the target audience."
