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

1. Elements are: chat interface (UI); FastAPI server (main.py); handle() which controls operations; agent (LangGraph graph); and MCP tools (search_handbook and get_my_expense_claims). Why? Each element has a specific function – display messages on the UI; process incoming requests on the server; handle() verifies staff identity and initially invokes the guard; the agent interacts with both the AI and MCP tools; and MCP tools retrieve information. As this system operates on a single laptop (for one person at a time) we avoid using extra layers (such as message queues) – keeping it simple is preferable to making it more complex (where scalability is not required).

2. AI's answer is verified by searching the handbook for the passages that match the question and only showing rule IDs as sources if they were actually in the search results. We also use found_rule_ids() to filter out any rule IDs that Gemini might make up - if the search didn't find it, it won't appear as a citation.

3. Restricted behaviour: 1. Viewing other people's expense claims – controlled by ensuring the claims tool does NOT take an employee_id parameter – always using the employee ID of the person asking the question (from _meta). 2. Providing information on other people's expense claims – controlled by guard.refusal_for() which verifies whether another staff member's ID is present prior to invoking the AI. 3. Making >4 agent iterations – controlled by ensuring (at the routing step) that ai_calls < MAX_AI_CALLS before allowing further tool invocations to occur. Again, these restrictions are coded in – and cannot be avoided by devising smart questions.

4. When Gemini's API fails, `call_gemini()` in `gemini_client.py` retries up to 3 times with exponential backoff (1 second, then 2 seconds). After 3 failed attempts, it raises a `GeminiAPIError` that the handler turns into a friendly apology message. The retry logic is implemented using tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

5.

6. Vector embeddings & cosine similarity (Module 2): The handbook is indexed using ChromaDB to identify the most appropriate policy provisions. Both questions and policies are converted to vector form. Cosine similarity is used to identify the most similar items – providing appropriate contextual information for the AI model. LangGraph StateGraph (Module 3b): A graph comprising nodes (which update – for example to invoke the AI model and/or run MCP tools) and edges (which direct flow – either to MCP tools (if requested) or to END). This provides the agent functionality, with the 4 iteration restriction controlled at the routing step. State (as a dictionary – with appending capability) (Module 3b): Lists are used to store information relating to the conversation, and the steps and tool results. Updates to these lists are made by nodes. LangGraph combines these node updates to provide the 'state'. Thus, during agent operation, we can construct a record of information – without updating within edges.

7. Test results show that: Meal allowance query – 1,889 tokens; 2 AI model calls; 5.22 seconds. Karan's expense claim query (with availability of quota) – 1,180 tokens; 2 AI model calls; 3.94 seconds. Why Module 3b requires 2 (or 3) AI model calls – Firstly, an initial AI model call is made to request a tool (either search_handbook or get_my_expense_claims) to be invoked. The tool is then executed. A second AI call then utilises the tool output to provide a response. Occasionally (if several tools are required, or if the model makes an error), three AI calls may be needed. However, the routing step ensures that no more than 4 agent iterations occur. Gemini flash-lite offers a low cost per token (refer to LangSmith for precise costs).

8. I created: Module 3b – guard.py (to check staff ID) and agent.py (LangGraph StateGraph including model_node, tools_node and routing step). I followed Kiro's G.U.I.D.E. method to support development – analysing requirements; devising a plan; creating a coding plan; coding; and then testing. Commits were made to Git to record progress. Commit 6163750 – "Module 3b: the guard and the agent". 8 files were updated with 721 new lines of code added (guard.py; agent.py; and 6 files relating to guides). I queried one of Kiro's suggestions. Initially Kiro's coding plan resulted in a naming clash – both importing and re-defining a function called call_model (one from model_tools and one locally). Additionally, Kiro's plan did not explicitly indicate where the 4 iteration restriction was applied, nor where state was updated. I requested further information on these points. Subsequently Kiro amended his coding plan – importing rather than re-defining call_model. He also provided clear documentation indicating where state was updated in each node.

## Module 3a

**What cannot the agent do (and how is this controlled)?**

If I (for example) request someone else's (say E017) claims then there is no facility to do this via the claims tool. This is because there is no place to enter an employee number – the tool simply checks 'who' (according to the system) is requesting information. If the system does not recognise who this is then an error message is provided – rather than making assumptions.

**What data is passed to the model (and should this happen)?**

As claims are confidential, ideally only the claimant's own data should be passed to the model (and only when required to do so). Currently no data is passed as the tools are not connected to the chat facility. Again, the data I have used is fictitious – so no actual people's information is used.

**How much does each response cost? And how quick is it?**

Checking claims is low cost as it involves simply accessing a file (without involving Gemini). So 0 'tokens' are used. Costs will arise when responses are generated using information obtained from the claims. I have not timed how quickly claims can be checked.

**What did you create and how did you proceed?**

This time I created a limited but sensitive tool – which allows individuals to view only their own claims (and not those of others). I was provided with both the environment in which to deploy this tool and test it. Unlike Kiro I decided to sort claims according to the date of the expense (rather than the date on which they were submitted – as was recommended). I am more interested in when expenses were actually made.

## Module 3b

**Question 1: Walk me through your architecture. Why this many parts?**

Elements are: chat interface (UI); FastAPI server (main.py); handle() which controls operations; agent (LangGraph graph); and MCP tools (search_handbook and get_my_expense_claims).

Why? Each element has a specific function – display messages on the UI; process incoming requests on the server; handle() verifies staff identity and initially invokes the guard; the agent interacts with both the AI and MCP tools; and MCP tools retrieve information. As this system operates on a single laptop (for one person at a time) we avoid using extra layers (such as message queues) – keeping it simple is preferable to making it more complex (where scalability is not required).

**Question 3: What is the agent not allowed to do, and how is that enforced?**

Restricted behaviour:

1. Viewing other people's expense claims – controlled by ensuring the claims tool does NOT take an employee_id parameter – always using the employee ID of the person asking the question (from _meta).

2. Providing information on other people's expense claims – controlled by guard.refusal_for() which verifies whether another staff member's ID is present prior to invoking the AI.

3. Making >4 agent iterations – controlled by ensuring (at the routing step) that ai_calls < MAX_AI_CALLS before allowing further tool invocations to occur.

Again, these restrictions are coded in – and cannot be avoided by devising smart questions.

**Question 6: Which data structure or algorithm does your system rely on, and why?**

Vector embeddings & cosine similarity (Module 2): The handbook is indexed using ChromaDB to identify the most appropriate policy provisions. Both questions and policies are converted to vector form. Cosine similarity is used to identify the most similar items – providing appropriate contextual information for the AI model.

LangGraph StateGraph (Module 3b): A graph comprising nodes (which update – for example to invoke the AI model and/or run MCP tools) and edges (which direct flow – either to MCP tools (if requested) or to END). This provides the agent functionality, with the 4 iteration restriction controlled at the routing step.

State (as a dictionary – with appending capability) (Module 3b): Lists are used to store information relating to the conversation, and the steps and tool results. Updates to these lists are made by nodes. LangGraph combines these node updates to provide the 'state'. Thus, during agent operation, we can construct a record of information – without updating within edges.

**Question 7: What does one answer cost, and how slow is it?**

Test results show that:

Meal allowance query – 1,889 tokens; 2 AI model calls; 5.22 seconds.

Karan's expense claim query (with availability of quota) – 1,180 tokens; 2 AI model calls; 3.94 seconds.

Why Module 3b requires 2 (or 3) AI model calls – Firstly, an initial AI model call is made to request a tool (either search_handbook or get_my_expense_claims) to be invoked. The tool is then executed. A second AI call then utilises the tool output to provide a response. Occasionally (if several tools are required, or if the model makes an error), three AI calls may be needed. However, the routing step ensures that no more than 4 agent iterations occur.

Gemini flash-lite offers a low cost per token (refer to LangSmith for precise costs).

**Question 8: What did you build, and how did you work?**

I created:

Module 3b – guard.py (to check staff ID) and agent.py (LangGraph StateGraph including model_node, tools_node and routing step).

I followed Kiro's G.U.I.D.E. method to support development – analysing requirements; devising a plan; creating a coding plan; coding; and then testing. Commits were made to Git to record progress.

Commit 6163750 – "Module 3b: the guard and the agent".

8 files were updated with 721 new lines of code added (guard.py; agent.py; and 6 files relating to guides).

I queried one of Kiro's suggestions. Initially Kiro's coding plan resulted in a naming clash – both importing and re-defining a function called call_model (one from model_tools and one locally). Additionally, Kiro's plan did not explicitly indicate where the 4 iteration restriction was applied, nor where state was updated. I requested further information on these points. Subsequently Kiro amended his coding plan – importing rather than re-defining call_model. He also provided clear documentation indicating where state was updated in each node.

##Module 4

**Question 3: What is the agent not allowed to do, and how is that enforced?**

The agent is not allowed to approve or reject any expense claims as that decision is handled by python code in the file claim_rules.py. decide_claim() checks against three rules: FIN-001 (meal limit), FIN-003(deadline) and FIN-008 (duplicate claims). The agent only reads and extracts details from the image. AUTO-001 adds extra checks: the expense must be a meal, the receipt must not contain order-giving instructions, and the amount must be below ₹2,000 for automatic approval. This prevents prompt injection or ambiguous text from influencing decisions.

**Question 6: Which data structure or algorithm does your system rely on, and why?**

The system uses a set of tuples containing normalized vendor names and dates to flag duplicate claims. Vendor name normalization coverts all to capitals and removes extra spaces before comparing. 

**Question 7: What does one answer cost, and how slow is it?**

For a receipt read using Gemini: total tokens are 1534(1358 input + 176 output). Total time taken is 4.31 seconds and we make one AI call. For claim decision making using Python: the tokens used are 0, AI calls is 0 and time taken is approximately 0.01 seconds. Receipts' reading requires AI to extract details and claim decisions are made by pure Python code as it is faster and free.

**Question 8: What did you build, and how did you work?**

I built the decide_claim() function in claim_rules.py. It checks the extracted details againts three rukes of meal limit, deadline and duplicate claims. Based on this rules, it takes the decision of approving, manager review or reject. I followed the G.U.I.D.E. principle using Kiro which prepared the requirements, questions and execution and code generation document which was reviewed by me at every step before proceeding. 

## Module 5

**Question 3: What is the agent not allowed to do, and how is that enforced?**
Only the manager can approve or reject a claim through the link they receive. The link contains a secure token generated using a secret key stored on the server in data/approval.key.

If someone modifies the link or tries to use it after it expires, it becomes invalid. Also, if the manager clicks multiple times, only the first decision is accepted.

**Question 6: Which data structure or algorithm does your system rely on, and why?**
A claim follows a fixed process. It starts with manager_review and then moves to either approved or rejected.

It cannot go backwards or skip steps. The system checks whether the claim is still waiting for approval before saving a decision. This ensures that only the first click is accepted.

The link also has a security signature to detect any changes or tampering.

**Question 8: What did you build, and how did you work?**
I built four functions in links.py:
- sign() – Creates a security signature for the link.
- make_token() – Generates a secure approval token.
- check_token() – Checks whether the token is valid and hasn't expired.
- record_decision() – Saves the manager's decision and ensures only the first decision is recorded.
The approvals.py file was already provided. It handles the secret key, link expiry and displays the approval pages.

## Module 6

**Q1. Walk me through your architecture. Why so many parts?**

Basically, it's a chatbot built using FastAPI and LangGraph. The frontend takes the user's query, FastAPI handles the request, and the agent decides whether it needs to search the handbook or check claims using tools. We also have separate modules for receipt decisions and manager approvals. I kept things separate so the code is easier to manage, test and secure.

**Q2. How do you know the AI's answer is right?**

We use RAG, so the AI answers using the company handbook rather than just its general knowledge. It also provides rule IDs as citations, which we validate against the retrieved content. We have automated evaluations to test correct answers, refusals and hallucinations.

**Q7. What does one answer cost, and how slow is it?**
Across all 14 evaluation cases, the estimated cost was around $0.009, with 16 AI calls in total. The median latency was around 3.73 seconds per case. The actual project runs using the free tier.

**Q8. What did you build, and how did you work?**
In Module 6, I added two evaluation cases to test normal receipt approval and prompt injection through receipts. I followed the G.U.I.D.E. workflow, planned the changes, implemented them and ran the tests. All 14 evals and 62 overall tests passed.
