# Roll_Number_DriveReady_OPC_2026

Daily tasks for the **AI Agents training program** (DriveReady One Person Company 2026). Every task uses one running example:
an assistant for **Sweet Crumbs Home Bakery** that grows from a single API call into a routed multi-agent system.

## Structure
```
Roll_Number_DriveReady_OPC_2026/
├── Day-1/  task.py + README.md   First LLM API call, system prompts, temperature, memory, tokens
├── Day-2/  task.py + README.md   Python essentials, chat loop with history, classifier, JSON extraction
├── Day-3/  task.py + README.md   LangChain chains, tests, first agent
├── Day-4/  task.py + README.md   Tools, Pydantic validation, Google Sheets
├── Day-5/  task.py + README.md   RAG with Chroma, memory per customer
├── Day-6/  task.py + README.md   LangGraph routing between specialist agents
├── requirements.txt
└── .gitignore
```

## How to run any day
The code was written and tested in **Google Colab**.
1. Create a free key at console.groq.com and save it in Colab **Secrets** as `GROQ_API_KEY` (turn on notebook access).
2. Open a new notebook, install the packages listed at the top of the day's `task.py` (the `# !pip ...` line).
   For Days 4 to 6 restart the session after installing.
3. Paste the steps from `task.py` into cells in order and run them. Days 4 to 6 ask you to allow Google Sheets access.

Never put the key in the code or in this repository.

## Progress
| Day | Topic | Status |
| --- | --- | --- |
| 1 | First LLM API call | Done |
| 2 | Python essentials, chat loop | Done |
| 3 | LangChain, tests, first agent | Done |
| 4 | Tools and Google Sheets | Done |
| 5 | RAG and memory | Done |
| 6 | LangGraph routing | Done |
