# 14 · Working with AI: review, debug, delegate

**Time: 1.5 h** · theory 25 min · questions 10 min · lab 1 (review) 15 min · lab 2 (repair) 30 min · lab 3 (spec) 10 min

Writing code is no longer the scarce skill; assistants do it in seconds. What companies now try to measure is whether you can tell good output from bad, and whether you stay in control of the work. Some interviews give you an assistant and watch how you use it. Others forbid it and ask how you use it at work. This chapter prepares you for both, and it is where the "Spot the AI mistake" drills of the earlier chapters come together.

## What you should be able to do after this chapter

- Ask the right question before an interview about the AI rules, and adapt to each format.
- Work in a visible loop: frame, plan, delegate a small step, read, run, probe, explain.
- Review AI-written code against a checklist and rank the findings by severity.
- Recognise the typical defects of generated code in Java and in Python.
- Write a task specification that an agent can execute and you can verify.
- Answer "how do you use AI in your work?" with substance.

## 1. Three situations, three behaviours

| Situation | What it looks like | What to do |
|---|---|---|
| AI forbidden | Classic live coding or whiteboard; sometimes a proctored online test | Do not use it. Chapters 1-13 are your preparation |
| AI allowed | "Use whatever you use at work", often your own editor and tools | Use it as in this chapter; narrate your decisions |
| AI is the subject | A round built around an assistant: repair a repository, review a generated pull request, direct an agent | You are scored on judgement, not on typing |

Rules differ between companies, and between rounds in the same company. **Always ask the recruiter in writing**: "Which rounds allow AI tools, and which tools?" Using AI where it is forbidden ends the process; refusing it where it is expected makes you look out of date. Keep practising without AI as well: most processes still include at least one round without it.

## 2. Formats you may meet

| Format | Task | What it really tests |
|---|---|---|
| Repository repair ("brownfield") | Fix a bug or add a feature in 10-30 files you did not write | Reading code, finding the right place, verifying |
| Review of AI code | A large generated pull request with planted defects | Scepticism, security sense, prioritising |
| Pair programming with AI | Build a feature from a vague request | Framing, small steps, testing |
| Agent delegation | Write the task for a coding agent, then review its diff | Specification, scope control, verification |
| Code comprehension | Explain what unfamiliar code does, with an assistant available | Whether you check the assistant's summary by reading |

Published descriptions of these rounds exist for several large companies, mostly as pilots or candidate reports, and they change often. Treat any specific description as an example, not as a promise. Links are at the end of this chapter.

## 3. What is scored

The published rubrics agree on the shape. One public example gives 100 points like this: verification and debugging 20, implementation and integration 20, delegation and tool choice 15, problem framing 10, prompt and context 10, efficiency 10, security and privacy 10, reproducibility and hand-off 5.

Read that list again: **generating code is not on it.** The largest items are checking the result and making it work in the existing system. In practice, interviewers write down:

- Did the candidate understand the problem before prompting?
- Did they read the generated code, or just accept it?
- Did they run it? Did they test an edge case the assistant did not mention?
- When the assistant was wrong, did they notice, and how fast?
- Can they explain every line they submitted?
- Did they keep secrets and private data out of the prompt?

Three failure styles that interviewers have described: the **showcase** (demonstrating the tool instead of solving the problem), the **feature marathon** (many half-verified features instead of one that works), and **hands-off** (letting the assistant drive and being unable to explain the result).

## 4. The working loop

The weak loop is: prompt → output → accept → next prompt. The strong loop has seven steps, and you say each one aloud.

1. **Frame.** Restate the task, ask about inputs, limits and edge cases, and say what "done" means. "Before I touch the tool: the ticket says retried requests create duplicates. I want to see where the key is handled."
2. **Read first.** In an existing codebase, open the relevant files yourself. Ask the assistant to summarise if you like, then confirm the summary by reading; summaries are often confidently wrong about details.
3. **Plan.** State your approach in two or three sentences before any code is generated. The approach is yours.
4. **Delegate one bounded step.** Give the context (file, function, constraint, expected behaviour) and ask for one thing. Do not paste the whole task and hope.
5. **Read the diff.** Every line. Look for what you did not ask for.
6. **Run and probe.** Run the tests. Then add the case the assistant did not think of: empty input, duplicate, null, a negative number, two calls at the same time.
7. **Explain and own.** Say what the change does, what you verified, and what you did not verify. "I have not tested concurrent retries; in production a unique constraint would cover that."

Two practical rules. If the fix is one line and you know it, type it; re-prompting for a one-line change looks like dependence. And if the assistant goes in circles after two attempts, stop, read the code, and think; more prompts rarely help.

## 5. How generated code fails

Assistants produce code that is locally plausible. The defects are therefore rarely syntax errors; they are things that look right. Learn the catalogue, because in a review round the planted defects come from it.

| Failure | What it looks like | How you catch it |
|---|---|---|
| Invented API or package | A method, parameter or dependency that does not exist, or exists in another version | Open the documentation; check the dependency in the registry before installing |
| Outdated idiom | `javax.*` in a Spring Boot 3+ project; `datetime.utcnow()`; `new Date()`; field injection | Know the current idiom (chapters 3, 5, 8, 10) |
| Happy path only | No handling of empty, null, duplicate, negative, very large | Ask "what is the smallest and the strangest input?" |
| Security hole | SQL built by concatenation, shell command built from input, secret in code, missing authorisation check, `pickle`/`yaml.load` on untrusted data | Follow every external input to where it is used |
| Hidden errors | Empty `catch`, `except Exception: pass`, returning `null`/`None` or an empty list on failure | Search the diff for `catch` and `except` |
| Concurrency | Check-then-act on shared state, unsynchronised counter, blocking call inside `async def` | Ask "what if two requests do this at the same time?" |
| Data access | N+1 queries, loading a whole table, missing transaction | Count the queries for a list of 100 items |
| Weak tests | Tests that assert nothing, test the mock, or repeat the implementation | Break the code on purpose: does any test fail? |
| Wrong arithmetic | Floating point for money, integer overflow, rounding mode, off-by-one at boundaries | Test the boundary values by hand |
| Scope creep | Refactors, renames and "improvements" nobody asked for | Compare the diff with the request |
| Confident claims | "All tests pass", "O(n)", "fully secure" in the description | Verify each claim yourself |

Some evidence, so that you can speak about this with numbers and not opinions:

- A study presented at USENIX Security 2025 generated 576,000 Python and JavaScript code samples with 16 models: on average about 20% of the recommended packages did not exist (about 5% for commercial models, about 22% for open-source ones), and many invented names were repeated across runs. Attackers can register those names; the technique is called **slopsquatting**.
- A large comparison of human-written and generated code in Python and Java found that generated code is simpler and more repetitive, but more often contains unused constructs, hardcoded debugging code, and high-risk weaknesses such as command injection and hardcoded secrets.
- Passing unit tests says little about quality: an analysis of several models found no direct relation between a model's test pass rate and the security or maintainability of its code.
- In a controlled study by METR in early 2025, experienced open-source developers were 19% slower on their own repositories with AI tools, while believing they were about 20% faster. Tools have improved since, and METR itself marks the numbers as dated. The lesson that remains is not "AI is slow"; it is that your feeling of speed is not evidence.

## 6. Giving context and writing a specification

A good prompt and a good task for an agent have the same parts. The better the specification, the smaller the review.

```
Goal         One sentence: the behaviour that must exist afterwards.
Context      Files to read first; how the feature is used; relevant conventions.
Scope        What to change.
Out of scope What must not change (public API, other modules, dependencies).
Constraints  Language version, libraries allowed, performance or security rules.
Done when    Checks that can be verified: these tests pass, this command prints that.
Report       Ask for a summary of what changed, what was not done, and open doubts.
```

The two lines people forget are **out of scope** and **done when**. Without the first you get surprise refactors; without the second you cannot tell whether the agent finished.

## 7. Security, privacy and honesty

- Never paste secrets, customer data or proprietary code into a tool your company or the interviewer has not approved. In an interview, say so: "I would not paste this key into a prompt."
- Check a new dependency before you install it: does it exist in the official registry, who publishes it, how old is it?
- You are responsible for what you submit. "The assistant wrote it" is never an answer.
- Say when you used AI. In an interview, narrate it; at work, follow the team's rule. Hiding it is what damages trust.

## 8. Talking about AI when it is not allowed in the round

You will still be asked. Prepare three things, all true:

1. **How you use it**: concrete tasks (tests for existing code, a first draft of boilerplate, explaining an unfamiliar module, reviewing your own diff).
2. **A time it was wrong**: what it produced, how you noticed, what you did. The labs below and the drills in every chapter give you real examples; better still, use one from your own work.
3. **Your rule for trust**: "I treat it as a fast junior colleague: I give it bounded tasks, I read everything, and nothing is merged without tests I understand."

Model answers are in [questions.md](questions.md).

## Lab 1 · Review a generated pull request (15 min)

Open [ai-review.md](ai-review.md). It contains a pull request for a Spring Boot service, written by an assistant, with planted defects. Find as many as you can in 12 minutes, rank them by severity, and write the three-line review comment you would post. Then compare with the answer key.

## Lab 2 · Repair a codebase you did not write (30 min)

A small order service in Python: [`python/ch14`](../../python/ch14) (five files). Tests: [`python/tests/ch14`](../../python/tests/ch14). You may use an assistant, as in a real round, but follow the loop from section 4 and speak aloud.

Three tickets are open:

- **Ticket 1 · Duplicate orders.** The mobile client retries `create_order` after a timeout and sends the same `idempotency_key`. Each retry creates a new order and the customer is charged twice. Expected: the same key from the same customer returns the original order and stores nothing new; the same key with a different request raises `IdempotencyConflict`; keys of different customers are independent; a request that fails validation does not use up the key.
- **Ticket 2 · Pagination.** A page of size 10 shows 11 orders, and the 11th appears again on the next page.
- **Ticket 3 · One cent missing.** Finance reports that some discounted totals are one cent lower than the invoice. The business rule is written in `pricing.py`.

Steps:

1. Read the five files before you prompt anything (5 min). Write one line per file: what it is responsible for.
2. Run the tests and read the failures:

   ```bash
   cd python
   pytest tests/ch14
   ```

3. Fix the tickets one at a time. Run the tests after each fix. The tests in the first block already pass and must keep passing.
4. Ticket 3 has a trap: the first fix most people and most assistants propose is still wrong. When your fix passes, explain why the obvious one did not.
5. Compare with [`solutions/python/ch14`](../../solutions/python/ch14) (`SOLUTIONS=1 pytest tests/ch14`).

<details>
<summary>The twist an interviewer adds at minute 20</summary>

"Good. Now this service runs as four instances behind a load balancer. Does your fix for ticket 1 still work?"

What a strong answer contains:

- No: the key-to-order map lives in the memory of one process, so a retry that reaches another instance creates a duplicate.
- The key must be stored where all instances see it: the database, with a **unique constraint** on `(customer_id, idempotency_key)`.
- "Look up, then insert" is a check-then-act race, even on one instance with several threads: two simultaneous retries both find nothing and both insert. Let the database decide: insert, and on a unique-constraint violation load and return the existing order.
- The order and the key must be written in the same transaction.
- Keys need an expiry (for example 24 hours), or the table grows for ever.

You do not have to implement this in the lab. You have to say it.

</details>

## Lab 3 · Write the task for an agent (10 min)

New requirement for the same service: "Customers can cancel an order. A cancelled order keeps its data, is marked as cancelled, and cannot be cancelled twice. Cancelling another customer's order must fail."

Write the specification you would give to a coding agent, using the seven parts from section 6. Take 7 minutes. Then compare with the model below. If you have an agent available, run your specification and review the diff with the checklist in the [cheatsheet](cheatsheet.md): that is the full delegation round.

<details>
<summary>Model specification</summary>

```
Goal
  Add order cancellation to the order service in python/ch14.

Context
  Read service.py, models.py and repository.py first. Orders are frozen dataclasses;
  the service validates and raises OrderError subclasses; the repository stores orders.
  Tests are in python/tests/ch14 and run with `pytest tests/ch14` from python/.

Scope
  - Add a boolean field `cancelled` to Order, default False.
  - Add OrderService.cancel_order(customer_id, order_id) -> Order.
  - Raise OrderNotFound (new, subclass of OrderError) when the order does not exist
    OR belongs to another customer. Use the same error for both, so that a caller
    cannot discover other customers' order ids.
  - Raise OrderAlreadyCancelled (new, subclass of OrderError) on a second cancel.
  - Add tests for: success, unknown id, other customer's order, double cancel,
    and that a cancelled order still appears in list_orders.

Out of scope
  - Do not change create_order, list_orders, pricing.py or existing tests.
  - Do not add dependencies. Do not rename existing classes or functions.

Constraints
  - Python 3.12, standard library only. Order stays immutable: create a new Order
    with dataclasses.replace and save it.

Done when
  - `pytest tests/ch14` passes, including all tests that existed before.
  - The diff touches only models.py, service.py and the ch14 test folder.

Report
  - List the files changed, the new tests, and anything you were unsure about.
```

Points to notice: the authorisation rule is explicit (the most commonly forgotten requirement), "out of scope" prevents a refactor of working code, and "done when" can be checked by a command and by looking at the list of changed files.

</details>

## Summary

1. Ask which rounds allow AI. Prepare for both; most processes still have a round without it.
2. In AI rounds the score is for framing, reading, verifying and explaining. Generating code earns nothing by itself.
3. Strong loop: frame, read, plan, delegate one bounded step, read the diff, run and probe, explain.
4. The approach is yours; the assistant fills in steps. If you cannot explain a line, do not submit it.
5. Generated code fails in plausible ways: invented APIs, happy path only, injection, secrets, hidden errors, races, N+1, weak tests, wrong rounding, scope creep.
6. Passing tests prove little if the assistant also wrote the tests. Break the code and see whether a test notices.
7. Verify every claim in a generated description: "all tests pass", "O(n)", "secure".
8. A specification needs a goal, context, scope, out of scope, constraints, "done when" and a report.
9. Keep secrets and private data out of prompts; check that a dependency exists before installing it.
10. Have three true stories ready: how you use AI, a time it was wrong, and your rule for trusting it.

## Sources and further reading

- Interview Cake, [AI-assisted coding interviews: how to prepare](https://www.interviewcake.com/ai-assisted-coding-interview)
- bool.dev, [AI-assisted coding interviews: 6 formats and how to score them](https://bool.dev/blog/detail/ai-assisted-coding-interviews) (source of the 100-point rubric and the three failure styles)
- Formation, [AI-assisted coding interview: what gets scored now](https://formation.dev/blog/ai-assisted-coding-interviews)
- Spracklen et al., "We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs", USENIX Security 2025; summary of the figures at [ReversingLabs](https://www.reversinglabs.com/glossary/slopsquatting)
- [Human-Written vs. AI-Generated Code: A Large-Scale Study of Defects, Vulnerabilities, and Complexity](https://arxiv.org/abs/2508.21634)
- [Assessing the Quality and Security of AI-Generated Code: A Quantitative Analysis](https://arxiv.org/abs/2508.14727)
- [A Survey of Bugs in AI-Generated Code](https://arxiv.org/abs/2512.05239)
- METR, [Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)

Next: [15 · Behavioural questions and mock interviews](../15-behavioural-and-mock-interviews/README.md)
