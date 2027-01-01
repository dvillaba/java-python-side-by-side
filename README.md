# Java and Python, side by side

A hands-on course of about 20 hours for developers who want to learn one of these languages from the other, or refresh both.

Java and Python are usually taught separately, which is a pity, because a lot of what makes each one click is seeing how the other solves the same problem. Python's `dict` is easier to understand when it sits next to `HashMap`. The GIL makes more sense once you have compared it with Java threads. A `Protocol` is less mysterious if you already think in interfaces. So this course goes through Java, then Python, and then puts the two next to each other.

Everything is in this repository and it's free. You need a JDK, Python and an editor.

## How it teaches

I used technical interviews to decide how deep to go. For every topic I asked what a good interviewer would want to know about it, and wrote the chapter so that you can answer that question and the one that comes after it. That isn't because I expect everyone here to be job hunting. Those questions simply turn out to be a good map of what matters in practice: how a `HashMap` really works, why a mutable default argument bites, what `@Transactional` does and when it quietly does nothing. If you do have interviews coming, chapters 12 to 15 deal with them directly.

You write code in every chapter. There are about 50 small exercises, each one specified by tests (more than 400 in total, JUnit and pytest). The tests fail when you start and pass when you're done, and there's a reference solution to compare with afterwards.

You also practise reading code that is wrong. More and more code is written by AI assistants, and a growing part of the job is judging it. Each chapter ends with a couple of snippets that compile, look reasonable and have real defects in them, for you to find before you open the answers. Chapter 14 goes further: you review a generated pull request, fix bugs in a small codebase you didn't write, and write the task description for a coding agent.

## Who it's for

It should suit you if you already program and one of these sounds familiar:

- you work in Java and want to be comfortable in Python, or the other way round
- you used one of them years ago and it has gone rusty
- you use both, but you've never sat down and filled the gaps

It is not a first programming course. I assume you know what a loop, a class and a unit test are. It also won't make you an expert in 20 hours; nothing will. What you should end up with is a solid understanding of the parts of both languages that come up all the time, and enough practice to trust it.

## The chapters

| # | Chapter | Hours |
|---|---|---|
| 00 | [How interviews work now, and how to use this course](chapters/00-how-interviews-work/README.md) | 0.5 |
| | **Java** | |
| 01 | [Java core and OOP](chapters/01-java-core-oop/README.md) | 1.5 |
| 02 | [Collections and generics](chapters/02-java-collections-generics/README.md) | 1.5 |
| 03 | [Streams, lambdas and modern Java (17-25)](chapters/03-java-streams-modern-java/README.md) | 1 |
| 04 | [Concurrency and the JVM](chapters/04-java-concurrency-jvm/README.md) | 1.5 |
| 05 | [Spring Boot, JPA and testing](chapters/05-java-spring-boot-jpa-testing/README.md) | 1.5 |
| | **Python** | |
| 06 | [Python core and the data model](chapters/06-python-core-data-model/README.md) | 1.5 |
| 07 | [Decorators, generators and context managers](chapters/07-python-decorators-generators-context-managers/README.md) | 1.5 |
| 08 | [OOP, dataclasses and typing](chapters/08-python-oop-dataclasses-typing/README.md) | 1 |
| 09 | [Concurrency: the GIL, threads and asyncio](chapters/09-python-concurrency-gil-asyncio/README.md) | 1 |
| 10 | [FastAPI, pytest and packaging](chapters/10-python-fastapi-pytest-packaging/README.md) | 1 |
| | **Both languages** | |
| 11 | [Java and Python side by side](chapters/11-java-vs-python/README.md) | 0.5 |
| 12 | [Live-coding patterns and Big-O](chapters/12-live-coding-patterns/README.md) | 2.5 |
| 13 | [SQL, REST and light system design](chapters/13-sql-rest-system-design/README.md) | 1.5 |
| 14 | [Working with AI: review, debug, delegate](chapters/14-working-with-ai/README.md) | 1.5 |
| 15 | [Behavioural questions and mock interviews](chapters/15-behavioural-and-mock-interviews/README.md) | 0.5 |
| | **Total** | **20** |

The hours assume you read the theory, answer the questions out loud and do the exercises with a timer. A few chapters are dense (04, 06 and 13 in particular), so don't be surprised if they run over.

If you only care about one language, do its five chapters plus 11 and 12. If you're here for the AI part, chapter 14 stands on its own.

## Inside a chapter

Every chapter folder has the same files, and the time budget is printed at the top.

- `README.md` is the theory, followed by the practice instructions and a ten-line summary.
- `questions.md` has the questions people most often get asked about the topic, with a short model answer and the usual follow-ups. Cover the answer and say yours aloud before you read it. It feels silly and it works.
- `ai-review.md` is the "spot the mistake" exercise. The answers are folded so you don't see them by accident.
- `cheatsheet.md` is one page for quick review later.

The exercise code lives in `java/` and `python/`, and the solutions in `solutions/`.

[Chapter 00](chapters/00-how-interviews-work/README.md) has a plan for ten two-hour sessions, and a shorter route if you're in a hurry.

## Getting started

You need JDK 21 or newer, Maven 3.9+, and Python 3.12 or newer. I use VS Code, and the repository recommends the Java and Python extensions when you open it, but any editor is fine.

```bash
git clone https://github.com/dvillaba/java-python-side-by-side.git
cd java-python-side-by-side

# Python environment, once
cd python
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd ..

# Optional sanity check: every solution passes, every starter fails
python3 scripts/verify.py
```

The check takes a few minutes the first time because Maven downloads its dependencies. The last line should say `OK`.

To run the exercises of one chapter:

```bash
cd java && mvn test -Dtest='ch01.**'          # Java
cd python && pytest tests/ch06                # Python, your code
cd python && SOLUTIONS=1 pytest tests/ch06    # Python, the reference solutions
```

The tests fail until you replace the `TODO`s. That's the exercise. In VS Code you can also run a single test from the Testing panel.

## Where things are

```
chapters/    one folder per chapter: theory, questions, review exercise, cheatsheet
java/        a single Maven project; package chNN is the starter code for chapter NN
python/      a single pytest project; package chNN is the starter code for chapter NN
solutions/   reference solutions, laid out the same way as java/ and python/
scripts/     verify.py, which checks that solutions pass and starters fail
```

## A word on using an AI assistant while you study

Use one, but second. Do the exercise yourself with the timer running, then ask an assistant to review what you wrote, and then check its review: is each remark actually right, and did it miss anything the tests or the reference solution show? You get the practice of writing the code and the practice of judging a review, in that order. If you start with the assistant you get neither.

## Versions

The Java code compiles with Java 21, and features from 22 to 25 are explained in the text. The Python code runs on 3.12 and later. The Spring chapter uses Spring Boot 4. Where something depends on the version, the chapter says which one. Both languages move quickly, so if something behaves differently on your machine, the official documentation wins.

## Mistakes and suggestions

There will be mistakes. If you find one, or something is explained badly, open an issue or send a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) explains how the chapters are put together and how to check a change before you send it.

## License

[MIT](LICENSE). Use it, adapt it, teach with it.
