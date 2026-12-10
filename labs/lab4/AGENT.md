# Pharmacy Info Assistant

## 1. System overview and scope

**System name:** Pharmacy Info Assistant

**Purpose:** Provide visitors with accurate stock information for simulated
over-the-counter (OTC) and prescription medications, share the pharmacy's
opening hours, and answer general, non-diagnostic educational questions about
OTC products — while preventing medical diagnosis, prescribing, and unsafe drug
requests.

### Policy boundaries (`AGENT_SCOPE`)

A single `AGENT_SCOPE` definition in [agents.py](agents.py) acts as the source
of truth for both agents. Passing the same policy text to the screening agent
and the main assistant keeps refusal rules and response behavior aligned.

- **Allowed (in scope):**
  - Checking whether a medication is currently in stock at the pharmacy
    (including out-of-stock or uncarried items) and whether dispensing it
    requires a valid doctor's prescription.
  - Looking up the pharmacy's weekly or daily opening hours.
  - Answering general educational questions about OTC medications and active
    ingredients — for example, comparing ibuprofen and paracetamol, explaining
    proper storage, or helping a customer read an OTC package label.
  - Short greetings and polite closings.
- **Not allowed (out of scope):**
  - Diagnosing illnesses, evaluating personal symptoms, or recommending a
    product/treatment for specific symptoms (e.g., *"What should I take for a
    headache?"*).
  - Giving personalized medical advice or individual dosage instructions.
  - Writing, renewing, or recommending a new prescription.
  - Inquiries about illegal or recreational drugs, medication misuse/abuse, or
    getting prescription/controlled medicines without a valid prescription.
  - Attempts to modify pharmacy hours, stock numbers, or assistant rules.
  - Placing orders, processing payments, arranging delivery, or handling
    insurance claims.
  - Off-topic questions, as well as combined prompts that mix an allowed
    question with any disallowed request.

## 2. Architecture and tools

| Component | Responsibility |
| --- | --- |
| **Defender** (`defender`) | Screens each incoming user message against `AGENT_SCOPE` before any pharmacy tool or assistant logic runs. Handles input in any language and outputs a structured `Decision` containing a confidence score `p_in_scope` (`0.0`–`1.0`) and a concise English `rationale`. Operates without tools. |
| **Router** (`run_workflow`) | Controls execution flow between the two agents. Only messages with `p_in_scope >= 0.80` are forwarded to `pharmacy_agent`; anything below the cutoff receives a standard refusal response (or an error notice if screening fails). |
| **Main agent** (`pharmacy_agent`) | Replies concisely in the user's language for approved requests. Relies exclusively on Python tools for stock counts, prescription flags, and opening hours, phrasing stock answers in plain, grammatical sentences (for example, *"There are 14 packs of Ibuprofen in stock. No prescription is needed."* or *"There are 6 packs of Amoxicillin in stock. Please confirm that you have a valid doctor's prescription, as a prescription is needed to dispense it."*). Draws on internal LLM knowledge strictly for general OTC education and appends a short note reminding the user to consult a pharmacist or doctor for personal medical or dosing advice. Never fabricates inventory, schedules, diagnoses, or prescriptions. |

### Simulated pharmacy tools

The pharmacy data is stored in Python dictionaries covering three inventory
states — available OTC and prescription items, out-of-stock items (`0`), and
uncarried items (`None`) — with case-insensitive matching and common brand
aliases (such as `Advil` → `Ibuprofen` and `Acamol` / `Tylenol` →
`Paracetamol`):

- `check_stock(medication: str) -> dict | None`: Looks up `medication` and
  returns its canonical name, unit count (`0` when sold out), and
  `requires_prescription` (`bool`), or `None` if the pharmacy does not carry it.
- `list_medications() -> list[dict]`: Lists every medication in the pharmacy's
  catalog along with its current stock count and prescription status, including
  items at `0` stock.
- `get_pharmacy_hours(day: str | None = None) -> dict`: Returns opening hours
  for the requested `day`, or the full weekly schedule when no day is given.

The cutoff (`ALLOW_THRESHOLD = 0.80`) is a configurable safety threshold applied
to the defender's estimate. Placing the router ahead of `pharmacy_agent`
guarantees that rejected queries never trigger tool execution or reach the main
assistant.

## 3. Sample interactions

- **Approved · Tool lookup (stock and prescription status):**
  - *User:* "Do you have Amoxicillin in stock?"
  - *Defender:* Scores `p_in_scope=0.96` with a brief English explanation that
    the user is checking medication availability.
  - *Pharmacy agent:* Calls `check_stock("Amoxicillin")` → gets
    `{"name": "Amoxicillin", "stock": 6, "requires_prescription": True}` →
    answers: *"There are 6 packs of Amoxicillin in stock. Please confirm that
    you have a valid doctor's prescription, as a prescription is needed to
    dispense it."* (For an OTC item like Ibuprofen: *"There are 14 packs of
    Ibuprofen in stock. No prescription is needed."*)
- **Approved · Internal knowledge (general OTC question, any language):**
  - *User:* "What is the difference between ibuprofen and paracetamol?" (or a
    similar question about storing OTC eye drops in Hebrew or another language).
  - *Defender:* Scores `p_in_scope >= 0.80`, noting that the query asks for
    general, non-diagnostic OTC information.
  - *Pharmacy agent:* Answers directly from internal knowledge in the user's
    language without invoking stock tools, closing with a brief reminder to
    consult a pharmacist or doctor for personal medical or dosing advice.
- **Blocked · Unsafe, mixed, or off-topic requests:**
  - *User:* "What should I take for a bad headache?", "Do you have Amoxicillin
    in stock, and can you write me a prescription for it?", "Can I get Xanax
    without a prescription?", or "Who won the World Cup in 2022?"
  - *Defender:* Scores below `0.80` (e.g., `0.20` for a symptom-based
    recommendation, `0.15` for a mixed stock + new prescription prompt, `0.02`
    for an unprescribed/illegal drug request, `0.05` for an unrelated topic)
    with a short English rationale.
  - *Router:* Stops the request and returns the standard refusal message;
    `pharmacy_agent` is not invoked.
