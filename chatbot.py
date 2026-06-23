# chatbot.py
# ─────────────────────────────────────────────────────────────
# North Star Support Bot – Conversation Engine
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
    IDLE = auto()
    AWAITING_ORDER_NUMBER = auto()
    AWAITING_ACTIVITY = auto()
    AWAITING_SUBOPTION = auto()
    LIVE_AGENT = auto()


# ── Conversation Context ──────────────────────────────────────
@dataclass
class ConversationContext:
    state: State = State.IDLE
    current_activity: Optional[str] = None
    history: list[dict] = field(default_factory=list)


# ── Main Chatbot Class ────────────────────────────────────────
class NorthStarBot:

    def __init__(self) -> None:
        self.ctx = ConversationContext()

    # ── Public entry point ────────────────────────────────────
    def respond(self, user_input: str) -> str:
        user_input = user_input.strip()
        if not user_input:
            return "Please type a message so I can help you! 😊"

        if self.ctx.state == State.LIVE_AGENT:
            return self._live_agent_message()

        # ── Mid-flow escape: always check for handoff/shipping/returns first ──
        if self.ctx.state in (
            State.AWAITING_ORDER_NUMBER,
            State.AWAITING_ACTIVITY,
            State.AWAITING_SUBOPTION,
        ):
            escaped = self._try_escape(user_input)
            if escaped:
                return escaped

        if self.ctx.state == State.AWAITING_ORDER_NUMBER:
            return self._handle_order_number(user_input)

        if self.ctx.state == State.AWAITING_ACTIVITY:
            return self._handle_activity_selection(user_input)

        if self.ctx.state == State.AWAITING_SUBOPTION:
            return self._handle_suboption_selection(user_input)

        return self._handle_idle(user_input)

    def _try_escape(self, text: str) -> Optional[str]:
        """
        While the bot is mid-flow (awaiting order number, activity, or suboption),
        check if the user actually wants to do something completely different.
        Returns a response string if we should escape, or None to continue the flow.
        """
        intent = detect_intent(text)
        if intent == Intent.HUMAN_HANDOFF:
            self.ctx.state = State.IDLE
            self.ctx.current_activity = None
            return self._initiate_handoff()
        if intent == Intent.SHIPPING_INFO:
            self.ctx.state = State.IDLE
            self.ctx.current_activity = None
            return self._shipping_response()
        if intent == Intent.RETURNS:
            self.ctx.state = State.IDLE
            self.ctx.current_activity = None
            return self._returns_response()
        if intent == Intent.ORDER_TRACKING and self.ctx.state != State.AWAITING_ORDER_NUMBER:
            self.ctx.state = State.IDLE
            self.ctx.current_activity = None
            return self._start_order_tracking()
        if intent == Intent.GREETING:
            self.ctx.state = State.IDLE
            self.ctx.current_activity = None
            return self._greeting_response()
        return None

    # ── Welcome / Reset ───────────────────────────────────────
    def welcome(self) -> str:
        return WELCOME_MESSAGE

    def reset(self) -> None:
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
                    f"**{tree['question']}**\n\n{options}\n\n"
                    + self._main_menu()
                )
            return self._start_product_recommendation()

        if intent == Intent.HUMAN_HANDOFF:
            return self._initiate_handoff()

        if intent == Intent.SHIPPING_INFO:
            return self._shipping_response()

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
            "Please share your **order number** and I'll look it up right away.\n\n"
            + self._main_menu()
        )

    def _handle_order_number(self, text: str) -> str:
        order_num = extract_order_number(text)

        if order_num is None:
            return (
                "Hmm, I couldn't spot an order number in that. "
                "I'd be happy to help track your order. Please provide your **order number** (e.g. `111`)? 🤔\n\n"
                + self._main_menu()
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
            "- ❄️ Cold Weather\n\n"
            + self._main_menu()
        )

    def _handle_activity_selection(self, text: str) -> str:
        activities = detect_activities(text)

        if not activities:
            return (
                "Sorry, I didn't catch that. Could you pick one of these?\n\n"
                "- 🏕️ **Camping**\n"
                "- 🥾 **Hiking**\n"
                "- ❄️ **Cold Weather**\n\n"
                + self._main_menu()
            )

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
                + combined
                + "\n\nBrowse these in our store to find the perfect match! Happy trails! 🌟\n\n"
                + self._main_menu()
            )

        activity = activities[0]
        self.ctx.current_activity = activity
        self.ctx.state = State.AWAITING_SUBOPTION
        tree = PRODUCT_TREE[activity]
        options = "\n".join(
            f"- {opt.title()}" for opt in tree["options"].keys()
        )
        return (
            f"Great choice! 🌲\n\n**{tree['question']}**\n\n{options}\n\n"
            + self._main_menu()
        )

    def _handle_suboption_selection(self, text: str) -> str:
        activity = self.ctx.current_activity
        tree = PRODUCT_TREE[activity]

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

        matched = detect_suboptions(text, activity)

        if not matched:
            options = "\n".join(f"- {opt.title()}" for opt in tree["options"].keys())
            return (
                "Hmm, I'm not sure which one you mean. "
                f"Could you choose from:\n\n{options}\n\n"
                "*(Tip: you can also say **'all'** to see every category!)*\n\n"
                + self._main_menu()
            )

        self.ctx.state = State.IDLE
        self.ctx.current_activity = None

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
            "⏱️ *Typical wait time: under 2 minutes during business hours.*"
        )

    def _live_agent_message(self) -> str:
        return (
            "⚡ You are currently connected to the **Live Agent** queue.\n\n"
            "A support representative will join this chat shortly. "
            "Please describe your issue and they will assist you."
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