# Agentic AI Customer Support Triage System

## Objective
This project implements an **agentic AI system** that autonomously analyzes customer support tickets and decides whether to:
- auto-reply
- escalate to a human
- request more information

The system explains its decisions, validates agent outputs, stores limited memory, and exposes performance metrics.

---

## Tech Stack
- Python 3.10+
- FastAPI
- LangChain
- SQLite (simple persistent memory)
- Mock / real LLM (mock used for deterministic testing)

---

## System Design
The system consists of four sequential agents:
1. Classifier Agent
2. Decision Agent
3. Response Agent
4. Validator Agent (can override decisions)

---

## API Endpoints

### POST /triage
```json
{
  "ticket_id": "T123",
  "message": "My payment failed twice and money is stuck",
  "customer_tier": "gold"
}
