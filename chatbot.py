# chatbot.py
# ─────────────────────────────────────────────────────────────
# North Star Support Bot – Conversation Engine
#
# Manages conversation state, generates responses, and
# orchestrates multi-turn flows (order tracking, returns,
# product recommendations, human handoff, shipping info).
# ─────────────────────────────────────────────────────────────

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from data import (
    ORDER_DATABASE,
    RETURN_POLICY,
    SHIPPING_OPTIONS,
    PRODUCT_TREE,
    WELCOME_MESSAGE,
)
from intents import (
    Intent,
    ACTIVITY_LABELS,
    detect_intent,
    detect_activity,
    detect_activities,
    detect_suboption,
    detect_suboptions,
    is_select_all,
    extract_order_number,
)


# ── Conversation States ───────────────────────────────────────
class State(Enum):
    IDLE = auto()                    # Waiting for initial user input
    AWAITING_ORDER_NUMBER = auto()   # Asked for order number, waiting
    AWAITING_ACTIVITY = auto()       # Asked what activity, waiting
    AWAITING_SUBOPTION = auto()      # Asked follow-up category, waiting
    LIVE_AGENT = auto()              # Handed off to live agent


# ── Conversation Context ──────────────────────────────────────
@dataclass
class ConversationContext:
    state: State = State.IDLE
    current_activity: Optional[str] = None   # e.g. "camping"
    history: list[dict] = field(default_factory=list)  # [{role, content}]


# ── Main Chatbot Class ────────────────────────────────────────
class NorthStarBot:
    """
    Rule-based chatbot for North Star Outdoor Gear support.
    Maintains state across turns via ConversationContext.
    """

    def __init__(self) -> None:
        self.ctx = ConversationContext()

    # ── Public entry point ────────────────────────────────────
    def respond(self, user_input: str) -> str:
        """
        Accept raw user text, update state, return bot response string.
        Markdown formatting is supported (rendered by Streamlit).
        """
        user_input = user_input.strip()
        if not user_input:
            return "Please type a message so I can help you! 😊"

        # ── Live Agent exit commands (always checked first) ─────────
        # These phrases escape LIVE_AGENT state regardless of casing.
        _EXIT = {"menu", "main menu", "back", "exit", "return"}
        if self.ctx.state == State.LIVE_AGENT:
            if user_input.lower().strip() in _EXIT:
                return self._exit_live_agent()
            return self._live_agent_message()

        # Route based on current conversation state
        if self.ctx.state == State.AWAITING_ORDER_NUMBER:
            return self._handle_order_number(user_input)

        if self.ctx.state == State.AWAITING_ACTIVITY:
            return self._handle_activity_selection(user_input)

        if self.ctx.state == State.AWAITING_SUBOPTION:
            return self._handle_suboption_selection(user_input)

        # Default: detect intent from scratch
        return self._handle_idle(user_input)

    # ── Welcome / Reset ───────────────────────────────────────
    def welcome(self) -> str:
        """Return the initial greeting message."""
        return WELCOME_MESSAGE

    def reset(self) -> None:
        """Reset conversation state (used by UI 'New Chat' button)."""
        self.ctx = ConversationContext()

    # ── IDLE State Handler ────────────────────────────────────
    def _handle_idle(self, text: str) -> str:
        intent = detect_intent(text)

        if intent == Intent.GREETING:
            return self._greeting_response()

        if intent == Intent.ORDER_TRACKING:
            return self._start_order_tracking()

        if intent == Intent.RETURNS:
            return self._returns_response()

        if intent == Intent.PRODUCT_RECOMMENDATION:
            # Check if user already mentioned one or more activities
            activities = detect_activities(text)
            if len(activities) > 1:
                parts = []
                for act in activities:
                    tree = PRODUCT_TREE[act]
                    all_cats = []
                    for cats in tree["options"].values():
                        all_cats.extend(cats)
                    cats_str = "\n".join(f"  - {c}" for c in all_cats)
                    parts.append(f"**{act.title()}** 🌲\n{cats_str}")
                combined = "\n\n".join(parts)
                return (
                    "Great choices! Here are recommended categories for all your activities:\n\n"
                    + combined
                    + "\n\nBrowse these in our store to find the perfect match! Happy trails! 🌟\n\n"
                    + self._main_menu()
                )
            elif len(activities) == 1:
                activity = activities[0]
                self.ctx.current_activity = activity
                self.ctx.state = State.AWAITING_SUBOPTION
                tree = PRODUCT_TREE[activity]
                options = "\n".join(
                    f"- {opt.title()}" for opt in tree["options"].keys()
                )
                return (
                    f"Great, let's gear you up for **{activity.title()}**! 🌲\n\n"
                    f"**{tree['question']}**\n\n{options}"
                )
            return self._start_product_recommendation()

        if intent == Intent.HUMAN_HANDOFF:
            return self._initiate_handoff()

        if intent == Intent.SHIPPING_INFO:
            return self._shipping_response()

        # Fallback
        return self._fallback_response()

    # ── Greeting ──────────────────────────────────────────────
    def _greeting_response(self) -> str:
        return (
            "Hey there! Great to see you! 🌟\n\n"
            "I'm **North Star Support Bot** and I'm here to help. "
            "What can I do for you today?\n\n"
            + self._main_menu()
        )

    # ── Order Tracking Flow ───────────────────────────────────
    def _start_order_tracking(self) -> str:
        self.ctx.state = State.AWAITING_ORDER_NUMBER
        return (
            "Sure thing! I'd love to help you track your order. 🔍\n\n"
            "Please share your **order number** and I'll look it up right away."
        )

    def _handle_order_number(self, text: str) -> str:
        order_num = extract_order_number(text)

        if order_num is None:
            return (
                "Hmm, I couldn't spot an order number in that. "
                "Could you type just the **number** (e.g. `111`)? 🤔"
            )

        self.ctx.state = State.IDLE

        if order_num in ORDER_DATABASE:
            order = ORDER_DATABASE[order_num]
            return (
                f"{order['emoji']} **Order #{order_num} — {order['status']}**\n\n"
                f"{order['detail']}\n\n"
                "Is there anything else I can help you with?\n\n"
                + self._main_menu()
            )
        else:
            return (
                f"❌ I couldn't find **Order #{order_num}** in our system.\n\n"
                "Please double-check your order confirmation email "
                "or contact us for further help.\n\n"
                "Anything else I can do for you?\n\n"
                + self._main_menu()
            )

    # ── Returns & Exchanges ───────────────────────────────────
    def _returns_response(self) -> str:
        p = RETURN_POLICY
        return (
            "🔄 **Returns & Exchanges – North Star Policy**\n\n"
            f"{p['summary']}\n\n"
            "**How to start a return:**\n"
            f"👉 Visit our returns portal: [{p['url']}]({p['url']})\n\n"
            "Our team will get back to you within 1–2 business days "
            "once your return request is submitted.\n\n"
            "Anything else I can help you with?\n\n"
            + self._main_menu()
        )

    # ── Product Recommendation Flow ───────────────────────────
    def _start_product_recommendation(self) -> str:
        self.ctx.state = State.AWAITING_ACTIVITY
        return (
            "Awesome — let's find you the perfect gear! 🎒\n\n"
            "**What activity are you shopping for?**\n\n"
            "- 🏕️ Camping\n"
            "- 🥾 Hiking\n"
            "- ❄️ Cold Weather"
        )

    def _handle_activity_selection(self, text: str) -> str:
        activities = detect_activities(text)

        if not activities:
            return (
                "Hmm, I don't carry gear for that specifically — "
                "but I can help you find the right fit! 🏔️\n\n"
                "Our store covers three main activity categories. "
                "Which is closest to what you need?\n\n"
                "- 🏕️ **Camping** — tents, sleeping bags, camp cooking\n"
                "- 🥾 **Hiking** — boots, backpacks, trail clothing\n"
                "- ❄️ **Cold Weather** — jackets, base layers, gloves\n\n"
                "*Just type the one that fits best!*"
            )

        # Multiple activities → show all sub-options across all of them
        if len(activities) > 1:
            self.ctx.state = State.IDLE
            self.ctx.current_activity = None
            parts = []
            for act in activities:
                tree = PRODUCT_TREE[act]
                all_cats = []
                for cats in tree["options"].values():
                    all_cats.extend(cats)
                cats_str = "\n".join(f"  - {c}" for c in all_cats)
                parts.append(f"**{act.title()}** 🌲\n{cats_str}")
            combined = "\n\n".join(parts)
            return (
                "Great choices! Here are recommended categories for all your activities:\n\n"
                f"{combined}\n\n"
                "Browse these in our store to find the perfect match! Happy trails! 🌟\n\n"
                + self._main_menu()
            )

        # Single activity → proceed to suboption step
        activity = activities[0]
        self.ctx.current_activity = activity
        self.ctx.state = State.AWAITING_SUBOPTION
        tree = PRODUCT_TREE[activity]
        options = "\n".join(
            f"- {opt.title()}" for opt in tree["options"].keys()
        )
        return f"Great choice! 🌲\n\n**{tree['question']}**\n\n{options}"

    def _handle_suboption_selection(self, text: str) -> str:
        activity = self.ctx.current_activity
        tree = PRODUCT_TREE[activity]

        # ── "All" shortcut: user said "all", "all 3", "everything", etc. ──
        if is_select_all(text):
            self.ctx.state = State.IDLE
            self.ctx.current_activity = None
            parts = []
            for sub, cats in tree["options"].items():
                cats_str = "\n".join(f"  - {c}" for c in cats)
                parts.append(f"**{sub.title()}**\n{cats_str}")
            combined = "\n\n".join(parts)
            return (
                f"🛒 **All {activity.title()} Categories**\n\n"
                f"{combined}\n\n"
                "Browse these in our store to find the perfect match! "
                "Happy trails! 🌟\n\n"
                + self._main_menu()
            )

        # ── Detect every suboption mentioned ──────────────────────────────
        matched = detect_suboptions(text, activity)

        if not matched:
            SUBOPTION_DESCRIPTIONS = {
                "camping": {
                    "shelter": "tents, tarps, hammocks",
                    "sleeping": "sleeping bags, pads, pillows",
                    "cooking": "stoves, cookware, kitchen gear",
                },
                "hiking": {
                    "footwear": "boots, shoes, sandals",
                    "backpacks": "daypacks, multi-day packs, hydration packs",
                    "clothing": "shirts, pants, rain jackets",
                },
                "cold weather": {
                    "jackets": "down jackets, softshells, hardshells",
                    "base layers": "thermals, merino wool sets",
                    "gloves": "insulated gloves, mittens, liner gloves",
                },
            }
            descs = SUBOPTION_DESCRIPTIONS.get(activity, {})
            options = "\n".join(
                f"- **{opt.title()}** — {descs.get(opt, '')}"
                for opt in tree["options"].keys()
            )
            return (
                f"No worries! Here are the {activity.title()} sub-categories "
                f"we carry. Which one interests you?\n\n{options}\n\n"
                f"*(Tip: say **'all'** to see every {activity.title()} category at once!)*"
            )

        self.ctx.state = State.IDLE
        self.ctx.current_activity = None

        # ── Single suboption ──────────────────────────────────────────────
        if len(matched) == 1:
            sub = matched[0]
            cats_str = "\n".join(f"- {c}" for c in tree["options"][sub])
            return (
                f"🛒 **Recommended Categories for {sub.title()} ({activity.title()})**\n\n"
                f"{cats_str}\n\n"
                "Browse these in our store to find the perfect match for your adventure! "
                "Happy trails! 🌟\n\n"
                + self._main_menu()
            )

        # ── Multiple suboptions ───────────────────────────────────────────
        parts = []
        for sub in matched:
            cats_str = "\n".join(f"  - {c}" for c in tree["options"][sub])
            parts.append(f"**{sub.title()}**\n{cats_str}")
        combined = "\n\n".join(parts)
        return (
            f"🛒 **Recommended Categories for {activity.title()}**\n\n"
            f"{combined}\n\n"
            "Browse these in our store to find the perfect match! "
            "Happy trails! 🌟\n\n"
            + self._main_menu()
        )

    # ── Human Handoff ─────────────────────────────────────────
    def _initiate_handoff(self) -> str:
        self.ctx.state = State.LIVE_AGENT
        return (
            "No problem. I'm transferring you to a **Live Agent** now. 🙋\n\n"
            "Please hold on — a member of our support team will be "
            "with you shortly.\n\n"
            "⏱️ *Typical wait time: under 2 minutes during business hours.*\n\n"
            "💬 Type **`menu`** anytime to return to the main menu."
        )

    def _live_agent_message(self) -> str:
        return (
            "⚡ You are currently connected to the **Live Agent** queue.\n\n"
            "A support representative will join this chat shortly.\n"
            "Please describe your issue for the support team.\n\n"
            "💬 Type **`menu`** anytime to return to the main menu."
        )

    def _exit_live_agent(self) -> str:
        """Exit LIVE_AGENT state and return user to the main menu."""
        self.ctx.state = State.IDLE
        self.ctx.current_activity = None
        return (
            "👋 Welcome back to **North Star Support Bot**!\n\n"
            "You've exited the Live Agent queue and returned to the main menu.\n\n"
            + self._main_menu()
        )

    # ── Shipping Information ──────────────────────────────────
    def _shipping_response(self) -> str:
        std = SHIPPING_OPTIONS["standard"]
        exp = SHIPPING_OPTIONS["expedited"]
        return (
            "🚚 **North Star Shipping Options**\n\n"
            f"📬 **{std['name']}**\n"
            f"  - Delivery: {std['duration']}\n"
            f"  - Cost: {std['cost']}\n\n"
            f"⚡ **{exp['name']}**\n"
            f"  - Delivery: {exp['duration']}\n"
            f"  - Cost: {exp['cost']}\n\n"
            "Orders placed before **2 PM EST** ship the same day. "
            "Anything else I can help with?\n\n"
            + self._main_menu()
        )

    # ── Fallback ──────────────────────────────────────────────
    def _fallback_response(self) -> str:
        return (
            "Sorry, I didn't understand that. 🤔\n\n"
            "But no worries — here's what I *can* help you with:\n\n"
            + self._main_menu()
        )

    # ── Helper: Main Menu ─────────────────────────────────────
    def _main_menu(self) -> str:
        return (
            "📋 **What would you like to do?**\n"
            "- 📦 Track an order\n"
            "- 🔄 Returns & exchanges\n"
            "- 🎒 Product recommendations\n"
            "- 🚚 Shipping information\n"
            "- 🙋 Talk to a live agent"
        )