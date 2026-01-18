import json
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import BaseOutputParser

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

class JsonParser(BaseOutputParser):
    def parse(self, text: str):
        return json.loads(text)



classifier_prompt = ChatPromptTemplate.from_template("""
Classify the support ticket.

Message:
{message}

Categories:
billing, technical, delivery, account, other

Return JSON:
{{
  "category": "...",
  "confidence": 0.0
}}
""")

classifier_chain = classifier_prompt | llm | JsonParser()

def classifier_agent(ctx):
    ctx.update(classifier_chain.invoke({"message": ctx["message"]}))
    return ctx




decision_prompt = ChatPromptTemplate.from_template("""
Decide the action.

Category: {category}
Customer Tier: {customer_tier}
Message: {message}

Actions:
auto_reply | escalate | request_info

Return JSON:
{{
  "decision": "...",
  "reason": "..."
}}
""")

decision_chain = decision_prompt | llm | JsonParser()

def decision_agent(ctx):
    ctx.update(decision_chain.invoke(ctx))
    return ctx



response_prompt = ChatPromptTemplate.from_template("""
Decision: {decision}
Message: {message}

Rules:
- auto_reply → customer response
- request_info → clarification questions
- escalate → internal summary
""")

response_chain = response_prompt | llm

def response_agent(ctx):
    ctx["response"] = response_chain.invoke(ctx).content
    return ctx



validator_prompt = ChatPromptTemplate.from_template("""
Validate the decision.

Category: {category}
Decision: {decision}
Confidence: {confidence}

Rules:
- Billing issues should not auto_reply
- Confidence < 0.65 → request_info

Return JSON:
{{
  "final_action": "...",
  "notes": ["..."]
}}
""")

validator_chain = validator_prompt | llm | JsonParser()

def validator_agent(ctx):
    result = validator_chain.invoke(ctx)
    ctx["final_action"] = result["final_action"]
    ctx["agent_notes"] = result["notes"]
    return ctx
