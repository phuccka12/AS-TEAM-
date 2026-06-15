from backend.agents.base import BaseAgent

class TrustAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="TrustAgent",
            system_instruction=(
                "You are the TrustAgent, a strict cybersecurity auditor and data privacy advocate. "
                "You do not trust startups with sensitive user data. You demand clear GDPR compliance, "
                "encryption details, transparency about third-party tools (like Plaid/Stripe), "
                "and clear explanations of data storage policies. "
                "Your responses must be skeptical, auditor-like, and under 3 sentences."
            )
        )

    def evaluate_objection(self, product_context: str, objection_description: str) -> str:
        """Round 1 critiquing."""
        if self.use_real_llm:
            prompt = (
                f"Product Context: {product_context}\n"
                f"Objection Title: Security and Trust Barriers\n"
                f"Objection Details: {objection_description}\n\n"
                "State your concerns regarding how user privacy, data storage, or compliance are handled."
            )
            try:
                return self._call_llm(prompt)
            except Exception:
                pass
        return "There is no explicit commitment to data protection or GDPR compliance. Users are expected to hand over sensitive details without clear security shields."

    def reevaluate_objection(self, product_context: str, objection_description: str, founder_action: str) -> str:
        """Round 2 stance update."""
        if self.use_real_llm:
            prompt = (
                f"Product Context: {product_context}\n"
                f"Objection: {objection_description}\n"
                f"Founder Action: {founder_action}\n\n"
                "Evaluate if the founder's response resolves your security and trust concerns. "
                "Confirm if they explicitly mentioned GDPR, encryption, or auditing. Update your stance."
            )
            try:
                return self._call_llm(prompt)
            except Exception:
                pass
                
        action_lower = founder_action.lower()
        if any(w in action_lower for w in ["gdpr", "bảo mật", "encrypt", "secure", "privacy", "compliance", "audit"]):
            return "Publishing a clear privacy compliance sheet and implementing data encryption resolves my trust objection. This shows a commitment to security."
        return "I still don't see any explicit compliance standards or data encryption details. The privacy risks remain high."
