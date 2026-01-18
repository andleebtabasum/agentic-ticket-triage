import time
from fastapi import FastAPI
from app.model import TicketInput
from app.agents import (
    classifier_agent,
    decision_agent,
    response_agent,
    validator_agent
)
from app.utils import safe_agent_call
from app.db import store_ticket, fetch_decisions

app = FastAPI()



def run_agents(ticket: TicketInput):
    ctx = {
        "ticket_id": ticket.ticket_id,
        "message": ticket.message,
        "customer_tier": ticket.customer_tier
    }

    ctx = safe_agent_call(
        classifier_agent,
        ctx,
        fallback={"category": "other", "confidence": 0.5}
    )

    ctx = safe_agent_call(
        decision_agent,
        ctx,
        fallback={"decision": "request_info", "reason": "Decision error"}
    )

    ctx = safe_agent_call(
    response_agent,
    ctx,
    fallback={"response": "Unable to generate response at this time."}
)


    ctx = safe_agent_call(
        validator_agent,
        ctx,
        fallback={"final_action": "request_info", "agent_notes": ["Validation fallback"]}
    )

    return ctx



@app.post("/triage")
def triage(ticket: TicketInput):
    start = time.time()
    ctx = run_agents(ticket)
    latency = round((time.time() - start) * 1000, 2)

    store_ticket(
        ticket.ticket_id,
        ctx["category"],
        ctx["final_action"],
        ctx["confidence"]
    )

    return {
        "ticket_id": ticket.ticket_id,
        "category": ctx["category"],
        "decision": ctx["decision"],
        "final_action": ctx["final_action"],
        "response": ctx["response"],
        "confidence": ctx["confidence"],
        "agent_notes": ctx["agent_notes"] + [f"Latency: {latency} ms"]
    }




@app.get("/stats")
def stats():
    rows = fetch_decisions()
    total = len(rows)

    if total == 0:
        return {}

    return {
        "avg_latency_ms": None,
        "tickets_processed": total,
        "escalation_rate": round(sum(1 for r in rows if r["decision"] == "escalate") / total, 2),
        "auto_reply_rate": round(sum(1 for r in rows if r["decision"] == "auto_reply") / total, 2)
    }
