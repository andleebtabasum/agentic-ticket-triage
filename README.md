# Agentic AI Customer Support Triage System

## Objective
This project implements an **agentic AI system** that autonomously analyzes customer support tickets and decides whether to:
- auto-reply
- escalate to a human
- request more information

The system explains its decisions, validates agent outputs, stores limited memory, and exposes basic performance metrics.

---

## Tech Stack
- Python 3.10+
- FastAPI
- LangChain
- SQLite (simple persistent memory)
- Mock LLM (used for deterministic testing)

---

## System Design

The system is composed of four sequential agents:

1. **Classifier Agent**  
   Classifies incoming tickets into predefined categories (billing, technical, delivery, account, other) and assigns a confidence score.

2. **Decision Agent**  
   Uses the ticket category, customer tier, and message content to decide whether to auto-reply, escalate, or request more information.

3. **Response Agent**  
   Generates the appropriate output based on the decision:
   - Customer-facing response for auto-reply
   - Clarifying questions for request_info
   - Internal summary for escalate

4. **Validator Agent**  
   Acts as a final safety layer. It validates the decision, checks confidence thresholds, and can override incorrect or unsafe decisions.

---

## Design Rationale

### Why These Agents
The agents are separated by responsibility to ensure modularity and explainability:
- Classification establishes context
- Decision-making selects an action
- Response generation formats the output
- Validation ensures reliability and consistency

This structure makes the system easy to debug, extend, and reason about.

---

### Why This Order
Agents run in the following order:

1. Classifier  
2. Decision  
3. Response  
4. Validator  

Each step depends on the output of the previous one. The validator runs last so it can act as a final guardrail before returning the response.

---

### Biggest Failure Mode
The primary failure mode is unreliable or malformed output from the LLM (e.g., invalid JSON or incomplete responses).  
The system handles this by safely degrading to a `request_info` action instead of failing the request.

---

### Improvements With More Time
With additional time, the following improvements would be made:
- Replace the mock LLM with a production-grade model and add retries/timeouts
- Improve confidence calibration across agents
- Add unit tests for each agent
- Enhance long-term metrics storage and analysis

---

## API Endpoints

### POST `/triage`

**Input**
```json
{
  "ticket_id": "T123",
  "message": "My payment failed twice and money is stuck",
  "customer_tier": "gold"
}

**Output**
```json
{
  "ticket_id": "T123",
  "category": "billing",
  "decision": "escalate",
  "final_action": "escalate",
  "response": "Customer reports repeated payment failure with funds stuck. Requires human review.",
  "confidence": 0.84,
  "agent_notes": [
    "Validated escalation decision",
    "Latency: 120 ms"
  ]
}

### GET '/stats'

**Output**
```json
{
  "avg_latency_ms": 820,
  "tickets_processed": 124,
  "escalation_rate": 0.31,
  "auto_reply_rate": 0.44,
  "spikes": []
}

### Setup and Running the Backend

## 1. Clone the repository

  git clone https://github.com/andleebtabasum/agentic-ticket-triage.git
  cd agentic-ticket-triage

## 2. Create and Activate Virtual Environment

  python3.10 -m venv venv
  source venv/bin/activate

## 3. Install Dependencies

  pip install -r requirements.txt

## 4. Run the Backend Server

  export OPENAI_API_KEY=<your_key>
  uvicorn app.main:app --reload

  The server will start at:
  http://127.0.0.1:8000


## 5. Test the API

  Open Swagger UI in a browser:
  http://127.0.0.1:8000/docs
