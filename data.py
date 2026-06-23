# data.py
# ─────────────────────────────────────────────────────────────
# North Star Support Bot – Static Data Store
# All mock data used by the chatbot is centralised here.
# No external APIs or databases are required.
# ─────────────────────────────────────────────────────────────

# ── Order Database ────────────────────────────────────────────
ORDER_DATABASE: dict[str, dict] = {
    "111": {
        "status": "Shipped",
        "detail": "Your order is on its way and arriving **tomorrow**! 🚚",
        "emoji": "🚚",
    },
    "222": {
        "status": "Processing",
        "detail": "Your order is currently being processed and will **ship within 24 hours**. 📦",
        "emoji": "📦",
    },
    "333": {
        "status": "Delivered",
        "detail": "Your order has been **delivered**! We hope you love your gear. 🏕️",
        "emoji": "✅",
    },
}

# ── Shipping Options ──────────────────────────────────────────
SHIPPING_OPTIONS: dict[str, dict] = {
    "standard": {
        "name": "Standard Shipping",
        "duration": "3–5 business days",
        "cost": "Free on orders over $50, otherwise $5.99",
    },
    "expedited": {
        "name": "Expedited Shipping",
        "duration": "1–2 business days",
        "cost": "$12.99",
    },
}

# ── Return Policy ─────────────────────────────────────────────
RETURN_POLICY: dict = {
    "window_days": 30,
    "condition": "unused and in original packaging",
    "url": "https://northstar-demo.com/returns",
    "summary": (
        "We accept returns and exchanges within **30 days** of purchase. "
        "Items must be **unused** and in their **original packaging**."
    ),
}

# ── Product Category Tree ─────────────────────────────────────
# activity → follow-up label → list of recommended categories
PRODUCT_TREE: dict[str, dict] = {
    "camping": {
        "question": "What kind of camping gear are you looking for?",
        "options": {
            "shelter": ["Tents", "Tarps & Canopies", "Hammocks"],
            "sleeping": ["Sleeping Bags", "Sleeping Pads", "Pillows & Liners"],
            "cooking": ["Camp Stoves", "Cookware Sets", "Camp Kitchen Accessories"],
        },
    },
    "hiking": {
        "question": "What hiking gear do you need?",
        "options": {
            "footwear": ["Trail Running Shoes", "Hiking Boots", "Sandals & Water Shoes"],
            "backpacks": ["Daypacks", "Multi-Day Packs", "Hydration Packs"],
            "clothing": ["Moisture-Wicking Shirts", "Hiking Pants", "Rain Jackets"],
        },
    },
    "cold weather": {
        "question": "What cold-weather gear interests you?",
        "options": {
            "jackets": ["Down Jackets", "Softshell Jackets", "Hardshell Shells"],
            "base layers": ["Thermal Tops", "Thermal Bottoms", "Merino Wool Sets"],
            "gloves": ["Insulated Gloves", "Mittens", "Liner Gloves"],
        },
    },
}

# ── Bot Persona ───────────────────────────────────────────────
BOT_NAME = "North Star Support Bot 🌟"
WELCOME_MESSAGE = (
    "Hey there, adventurer! 🏔️ I'm the **North Star Support Bot**, "
    "your guide to all things outdoor gear.\n\n"
    "How can I help you today? You can ask me about:\n"
    "- 📦 **Order Tracking**\n"
    "- 🔄 **Returns & Exchanges**\n"
    "- 🎒 **Product Recommendations**\n"
    "- 🚚 **Shipping Information**\n"
    "- 🙋 **Talk to a Live Agent**"
)
