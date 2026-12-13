# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.
2. AI's answer is verified by searching the handbook for the passages that match the question and only showing rule IDs as sources if they were actually in the search results. We also use found_rule_ids() to filter out any rule IDs that Gemini might make up - if the search didn't find it, it won't appear as a citation.
3.
4. When Gemini's API fails, `call_gemini()` in `gemini_client.py` retries up to 3 times with exponential backoff (1 second, then 2 seconds). After 3 failed attempts, it raises a `GeminiAPIError` that the handler turns into a friendly apology message. The retry logic is implemented using tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.
5.
6. The system relies on vector embeddings and cosine similarity. Embeddings turn both the question and the handbook rules into vectors (lists of numbers) that capture meaning, not just words. Then cosine similarity measures the angle between vectors - a small angle (low distance) means similar meaning. For fast lookup, I use Chroma, which stores the embedded rules in an index. When a question comes in, it gets embedded the same way, and Chroma quickly finds the closest matches without comparing against all 12 rules one by one. I also use a set in found_rule_ids() that checks whether a rule ID exists in the search results; this is instant, which matters when filtering citations.
7. For the question "What is FinnacleDesk?", the answer cost 81 total tokens (44 input + 37 output) and took 2.97 seconds. The token counts come directly from Gemini's `usage_metadata` and are displayed in the usage section of every reply. LangSmith tracks these counts to calculate the actual cost of each AI call, ensuring accurate observability of what the desk spends on AI.
8.

## Module 3a

**What cannot the agent do (and how is this controlled)?**

If I (for example) request someone else's (say E017) claims then there is no facility to do this via the claims tool. This is because there is no place to enter an employee number – the tool simply checks 'who' (according to the system) is requesting information. If the system does not recognise who this is then an error message is provided – rather than making assumptions.

**What data is passed to the model (and should this happen)?**

As claims are confidential, ideally only the claimant's own data should be passed to the model (and only when required to do so). Currently no data is passed as the tools are not connected to the chat facility. Again, the data I have used is fictitious – so no actual people's information is used.

**How much does each response cost? And how quick is it?**

Checking claims is low cost as it involves simply accessing a file (without involving Gemini). So 0 'tokens' are used. Costs will arise when responses are generated using information obtained from the claims. I have not timed how quickly claims can be checked.

**What did you create and how did you proceed?**

This time I created a limited but sensitive tool – which allows individuals to view only their own claims (and not those of others). I was provided with both the environment in which to deploy this tool and test it. Unlike Kiro I decided to sort claims according to the date of the expense (rather than the date on which they were submitted – as was recommended). I am more interested in when expenses were actually made.
