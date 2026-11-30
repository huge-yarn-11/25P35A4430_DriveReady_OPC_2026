# Day 4: Tools, structured output and Google Sheets

## Task
Turn the chatbot into an **agent** that can do things: look up prices, check opening hours and save confirmed orders to a
Google Sheet, with every order validated before it is saved.

## What the code does
1. Connects `ChatGroq` and authorises Google Sheets through Colab. It opens the sheet **Sweet Crumbs Orders** if it
   exists or creates it, and adds the header row only once.
2. Defines an `Order` model with **Pydantic** (`Literal` item, `qty >= 1`, non-empty name and date).
3. Defines three tools with `@tool`:
   - `get_price(item, qty)` for prices from the menu,
   - `is_open(day)` for opening hours,
   - `log_order(...)` validates with `Order`, then appends a row to the sheet and reports if the write fails.
4. Creates the agent with `create_agent` and a system prompt with rules (always use tools, ask for missing details).
5. `chat()` keeps the whole message list as memory and handles errors.
6. Prints every message, including tool calls, to show how the agent decided what to do.
7. Runs edge-case tests.

## Key concepts
Tool calling, docstrings as tool descriptions, structured output / validation with Pydantic, writing to Google Sheets,
agent memory by passing messages back, error handling.

## How to run
1. Run `!pip install -q -U langchain langchain-core langchain-groq gspread`, then **Runtime -> Restart session**
   (this avoids a `langchain-core` version mismatch).
2. Add `GROQ_API_KEY` to Colab Secrets.
3. Run the steps from `task.py` and allow Google access when asked. Check the sheet after the booking step.

## Results
- "Are you open on Sunday? How much are 2 chocolate cakes?" -> the agent called `is_open` and `get_price` and answered
  Sunday 10 am to 6 pm and Rs 1,300.
- "I'm Ravi. Please book 2 eggless chocolate cakes for 24 Dec." -> `log_order` saved the row and the agent read it back.
- Edge cases behaved correctly: a **donut** was refused (not on the menu), a missing **date** was asked for, and
  **0 cupcakes** was refused.

## What I learned
The model should never guess prices or save unchecked data; tools plus validation make the answers reliable and keep bad
orders out of the sheet.
