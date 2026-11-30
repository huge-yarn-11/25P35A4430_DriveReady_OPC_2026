# Day 3: LangChain prompts, chains, tests and a first agent

## Task
Move from raw API calls to **LangChain**: a reusable prompt template, a chain with chat history, a small automatic test set,
and the first `create_agent` call.

## What the code does
1. Installs LangChain and connects `ChatGroq`.
2. `ChatPromptTemplate` with a `MessagesPlaceholder("history")`, joined into a chain:
   `prompt | llm | StrOutputParser()`.
3. `ask()` keeps the chat history, so "What's my name?" is answered correctly after "I'm Ravi".
4. Writes `tests.csv` with questions and a `must_include` text for each.
5. `run_tests()` runs every question through the chain and prints PASS or FAIL with a score.
6. Creates a first agent with `create_agent` and no tools yet (tools come on Day 4).

## Key concepts
Prompt templates, chains (`|`), message history, output parsers, simple test-driven checking of an LLM, agents.

## How to run
Add `GROQ_API_KEY` to Colab Secrets, install `langchain langchain-groq`, and run the steps from `task.py` in order.

## Results
Test score: **3 of 5 passed (60%)**.

| Question | Result |
| --- | --- |
| How much is a plum cake? | PASS (500) |
| Do you make eggless cakes? | FAIL |
| Can I get a cake today evening? | FAIL |
| Do you deliver to Kakinada? | PASS ("I'll check with the owner.") |
| What is the price of 6 cupcakes? | PASS (480) |

The two failures were checks for exact text ("eggless", "24 hours"). The shown answers look right in meaning, so the test
is probably too strict about wording (for example a hyphenated "24-hour" or "egg-less"). A better test would normalise
text or check several accepted phrases.

## What I learned
Even a tiny automatic test set shows weak spots quickly, and string matching is a fragile way to grade language.
