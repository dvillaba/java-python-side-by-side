# 00 · How interviews work now, and how to use this course

**Time: 0.5 h** · reading 15 min · setup and first test run 15 min

You have about 20 hours. That is not enough to become an expert in two languages, and it does not need to be. It is enough to cover what interviewers really ask, to practise saying the answers aloud, and to train the skill that has become the centre of technical interviews: judging code you did not write, including code written by an AI assistant.

## What you should be able to do after this chapter

- Describe the rounds of a typical process and what each one tests.
- Know which chapter prepares which round.
- Ask the right question about AI tools before an interview.
- Run the Java and Python tests of this repository on your machine.
- Follow a study method that fits in 20 hours.

## 1. The rounds of a typical process

Processes for mid-level backend roles usually have four to six steps. Names vary; the content is stable.

| Round | Length | What it tests | Chapters |
|---|---|---|---|
| Recruiter screen | 20-30 min | Fit with the role, your story, salary range, logistics | 15 |
| Technical screen or online test | 45-60 min | One or two coding problems, sometimes quiz questions | 12, plus 1-10 |
| Live coding | 45-60 min | Problem solving aloud, clean code, testing your own solution | 12 |
| Language and framework deep dive | 45-60 min | "How does a HashMap work?", "What is the GIL?", Spring, FastAPI | 1-11 |
| Design and data | 45-60 min | API and data model for a small system, SQL, trade-offs | 13 |
| AI-assisted round (in a growing number of companies) | 45-60 min | Fix or review code with an assistant; your judgement | 14, and the drill in every chapter |
| Behavioural | 30-45 min | Past situations, collaboration, how you handle problems | 15 |

For a role that asks for both Java and Python, expect the deep dive to go far in your stronger language and to check the other at working level, plus comparison questions ("how would this differ in Python?"). Chapter 11 is for those.

## 2. What interviewers listen for

Across all rounds, the same four things:

1. **Correct fundamentals.** Short, precise answers. "A HashMap uses the hash code to choose a bucket and equals to find the key in it" is better than three minutes of approximate talk.
2. **Reasoning aloud.** In coding rounds silence is scored as zero information. Say what you are considering and why you reject it.
3. **Verification.** Do you test your own code? Do you name the edge cases? Do you state the complexity?
4. **Honesty about limits.** "I have not used that in production; here is what I know about it" is a good answer. Invented experience is exposed by the second follow-up question.

## 3. AI in interviews: ask first

Companies are in three different places, sometimes inside the same process:

- **AI forbidden**: classic rounds. Using a tool is treated as cheating.
- **AI allowed**: "work as you normally work". You are expected to use tools sensibly and explain what you do.
- **AI is the subject**: the round is designed around an assistant. Typical tasks: repair a small repository you did not write, review a generated pull request with planted defects, or write the task for a coding agent and review its output.

So before every process, ask the recruiter in writing: **"Which rounds allow AI tools, and which tools?"**

In the rounds with AI, generating code earns nothing. The score is for understanding the problem before prompting, reading what the assistant produced, running and testing it, noticing when it is wrong, and being able to explain every line. That is why every chapter of this course ends with a "Spot the AI mistake" drill, and why chapter 14 has three labs in the real formats.

## 4. How each chapter works

Every chapter has the same parts, and the time budget is printed at the top.

| File | What you do with it |
|---|---|
| `README.md` | Read the theory once, actively: stop at each code example and predict the result |
| `questions.md` | Cover the answer, say yours **aloud**, compare. Mark the ones you missed |
| `ai-review.md` | Find the defects in the generated snippets with a timer, then open the answers |
| Practice code | Make the failing tests pass. Time limit as printed. Then read the solution |
| `cheatsheet.md` | Reread the evening before an interview |

Three rules make the difference between reading a course and being ready:

1. **Speak.** Interviews are oral. An answer you have only read will not come out well the first time you say it.
2. **Practise first without an assistant.** Solve the exercise yourself, then ask an assistant to review your solution, and review its review. You train both skills, in the right order.
3. **Repeat the misses.** Start each session with five minutes on the questions you marked in the previous one.

## 5. A schedule

Ten sessions of two hours. Adjust the order if an interview date forces you to: chapters 12 and 14 give the most per hour.

| Session | Chapters |
|---|---|
| 1 | 00 (0.5 h), 01 Java core and OOP (1.5 h) |
| 2 | 02 Collections and generics (1.5 h), start 03 (0.5 h) |
| 3 | Finish 03 Streams and modern Java (0.5 h), 04 Concurrency and the JVM (1.5 h) |
| 4 | 05 Spring Boot, JPA and testing (1.5 h), then a first try at two problems of chapter 12 in Java (0.5 h) |
| 5 | 06 Python core (1.5 h), start 07 (0.5 h) |
| 6 | Finish 07 Decorators, generators, context managers (1 h), 08 OOP, dataclasses, typing (1 h) |
| 7 | 09 Concurrency (1 h), 10 FastAPI, pytest, packaging (1 h) |
| 8 | 11 Java and Python side by side (0.5 h), 12 Live-coding patterns: theory and problems (1.5 h) |
| 9 | 12: the remaining problems (0.5 h), 13 SQL, REST, system design (1.5 h) |
| 10 | 14 Working with AI (1.5 h), 15 Behavioural (0.5 h) |

If you have only one weekend before an interview: chapters 01, 02, 06, 07, the problems of 12 in the language of the interview, and 14.

## 6. Setup (15 min)

You need:

- **JDK 21 or newer** (`java -version`) and **Maven 3.9+** (`mvn -v`)
- **Python 3.12 or newer** (`python3 --version`)
- **VS Code** with the recommended extensions. When you open this folder, VS Code offers to install them: *Extension Pack for Java*, *Python*, *Pylance*.

Then, from the repository root:

```bash
# Python: create the virtual environment once
cd python
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd ..

# Check everything: reference solutions pass, starters fail (takes a few minutes the first time,
# because Maven downloads the dependencies)
python3 scripts/verify.py
```

The last line of the output must be `OK`.

Now run the tests of chapter 01 the way you will during the course:

```bash
cd java
mvn test -Dtest='ch01.**'
```

They fail. That is correct: the starter code has `TODO`s, and your work in each chapter is to make the tests pass. In VS Code you can also use the **Testing** panel (the flask icon) to run one test or one class, for both Java and Python.

For Python chapters:

```bash
cd python
pytest tests/ch06                # your code
SOLUTIONS=1 pytest tests/ch06    # the reference solutions
```

## Summary

1. A process has four to six rounds: screen, coding, language deep dive, design and data, often an AI-assisted round, behavioural.
2. Every round scores fundamentals, reasoning aloud, verification and honesty.
3. Ask which rounds allow AI tools. Prepare for rounds with and without them.
4. In AI rounds you are scored on judgement: framing, reading, testing, explaining.
5. Each chapter: theory, questions aloud, AI review with a timer, practice with tests, cheatsheet.
6. Speak your answers. Reading is not rehearsing.
7. Solve first without an assistant, then use one to review, and review its review.
8. Start every session with the questions you missed in the last one.
9. Tests fail on the starter code by design; solutions are in `solutions/`.
10. `python3 scripts/verify.py` must print `OK` before you start.

Next: [01 · Java core and OOP](../01-java-core-oop/README.md)
