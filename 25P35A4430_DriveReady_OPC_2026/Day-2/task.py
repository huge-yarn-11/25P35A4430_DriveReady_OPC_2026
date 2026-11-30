"""Day 2: Python essentials and a chat loop with memory

Sweet Crumbs Home Bakery assistant, AI Agents training (DriveReady OPC 2026).
Written for Google Colab: it reads GROQ_API_KEY from Colab Secrets.
Cells are separated by "# --- Step" markers; in Colab, paste each step into its own cell.
"""


# --- Step 1: Connect to the model ----------------------------------------
# !pip install -q openai
from google.colab import userdata
from openai import OpenAI

client = OpenAI(
    api_key=userdata.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)


# --- Step 2: Dictionaries, JSON and the menu -----------------------------
MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}   # key -> value
print(MENU.get("donut", "donuts not available"))                  # no crash

order = {"name": "Ravi", "item": "plum cake", "qty": 2, "eggless": True}
print(order["qty"] * MENU[order["item"]])                         # 1000

import json
text = json.dumps(order)           # dict -> JSON string, to send or save
back = json.loads(text)            # JSON string -> dict
print(text)
print(back)


# --- Step 3: A price function --------------------------------------------
def get_price(item, qty=1):
    """Return the total price in rupees for qty of an item on the Sweet Crumbs menu."""
    return MENU[item.lower().strip()] * qty

print(get_price("cupcake", 6))     # 480
print(get_price("Plum Cake"))      # 500


# --- Step 4: Chat function with history limit, error handling and a logging decorator ----
import json, functools
from openai import RateLimitError, APIConnectionError

MODEL = "openai/gpt-oss-120b"
MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}

SYSTEM = f"""ROLE:   You are the friendly assistant for Sweet Crumbs Home Bakery.
FACTS:  Menu with prices in rupees: {json.dumps(MENU)}
        Orders need 24 hours' notice. All cakes have eggless versions.
RULES:  Never promise a delivery time. If it isn't in FACTS, say "I'll check with the owner."
        Remember the customer's name and order during the chat.
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"   [log] {func.__name__}{args} -> {result!r}")
        return result
    return wrapper

@log_call
def get_price(item: str, qty: int = 1) -> int:
    """Return the total price in rupees for qty of an item on the menu."""
    return MENU[item.lower().strip()] * qty

history = [{"role": "system", "content": SYSTEM}]
MAX_TURNS = 8

def chat(user_text: str) -> str:
    history.append({"role": "user", "content": user_text})
    recent = [history[0]] + history[1:][-MAX_TURNS:]
    try:
        response = client.chat.completions.create(model=MODEL, messages=recent, temperature=0.3)
        reply = response.choices[0].message.content
    except RateLimitError:
        reply = "We're a little busy. Please try again in a minute."
    except APIConnectionError:
        reply = "I can't reach the server right now. Please try again shortly."
    history.append({"role": "assistant", "content": reply})
    return reply

print("Total for 6 cupcakes:", get_price("cupcake", 6))


# --- Step 5: Interactive chat loop ---------------------------------------
while True:
    text = input("You: ")
    if text.lower().strip() in ("bye", "exit", "quit"):
        print("Bot: Thank you for visiting Sweet Crumbs!")
        break
    print("Bot:", chat(text))


# --- Step 6: Few-shot message classifier ---------------------------------
def classify(message: str) -> str:
    msgs = [
        {"role": "system", "content": "Label the customer message with one word: order, question or complaint."},
        {"role": "user", "content": "need 2 plum cakes for friday"}, {"role": "assistant", "content": "order"},
        {"role": "user", "content": "do you have eggless?"},         {"role": "assistant", "content": "question"},
        {"role": "user", "content": "the cake was dry yesterday"},   {"role": "assistant", "content": "complaint"},
        {"role": "user", "content": message}]
    return client.chat.completions.create(model=MODEL, messages=msgs, temperature=0).choices[0].message.content.strip()

for m in ["need 3 cupcakes on monday", "do u deliver near JNTU?", "my cake was stale"]:
    print(m, "->", classify(m))


# --- Step 7: Extract an order as JSON ------------------------------------
def extract_order(text: str):
    prompt = "Return ONLY JSON with keys name, item, qty, date, eggless (true/false) for this order: " + text
    raw = client.chat.completions.create(model=MODEL, temperature=0,
          messages=[{"role": "user", "content": prompt}]).choices[0].message.content
    try:
        return json.loads(raw.strip().strip("`").replace("json", "", 1))
    except json.JSONDecodeError:
        return None

print(extract_order("I'm Ravi, 2 eggless chocolate cakes for 24 Dec"))
