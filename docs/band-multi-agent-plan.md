# Band of Agents Hackathon Implementation Plan

## 1. Hackathon fit

This project should be positioned as a **pre-launch risk governance workflow** for startup teams. It fits the Band of Agents Hackathon because the product already models an enterprise-style review process: research a pitch, identify launch risks, debate mitigation, and make a traceable readiness decision.

Primary track:

- **Track 3: Regulated & High-Stakes Workflows** because the workflow focuses on risk, trust, privacy, compliance, traceability, and careful launch decisions.

Secondary track:

- **Track 1: Internal Enterprise Workflows** because the same system can be framed as an internal approval workflow before product launch.

The hackathon challenge requires at least 3 agents collaborating through Band, with Band acting as the coordination layer rather than a final notification channel. The judging criteria emphasize:

- application of Band as the coordination layer;
- clear task handoffs, shared context, role specialization, task state, and coordination;
- an understandable presentation of the multi-agent workflow;
- business value for a real enterprise process;
- originality beyond a simple chatbot or linear automation.

Source: <https://lablab.ai/ai-hackathons/band-of-agents-hackathon>

## 2. Current system reality

The repository already has a useful base:

- FastAPI backend in `backend/main.py`
- one `Product` with multiple `Objection` records;
- one `BandPost` mirror per objection;
- `DiscussionLog` timeline for the dashboard;
- `BandClient` with mock/live post, comment, poll, and comment pull support;
- specialized agents: `PriceAgent`, `TrustAgent`, `ChallengerAgent`, `AnalystAgent`;
- `ResearchAgent` reading local competitor context from `local_kb.json`;
- React dashboard with pitch submission, Band-room style timeline, and launch readiness.

Current gaps against the hackathon rubric:

- `create_product_pitch()` and `submit_founder_feedback()` still call agents directly from the backend.
- Band comments are mostly output records, not task handoffs.
- WebSocket adapters ignore messages from other agents, so agent-to-agent collaboration does not happen yet.
- `DiscussionLog` has no structured fields for `message_type`, `task_id`, `status`, or `next_agent`.
- The dashboard does not expose task state or handoff sequence clearly enough for judging.

## 3. Target demo workflow

For the hackathon demo, keep the current **one objection = one Band thread** design. This matches the existing `BandPost.objection_id` model and avoids a risky pitch-level refactor.

Main demo thread should use a `TRUST` or `PRICE` objection, not `CONVENIENCE`, because role specialization is clearer:

- `PlannerAgent` creates the task and assigns the next role.
- `TrustAgent` or `PriceAgent` performs specialist analysis.
- `ChallengerAgent` reviews the specialist output and challenges weak assumptions.
- `AnalystAgent` synthesizes the full thread and decides whether the objection is `ACTIVE`, `MITIGATED`, or `RESOLVED`.

The demo story:

1. Founder submits a startup pitch.
2. Backend creates three objections as it does today.
3. For each objection, backend creates a Band thread.
4. `PlannerAgent` posts a structured plan into the thread.
5. The assigned specialist reads the plan from Band and posts analysis.
6. `ChallengerAgent` reads the specialist output from Band and posts review/challenge.
7. `AnalystAgent` reads the whole thread from Band and posts synthesis.
8. Founder submits mitigation for one objection.
9. The same thread runs a reevaluation cycle.
10. Dashboard shows the role sequence, task status, remaining concerns, and updated launch readiness.

This satisfies the hackathon requirement because Band is used in the middle of the workflow for context sharing, delegation, review, and decision-making.

## 4. Band message contract

Each Band comment should contain a readable message plus a machine-readable metadata block. The metadata lets the backend and agents parse workflow state without relying on custom Band payload support.

Use this payload shape:

```json
{
  "task_id": "uuid",
  "product_id": "uuid",
  "objection_id": "uuid",
  "message_type": "PLAN|ANALYSIS|CHALLENGE|SYNTHESIS|FOUNDER_REPLY",
  "sender_role": "PlannerAgent|PriceAgent|TrustAgent|ChallengerAgent|AnalystAgent|Founder",
  "status": "OPEN|IN_PROGRESS|WAITING_REVIEW|DECIDED",
  "next_agent": "PriceAgent|TrustAgent|ChallengerAgent|AnalystAgent|null",
  "summary": "short human summary"
}
```

Processing rules:

- An agent only responds when `next_agent` matches its role.
- An agent never responds to its own previous message.
- `ChallengerAgent` must respond to the specialist output, not directly to the initial pitch.
- `AnalystAgent` is the only agent allowed to emit `SYNTHESIS` with `DECIDED`.
- Backend updates `Objection.status`, `round_2_summary`, WRI, and poll votes only after Analyst synthesis.

## 5. Implementation phases

### Phase 1: Structured message support

Add helper functions to format and parse Band collaboration messages. Keep plain text readable for demo, but store the parsed metadata in the database.

Minimal model change:

- extend `DiscussionLog` with optional `task_id`, `message_type`, `sender_role`, `status`, and `next_agent`;
- keep existing `agent_name`, `content`, and `round` fields so the current dashboard does not break.

### Phase 2: Add PlannerAgent

Create `backend/agents/planner_agent.py`.

Planner responsibilities:

- create one plan per objection;
- select the specialist based on objection category;
- write the first structured `PLAN` message;
- for founder feedback, restart the thread with a reevaluation plan.

For hackathon scope, do not add a full workflow engine. Planner can be deterministic with LLM-assisted wording.

### Phase 3: Refactor backend flow to Band-first collaboration

Update `create_product_pitch()`:

- keep product creation, research, objection generation, and Band post creation;
- replace direct specialist-only comment with the sequence:
  `PlannerAgent -> SpecialistAgent -> ChallengerAgent -> AnalystAgent`;
- write every step to Band through `BandClient`;
- mirror every step into `DiscussionLog` with metadata.

Update `submit_founder_feedback()`:

- write founder mitigation as `FOUNDER_REPLY`;
- restart reevaluation in the same objection thread;
- run specialist, challenger, and analyst in sequence;
- update scoring only after Analyst synthesis.

This can be implemented synchronously for demo stability. Live WebSocket agent-to-agent handling can remain a secondary enhancement if time is short, as long as Band comments are the shared context passed between each agent step.

### Phase 4: WebSocket runtime alignment

Update `run_websocket_agents.py` so adapters do not ignore all `sender_type == "agent"` messages. Instead:

- parse the metadata block;
- ignore messages without valid workflow metadata;
- ignore messages from the same role;
- respond only when `next_agent` matches the adapter role.

This makes the live Band room match the same collaboration contract as the backend-driven demo.

### Phase 5: Dashboard proof for judges

Keep the current objection-centric UI, but add visible workflow signals:

- role badge: Planner, Specialist, Challenger, Analyst, Founder;
- message type badge: PLAN, ANALYSIS, CHALLENGE, SYNTHESIS, FOUNDER_REPLY;
- task status badge: OPEN, IN_PROGRESS, WAITING_REVIEW, DECIDED;
- next-agent label when a handoff is pending;
- final Analyst decision and remaining concerns.

The goal is for judges to understand the collaboration flow without reading code or raw JSON.

## 6. Demo script

Recommended main demo:

1. Open the app and submit the `SafeSave App` FinTech pitch.
2. Select the TRUST objection thread.
3. Show Planner assigning the trust review task.
4. Show TrustAgent analyzing privacy and credential-handling risk.
5. Show ChallengerAgent challenging the mitigation assumptions.
6. Show AnalystAgent synthesizing status and remaining concerns.
7. Submit founder mitigation, for example: "We will use OAuth/Open Banking, never store bank credentials, publish SOC2 roadmap, and add encryption details."
8. Show the same thread reevaluating through specialist, challenger, and analyst.
9. Switch to dashboard and show WRI, readiness decision, resolved points, and remaining concerns.

This demo maps directly to the judging criteria:

- Band coordination layer: every role writes and reads the shared thread.
- Role specialization: planner, trust specialist, challenger, analyst.
- Task handoff: `next_agent` drives the sequence.
- Task state: status changes from OPEN to DECIDED.
- Business value: startup teams get a traceable pre-launch risk decision.
- Originality: the workflow is not a chatbot; it is a multi-agent review board.

## 7. Definition of done

The project is hackathon-ready when:

- at least one objection thread shows 4 roles collaborating through Band;
- at least 3 agents respond based on previous Band messages;
- all collaboration messages include parseable metadata;
- dashboard shows role sequence, message type, task state, and final decision;
- founder feedback reruns the reevaluation in the same thread;
- Analyst synthesis updates objection status, WRI, poll votes, and launch readiness;
- mock mode can run the whole demo without external keys;
- live Band mode can show the same thread if credentials are available.

## 8. Out of scope for this hackathon

Do not spend hackathon time on:

- pitch-level master threads;
- nested child threads;
- generalized workflow engine;
- production auth and reconciliation for every Band event;
- broad dashboard redesign;
- fully autonomous dynamic agent recruitment.

These are useful later, but they do not improve the core judging story as much as clear Band-mediated collaboration.

## 9. Implementation priority

1. Message contract helpers and `DiscussionLog` metadata.
2. `PlannerAgent`.
3. Backend synchronous Band-first workflow for `POST /api/products`.
4. Reevaluation workflow for `POST /api/products/{id}/feedback`.
5. Dashboard badges for role, type, status, and handoff.
6. WebSocket metadata filtering for live Band room parity.
7. Demo seed and README instructions for the TRUST objection walkthrough.

## 10. Final recommendation

This plan is aligned with the official Band of Agents Hackathon criteria and with the current codebase. The safest path is not to rebuild the architecture. Keep the existing objection-based model, add structured Band-mediated handoffs, make the collaboration visible in the dashboard, and demo one strong TRUST or PRICE thread end to end.
