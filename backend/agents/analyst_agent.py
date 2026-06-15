import json
from typing import List, Dict, Any
from backend.agents.base import BaseAgent

class AnalystAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="AnalystAgent",
            system_instruction=(
                "You are the AnalystAgent. Analyze discussion logs to determine risk mitigation progress. "
                "You must break down the objection into concrete concern points. "
                "Count how many points are RESOLVED and how many remain ACTIVE based on the founder's feedback. "
                "Return a strictly valid JSON containing: "
                "'resolved_points' (list of strings), 'remaining_points' (list of strings), "
                "'status' (one of RESOLVED, MITIGATED, ACTIVE), "
                "'remaining_concerns_summary' (brief string summarizing the remaining risks), "
                "'action_recommendations' (list of 2-3 specific developer tasks to clear the remaining points)."
            )
        )

    def analyze(self, objection_title: str, objection_desc: str, conversation_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        if self.use_real_llm:
            prompt = (
                f"Objection Title: {objection_title}\nDescription: {objection_desc}\n\n"
                f"Conversation History: {json.dumps(conversation_history)}\n\n"
                "Identify which concern sub-points have been fully resolved by the founder, "
                "and which sub-points are still active. Be critical."
            )
            try:
                res = self._call_llm(prompt, json_mode=True)
                return json.loads(res)
            except Exception:
                pass

        # Mock / Rule-Based Parsing Fallback
        founder_feedback = ""
        for log in conversation_history:
            if log.get("author_name") == "Founder" or log.get("agent_name") == "Founder":
                founder_feedback = log.get("content", "").lower()
                
        # Default active state
        resolved = []
        remaining = ["Verify initial price ROI", "Lower upfront commitment barrier", "Provide free-tier plan"]
        status = "ACTIVE"
        summary = "No founder action taken yet."
        recs = ["Introduce a freemium billing tier.", "Add a 14-day free trial button."]

        if founder_feedback:
            # Simple keyword matching to simulate state machine changes
            if any(w in founder_feedback for w in ["free", "trial", "discount", "giảm"]):
                resolved.append("Lower upfront commitment barrier")
                remaining = ["Verify initial price ROI", "Provide free-tier plan"]
                status = "MITIGATED"
                summary = "Founder proposed a discount/trial, but long-term value verification is still pending."
                recs = ["Log usage metrics to show product value.", "Introduce pricing tiers based on usage."]
                
            if any(w in founder_feedback for w in ["gdpr", "bảo mật", "encrypt", "secure", "privacy", "compliance", "audit"]):
                resolved.append("Implement data security encryption")
                remaining = ["Establish formal GDPR audit framework"]
                status = "MITIGATED"
                summary = "Encryption is set up, but formal legal compliance certifications are missing."
                recs = ["Draft and link a GDPR-compliant privacy policy page.", "Create a security status badge in dashboard."]
                
        return {
            "resolved_points": resolved,
            "remaining_points": remaining,
            "status": status,
            "remaining_concerns_summary": summary,
            "action_recommendations": recs
        }
