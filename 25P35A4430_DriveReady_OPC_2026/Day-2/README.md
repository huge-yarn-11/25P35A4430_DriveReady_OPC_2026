# Day 2: Python essentials and a chat loop with memory

## Task
Use the Python basics an agent needs (dictionaries, JSON, functions, decorators, error handling) and build a
terminal chatbot that remembers the conversation, plus two small helpers: a message classifier and an order extractor.

## What the code does
1. Connects to Groq through the OpenAI client.
2. Uses a **dictionary** for the menu, `.get()` for safe lookups, and `json.dumps` / `json.loads` to convert an order.
3. Writes `get_price(item, qty)` that returns a total from the menu.
4. Builds `chat()` with:
   - a system prompt that includes the menu as JSON,
   - a **history** list that is trimmed to the last `MAX_TURNS` messages,
   - `try/except` for rate limits and connection errors,
   - a **decorator** `@log_call` that prints every function call and its result.
5. Runs an interactive `while True` loop that stops on `bye`, `exit` or `quit`.
6. `classify()` labels a message as `order`, `question` or `complaint` using **few-shot examples**.
7. `extract_order()` asks for JSON and parses it safely (returns `None` if the JSON is broken).

## Key concepts
dict, JSON, functions, decorators, exceptions, conversation history, few-shot prompting, structured extraction.

## How to run
Add `GROQ_API_KEY` to Colab Secrets, run `!pip install -q openai`, then paste the steps from `task.py` in order.
The chat loop waits for your input in the cell; type `exit` to stop.

## Results
- `get_price("cupcake", 6)` returns `480`; `get_price("Plum Cake")` returns `500` (case and spaces handled).
- The chatbot listed the menu, refused same-day cake orders (24 hour notice) and answered
  "I'll check with the owner" for things not in its facts (FAQ list, ingredients).
- Classifier: "need 3 cupcakes on monday" -> `order`, "do u deliver near JNTU?" -> `question`,
  "my cake was stale" -> `complaint`.
- Extractor on "I'm Ravi, 2 eggless chocolate cakes for 24 Dec" returned
  `{'name': 'Ravi', 'item': 'chocolate cake', 'qty': 2, 'date': '24 Dec', 'eggless': True}`.

## What I learned
Keeping only the recent messages controls cost, a decorator gives free logging, and asking for JSON turns free text into
data a program can use. The `get_price` function raises an error for items not on the menu; Day 4 fixes this by returning a
clear message instead.
