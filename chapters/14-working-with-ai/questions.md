# Interview questions · Working with AI

These are asked in technical rounds and, more and more, in behavioural rounds. The model answers show the shape of a good answer. Replace the examples with your own, and only say what is true for you: follow-up questions go into detail quickly.

### 1. How do you use AI tools in your daily work?

Name concrete tasks and your control over them. "Mostly for three things: a first draft of tests and boilerplate, understanding code I did not write, and a second opinion on my own diff before review. I give it small, bounded tasks with the relevant files as context, I read everything it produces, and I run the tests myself. I do not use it to decide the design."

**Follow-up:** Which tools? Answer honestly, and add that the habits matter more than the tool, since tools change every few months.

### 2. Tell me about a time an AI tool gave you wrong code. How did you notice?

Use a real case in the form situation → what it produced → how you noticed → what you did. "I asked for a fix for a rounding bug in a price calculation. It replaced truncation with `round()`. I tested the boundary, 30.5, and got 30, because Python rounds halves to the even number. I rewrote it with integer arithmetic and added the boundary case to the tests." The lesson to state: you test the edges the assistant did not mention.

### 3. How do you verify code that an assistant wrote?

"In layers. I read the diff line by line and compare it with what I asked for. I run the existing tests. Then I probe the edges: empty input, duplicates, invalid values, two calls at the same time. For anything that touches input, data access or money I follow the value through the code. And I check that new dependencies and API calls really exist in our versions."

**Follow-up:** The assistant also wrote the tests and they pass. Enough? No. Tests written from the implementation tend to confirm it. I break the code on purpose and check that a test fails, and I add cases from the requirements.

### 4. What are the typical mistakes in generated code?

Give a short list with one example each: invented packages or methods; only the happy path; security problems such as concatenated SQL, hardcoded secrets or a missing authorisation check; swallowed exceptions; race conditions; N+1 queries; tests that assert almost nothing; and changes outside the requested scope.

### 5. What is slopsquatting?

Assistants sometimes recommend packages that do not exist. Because the same invented names recur, an attacker can register them in the public registry with malicious code, and the next developer who follows the suggestion installs it. Defence: check that a package exists, who publishes it and how long it has existed before installing; use lock files and an approved list.

### 6. What would you never put into a prompt?

Secrets and credentials, personal or customer data, and proprietary code in tools the company has not approved. I follow the company policy on which tools may see which code.

### 7. How do you give an assistant a task so that the result is usable?

"Like a ticket for a colleague: the goal in one sentence, the files to read, what is in scope, what must not change, the constraints, and how we will know it is done. The two parts that matter most are 'out of scope', which prevents surprise refactors, and 'done when', which makes the result checkable."

### 8. When do you decide not to use AI for a task?

When I cannot verify the result, when the change is a one-line edit I already know, when the data may not leave the company, and when I am learning something I need to understand myself. Also when it has failed twice on the same problem: then reading the code is faster than prompting again.

### 9. Does AI make you faster?

A balanced, honest answer: "For boilerplate, tests and unfamiliar APIs, clearly yes. For changes deep in a codebase I know well, less than it feels; there is a controlled study from 2025 where experienced developers were slower with AI while believing they were faster. So I measure by finished, reviewed work, not by how fast code appears."

### 10. You are reviewing a colleague's pull request that was clearly generated. What do you do differently?

Nothing in the standard I apply: the author is responsible for the code, whoever typed it. In practice I look harder at the typical weak points: authorisation, input handling, error handling, tests that prove nothing, unrelated changes. If the description makes claims, I verify them.

### 11. How do you stay good at programming if the assistant writes much of the code?

"I keep doing the parts that build judgement: I design before I prompt, I read all generated code, I debug by reasoning before asking, and I regularly solve problems without assistance. Reviewing well requires knowing how to write it."

### 12. In this round you can use an assistant. How will you approach the task?

Say your loop before you start: "I will first make sure I understand the task and read the relevant code. Then I will tell you my plan. I will use the assistant for bounded steps, read what it gives me, run the tests and try edge cases. I will tell you what I verified and what I did not. Interrupt me whenever you like."
