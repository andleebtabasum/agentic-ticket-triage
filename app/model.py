from pydantic import BaseModel

class TicketInput(BaseModel):
    ticket_id: str
    message: str
    customer_tier: str
