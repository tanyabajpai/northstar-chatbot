# intents.py
# ─────────────────────────────────────────────────────────────
# North Star Support Bot – Intent Recognition Engine
#
# Uses keyword-matching + text normalisation to detect user intent.
# No ML or third-party NLP libraries required.
# ─────────────────────────────────────────────────────────────

import re
from enum import Enum, auto


# ── Intent Enum ───────────────────────────────────────────────
class Intent(Enum):
    ORDER_TRACKING = auto()
    RETURNS = auto()
    PRODUCT_RECOMMENDATION = auto()
    HUMAN_HANDOFF = auto()
    SHIPPING_INFO = auto()
    GREETING = auto()
    UNKNOWN = auto()


# ── Keyword Maps ──────────────────────────────────────────────
# Each intent maps to a list of trigger keyword/phrase patterns.
# Patterns are matched against the normalised user input.

INTENT_KEYWORDS: dict[Intent, list[str]] = {
    Intent.ORDER_TRACKING: [
        "order", "track", "package", "shipment", "where is my",
        "order status", "check my order", "check order",
        "track my order", "track order", "find my order",
        "my package", "where's my", "parcel", "delivery status",
        "order number", "wheres my",
    ],
    Intent.RETURNS: [
        "return", "refund", "exchange", "send back", "return policy",
        "return an item", "return item", "exchange product",
        "money back", "return request", "refund request",
        "swap", "replace", "replacement",
    ],
    Intent.PRODUCT_RECOMMENDATION: [
        "recommend", "suggestion", "what should i buy", "looking for",
        "need gear", "need some gear", "product", "help me choose", "find gear",
        "best gear", "what gear", "which product", "shop for",
        "shopping for", "buy", "purchase", "find me", "help me find",
        "gear", "apparel", "equipment", "kit", "supplies",
    ],
    Intent.HUMAN_HANDOFF: [
        "human", "live agent", "agent", "real person", "customer service",
        "talk to someone", "speak to someone", "representative",
        "support team", "person", "human support", "talk to a human",
        "live support", "connect me", "transfer me",
    ],
    Intent.SHIPPING_INFO: [
        "shipping", "delivery", "how long", "shipping time",
        "shipping options", "delivery options", "standard shipping",
        "expedited", "express", "ship time", "how fast",
        "when will it arrive", "delivery time", "ship cost",
        "shipping cost", "shipping fee",
    ],
    Intent.GREETING: [
        "hello", "hi", "hey", "howdy", "good morning", "good afternoon",
        "good evening", "what's up", "sup", "greetings", "start",
    ],
}

# ── Activity Keywords for Product Recommendations ─────────────
# Broad, natural-language keywords users might actually type —
# including seasons, settings, and activities adjacent to our 3 categories.
ACTIVITY_KEYWORDS: dict[str, list[str]] = {
    "camping": [
        "camp", "camping", "campsite", "campfire", "backpack camping",
        "outdoors", "outdoor", "nature", "wilderness", "backcountry",
        "summer", "summer camp", "weekend trip", "overnight", "backpacking",
        "festival", "glamping", "rv", "family trip", "bonfire",
    ],
    "hiking": [
        "hike", "hiking", "trail", "trekking", "trek", "walk",
        "mountain", "mountains", "hill", "hills", "path",
        "day trip", "day hike", "summit", "climb", "ascent",
        "national park", "park", "woods", "forest",
    ],
    "cold weather": [
        "cold", "winter", "snow", "freeze", "freezing",
        "cold weather", "chilly", "icy", "insulated",
        "fall", "autumn", "rainy", "rain", "wet", "wind", "windy",
        "arctic", "ski", "skiing", "snowboard", "snowboarding",
    ],
}

# ── Activity Display Labels ───────────────────────────────────
# Maps internal key → friendly label shown to user in suggestions
ACTIVITY_LABELS: dict[str, str] = {
    "camping": "🏕️ Camping",
    "hiking":  "🥾 Hiking",
    "cold weather": "❄️ Cold Weather",
}

# ── Sub-option Keywords per Activity ─────────────────────────
SUBOPTION_KEYWORDS: dict[str, dict[str, list[str]]] = {
    "camping": {
        "shelter": ["tent", "shelter", "tarp", "hammock", "canopy"],
        "sleeping": ["sleep", "sleeping bag", "pad", "mat", "pillow"],
        "cooking": ["cook", "stove", "cookware", "food", "meal", "kitchen"],
    },
    "hiking": {
        "footwear": ["shoe", "boot", "footwear", "sandal", "feet", "foot"],
        "backpacks": ["backpack", "pack", "bag", "daypack", "hydration"],
        "clothing": ["shirt", "pant", "jacket", "rain", "clothing", "apparel", "wear"],
    },
    "cold weather": {
        "jackets": ["jacket", "coat", "shell", "puffer", "down"],
        "base layers": ["base layer", "thermal", "merino", "underwear", "liner"],
        "gloves": ["glove", "mitten", "hand", "finger"],
    },
}


# ── "Select All" Phrases ─────────────────────────────────────
# When user says any of these during suboption step → return all categories
ALL_PHRASES: list[str] = [
    "all", "all of them", "all 3", "all three", "everything",
    "each", "every", "both", "all options", "show all",
    "all of it", "all categories", "all types",
]


# ── Text Normalisation ────────────────────────────────────────
def normalise(text: str) -> str:
    """Lowercase, strip punctuation, collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ── Order Number Extraction ───────────────────────────────────
def extract_order_number(text: str) -> str | None:
    """Return the first sequence of digits found in text, or None."""
    match = re.search(r"\b(\d+)\b", text)
    return match.group(1) if match else None


# ── Primary Intent Detection ──────────────────────────────────
def detect_intent(text: str) -> Intent:
    """
    Match the user's normalised input against every intent's keyword list.
    Return the intent with the most keyword hits; fallback to UNKNOWN.
    """
    norm = normalise(text)
    scores: dict[Intent, int] = {intent: 0 for intent in Intent}

    for intent, keywords in INTENT_KEYWORDS.items():
        for kw in keywords:
            if kw in norm:
                scores[intent] += 1

    best_intent = max(scores, key=lambda i: scores[i])
    return best_intent if scores[best_intent] > 0 else Intent.UNKNOWN


# ── Activity Detection (returns ALL matched activities) ───────
def detect_activities(text: str) -> list[str]:
    """
    Return ALL activities the user mentioned (e.g. 'camping and hiking'
    returns ['camping', 'hiking']). Returns empty list if none found.
    """
    norm = normalise(text)
    found: list[str] = []
    for activity, keywords in ACTIVITY_KEYWORDS.items():
        for kw in keywords:
            if kw in norm:
                found.append(activity)
                break  # don't double-count the same activity
    return found


def detect_activity(text: str) -> str | None:
    """Backwards-compatible single-activity wrapper."""
    results = detect_activities(text)
    return results[0] if results else None


# ── "Select All" Check ────────────────────────────────────────
def is_select_all(text: str) -> bool:
    """Return True if the user wants all sub-options (e.g. 'all', 'all 3')."""
    norm = normalise(text)
    if norm in ALL_PHRASES:
        return True
    return any(phrase in norm for phrase in ALL_PHRASES)


# ── Sub-option Detection (returns ALL matched suboptions) ─────
def detect_suboptions(text: str, activity: str) -> list[str]:
    """
    Return ALL suboption keys that match the user's text for a given activity.
    E.g. 'shelter and cooking' -> ['shelter', 'cooking'].
    """
    norm = normalise(text)
    if activity not in SUBOPTION_KEYWORDS:
        return []
    found: list[str] = []
    for suboption, keywords in SUBOPTION_KEYWORDS[activity].items():
        for kw in keywords:
            if kw in norm:
                found.append(suboption)
                break  # don't double-count the same suboption
    return found


def detect_suboption(text: str, activity: str) -> str | None:
    """Backwards-compatible single-suboption wrapper."""
    results = detect_suboptions(text, activity)
    return results[0] if results else None