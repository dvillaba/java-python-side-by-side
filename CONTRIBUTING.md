# Contributing and authoring guide

This file describes how every chapter is built, so that new chapters and fixes stay consistent. Chapter [01](chapters/01-java-core-oop) is the reference example: when in doubt, copy its shape.

## Goal of the course

Help a developer who already programs to learn or refresh Java and Python in about 20 hours. The depth of each topic is set by what a good technical interviewer would ask about it: every page should leave the reader able to answer the common question and the follow-up. That keeps the course focused on what matters in practice; depth beyond it stays out.

A second thread runs through every chapter: developers now work with AI assistants every day, and need to tell when the output is wrong. So each chapter trains reviewing plausible but defective code.

## Files in a chapter

```
chapters/NN-short-name/
  README.md      theory, practice instructions, 10-point summary
  cheatsheet.md  one page for quick review later
  questions.md   10-15 most asked questions with model answers and follow-ups
  ai-review.md   2-3 "AI-written" snippets with planted defects, answers in <details>
```

Three chapters differ on purpose: 00 (orientation) has only `README.md` and `cheatsheet.md`; 14 (working with AI) uses `ai-review.md` for its pull-request review lab and adds two more labs in its README; 15 (behavioural) has `mock-interviews.md` instead of `ai-review.md`. Chapter 12 adds `templates.md`, the reference with every pattern in both languages.

### README.md

In this order:

1. `# NN · Title`
2. `**Time: X h** · theory .. min · questions .. min · AI review .. min · practice .. min` (must add up to the chapter's budget)
3. One short paragraph: why interviewers ask about this.
4. `## What you should be able to do after this chapter` (4-7 bullets)
5. Numbered theory sections (`## 1. ...`). Short paragraphs, small code examples, tables where a comparison helps. Lead with the answer an interviewer wants, then the explanation. Call out classic traps explicitly.
6. `## Spot the AI mistake` (two lines pointing to ai-review.md)
7. `## Practice (.. min)`: what to implement, where the files are, the exact command to run the tests, where the solutions are.
8. `## Summary` (exactly 10 numbered one-line points)
9. `Next: [link to the next chapter]`

Length guide: about 150-200 lines of Markdown per hour of chapter time.

### cheatsheet.md

Tables, short lists and minimal code. No prose explanations. It must be usable alone.

### questions.md

`### N. Question` followed by a 2-4 sentence model answer written as the candidate would say it, then optional `**Follow-up:**` lines with short answers. Choose questions that are really asked, not trivia.

### ai-review.md

Each snippet has a realistic prompt as its heading (`## Snippet 1 · "..."`), code that compiles or runs and looks reasonable, and a `<details><summary>Answer</summary>` block listing each defect, its consequence, and the fix. Use defects that AI assistants really produce: missing edge cases, invented APIs or packages, security holes (injection, hardcoded secrets), swallowed errors, thread-unsafe code, N+1 queries, tests that only cover the happy path, outdated idioms. End with `## The habit to build`: 3-5 review questions the reader can reuse.

## Practice code

Practice takes 20-30 minutes per chapter (more in the live-coding chapter). Two to four small exercises, each with a clear docstring/Javadoc that fully specifies the behaviour. Tests are the specification; starters must compile/import and fail.

### Java (`java/`, one Maven project, Java 21, JUnit Jupiter + AssertJ)

```
java/src/main/java/chNN/            starter code, methods throw UnsupportedOperationException("TODO")
java/src/test/java/chNN/*Test.java  tests
solutions/java/src/main/java/chNN/  the COMPLETE package with solutions (all files, not only changed ones)
```

Run a chapter: `cd java && mvn test -Dtest='chNN.**'`.

### Python (`python/`, Python 3.12+ syntax, pytest)

```
python/chNN/__init__.py, *.py       starter code, functions raise NotImplementedError("TODO")
python/tests/chNN/test_*.py         tests (no __init__.py in test folders)
solutions/python/chNN/              the COMPLETE package with solutions
```

Run a chapter: `cd python && pytest tests/chNN`. Run against the solutions: `SOLUTIONS=1 pytest tests/chNN`.

Set up once: `cd python && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.

### Rules for exercises

- Every test class (Java) and every test file (Python) must fail against the starter and pass against the solution. `python3 scripts/verify.py` checks both.
- Solutions carry short comments on the points an interviewer would probe.
- No new dependencies without a strong reason. Python code must run on 3.12 and later. Java code must compile with `--release 21`; newer features (Java 22-25) are explained in theory only.
- Tests must be deterministic and fast: no sleeps longer than a few hundred milliseconds, no network.

## Writing style

- Plain, direct English. Short sentences. Many readers are not native speakers.
- Address the reader as "you". No filler, no hype, no emoji.
- State version facts precisely ("since Java 16", "since Python 3.10") and only when sure; check the official documentation.
- Relative links between files, so they work on GitHub and in VS Code preview.

## Checking your change

```bash
python3 scripts/verify.py            # everything
python3 scripts/verify.py java ch01  # one Java chapter
python3 scripts/verify.py python ch06
```
