import os
import json
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from sqlmodel import Session, select
from datetime import datetime

from backend import config
from backend.database import create_db_and_tables, get_session
from backend.models import Product, Objection, DiscussionLog, BandPost
from backend.band_client import BandClient
from backend.agents import (
    PriceAgent,
    TrustAgent,
    ChallengerAgent,
    ResearchAgent,
    ObjectionGenerator,
    AnalystAgent
)

# Initialize FastAPI App
app = FastAPI(title="AI Pre-Launch Risk Discovery Platform API")

# Add CORS Middleware to enable communication with Vite Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In Hackathon, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Decoupled Agent Entities
band_client = BandClient()
research_agent = ResearchAgent()
price_agent = PriceAgent()
trust_agent = TrustAgent()
challenger_agent = ChallengerAgent()
objection_generator = ObjectionGenerator()
analyst_agent = AnalystAgent()

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# Pydantic schemas
class PitchCreate(BaseModel):
    name: str
    description: str

class FeedbackSubmit(BaseModel):
    founder_action: str
    objection_id: str

def classify_business_model(description: str) -> str:
    """Heuristic helper to classify business models based on pitch description."""
    desc = description.lower()
    if "subscription" in desc or "monthly" in desc or "yearly" in desc or "charge" in desc or "membership" in desc:
        return "Subscription SaaS"
    if "transaction" in desc or "fee per" in desc or "commission" in desc or "cut" in desc:
        return "Transactional Marketplace"
    if "free" in desc and ("ad " in desc or "advertising" in desc or "ads" in desc):
        return "Ad-supported Freemium"
    return "B2B SaaS License"

# Helper to calculate WRI and Launch Decision
def update_product_risk_profile(product_id: str, db: Session):
    product = db.get(Product, product_id)
    if not product:
        return
    
    objections = db.exec(select(Objection).where(Objection.product_id == product_id)).all()
    
    total_wri = 0.0
    for obj in objections:
        # Get severity score
        sev_weight = 3.0 if obj.severity == "HIGH" else (2.0 if obj.severity == "MEDIUM" else 1.0)
        
        # Get mitigation score from structured JSON or fallback status
        mitigation_score = 0.0
        if obj.round_2_summary:
            try:
                summary_data = json.loads(obj.round_2_summary)
                mitigation_score = float(summary_data.get("mitigation_score", 0.0))
            except Exception:
                if obj.status == "MITIGATED":
                    mitigation_score = 0.75
                elif obj.status == "RESOLVED":
                    mitigation_score = 1.0
        else:
            if obj.status == "MITIGATED":
                mitigation_score = 0.75
            elif obj.status == "RESOLVED":
                mitigation_score = 1.0
            
        remaining_risk = sev_weight * (1.0 - mitigation_score)
        total_wri += remaining_risk
        
    product.weighted_risk_index = round(total_wri, 2)
    
    # Decide launch readiness
    if total_wri > 3.0:
        product.launch_decision = "NOT READY"
    elif total_wri >= 1.5:
        product.launch_decision = "LAUNCH WITH CAUTION"
    else:
        product.launch_decision = "READY"
        
    db.add(product)
    db.commit()
    db.refresh(product)
    
    # Update BAND Group Polls matching the Launch decision
    for obj in objections:
        bp = db.exec(select(BandPost).where(BandPost.objection_id == obj.id)).first()
        if bp and bp.poll_id:
            if product.launch_decision == "NOT READY":
                ready, caution, not_ready = 0, 1, 3
            elif product.launch_decision == "LAUNCH WITH CAUTION":
                ready, caution, not_ready = 1, 3, 0
            else:
                ready, caution, not_ready = 4, 0, 0
                
            band_client.vote_poll(bp.poll_id, ready, caution, not_ready)
            bp.poll_ready_votes = ready
            bp.poll_caution_votes = caution
            bp.poll_not_ready_votes = not_ready
            db.add(bp)
            
    db.commit()

# --- API ROUTER ENDPOINTS ---

@app.post("/api/products")
def create_product_pitch(payload: PitchCreate, db: Session = Depends(get_session)):
    """
    Step 1-5: Submit Pitch, Vector Research, Create BAND Posts & Round 1 Comments
    """
    # 1. Save initial Product record
    product = Product(name=payload.name, description=payload.description)
    db.add(product)
    db.commit()
    db.refresh(product)

    # 2. Research Layer (Vector Similarity Search)
    research_reviews = research_agent.retrieve_relevant_reviews(product.description, top_k=3)
    
    # Classify Industry based on closest retrieved competitor review
    if research_reviews:
        product.industry = research_reviews[0].get("industry", "SaaS")
    else:
        product.industry = "General SaaS"
        
    product.business_model = classify_business_model(product.description)
    db.add(product)
    
    # 3. Generate Objections (Price, Trust, Convenience)
    objections_data = objection_generator.generate(product.name, product.description, research_reviews)
    
    for obj_data in objections_data:
        objection = Objection(
            product_id=product.id,
            category=obj_data["category"],
            title=obj_data["title"],
            severity=obj_data["severity"],
            description=obj_data["description"],
            status="ACTIVE"
        )
        db.add(objection)
        db.commit()
        db.refresh(objection)
        
        # 4. Create BAND Post
        post_title = f"[{objection.category} RISK] - {objection.title}"
        post_body = (
            f"Description: {objection.description}\n\n"
            f"Factual Competitor Complaint: {research_reviews[0]['content'] if research_reviews else 'N/A'}"
        )
        band_post_res = band_client.create_post(post_title, post_body)
        
        # Create associated poll
        poll_id = band_client.create_poll(band_post_res["post_id"], "Evaluate Launch Readiness for this risk")
        
        band_post = BandPost(
            objection_id=objection.id,
            band_post_id=band_post_res["post_id"],
            band_link=band_post_res["url"],
            poll_id=poll_id
        )
        db.add(band_post)
        db.commit()

        # 5. Round 1 Discussion: Core Specialty Agent comments under BAND post
        if objection.category == "PRICE":
            agent_comment_text = price_agent.evaluate_objection(product.description, objection.description)
        elif objection.category == "TRUST":
            agent_comment_text = trust_agent.evaluate_objection(product.description, objection.description)
        else:
            agent_comment_text = challenger_agent.evaluate_objection(product.description, objection.description)

        # Write to BAND API
        band_client.create_comment(
            post_id=band_post.band_post_id,
            author_name=f"{objection.category.capitalize()}Agent",
            content=agent_comment_text
        )
        # Write to Local DB
        log = DiscussionLog(
            product_id=product.id,
            objection_id=objection.id,
            agent_name=f"{objection.category.capitalize()}Agent",
            content=agent_comment_text,
            round=1
        )
        db.add(log)
        db.commit()

    # Update WRI index & Poll
    update_product_risk_profile(product.id, db)
    db.refresh(product)

    return {
        "product_id": product.id,
        "name": product.name,
        "description": product.description,
        "industry": product.industry,
        "business_model": product.business_model,
        "launch_decision": product.launch_decision,
        "weighted_risk_index": product.weighted_risk_index,
        "objections": db.exec(select(Objection).where(Objection.product_id == product.id)).all()
    }

@app.post("/api/products/{id}/feedback")
def submit_founder_feedback(id: str, payload: FeedbackSubmit, db: Session = Depends(get_session)):
    """
    Step 6-9: Founder Feedback, Round 2 Stance updates, Checkpoint pulling, Analyst calculation & Poll voting
    """
    product = db.get(Product, id)
    objection = db.get(Objection, payload.objection_id)
    if not product or not objection:
        raise HTTPException(status_code=404, detail="Product or Objection not found.")
        
    bp = db.exec(select(BandPost).where(BandPost.objection_id == objection.id)).first()
    if not bp:
        raise HTTPException(status_code=404, detail="BAND Post mirror not found for this objection.")

    # 1. Founder Feedback: Post Comment to BAND and DB
    band_client.create_comment(
        post_id=bp.band_post_id,
        author_name="Founder",
        content=payload.founder_action
    )
    founder_log = DiscussionLog(
        product_id=product.id,
        objection_id=objection.id,
        agent_name="Founder",
        content=payload.founder_action,
        round=2
    )
    db.add(founder_log)
    db.commit()

    # 2. Round 2 Agent Stance Updates: Agent comments responding to Founder
    if objection.category == "PRICE":
        agent_comment_text = price_agent.reevaluate_objection(product.description, objection.description, payload.founder_action)
    elif objection.category == "TRUST":
        agent_comment_text = trust_agent.reevaluate_objection(product.description, objection.description, payload.founder_action)
    else:
        agent_comment_text = challenger_agent.reevaluate_objection(product.description, objection.description, payload.founder_action)

    band_client.create_comment(
        post_id=bp.band_post_id,
        author_name=f"{objection.category.capitalize()}Agent",
        content=agent_comment_text
    )
    agent_log = DiscussionLog(
        product_id=product.id,
        objection_id=objection.id,
        agent_name=f"{objection.category.capitalize()}Agent",
        content=agent_comment_text,
        round=2
    )
    db.add(agent_log)
    db.commit()

    # 3. Pull Discussion logs (Checkpoint Pulling)
    all_comments = band_client.get_comments(bp.band_post_id)

    # 4. Analyst Agent review
    analysis = analyst_agent.analyze(
        objection_title=objection.title,
        objection_desc=objection.description,
        conversation_history=all_comments
    )
    
    # Calculate mathematically grounded mitigation score: resolved / total
    resolved_count = len(analysis.get("resolved_points", []))
    remaining_count = len(analysis.get("remaining_points", []))
    total_points = resolved_count + remaining_count
    
    mitigation_score = 0.0
    if total_points > 0:
        mitigation_score = round(resolved_count / total_points, 2)
    elif analysis.get("status") == "RESOLVED":
        mitigation_score = 1.0
    elif analysis.get("status") == "MITIGATED":
        mitigation_score = 0.75
    
    # Update Objection State
    objection.status = analysis.get("status", "ACTIVE")
    objection.round_2_summary = json.dumps({
        "resolved_points": analysis.get("resolved_points", []),
        "remaining_points": analysis.get("remaining_points", []),
        "summary": analysis.get("remaining_concerns_summary", ""),
        "mitigation_score": mitigation_score
    })
    objection.updated_at = datetime.utcnow()
    db.add(objection)
    db.commit()

    # 5. Risk Engine: recalculate WRI & update Poll
    update_product_risk_profile(product.id, db)
    
    return {
        "objection_id": objection.id,
        "category": objection.category,
        "status": objection.status,
        "mitigation_score": mitigation_score,
        "remaining_concerns": analysis.get("remaining_concerns_summary", ""),
        "recommendations": analysis.get("action_recommendations", [])
    }

@app.get("/api/products/{id}/dashboard")
def get_product_dashboard(id: str, db: Session = Depends(get_session)):
    """
    Step 10: Retrieve full dashboard metrics and timeline logs
    """
    product = db.get(Product, id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
        
    objections = db.exec(select(Objection).where(Objection.product_id == id)).all()
    logs = db.exec(select(DiscussionLog).where(DiscussionLog.product_id == id).order_by(DiscussionLog.timestamp)).all()
    
    # Construct risk matrix
    risk_matrix = {}
    remaining_risks = []
    resolved_risks = []
    recommendations = []
    
    for obj in objections:
        # Extract mitigation info
        resolved_list = []
        remaining_list = []
        mitigation_val = 0.0
        
        if obj.round_2_summary:
            try:
                summary_data = json.loads(obj.round_2_summary)
                resolved_list = summary_data.get("resolved_points", [])
                remaining_list = summary_data.get("remaining_points", [])
                mitigation_val = summary_data.get("mitigation_score", 0.0)
            except Exception:
                if obj.status == "MITIGATED":
                    mitigation_val = 0.75
                elif obj.status == "RESOLVED":
                    mitigation_val = 1.0
        else:
            if obj.status == "MITIGATED":
                mitigation_val = 0.75
            elif obj.status == "RESOLVED":
                mitigation_val = 1.0

        risk_matrix[obj.category.lower()] = {
            "title": obj.title,
            "severity": obj.severity,
            "status": obj.status,
            "mitigation_score": mitigation_val,
            "resolved_points": resolved_list,
            "remaining_points": remaining_list
        }
        
        # Add to list of remaining or resolved
        if obj.status == "ACTIVE":
            remaining_risks.append(f"{obj.category}: {obj.description}")
        else:
            remaining_str = f" ({len(remaining_list)} remaining)" if remaining_list else ""
            resolved_risks.append(f"{obj.category}: {obj.title}{remaining_str}")
            
    # Compile a quick set of actions
    if product.launch_decision == "NOT READY":
        recommendations = [
            "Adjust pricing immediately to align with customer budget segments.",
            "Formulate and publish a clear GDPR and encryption policy statement.",
            "Create a quick-onboard tutorial flow to reduce setup time below 3 minutes."
        ]
    elif product.launch_decision == "LAUNCH WITH CAUTION":
        recommendations = [
            "Release as a public beta first with active feedback loops.",
            "Highlight security compliance tags on the pricing page."
        ]
    else:
        recommendations = [
            "Proceed with product launch! Monitor pricing conversion metrics.",
            "Run automated penetration testing to maintain trust rating."
        ]

    # Map logs to timelines
    timeline = []
    for log in logs:
        obj = db.get(Objection, log.objection_id)
        category = obj.category if obj else "General"
        
        timeline.append({
            "id": log.id,
            "agent_name": log.agent_name,
            "category": category,
            "content": log.content,
            "round": log.round,
            "timestamp": log.timestamp.isoformat()
        })

    return {
        "product_id": product.id,
        "name": product.name,
        "description": product.description,
        "industry": product.industry,
        "business_model": product.business_model,
        "launch_decision": product.launch_decision,
        "weighted_risk_index": product.weighted_risk_index,
        "risk_matrix": risk_matrix,
        "remaining_risks": remaining_risks,
        "resolved_risks": resolved_risks,
        "recommendations": recommendations,
        "timeline": timeline,
        "objections": [
            {
                "id": o.id,
                "category": o.category,
                "title": o.title,
                "severity": o.severity,
                "status": o.status,
                "description": o.description,
                "band_link": o.band_post.band_link if o.band_post else "#"
            } for o in objections
        ]
    }

# --- REMOTE AGENT WEBHOOK ENDPOINTS (BAND.AI) ---

class BandWebhookPayload(BaseModel):
    message: str
    room_id: str

def send_message_to_band_ai(room_id: str, content: str, agent_token: str):
    """Helper to post replies back to band.ai room via REST API."""
    import requests
    url = config.BAND_API_URL
    headers = {
        "Authorization": f"Bearer {agent_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "room_id": room_id,
        "content": content
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=10)
        logger.info(f"Post back to band.ai status: {res.status_code}")
    except Exception as e:
        logger.error(f"Failed to post back to band.ai: {e}")

@app.post("/webhook/price-agent")
def price_agent_webhook(payload: BandWebhookPayload, token: Optional[str] = None):
    agent_token = token or config.PRICE_AGENT_TOKEN or config.BAND_AI_API_KEY
    reply = price_agent.evaluate_objection(
        product_context="Pre-Launch Product Analysis",
        objection_description=payload.message
    )
    if agent_token:
        send_message_to_band_ai(payload.room_id, reply, agent_token)
    return {"status": "success", "reply": reply}

@app.post("/webhook/trust-agent")
def trust_agent_webhook(payload: BandWebhookPayload, token: Optional[str] = None):
    agent_token = token or config.TRUST_AGENT_TOKEN or config.BAND_AI_API_KEY
    reply = trust_agent.evaluate_objection(
        product_context="Pre-Launch Product Analysis",
        objection_description=payload.message
    )
    if agent_token:
        send_message_to_band_ai(payload.room_id, reply, agent_token)
    return {"status": "success", "reply": reply}

@app.post("/webhook/challenger-agent")
def challenger_agent_webhook(payload: BandWebhookPayload, token: Optional[str] = None):
    agent_token = token or config.CHALLENGER_AGENT_TOKEN or config.BAND_AI_API_KEY
    reply = challenger_agent.evaluate_objection(
        product_context="Pre-Launch Product Analysis",
        objection_description=payload.message
    )
    if agent_token:
        send_message_to_band_ai(payload.room_id, reply, agent_token)
    return {"status": "success", "reply": reply}

@app.post("/webhook/analyst-agent")
def analyst_agent_webhook(payload: BandWebhookPayload, token: Optional[str] = None):
    agent_token = token or config.ANALYST_AGENT_TOKEN or config.BAND_AI_API_KEY
    analysis = analyst_agent.analyze(
        objection_title="General Concern Analysis",
        objection_desc=payload.message,
        conversation_history=[{"author_name": "Founder", "content": payload.message}]
    )
    reply = json.dumps(analysis)
    if agent_token:
        send_message_to_band_ai(payload.room_id, reply, agent_token)
    return {"status": "success", "reply": analysis}

