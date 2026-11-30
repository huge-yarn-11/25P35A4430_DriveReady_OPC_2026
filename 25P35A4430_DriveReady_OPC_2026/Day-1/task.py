"""Day 1: Your first LLM API call

Sweet Crumbs Home Bakery assistant, AI Agents training (DriveReady OPC 2026).
Written for Google Colab: it reads GROQ_API_KEY from Colab Secrets.
Cells are separated by "# --- Step" markers; in Colab, paste each step into its own cell.
"""


# --- Step 1: Install the client ------------------------------------------
# !pip install -q openai


# --- Step 2: Imports -----------------------------------------------------
from google.colab import userdata
from openai import OpenAI


# --- Step 3: Connect to Groq and choose the model ------------------------
client = OpenAI(
    api_key=userdata.get("GROQ_API_KEY"),        # who you are, who pays
    base_url="https://api.groq.com/openai/v1",   # send requests to Groq, not OpenAI
)
MODEL = "openai/gpt-oss-120b"


# --- Step 4: First API call ----------------------------------------------
response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "You are a funny joker"},
        {"role": "user",   "content": "tell me a joke"},
    ],
)
print(response.choices[0].message.content)


# --- Step 5: System prompt with ROLE / FACTS / RULES / FORMAT and the ask() helper ----
SYSTEM = """ROLE:   You are the assistant for Sweet Crumbs Home Bakery.
FACTS:  We bake to order. Orders need 24 hours' notice. All cakes have eggless versions.
        Plum cake Rs 500. Chocolate cake Rs 650. Cupcake Rs 80.
RULES:  Never promise a delivery time. If the answer isn't in FACTS, say "I'll check with the owner."
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

def ask(user_text, system=SYSTEM, temperature=0.2):
    r = client.chat.completions.create(
        model=MODEL, temperature=temperature,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user_text}])
    return r.choices[0].message.content, r.usage

reply, usage = ask("Can I get an eggless cake today evening?")
print(reply)
print(usage)                                      # tokens used = what you pay for


# --- Step 6: Temperature comparison --------------------------------------
for t in (0.2, 1.2):
    for i in range(3):
        print(t, "->", ask("Write a tagline for Sweet Crumbs", temperature=t)[0])


# --- Step 7: What happens without facts in the prompt --------------------
print(ask("Do you deliver to Kakinada?", system="You are the assistant for Sweet Crumbs Home Bakery.")[0])


# --- Step 8: Memory by resending the history -----------------------------
print(ask("My name is Ravi")[0])
print(ask("What is my name?")[0])                 # forgets: separate calls
r = client.chat.completions.create(model=MODEL, messages=[
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": "My name is Ravi"},
    {"role": "assistant", "content": "Nice to meet you, Ravi!"},
    {"role": "user", "content": "What is my name?"}])
print(r.choices[0].message.content)               # remembers: history resent


# --- Step 9: Token cost in English vs Telugu -----------------------------
print("EN:", ask("How much is a plum cake?")[1].prompt_tokens)
print("TE:", ask("ప్లం కేక్ ధర ఎంత?")[1].prompt_tokens)
