# Day 5: RAG with a vector database and per-customer memory

## Task
Give the agent a knowledge base of bakery policies (delivery, payment, cancellation and so on) using **retrieval
augmented generation (RAG)**, and keep a separate memory for each customer.

## What the code does
1. Same setup as Day 4: model, Google Sheet, and the tools `get_price`, `is_open`, `log_order`.
2. Stores 12 FAQ facts in a **Chroma** vector database (`upsert`) and tests a semantic search
   ("Can you send the cake to my house?").
3. Adds a `search_faq` tool so the agent can look up policies.
4. Builds the agent with a **checkpointer** (`InMemorySaver`), so each `thread_id` has its own conversation memory.
5. `chat(thread_id, text)` runs the agent for one customer.
6. Tests several customers, an unknown question and shows the stored messages with `get_state`.

## Key concepts
Embeddings and semantic search, vector databases, RAG as a tool, checkpointers and thread IDs for memory.

## How to run
1. `!pip install -q -U langchain langchain-core langchain-groq langgraph gspread chromadb`, then restart the session.
2. Add `GROQ_API_KEY` to Colab Secrets, run the steps from `task.py` in order.
The first Chroma query downloads a small embedding model (about 80 MB).

## Results
- Delivery question with a Rs 1,300 order -> delivery within 5 km, free above Rs 1,000.
- "Does the plum cake have nuts?" -> yes, nuts and dried fruit (from the allergens FAQ).
- Another customer (`sravani`) asked about cancelling and got the 12 hour rule, with separate memory from Ravi.
- "What's my name, and will I pay for delivery?" -> remembered the name (Ravi) and used the FAQ (free above Rs 1,000).

## Observation and fix to try
"Do you make wedding cakes?" is **not in the FAQ**, but the agent answered "Yes" and quoted a 48 hour notice (taken from the
photo-cake FAQ). It should have said "I'll check with the owner." This is a grounding problem: the search always returns the
closest 3 facts even when none is relevant. Ideas to fix it: return the distance with each result and tell the agent
to refuse when the best match is far, or add an explicit rule that custom or wedding cakes need the owner's confirmation.
