# 🌟 North Star Support Bot

> A rule-based customer support chatbot for **North Star Outdoor Gear** — built with Python and Streamlit. No external APIs, no cloud NLP services, no LLMs required.

---

## 📋 Project Overview

North Star Support Bot is a fully functional, locally-running customer support chatbot for a small e-commerce company specialising in outdoor apparel and camping gear.

The bot handles four core support scenarios — order tracking, returns & exchanges, product recommendations, and live agent handoff — using a clean finite state machine and keyword-matching intent engine.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📦 Order Tracking | Looks up simulated orders #111, #222, #333; handles invalid IDs |
| 🔄 Returns & Exchanges | Explains 30-day policy, provides returns link |
| 🎒 Product Recommendations | 2-step guided flow → recommends product *categories* |
| 🙋 Human Handoff | Recognises escalation phrases; transitions to LIVE_AGENT state |
| 🚚 Shipping Info | Returns standard (3-5 days) and expedited (1-2 days) options |
| 🤔 Fallback Handling | "Didn't understand" + main menu for any unrecognised input |
| 💬 Intent Variations | 30+ keyword patterns per intent; handles natural language variations |
| 🔒 No External APIs | 100% local, rule-based Python — no OpenAI / Claude / Gemini |

---

## 🗂️ Folder Structure

```
northstar-chatbot/
│
├── app.py                  # Streamlit chat UI (entry point)
├── chatbot.py              # Conversation state machine + response generator
├── intents.py              # Intent detection, keyword matching, text normalisation
├── data.py                 # All static data: orders, shipping, policy, product tree
├── requirements.txt        # Python dependencies (streamlit only)
├── README.md               # This file
├── conversation_flows.md   # Full flow diagrams and state transition documentation
└── screenshots/            # Demo screenshots (add after recording)
```

### File Descriptions

**`data.py`** — Single source of truth for all mock business data. Contains the order database (orders 111, 222, 333), shipping options (standard / expedited), return policy details, and the product category tree (activity → sub-option → categories).

**`intents.py`** — Text normalisation (lowercase + strip punctuation) and keyword-based intent detection. Maps user messages to one of seven intents: ORDER_TRACKING, RETURNS, PRODUCT_RECOMMENDATION, HUMAN_HANDOFF, SHIPPING_INFO, GREETING, or UNKNOWN. Also includes activity/sub-option detection for the product recommendation flow.

**`chatbot.py`** — The conversation engine. Implements a `NorthStarBot` class with a `ConversationContext` dataclass tracking the current state (IDLE, AWAITING_ORDER_NUMBER, AWAITING_ACTIVITY, AWAITING_SUBOPTION, LIVE_AGENT). Each state has a dedicated handler method. Returns Markdown-formatted strings to the UI layer.

**`app.py`** — Streamlit frontend. Initialises session state, renders the chat history as styled HTML bubbles, handles the input form, and shows a live state badge and sidebar controls.

---

## ⚙️ Requirements

- Python 3.10 or higher
- `streamlit >= 1.32.0`

No other packages required.

---

## 🚀 Installation & Running

### 1. Clone or download the project

```bash
git clone https://github.com/YOUR_USERNAME/northstar-chatbot.git
cd northstar-chatbot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the chatbot

```bash
streamlit run app.py
```

The app will open at **http://localhost:8501** in your browser.

---

## 💬 Example Conversations

### Order Tracking
```
You:  Track my package
Bot:  Sure thing! Please share your order number.
You:  111
Bot:  🚚 Order #111 — Shipped. Arriving tomorrow!
```

### Returns
```
You:  I want to return an item
Bot:  🔄 Returns & Exchanges – North Star Policy
      Returns accepted within 30 days. Items must be unused
      and in original packaging.
      👉 https://northstar-demo.com/returns
```

### Product Recommendations
```
You:  I need some gear recommendations
Bot:  What activity are you shopping for?
      Camping | Hiking | Cold Weather
You:  Hiking
Bot:  What hiking gear do you need?
      Footwear | Backpacks | Clothing
You:  Footwear
Bot:  🛒 Recommended: Trail Running Shoes, Hiking Boots, Sandals
```

### Human Handoff
```
You:  I need to talk to a real person
Bot:  No problem. I'm transferring you to a Live Agent now. 🙋
```

### Fallback
```
You:  qwerty blah blah
Bot:  Sorry, I didn't understand that. 🤔
      Here's what I can help with: [main menu]
```

---

## 🧪 Test Scenarios

See the `TEST SCENARIOS` section at the bottom of this README for 15 complete test conversations.

---

## 📸 Screenshots

> Add screenshots to the `screenshots/` folder after running the app.
> Suggested filenames:
> - `screenshots/01_welcome.png`
> - `screenshots/02_order_tracking.png`
> - `screenshots/03_returns.png`
> - `screenshots/04_product_recs.png`
> - `screenshots/05_human_handoff.png`
> - `screenshots/06_shipping.png`
> - `screenshots/07_fallback.png`

---

## 🔮 Future Improvements

1. **Natural Language Processing** — Integrate spaCy or a lightweight NLP library for better intent understanding and entity extraction.
2. **Database Integration** — Connect to a real orders database (PostgreSQL / SQLite) instead of hardcoded mock data.
3. **Authentication** — Add customer login to auto-populate order history.
4. **Multi-language Support** — Add French (Canada) to serve all North American consumers.
5. **Analytics Dashboard** — Track most common intents, fallback rate, and conversation length.
6. **Proactive Suggestions** — Detect typing patterns and surface quick-reply buttons.
7. **Order Notifications** — Send SMS/email when order status changes.
8. **Voice Interface** — Add speech-to-text for accessibility.

---

## 🎬 Video Demo Script

### Duration: 2–3 minutes

---

**[0:00–0:15] — Introduction**

> "Hi! I'm demonstrating the North Star Support Bot — a customer support chatbot I built for a simulated outdoor gear e-commerce company. It's built entirely with Python and Streamlit using rule-based logic, no external APIs. Let me show you how it works."

---

**[0:15–0:40] — Scenario 1: Order Tracking**

*Type:* `Where is my order?`

> "Here I'm asking about my order in a natural way. The bot recognised the intent and asks for my order number."

*Type:* `111`

> "I type just the number. The bot looks it up and tells me Order 111 is shipped and arriving tomorrow. Let me try an invalid one."

*Type:* `Track order 999`

> "For an order that doesn't exist, the bot gives a clear 'not found' message and returns to the main menu."

---

**[0:40–1:05] — Scenario 2: Returns & Exchanges**

*Type:* `I want to return an item`

> "Now I'm asking about returns. The bot immediately explains the 30-day return policy, the condition requirements, and gives me a direct link to the returns portal. No back-and-forth needed for this one."

---

**[1:05–1:45] — Scenario 3: Product Recommendations**

*Type:* `Can you recommend some gear?`

> "For product recommendations, the bot guides me through a two-step flow. First it asks what activity I'm shopping for."

*Type:* `Camping`

> "I say camping. Now it asks what kind of camping gear."

*Type:* `I need a sleeping bag`

> "I say sleeping. The bot recognises that keyword and recommends the Sleeping category — Sleeping Bags, Sleeping Pads, and Pillows & Liners. Notice it recommends categories, not specific products."

---

**[1:45–2:05] — Scenario 4: Human Handoff**

*Type:* `Talk to a human`

> "If a customer needs a real person, they just type this. The bot responds with the handoff message and transitions to the Live Agent state. Any further messages confirm they're in the queue."

---

**[2:05–2:25] — Scenario 5: Fallback**

*Click 'New Conversation' in sidebar first*

*Type:* `asdfgh random gibberish`

> "Finally, the fallback scenario. The bot doesn't understand this message, says so clearly, and offers the full menu of options so the user is never left stuck."

---

**[2:25–2:45] — Wrap Up**

> "That covers all four core use cases: order tracking, returns, product recommendations, and human handoff — plus shipping info and fallback handling. The bot handles natural language variations, maintains conversation state across multiple turns, and always returns the user to the main menu after each resolution. Thanks for watching!"

---

## 🧪 TEST SCENARIOS

---

### Scenario 1 — Order Tracking: Valid Order #111
```
User: Where is my order?
Bot:  Sure thing! I'd love to help you track your order. 🔍
      Please share your order number and I'll look it up right away.
User: 111
Bot:  🚚 Order #111 — Shipped
      Your order is on its way and arriving tomorrow!
      [Main Menu]
```

---

### Scenario 2 — Order Tracking: Valid Order #222
```
User: Track my package
Bot:  Please share your order number.
User: Order 222
Bot:  📦 Order #222 — Processing
      Your order is currently being processed and will ship within 24 hours.
      [Main Menu]
```

---

### Scenario 3 — Order Tracking: Valid Order #333
```
User: Check order status
Bot:  Please share your order number.
User: #333
Bot:  ✅ Order #333 — Delivered
      Your order has been delivered! We hope you love your gear. 🏕️
      [Main Menu]
```

---

### Scenario 4 — Order Tracking: Invalid Order
```
User: Track order 999
Bot:  Please share your order number.
      (bot extracts 999 inline from "Track order 999" — asks for a number if none found)
      ❌ I couldn't find Order #999 in our system.
      Please double-check your order confirmation email.
      [Main Menu]
```

---

### Scenario 5 — Returns: Return Policy
```
User: What is your return policy?
Bot:  🔄 Returns & Exchanges – North Star Policy
      We accept returns within 30 days of purchase.
      Items must be unused and in their original packaging.
      👉 https://northstar-demo.com/returns
      [Main Menu]
```

---

### Scenario 6 — Returns: Exchange Request
```
User: I'd like to exchange my jacket
Bot:  🔄 Returns & Exchanges – North Star Policy
      We accept returns within 30 days of purchase.
      Items must be unused and in their original packaging.
      👉 https://northstar-demo.com/returns
      [Main Menu]
```

---

### Scenario 7 — Product Recs: Camping → Shelter
```
User: I need some gear suggestions
Bot:  What activity are you shopping for? Camping | Hiking | Cold Weather
User: Camping
Bot:  What kind of camping gear are you looking for? Shelter | Sleeping | Cooking
User: Tent
Bot:  🛒 Recommended Categories for Shelter (Camping):
      - Tents
      - Tarps & Canopies
      - Hammocks
```

---

### Scenario 8 — Product Recs: Hiking → Footwear
```
User: Help me find hiking gear
Bot:  What activity are you shopping for?
User: Hiking
Bot:  What hiking gear do you need? Footwear | Backpacks | Clothing
User: Shoes
Bot:  🛒 Recommended Categories for Footwear (Hiking):
      - Trail Running Shoes
      - Hiking Boots
      - Sandals & Water Shoes
```

---

### Scenario 9 — Product Recs: Cold Weather → Base Layers
```
User: I need cold weather gear
Bot:  What activity are you shopping for?
      (detects "cold" keyword → skips directly to AWAITING_SUBOPTION)
Bot:  What cold-weather gear interests you? Jackets | Base Layers | Gloves
User: Thermal clothing
Bot:  🛒 Recommended Categories for Base Layers (Cold Weather):
      - Thermal Tops
      - Thermal Bottoms
      - Merino Wool Sets
```

---

### Scenario 10 — Human Handoff: "Talk to a Human"
```
User: I want to talk to a human
Bot:  No problem. I'm transferring you to a Live Agent now. 🙋
      Please hold on — a member of our support team will be with you shortly.
User: (any follow-up)
Bot:  ⚡ You are currently connected to the Live Agent queue.
      A support representative will join this chat shortly.
```

---

### Scenario 11 — Human Handoff: "Customer Service"
```
User: Customer service please
Bot:  No problem. I'm transferring you to a Live Agent now. 🙋
      [LIVE_AGENT state activated]
```

---

### Scenario 12 — Shipping: Standard Shipping
```
User: How long does standard shipping take?
Bot:  🚚 North Star Shipping Options
      📬 Standard Shipping: 3–5 business days | Free over $50, else $5.99
      ⚡ Expedited Shipping: 1–2 business days | $12.99
```

---

### Scenario 13 — Shipping: Expedited Options
```
User: Do you have express delivery?
Bot:  🚚 North Star Shipping Options
      📬 Standard Shipping: 3–5 business days | Free over $50, else $5.99
      ⚡ Expedited Shipping: 1–2 business days | $12.99
      Orders placed before 2 PM EST ship the same day.
```

---

### Scenario 14 — Fallback: Random Question
```
User: What is the meaning of life?
Bot:  Sorry, I didn't understand that. 🤔
      Here's what I can help with: [Main Menu]
```

---

### Scenario 15 — Fallback: Gibberish
```
User: asdfjkl qwerty zxcvb
Bot:  Sorry, I didn't understand that. 🤔
      Here's what I can help with: [Main Menu]
```

---

*Built with ❤️ for the Upwork Talent Accelerator Program*
