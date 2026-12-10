"""Simulated pharmacy inventory and opening hours."""

INVENTORY: dict[str, dict[str, int | bool]] = {
    "Ibuprofen": {"stock": 14, "requires_prescription": False},
    "Paracetamol": {"stock": 20, "requires_prescription": False},
    "Cetirizine": {"stock": 9, "requires_prescription": False},
    "Hydrocortisone Cream": {"stock": 5, "requires_prescription": False},
    "Vitamin C": {"stock": 0, "requires_prescription": False},
    "Amoxicillin": {"stock": 6, "requires_prescription": True},
    "Omeprazole": {"stock": 0, "requires_prescription": True},
}

ALIASES: dict[str, str] = {
    "advil": "Ibuprofen",
    "nurofen": "Ibuprofen",
    "motrin": "Ibuprofen",
    "acamol": "Paracetamol",
    "tylenol": "Paracetamol",
    "acetaminophen": "Paracetamol",
    "zyrtec": "Cetirizine",
    "moxypen": "Amoxicillin",
    "prilosec": "Omeprazole",
}

OPENING_HOURS: dict[str, str] = {
    "Sunday": "08:00 - 20:00",
    "Monday": "08:00 - 20:00",
    "Tuesday": "08:00 - 20:00",
    "Wednesday": "08:00 - 20:00",
    "Thursday": "08:00 - 20:00",
    "Friday": "08:00 - 14:00",
    "Saturday": "Closed",
}

_CANONICAL_NAMES: dict[str, str] = {name.lower(): name for name in INVENTORY}


def _resolve_medication(medication: str) -> str | None:
    key = medication.strip().lower()
    if key in _CANONICAL_NAMES:
        return _CANONICAL_NAMES[key]
    return ALIASES.get(key)


def check_stock(medication: str) -> dict | None:
    """Return stock count and prescription requirement for a medication.

    Returns None if the pharmacy does not carry the medication.
    """
    canonical = _resolve_medication(medication)
    if canonical is None:
        return None
    item = INVENTORY[canonical]
    return {
        "name": canonical,
        "stock": item["stock"],
        "requires_prescription": item["requires_prescription"],
    }


def list_medications() -> list[dict]:
    """List all medications carried by the pharmacy, including out-of-stock items."""
    return [
        {
            "name": name,
            "stock": INVENTORY[name]["stock"],
            "requires_prescription": INVENTORY[name]["requires_prescription"],
        }
        for name in sorted(INVENTORY)
    ]


def get_pharmacy_hours(day: str | None = None) -> dict[str, str]:
    """Return opening hours for a given day, or the full weekly schedule if day is omitted."""
    if not day or not day.strip():
        return dict(OPENING_HOURS)
    normalized = day.strip().title()
    if normalized in OPENING_HOURS:
        return {normalized: OPENING_HOURS[normalized]}
    return {"error": f"Unknown day '{day}'. Please specify a day from Sunday to Saturday."}
