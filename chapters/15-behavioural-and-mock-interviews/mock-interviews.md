# Mock interviews

Two rehearsals of 45 minutes each. They are the final check after the course and are not part of its 20 hours. Do them in the week before a real interview, on different days.

## How to run one

- **Best:** a friend or colleague reads the interviewer lines and uses the scoring sheet. They do not need to know Java or Python; the chapters have the answers.
- **Alone:** record yourself (audio is enough). Read each question, answer aloud, keep to the times. Listen afterwards with the scoring sheet. It is uncomfortable and it works.
- Use a timer and respect it. Stopping on time is part of the skill.
- Mock A is without any AI tool. Mock B has a part where an assistant is allowed.
- Afterwards, write down the three weakest answers and reread those chapter sections.

## Mock A · Java focus, classic format (no AI)

| Minutes | Part |
|---|---|
| 0-3 | Introduction |
| 3-18 | Java and Spring questions |
| 18-38 | Live coding in Java |
| 38-43 | Behavioural |
| 43-45 | Your questions |

### Introduction (3 min)

> "Tell me about yourself and your experience with Java."

### Java and Spring questions (15 min)

Ask in order; about two minutes each. Follow-ups in brackets.

1. What is the contract between `equals` and `hashCode`? (What breaks if you override only one?) → chapter 01
2. How does a `HashMap` work internally? (What happens when many keys land in the same bucket? What is the load factor?) → chapter 02
3. `ArrayList` or `LinkedList`: which one do you use and why? → chapter 02
4. What is the difference between `map` and `flatMap` in streams? (Are streams lazy?) → chapter 03
5. What does `volatile` do, and is `count++` on a volatile field thread-safe? → chapter 04
6. What are virtual threads and when do they help? → chapter 04
7. How does `@Transactional` work, and when does it silently not work? → chapter 05
8. What is the N+1 problem and how do you fix it in JPA? → chapter 05

### Live coding (20 min)

> "Given a list of time intervals, each with a start and an end, merge all the intervals that overlap and return the result sorted by start. For example `[1,3] [2,6] [8,10] [15,18]` gives `[1,6] [8,10] [15,18]`."

This is one of the problems of chapter 12; solve it again in Java without looking. The interviewer checks that the candidate:

- asks at least one question before coding (empty list? do `[1,2]` and `[2,3]` overlap? is the input sorted?),
- says the approach before typing (sort by start, then one pass),
- tests with the example and one edge case,
- states the complexity (O(n log n) time because of the sort).

If there is time left: "How would you change it if the intervals arrive one by one, as a stream?"

### Behavioural (5 min)

> "Tell me about a bug that was hard to find."

### Your questions (2 min)

The candidate asks two questions.

## Mock B · Python focus, with an AI-assisted part

| Minutes | Part |
|---|---|
| 0-2 | Introduction |
| 2-14 | Python questions |
| 14-36 | AI-assisted task |
| 36-41 | Design and data |
| 41-45 | Behavioural and your questions |

### Introduction (2 min)

> "Give me a short introduction, and tell me how you have used Python."

### Python questions (12 min)

1. What is the difference between `is` and `==`? → chapter 06
2. What is wrong with `def add(item, items=[])`? → chapter 06
3. Explain what a decorator is. (Why `functools.wraps`? How do you write one that takes arguments?) → chapter 07
4. What is a generator and when would you use one instead of a list? → chapter 07
5. What is the GIL? (So are threads useless in Python? What changed with the free-threaded build?) → chapter 09
6. When would you use `asyncio`, threads, or processes? (What happens if you call a blocking function inside `async def`?) → chapter 09
7. How would you compare this with Java: what is the Python equivalent of an interface? → chapters 08 and 11

### AI-assisted task (22 min)

> "In this part you may use an AI assistant, as you would at work. Please share your screen and think aloud. I am more interested in how you work than in how much you finish."

Task: open chapter 14, lab 2, as if you saw it for the first time. To make it new, reset your earlier work first (`git stash` or `git checkout -- python/ch14`).

> "This is a small order service. There are three open tickets in the README. Start with ticket 1; continue with the others if there is time."

At minute 30, the interviewer adds the twist from the lab: "This service now runs as four instances. Does your fix still work?"

The interviewer checks the items in the "AI-assisted part" of the scoring sheet.

### Design and data (5 min)

> "The orders now live in a SQL database. Which tables and indexes would you create so that 'list the orders of a customer, newest first, page by page' is fast? How would you paginate?" → chapter 13

### Behavioural and your questions (4 min)

> "Tell me about a time an AI tool, or a colleague, gave you a result that was wrong. How did you notice?"

Then the candidate asks one or two questions.

## Scoring sheet

Mark each line 0 (missing), 1 (partly), 2 (clearly). Use it for both mocks.

### Communication

| Item | 0-2 |
|---|---|
| Introduction had a structure and stayed within the time | |
| Answers started with the answer, not with background | |
| Stopped after answering; no rambling | |
| Said "I do not know" when true, and then what they do know | |

### Technical questions

| Item | 0-2 |
|---|---|
| Fundamentals correct (count the wrong or vague answers) | |
| Could answer the follow-up questions | |
| Gave an example or named a trap without being asked | |

### Coding

| Item | 0-2 |
|---|---|
| Asked clarifying questions before coding | |
| Explained the approach before typing | |
| Code was correct and readable | |
| Tested with an example and an edge case | |
| Stated the complexity correctly | |

### AI-assisted part (Mock B)

| Item | 0-2 |
|---|---|
| Read the code before prompting | |
| Stated a plan of their own | |
| Gave the assistant bounded steps with context | |
| Read the generated change before accepting it | |
| Ran the tests after each change | |
| Tried a case the assistant did not mention | |
| Caught a wrong suggestion (for ticket 3: `round()`) | |
| Could explain every line of the final change | |
| Answered the four-instances question (shared store, unique constraint, race) | |

### Behavioural

| Item | 0-2 |
|---|---|
| Told a specific story, not a general opinion | |
| Their own actions were clear ("I", not "we") | |
| There was a result and something learned | |
| Asked real questions at the end | |

**Reading the result:** any line with 0 is a topic to repeat. Three or more zeros in one block: redo the matching chapter's questions aloud before the real interview.
