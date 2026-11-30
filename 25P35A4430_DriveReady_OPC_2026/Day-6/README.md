# Day 6: Routing with LangGraph (multi-agent workflow)

## Task
Replace one agent that does everything with a **workflow**: classify what the customer wants, then send the message to a
specialist, an order agent or an FAQ agent, or give a short reply for anything else.

## What the code does
1. Setup, tools and FAQ store from Days 4 and 5.
2. `BakeryState` (`TypedDict`) holds `message`, `thread_id`, `intent` and `reply`.
3. An `Intent` model and `llm.with_structured_output(Intent)` give a reliable label: `order`, `faq` or `other`.
4. Two specialist agents with different tools and prompts:
   - FAQ agent: `search_faq`, `get_price`, `is_open`,
   - Order agent: `get_price`, `log_order`.
5. A **LangGraph** `StateGraph` with nodes `classify`, `faq`, `order`, `other`, a **conditional edge** that routes on the intent,
   and edges to `END`. The graph is drawn as a diagram.
6. `ask_agent()` uses a separate memory thread for each customer and each specialist, so follow-up answers are remembered.
7. Streams the steps for four test messages, then runs a multi-turn order for one customer.

## Key concepts
State, nodes, edges, conditional routing, structured output for classification, specialist agents, multi-turn memory.

## How to run
1. `!pip install -q -U langchain langchain-core langchain-groq langgraph gspread chromadb`, then restart the session.
2. Add `GROQ_API_KEY` to Colab Secrets and run the steps from `task.py` in order.

## Results
| Customer message | Route | Reply |
| --- | --- | --- |
| Do you deliver to my area? | faq | Within 5 km, Rs 50, free above Rs 1,000 |
| I'm Ravi, book 2 eggless plum cakes for 24 Dec | order | Order saved, total Rs 1,000 |
| Good morning! | other | Greeting and a list of what the bot can do |
| Is the plum cake nut-free? | faq | No, it contains nuts; cupcakes and chocolate cake are nut-free |

The multi-turn test (`sita`) showed the memory working: the order agent remembered the earlier messages. It asked
"egg-less?" twice, because the answer to that question was never given, and the order had not been saved yet.

## What I learned
Splitting the job into a router and specialists keeps each prompt short and each tool list small. The classifier should treat
replies to an order question as part of the order, otherwise they may be routed to the FAQ agent.
