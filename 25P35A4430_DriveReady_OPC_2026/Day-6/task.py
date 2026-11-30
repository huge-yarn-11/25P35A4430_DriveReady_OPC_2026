"""Day 6: Routing with LangGraph: a multi-agent workflow

Sweet Crumbs Home Bakery assistant, AI Agents training (DriveReady OPC 2026).
Written for Google Colab: it reads GROQ_API_KEY from Colab Secrets.
Cells are separated by "# --- Step" markers; in Colab, paste each step into its own cell.
"""


# --- Step 1: Install packages --------------------------------------------
# !pip install -q -U langchain langchain-core langchain-groq langgraph gspread chromadb


# --- Step 2: Model and Google Sheet setup --------------------------------
import os
from google.colab import userdata, auth
os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")

from langchain_groq import ChatGroq
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)

auth.authenticate_user()
import gspread
from google.auth import default
creds, _ = default()
gc = gspread.authorize(creds)

try:
    sh = gc.open("Sweet Crumbs Orders")
except gspread.SpreadsheetNotFound:
    sh = gc.create("Sweet Crumbs Orders")
ws = sh.sheet1
if not ws.get_all_values():
    ws.append_row(["name", "item", "qty", "date", "eggless", "total"])
print("Sheet ready:", sh.url)


# --- Step 3: Menu, FAQ store and tools -----------------------------------
import chromadb
from typing import Literal
from pydantic import BaseModel, Field
from langchain.tools import tool

MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
HOURS = {"monday": "9 am to 8 pm", "tuesday": "9 am to 8 pm", "wednesday": "9 am to 8 pm",
         "thursday": "9 am to 8 pm", "friday": "9 am to 8 pm", "saturday": "9 am to 8 pm",
         "sunday": "10 am to 6 pm"}

FAQS = {
    "delivery":     "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",
    "payment":      "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",
    "photo_cake":   "Photo cakes and custom designs need 48 hours' notice.",
    "notice":       "Regular orders need 24 hours' notice.",
    "eggless":      "All our cakes have eggless versions at the same price.",
    "allergens":    "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",
    "storage":      "Keep cakes in the fridge and eat them within 3 days.",
    "message":      "A message on the cake is free, up to 20 letters.",
    "candles":      "Candles are free with every cake.",
    "discounts":    "Bulk-order discounts need the owner's approval.",
    "pickup":       "Pickup is during opening hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",
}
chroma = chromadb.Client()
faq = chroma.get_or_create_collection(name="sweet_crumbs_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))
print(faq.count(), "facts stored")

class Order(BaseModel):
    """A cake order taken from a customer's chat message."""
    name: str = Field(description="Customer's first name", min_length=1)
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(description="Menu item")
    qty: int = Field(description="How many", ge=1)
    date: str = Field(description="Pickup date as the customer said it", min_length=1)
    eggless: bool = Field(description="True if the customer asked for eggless")

@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a quantity of one menu item.

    Args:
        item: Menu item, e.g. "plum cake", "chocolate cake" or "cupcake"
        qty: How many the customer wants
    """
    price = MENU.get(item.lower().strip())
    if price is None:
        return f"'{item}' is not on the menu. We have: {', '.join(MENU)}."
    if qty < 1:
        return "Quantity must be at least 1."
    return f"{qty} x {item} = Rs {price * qty}"

@tool
def is_open(day: str) -> str:
    """Check the bakery's opening hours for a day of the week, e.g. "sunday"."""
    hours = HOURS.get(day.lower().strip())
    return f"Open {hours} on {day}." if hours else f"'{day}' is not a day of the week."

@tool
def search_faq(question: str) -> str:
    """Search Sweet Crumbs' policies and FAQs: delivery, payment, cancellation,
    photo cakes, allergens, storage, candles and messages on cakes.
    Use for any question about rules or policies, not for prices or opening hours."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])

@tool
def log_order(name: str, item: str, qty: int, date: str, eggless: bool) -> str:
    """Save a confirmed cake order to the Orders sheet.
    Use only when the customer has given their name, item, quantity and pickup date."""
    try:
        order = Order(name=name.strip(), item=item.lower().strip(), qty=qty,
                      date=date.strip(), eggless=eggless)
    except Exception as e:
        return f"Could not save the order: {e}. Ask the customer to correct it."
    total = MENU[order.item] * order.qty
    try:
        ws.append_row([order.name, order.item, order.qty, order.date,
                       "yes" if order.eggless else "no", total])
    except Exception as e:
        return f"The sheet could not be updated ({e}). Tell the customer the order was NOT saved."
    return f"Saved: {order.qty} x {order.item} for {order.name} on {order.date}, Rs {total}."


# --- Step 4: Shared state and intent classifier --------------------------
from typing_extensions import TypedDict

class BakeryState(TypedDict):
    message: str       # what the customer wrote
    thread_id: str     # which customer this is (keeps each customer's memory separate)
    intent: str        # filled in by the classify step
    reply: str         # filled in by whichever path handles it

class Intent(BaseModel):
    intent: Literal["order", "faq", "other"] = Field(
        description="order = wants to buy or book cakes, or is answering a question about their order; "
                    "faq = asks about prices, timings or policies; "
                    "other = greetings or anything unrelated to the bakery")

classifier = llm.with_structured_output(Intent)       # Day 4: structured output
print(classifier.invoke("Book 2 plum cakes for Saturday").intent)


# --- Step 5: Two specialist agents ---------------------------------------
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

FAQ_PROMPT = """You answer questions for Sweet Crumbs Home Bakery.
Use get_price for prices, is_open for timings and search_faq for policies. Never guess.
If the answer isn't found, say "I'll check with the owner." Under 50 words."""

ORDER_PROMPT = """You take cake orders for Sweet Crumbs Home Bakery.
Use get_price for totals. Before log_order, make sure you have name, item, quantity and
pickup date; ask for anything missing. After saving, read the order back. Under 60 words."""

faq_agent = create_agent(model=llm, tools=[search_faq, get_price, is_open],
                         system_prompt=FAQ_PROMPT, checkpointer=InMemorySaver())
order_agent = create_agent(model=llm, tools=[get_price, log_order],
                           system_prompt=ORDER_PROMPT, checkpointer=InMemorySaver())


# --- Step 6: Build the LangGraph workflow --------------------------------
from langgraph.graph import StateGraph, START, END

def classify(state: BakeryState) -> dict:
    return {"intent": classifier.invoke(state["message"]).intent}

def ask_agent(agent, state: BakeryState, kind: str) -> str:
    # one memory thread per customer and per specialist
    config = {"configurable": {"thread_id": f"{state.get('thread_id', 'default')}-{kind}"}}
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": state["message"]}]}, config)
        return result["messages"][-1].content
    except Exception as e:
        print("Agent error:", e)
        return "Sorry, I'm a little busy. Please try again in a minute."

def answer_faq(state: BakeryState) -> dict:
    return {"reply": ask_agent(faq_agent, state, "faq")}

def take_order(state: BakeryState) -> dict:
    return {"reply": ask_agent(order_agent, state, "order")}

def other(state: BakeryState) -> dict:
    return {"reply": "Hello from Sweet Crumbs! I can help with cakes, prices, orders and our policies."}

def route(state: BakeryState) -> str:
    return state["intent"]

builder = StateGraph(BakeryState)
builder.add_node("classify", classify)
builder.add_node("faq", answer_faq)
builder.add_node("order", take_order)
builder.add_node("other", other)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, {"order": "order", "faq": "faq", "other": "other"})
builder.add_edge("faq", END)
builder.add_edge("order", END)
builder.add_edge("other", END)
graph = builder.compile()
print("Graph ready")


# --- Step 7: Draw the graph ----------------------------------------------
from IPython.display import Image, display
try:
    display(Image(graph.get_graph().draw_mermaid_png()))
except Exception as e:
    print("Picture needs internet access to mermaid.ink; showing text instead.\n")
    print(graph.get_graph().draw_mermaid())


# --- Step 8: Stream the steps for test messages --------------------------
tests = ["Do you deliver to my area?",
         "I'm Ravi, book 2 eggless plum cakes for 24 Dec",
         "Good morning!",
         "Is the plum cake nut-free?"]

for msg in tests:
    print("\nCustomer:", msg)
    for step in graph.stream({"message": msg, "thread_id": "demo"}, stream_mode="updates"):
        print("  ", step)


# --- Step 9: Multi-turn test with memory ---------------------------------
def handle(thread_id: str, message: str) -> str:
    return graph.invoke({"message": message, "thread_id": thread_id})["reply"]

print(handle("sita", "I want to order a cupcake."))        # should ask for name, quantity and date
print(handle("sita", "I'm Sita, 3 cupcakes for 26 Dec."))  # it remembers the earlier message
print(handle("sita", "How much was that in total?"))
