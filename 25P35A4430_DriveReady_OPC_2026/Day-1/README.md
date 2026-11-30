# Day 1: Your first LLM API call

## Task
Make the first call to a large language model, give it a role with a system prompt, and see how
temperature, missing facts, memory and language affect the result. The use case is the assistant for
**Sweet Crumbs Home Bakery**.

## What the code does
1. Connects to the Groq API through the OpenAI client (`base_url` points to Groq).
2. Sends a first chat request with a system and a user message.
3. Builds a structured system prompt (`ROLE`, `FACTS`, `RULES`, `FORMAT`) with the menu, the 24 hour notice rule and the
   "I'll check with the owner" fallback.
4. Wraps the call in `ask()` that returns the reply and the token usage.
5. Compares **temperature 0.2 and 1.2** on the same prompt.
6. Asks a question with a minimal system prompt to see what the model invents without facts.
7. Shows that the model **forgets** between calls and **remembers** when the history is sent again.
8. Compares prompt tokens for an English and a Telugu question.

## Key concepts
- Chat messages have roles: `system`, `user`, `assistant`.
- `temperature` controls how varied the answers are; low for facts, higher for creative text.
- The model has no memory: you resend the conversation every time.
- Tokens are what you pay for, so `usage` is worth printing.

## How to run
1. Open a new Google Colab notebook.
2. Add your Groq key in **Secrets** (key icon on the left) with the name `GROQ_API_KEY` and enable notebook access.
3. Paste the steps from `task.py` into cells and run them in order (`!pip install -q openai` first).

## Results
| Experiment | What happened |
| --- | --- |
| Eggless cake today evening | Politely said 24 hours' notice is needed, suggested ordering for tomorrow. |
| Temperature 0.2 vs 1.2 | Taglines at 0.2 were nearly identical; at 1.2 they varied more in wording. |
| "Do you deliver to Kakinada?" with no facts | The model **made up** delivery charges, time slots and payment methods. |
| "My name is Ravi" then "What is my name?" as separate calls | Forgot the name (said it would check with the owner). |
| Same two messages with history resent | Answered "Your name is Ravi." |
| Prompt tokens English vs Telugu | 180 vs 182, almost the same for this short question. |

## What I learned
Without facts in the prompt the model answers confidently and wrongly, so the bakery's real rules must be given to it.
That is the reason for the system prompt now and for retrieval (RAG) on Day 5.
