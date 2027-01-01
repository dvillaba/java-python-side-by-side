# Cheatsheet · The interview process

## Rounds and what to reread before each

| Round | Reread |
|---|---|
| Recruiter screen | [15](../15-behavioural-and-mock-interviews/cheatsheet.md): your 90-second introduction, your questions |
| Online test / live coding | [12](../12-live-coding-patterns/cheatsheet.md): patterns, complexity table |
| Java deep dive | [01](../01-java-core-oop/cheatsheet.md), [02](../02-java-collections-generics/cheatsheet.md), [03](../03-java-streams-modern-java/cheatsheet.md), [04](../04-java-concurrency-jvm/cheatsheet.md), [05](../05-java-spring-boot-jpa-testing/cheatsheet.md) |
| Python deep dive | [06](../06-python-core-data-model/cheatsheet.md), [07](../07-python-decorators-generators-context-managers/cheatsheet.md), [08](../08-python-oop-dataclasses-typing/cheatsheet.md), [09](../09-python-concurrency-gil-asyncio/cheatsheet.md), [10](../10-python-fastapi-pytest-packaging/cheatsheet.md) |
| "Compare Java and Python" | [11](../11-java-vs-python/cheatsheet.md) |
| Design and data | [13](../13-sql-rest-system-design/cheatsheet.md) |
| AI-assisted round | [14](../14-working-with-ai/cheatsheet.md): the loop and the review checklist |
| Behavioural | [15](../15-behavioural-and-mock-interviews/cheatsheet.md): your stories |

## Questions to ask the recruiter before the process

- How many rounds, how long, and with whom?
- Which language will the coding round use? Can I choose?
- **Which rounds allow AI tools, and which tools?**
- Is the coding done in my own editor, a shared online editor, or on a whiteboard?
- Is there a take-home task? How much time is expected?

## In every technical answer

1. Answer first, in one sentence.
2. Explain why, in two more.
3. Give one example or one trap.
4. Stop. Let them ask the follow-up.

## In every coding problem

1. Repeat the problem; ask about input size, empty input, duplicates, invalid values.
2. Work through one example by hand.
3. State the simple solution and its complexity.
4. Improve, say the idea before you type.
5. Code in small steps, talking.
6. Test with your example and one edge case.
7. State time and space complexity.

## Commands

| Action | Command |
|---|---|
| Java tests of one chapter | `cd java && mvn test -Dtest='ch01.**'` |
| Python tests of one chapter | `cd python && pytest tests/ch06` |
| Python tests against the solutions | `cd python && SOLUTIONS=1 pytest tests/ch06` |
| Check the whole repository | `python3 scripts/verify.py` |

## The evening before

- Reread the cheatsheets for the rounds of tomorrow, nothing new.
- Say your introduction and two stories aloud once.
- Check camera, microphone, editor, and that the tests run.
- Sleep. It is worth more than one more chapter.
