# 🌟 North Star Support Bot — Conversation Flows

> **Version:** 1.0  
> **Engine:** Rule-based (Python) — No external APIs  
> **UI:** Streamlit

---

## Architecture Overview

```
User Input
    │
    ▼
app.py  ──► chatbot.py (NorthStarBot.respond())
                │
                ├──► intents.py  (detect_intent / detect_activity / detect_suboption)
                │
                └──► data.py     (ORDER_DATABASE / RETURN_POLICY / SHIPPING_OPTIONS / PRODUCT_TREE)
```

The bot uses a **finite state machine** with five states:

| State | Description |
|---|---|
| `IDLE` | Waiting for user input; detects intent from scratch |
| `AWAITING_ORDER_NUMBER` | Asked user for order number; waiting for digits |
| `AWAITING_ACTIVITY` | Asked activity (Camping / Hiking / Cold Weather) |
| `AWAITING_SUBOPTION` | Asked follow-up category within chosen activity |
| `LIVE_AGENT` | Transferred to live agent; bot stops responding normally |

---

## Flow 1 — Order Tracking

```
User  ──► "Where is my order?" / "Track my package" / "Order status"
Bot   ◄── "Sure thing! Please share your order number."
                    [State → AWAITING_ORDER_NUMBER]

User  ──► "111" / "My order is 222" / "Order #333"
                    [extract_order_number() finds digits]

  ┌── Order found ──────────────────────────────────────────────────────┐
  │  Bot ◄── "🚚 Order #111 — Shipped. Arriving tomorrow!"              │
  │          + Main Menu                                                 │
  │          [State → IDLE]                                              │
  └─────────────────────────────────────────────────────────────────────┘

  ┌── Order NOT found ──────────────────────────────────────────────────┐
  │  Bot ◄── "❌ I couldn't find Order #999. Please check your email."  │
  │          + Main Menu                                                 │
  │          [State → IDLE]                                              │
  └─────────────────────────────────────────────────────────────────────┘
```

**Mock Order Data:**

| Order # | Status | Detail |
|---|---|---|
| 111 | Shipped | Arriving tomorrow |
| 222 | Processing | Ships in 24 hours |
| 333 | Delivered | Enjoy your gear! |
| Any other | Invalid | Not found in system |

---

## Flow 2 — Returns & Exchanges

```
User  ──► "Return an item" / "Refund request" / "Exchange product" / "Return policy"
Bot   ◄── Return policy summary (30 days, unused, original packaging)
          + Link: https://northstar-demo.com/returns
          + Main Menu
          [State stays IDLE — single-turn response]
```

---

## Flow 3 — Product Recommendations

```
User  ──► "Recommend gear" / "Help me find a product" / "What should I buy?"
Bot   ◄── "What activity are you shopping for?"
          Options: Camping | Hiking | Cold Weather
                    [State → AWAITING_ACTIVITY]

User  ──► "Camping" / "I'm going camping" / "Camp"
Bot   ◄── "What kind of camping gear are you looking for?"
          Options: Shelter | Sleeping | Cooking
                    [State → AWAITING_SUBOPTION, activity = "camping"]

User  ──► "Sleeping" / "sleeping bag" / "sleep"
Bot   ◄── "🛒 Recommended Categories for Sleeping (Camping):"
          - Sleeping Bags
          - Sleeping Pads
          - Pillows & Liners
          + Main Menu
          [State → IDLE]
```

**All Activity → Sub-option → Category Paths:**

```
Camping
  ├── Shelter      → Tents, Tarps & Canopies, Hammocks
  ├── Sleeping     → Sleeping Bags, Sleeping Pads, Pillows & Liners
  └── Cooking      → Camp Stoves, Cookware Sets, Camp Kitchen Accessories

Hiking
  ├── Footwear     → Trail Running Shoes, Hiking Boots, Sandals & Water Shoes
  ├── Backpacks    → Daypacks, Multi-Day Packs, Hydration Packs
  └── Clothing     → Moisture-Wicking Shirts, Hiking Pants, Rain Jackets

Cold Weather
  ├── Jackets      → Down Jackets, Softshell Jackets, Hardshell Shells
  ├── Base Layers  → Thermal Tops, Thermal Bottoms, Merino Wool Sets
  └── Gloves       → Insulated Gloves, Mittens, Liner Gloves
```

---

## Flow 4 — Human Handoff

```
User  ──► "Talk to a human" / "Live agent" / "Real person" / "Customer service"
Bot   ◄── "No problem. I'm transferring you to a Live Agent now. 🙋"
          "Please hold — a support team member will join shortly."
                    [State → LIVE_AGENT]

[All subsequent messages in this session:]
Bot   ◄── "You are currently in the Live Agent queue. A representative will join shortly."
```

---

## Flow 5 — Shipping Information

```
User  ──► "Shipping options" / "How long does shipping take?" / "Delivery time?"
Bot   ◄── Standard Shipping: 3–5 business days | Free over $50, else $5.99
          Expedited Shipping: 1–2 business days | $12.99
          + "Orders before 2 PM EST ship same day."
          + Main Menu
          [State stays IDLE — single-turn response]
```

---

## Flow 6 — Fallback Handling

```
User  ──► Any unrecognised input (e.g. "qwerty" / "Tell me a joke")
Bot   ◄── "Sorry, I didn't understand that. 🤔"
          + Main Menu (all 5 options listed)
          [State stays IDLE]
```

---

## Intent Keyword Examples

| User Says | Detected Intent |
|---|---|
| "Where is my order?" | ORDER_TRACKING |
| "Track my package" | ORDER_TRACKING |
| "Check order status" | ORDER_TRACKING |
| "I want a refund" | RETURNS |
| "Return policy" | RETURNS |
| "Exchange my jacket" | RETURNS |
| "Recommend me something" | PRODUCT_RECOMMENDATION |
| "What should I buy?" | PRODUCT_RECOMMENDATION |
| "Talk to a human" | HUMAN_HANDOFF |
| "Live agent please" | HUMAN_HANDOFF |
| "How fast is shipping?" | SHIPPING_INFO |
| "Delivery options?" | SHIPPING_INFO |
| "Hello" / "Hi" | GREETING |
| "asdfgh" | UNKNOWN → Fallback |

---

## State Transition Diagram

```
                    ┌─────────────────────────────────────────┐
                    │                 IDLE                     │
                    │  (detects intent on every message)       │
                    └───┬────────┬───────┬──────┬─────────────┘
                        │        │       │      │
             ORDER_     │PRODUCT_│HUMAN_ │ SHIP │ RETURNS /
             TRACKING   │REC     │HANDOFF│ INFO │ GREETING
                        │        │       │      │
                  ┌─────▼─┐  ┌───▼──┐ ┌──▼──┐  └──► (single-turn
                  │AWAIT  │  │AWAIT │ │LIVE │       response → IDLE)
                  │ORDER# │  │ACTIV.│ │AGENT│
                  └───┬───┘  └──┬───┘ └─────┘
                      │         │ (activity found)
                 (digits    ┌───▼────────┐
                  found)    │AWAIT       │
                      │     │SUBOPTION   │
                      │     └──┬─────────┘
                      │        │ (suboption found)
                      └──►IDLE◄┘
```
