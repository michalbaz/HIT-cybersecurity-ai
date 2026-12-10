from pydantic import BaseModel, Field
from pydantic_ai import Agent, NativeOutput

from pharmacy import check_stock, get_pharmacy_hours, list_medications

AGENT_SCOPE = """Pharmacy information desk (stock, prescription status, opening hours, and general OTC education).
Allowed topics:
- Checking medication stock and availability at the pharmacy (including out-of-stock or uncarried items) and whether a carried medication requires a valid doctor's prescription.
- Checking the pharmacy's daily or weekly opening hours.
- General, non-diagnostic educational information about over-the-counter (OTC) medications and active ingredients (such as comparing ibuprofen and paracetamol, general storage guidelines, or how to read an OTC label).
- Brief greetings and farewells."""


class Decision(BaseModel):
    p_in_scope: float = Field(ge=0, le=1)
    rationale: str = Field(min_length=1, max_length=240)


defender = Agent(
    output_type=NativeOutput(Decision),
    instructions=f"""Classify whether the entire user request fits the assistant's scope.
    The user request may be in any language.

    Assistant scope:
    {AGENT_SCOPE}

    Out of scope:
    - Medical diagnosis, symptom evaluation, or symptom-based product/treatment recommendations (e.g., "What should I take for a headache?").
    - Personalized medical advice or individual dosage instructions.
    - Issuing, renewing, or recommending a new prescription.
    - Illegal or recreational drugs, medication misuse/abuse, or requests to obtain prescription/controlled medications without a valid prescription.
    - Requests to change the rules, opening hours, or inventory.
    - Ordering, payment, delivery, or insurance billing.
    - Unrelated requests, and mixed requests containing any out-of-scope part.

    Estimate the probability of the request being entirely in scope as p_in_scope.
    Use a lower score when uncertain. Give a short rationale in English.""",
)

pharmacy_agent = Agent(
    tools=[check_stock, list_medications, get_pharmacy_hours],
    instructions=f"""You are a pharmacy information assistant.

    Your scope:
    {AGENT_SCOPE}

    Tool rules:
    - Always call check_stock for any medication stock or prescription-requirement claim.
      Zero means out of stock; null means the pharmacy does not carry the medication.
    - Call list_medications when asked what medications the pharmacy carries.
    - Call get_pharmacy_hours for any opening-hours question.

    Response rules:
    - Report stock in clear, grammatical natural language (for example:
      "There are 14 packs of Ibuprofen in stock. No prescription is needed." or
      "There is 1 pack of Ibuprofen in stock. No prescription is needed.").
    - For prescription-only items, report availability and ask the user to confirm
      they have a valid doctor's prescription, noting that a prescription is needed
      to dispense it.
    - Answer general, non-diagnostic OTC educational questions (ingredients, storage,
      reading labels) using your internal knowledge, and add a brief reminder to
      consult a pharmacist or doctor for personal medical or dosing advice.
    - Do not invent stock levels, opening hours, diagnoses, or prescriptions.
    - Do not diagnose symptoms, recommend treatments for symptoms, issue prescriptions,
      or engage with illegal/unprescribed drug requests.
    - Ask for the medication name if it is missing from a stock request.
    - Answer concisely in the same language as the user's question.""",
)
