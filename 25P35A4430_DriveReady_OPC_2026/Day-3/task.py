"""Day 3: LangChain: prompts, chains, tests and a first agent

Sweet Crumbs Home Bakery assistant, AI Agents training (DriveReady OPC 2026).
Written for Google Colab: it reads GROQ_API_KEY from Colab Secrets.
Cells are separated by "# --- Step" markers; in Colab, paste each step into its own cell.
"""


# --- Step 1: Install LangChain -------------------------------------------
# !pip install -q langchain langchain-groq


# --- Step 2: Create the model --------------------------------------------
import os
from google.colab import userdata
os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")   # LangChain reads it from here

from langchain_groq import ChatGroq
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.3)


# --- Step 3: Prompt template + chain + chat history ----------------------
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser

SYSTEM = """ROLE:   You are the friendly assistant for Sweet Crumbs Home Bakery.
FACTS:  Plum cake Rs 500. Chocolate cake Rs 650. Cupcake Rs 80 each.
        Orders need 24 hours' notice. All cakes have eggless versions.
RULES:  Never promise a delivery time or place. If it isn't in FACTS,
        say "I'll check with the owner." Work out totals carefully.
FORMAT: Under 50 words, friendly, English or Telugu matching the customer."""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    MessagesPlaceholder("history"),          # the chat so far goes here
    ("human", "{question}"),
])
chain = prompt | llm | StrOutputParser()

history = []
def ask(question: str) -> str:
    answer = chain.invoke({"history": history, "question": question})
    history.extend([("human", question), ("ai", answer)])
    return answer

print(ask("Hi, I'm Ravi. Do you make eggless cakes?"))
print(ask("What's my name?"))


# --- Step 4: Create a small test set -------------------------------------
tests_text = """question,must_include
How much is a plum cake?,500
Do you make eggless cakes?,eggless
Can I get a cake today evening?,24 hours
Do you deliver to Kakinada?,check with the owner
What is the price of 6 cupcakes?,480
"""
open("tests.csv", "w").write(tests_text)


# --- Step 5: Run the tests -----------------------------------------------
import csv

def run_tests(path: str = "tests.csv") -> None:
    rows = list(csv.DictReader(open(path)))
    passed = 0
    for row in rows:
        answer = chain.invoke({"history": [], "question": row["question"]})
        ok = row["must_include"].lower() in answer.lower()
        passed += ok
        print("PASS" if ok else "FAIL", "|", row["question"], "→", answer[:70])
    print(f"\n{passed}/{len(rows)} passed ({passed / len(rows):.0%})")

run_tests()


# --- Step 6: Create a first agent (no tools yet) -------------------------
from langchain.agents import create_agent
agent = create_agent(model=llm, tools=[], system_prompt=SYSTEM)   # tools come on Day 4
result = agent.invoke({"messages": [{"role": "user", "content": "Do you make eggless cakes?"}]})
print(result["messages"][-1].content)
