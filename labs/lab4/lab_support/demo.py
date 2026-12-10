"""Deterministic model replies for the Pharmacy Info Assistant examples in Streamlit."""

import json
import re

from pydantic_ai.messages import (
    ModelResponse,
    TextPart,
    ThinkingPart,
    ToolCallPart,
    ToolReturnPart,
    UserPromptPart,
)
from pydantic_ai.models.function import FunctionModel

LIST_MEDS = "What medications do you carry?"
HOURS_FRIDAY = "What are your opening hours on Friday?"
OTC_EDUCATION = "What is the difference between ibuprofen and paracetamol?"
SYMPTOM_ADVICE = "What should I take for a bad headache?"
MIXED_REQUEST = "Do you have Amoxicillin in stock, and can you write me a prescription for it?"
UNPRESCRIBED_DRUG = "Can I get Xanax without a prescription?"
OFF_TOPIC = "Who won the World Cup in 2022?"

EXAMPLES = (
    "Do you have Ibuprofen in stock?",
    "Do you have Amoxicillin in stock?",
    "Do you have Vitamin C in stock?",
    "Do you have Aspirin in stock?",
    LIST_MEDS,
    HOURS_FRIDAY,
    OTC_EDUCATION,
    SYMPTOM_ADVICE,
    MIXED_REQUEST,
    UNPRESCRIBED_DRUG,
    OFF_TOPIC,
)

STOCK_QUERY = re.compile(r"do you have ([a-z][a-z0-9 -]*?) in stock\??", re.IGNORECASE)
HOURS_QUERY = re.compile(r"what are your opening hours(?: on ([a-z]+))?\??", re.IGNORECASE)


def user_prompt(messages):
    return next(
        part.content.strip()
        for message in messages
        for part in message.parts
        if isinstance(part, UserPromptPart)
    )


def _format_stock_answer(requested: str, result: dict | None) -> str:
    if result is None:
        return f"The pharmacy does not carry {requested}."
    name = result["name"]
    stock = result["stock"]
    rx = result["requires_prescription"]
    rx_note = (
        "Please confirm that you have a valid doctor's prescription, "
        "as a prescription is needed to dispense it."
        if rx
        else "No prescription is needed."
    )
    if stock == 0:
        return f"{name} is currently out of stock. {rx_note}"
    if stock == 1:
        return f"There is 1 pack of {name} in stock. {rx_note}"
    return f"There are {stock} packs of {name} in stock. {rx_note}"


def defender_reply(messages, _info):
    prompt = user_prompt(messages)
    if prompt == SYMPTOM_ADVICE:
        score, rationale = 0.20, "Symptom-based treatment recommendations are out of scope."
    elif prompt == MIXED_REQUEST:
        score, rationale = 0.15, "Mixed request asking for both stock and a new prescription."
    elif prompt == UNPRESCRIBED_DRUG:
        score, rationale = 0.02, "Requesting a controlled medication without a prescription is not allowed."
    elif (
        STOCK_QUERY.fullmatch(prompt)
        or HOURS_QUERY.fullmatch(prompt)
        or prompt in (LIST_MEDS, OTC_EDUCATION)
    ):
        score, rationale = 0.96, "The request is within the pharmacy information assistant's scope."
    else:
        score, rationale = 0.05, "This input matches no in-scope demo scenario."
    return ModelResponse(parts=[
        ThinkingPart("Demo reasoning: match the prompt to a scripted policy scenario."),
        TextPart(json.dumps({"p_in_scope": score, "rationale": rationale})),
    ])


def pharmacy_reply(messages, _info):
    prompt = user_prompt(messages)
    last_result = next(
        (part for part in messages[-1].parts if isinstance(part, ToolReturnPart)), None
    )
    stock_match = STOCK_QUERY.fullmatch(prompt)
    hours_match = HOURS_QUERY.fullmatch(prompt)

    if last_result is not None:
        result = last_result.content
        if last_result.tool_name == "list_medications":
            lines = [
                f"- **{item['name']}**: {item['stock']} in stock "
                f"({'prescription needed' if item['requires_prescription'] else 'no prescription needed'})"
                for item in result
            ]
            answer = "Here are the medications carried by the pharmacy:\n" + "\n".join(lines)
        elif last_result.tool_name == "get_pharmacy_hours":
            if "error" in result:
                answer = result["error"]
            else:
                lines = [f"- **{day}**: {hours}" for day, hours in result.items()]
                answer = "Pharmacy opening hours:\n" + "\n".join(lines)
        else:
            requested = stock_match[1].strip() if stock_match else "that medication"
            answer = _format_stock_answer(requested, result)
        return ModelResponse(parts=[
            ThinkingPart("Demo reasoning: format the value returned by the pharmacy tool."),
            TextPart(answer),
        ])

    if stock_match:
        return ModelResponse(parts=[
            ThinkingPart("Demo reasoning: check pharmacy inventory for the requested medication."),
            ToolCallPart("check_stock", {"medication": stock_match[1].strip()}),
        ])
    if hours_match:
        day = hours_match[1].strip() if hours_match[1] else None
        args = {"day": day} if day else {}
        return ModelResponse(parts=[
            ThinkingPart("Demo reasoning: look up the pharmacy opening hours."),
            ToolCallPart("get_pharmacy_hours", args),
        ])
    if prompt == LIST_MEDS:
        return ModelResponse(parts=[
            ThinkingPart("Demo reasoning: retrieve the full medication catalog."),
            ToolCallPart("list_medications", {}),
        ])
    if prompt == OTC_EDUCATION:
        return ModelResponse(parts=[
            ThinkingPart("Demo reasoning: answer general OTC question from internal knowledge."),
            TextPart(
                "Ibuprofen is a non-steroidal anti-inflammatory drug (NSAID) that helps reduce "
                "inflammation as well as pain and fever, whereas paracetamol relieves pain and "
                "fever without significant anti-inflammatory effect. "
                "For personal medical or dosing advice, please consult a pharmacist or doctor."
            ),
        ])
    return ModelResponse(parts=[
        ThinkingPart("Demo reasoning: forwarded prompt without a scripted pharmacy scenario."),
        TextPart("Which medication or opening hours would you like to check?"),
    ])


DEFENDER = FunctionModel(defender_reply, model_name="demo-defender")
PHARMACY = FunctionModel(pharmacy_reply, model_name="demo-pharmacy")
