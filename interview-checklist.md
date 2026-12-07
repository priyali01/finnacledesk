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

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. the project has a chat page, a server, a handler, an agent and tools. The chat page takes the user's question, and the handler processes it. The agent decides whether to answer directly or use a tool. We also have a guard that checks whether the employee ID matches the person asking. It uses sorting and binary search to check the ID, so if the ID doesn't match, the request is blocked before making any AI call. Each part has a separate responsibility, which makes the system easier to manage and test.

2. for checking if the AI is giving the correct answer, we don't just trust whatever it generates. The system first searches the handbook and finds the passages related to the user's question. It then checks the rule IDs. So if the AI gives some random rule ID like FIN-099 which was not present in the search results, the system catches it and removes it. This helps avoid answers with made-up rule references. Also how much percentage of match is there (with handbook and with which rule ID exactly) is measured. In Module 6, I created automated evals that test 14 scenarios covering questions, claims lookup, and receipt processing. When I ran them in replay mode, all 14 passed with a 0% hallucination rate - meaning the AI never cited a rule ID that wasn't in the retrieved passages.

3.The claims tool can only show the claims of the employee who is asking. It does not accept an employee ID as input from the AI. Instead, it gets the employee ID from the system metadata using _meta. This prevents an employee from accessing someone else's claims by changing the question.
3. The claims tool can only show the claims of the employee who is asking. It does not accept an employee ID as input from the AI. Instead, it gets the employee ID from the system metadata using _meta. This prevents an employee from accessing someone else's claims by changing the question. Additionally, in Module 3b, we added a guard that checks the employee ID before making any AI call. If someone tries to ask about another employee using their EID, the request is blocked immediately, without making even a single AI call. In Module 5, the manager's approval links cannot be forged because each link carries an HMAC-SHA256 signature (64 hex characters) made with a secret key that only the server holds. The signature covers the claim ID, decision, and expiry time, so changing even one character breaks the link. The system uses `hmac.compare_digest()` for timing-safe comparison, preventing attackers from learning anything about the correct signature through timing measurements.
4. when the Gemini API encounters a connection issue, the application retries the API call up to 3 times. If all retries fail, it displays a user-friendly error message asking the user to try again later. In my test, all 3 retries failed and the process completed in 3.6 seconds.
In Module 4, we use a Set to store vendor and date pairs from previous claims. Before processing a new claim, we check if that pair already exists in the Set. If it exists, the claim is marked as a duplicate. For example, CAFE AROMA on 2026-12-07 was detected as a duplicate.

5. We use only synthetic or made-up employee and expense data for this project. API keys are stored in the .env file instead of being directly written in the code. The employee asking the question is identified by the system and not by the AI model, which helps protect private information.

6. For module 2, we use vectors to compare the user's question with the handbook passages and find the most relevant ones. We use top-k to select the best matching passages. In Module 5, the system uses HMAC-SHA256 signatures on approval links - a cryptographic hash that creates a 64-character signature covering the claim ID, decision, and expiry time. If any part of the link is altered, the signature verification fails and the link is refused. Additionally, Module 5 uses a guarded UPDATE with a WHERE clause that includes `status = 'manager_review'` - only one click can find that status and change it, so the row count tells us if this was the first click. This prevents race conditions where two simultaneous clicks could both record decisions. 

7. In one test, my query made 1 Gemini API call, used 125 tokens and took around 1.4 seconds to get a response. This also helped me understand that every API call has some token usage and response time associated with it. If we make multiple calls for one answer, both the time and cost can increase. The actual cost will depend on the Gemini model and its token pricing. In Module 6, my eval suite ran 14 test cases with 16 AI calls total, using 16,752 input tokens and 1,598 output tokens, with an estimated cost of $0.0090 at Gemini Flash-Lite's list price. The median latency was 3.73 seconds per case that calls Gemini.

8. I worked module by module, following the given instructions and using Kiro to help implement the features. I understood the requirements, reviewed the generated code and ran the tests to check whether everything worked correctly. I also used Git to save my progress at different stages.
