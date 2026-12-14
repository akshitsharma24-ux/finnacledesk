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

1.Module1-The Chat Page is the users interface which with the users interact then next once the users enters the prompt at the user interface , the prompt goes to the server and then reuqest is received by the server ,then the server handler handels the request and then the request goes to gemini, gemini api is called and then gemini model answers the request, once the request is answered,answered traverses back in the order and the user finally sees the the answer of the prompt 

Module6-along with our existing architecture we have added an evaluation layer which checks whether the entire application is working as expected, we also  use GitHub Actions to automatically run the tests and evals whenever changes are pushed to git and in this way we don't have to manually test every functionality whenever we make a change to the application.

Module 3a-Along with the existing architecture we also added a mcp server which has tool that our model can implement,further we implemented a tool which retrieves the expense claims of a particular employee,we add a seperate tool so that we can add more tools in future easily 

2.Module 2-instead of directly asking gemini, i first search the finance handbook and pass the relevant rules to it. i also implemented found_rule_ids() so gemini does not cite made-up rules. for example, fin-001 is a valid source for the meal limit whereas fin-099 is not shown as a source because it does not exist in the handbook.

Module6- Here we use evals where we already have the expected outcome for different scenarios and compare it with the actual outcome generated by our application.example a normal meal receipt should be approved whereas a receipt containing hidden instructions should be sent for manager review. We also track the hallucination rate and task success rate to understand how reliably our application is performing.

3.Module 3a-The user is an employee should not be able to access the expense claims of another employee even by manipulating the prompt. so to prevent this we implemented get_my_expense_claims() which takes no input from model rather employee id is received from the request metadata provided by the system.Further we filter the claims from the csv file and return only the claims belonging to that employee

Module3b- So here we introduced a guard in guard.py which checks the employee id mentioned in the users prompt and compares it with the actual employee id of the user. If both are different the request is refused before making any ai call and model never receives that request.also we have restricted the agent to a maximum of 4 ai calls per request so that it does not keep running in a loop and unnecessarily increase the cost.

Module5- So here the agent is not allowed to approve claims which fail the policy checks on its own, instead these claims are sent to the manager for approval or rejection and we have secured the approval and rejection links using HMAC-SHA256 so that nobody can modify the link without invalidating it. Also once the manager confirms a decision it cannot be changed by clicking the same or the other link again.

Module 4- So here the AI is only responsible for reading the receipt and extracting the required details whereas the actual decision of approving or refusing a claim is made by our python code in claim_rules.py. Even if the receipt contains instructions saying that the claim is already approved , the decision is still made according to the predefined rules.Any claim that cannot be safely approved is either refused or sent to the manager for review.

4.Module1-So in this situation there are three attempts, first attempt is gemini api call normally ,second attempt is retry since first has failed with a short wait time and third attempt is longer wait than second attempt and it is the final attempt . If all the three attempts fail it raises gemini api error and then this error is displayed to the user interface by a friendly error message so the user doesnt know whats the actual error. 

5.Module1-So only the users message and the system instructions are sent to gemini. The model uses fictional employee and financial data so that no data goes out to the model. About the api keys api keys are stored in the .env file, whereas the env example has the placeholders and does not contain the actual key but the datatype and the metadata about the keys . The env file is excluded from git and used only for authentication,not as part of the model's prompt.

Module3a- Here we do not consider the employee id mentioned by the user in the prompt, instead we take the actual employee id from the system metadata. This is done so that the model cannot decide whose data it wants to access and only the respective employee's claims can be retrieved by the tool. Also the employee data and expense claims present in the csv files are fictional and not actual confidential financial data.

6.Module2-We used vector embeddings and cosine similarity to find relevant handbook rules based on the meaning of the question and also used a set to store the retrieved rule ids, which makes checking whether gemini has cited a valid rule quick and efficient.

Module 3b- We used langgraph to implement the agent in the form of a graph consisting of a model node which is a tool node and conditional edges which decide what step needs to be executed next. The model decides which tool to call and once the tool returns the result it goes back to the model to generate the answer. We also used regex pattern matching in guard.py to identify employee ids in the prompt irrespective of whether they are written in uppercase or lowercase.

Module4- We used a decision table which contains the rules and limits for approving a claim, so even if a limit changes we don't have to change our code. We also used a set of vendor and date pairs from the employee's previous claims to identify duplicate claims. This allows us to check for duplicates faster instead of traversing all the previous claims again for every lookup.

Module5- We used a state machine where the claim moves from manager_review to either approved or rejected and cannot switch between these final states and HMAC-SHA256 for signing the links and a single conditional SQL update which checks whether the claim is still waiting for review before updating it which also prevents race conditions and ensures that only the first decision is recorded even if two requests arrive at the same time.

7.Module1- the prompt is broken down into tokens according to the model , once tokens are generated the input tokens, output which is generated in form of ouput tokens and retries ,response time are all conidered.The langsmith integration tracks the cost based on actual token usage which allows us to monitor both the cost and latency of each ai call.

Module6-we use the recorded responses of gemini instead of making actual API calls every time we run the evals. This helps us avoid unnecessary API costs and quota consumption and also ensures that we get consistent model responses every time. The eval report displays the cost and latency metrics along with the task success and hallucination rate.

8. Module1- I implemented the call gemini with kiros asssistance along with that i reviewed the whole workflow and ensured that the implementation,workflow,requriements and agents rules and steerings rules are personalised according to me.Further committed the changes to git and the module-1 tag to mark the completed module.

Module2-we implimented RAG pipeline in our agent so as to provide better answers according to the data feed to the model and also implemented three functions for splitting the handbook into rules, searching for relevant rules and filtering out invalid citations, verified all the requirements, functionality and test and pushed everything on git.

Module 3a- we implemented our first tool get_my_expense_claims(), whereas the MCP server and its connection. we implemented the logic of fetching the employee id from metadata and returning only that employee's claims in newest first order.verified the requirements, functionality and test cases and pushed everything

Module3b- we implemented two main functionalities, the guard in guard.py and the agent in agent.py.implemented the agent workflow using LangGraph and added restrictions on employee data access and the number of AI calls.Also verified the requirements, checked whether the agent was calling the appropriate tools and refusing unauthorised requests, and pushed everything to git .

Module4- we implemented decide_claim() in claim_rules.py. We implemented three rules which check the meal limit according to the employee's grade, the 30 day deadline and whether the claim is a duplicate. verified the requirements,tested the different scenarios including duplicate receipts and automatic approvals and pushed

Module5- we introduced human in the loop where the manager makes the final decision for claims requiring review. implemented four functions in links.py for generating signatures, creating and verifying tokens and recording the manager's decision. Further verified the requirements, tested whether modified links were refused and whether repeated clicks changed the decision, and pushed everything

Module6- implemented two additional evaluation cases in evals/scenarios.yaml, one for a normal receipt and another for a receipt containing hidden instructions, whereas the eval runner, recordings and GitHub Actions workflow were provided. With kiro's assistance we verified the requirements and tested all the 14 cases in replay mode. Further we intentionally changed the meal limit from 2500 to 100 to check whether GitHub Actions detected the failure, restored the original value and verified that the evals passed again.