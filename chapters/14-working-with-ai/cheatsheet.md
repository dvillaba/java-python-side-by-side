# Cheatsheet · Working with AI

## Before the interview

Ask in writing: "Which rounds allow AI tools, and which tools?"

| Round | Behaviour |
|---|---|
| AI forbidden | Do not use it |
| AI allowed | Use it, narrate every decision |
| AI is the subject | Show judgement: framing, reading, verifying |

## The loop (say each step aloud)

1. **Frame**: restate the task, ask about edge cases, define "done"
2. **Read**: open the code yourself; confirm any summary by reading
3. **Plan**: your approach in 2-3 sentences, before generating
4. **Delegate**: one bounded step, with context
5. **Read the diff**: every line; look for what you did not ask for
6. **Run and probe**: tests, then the edge case nobody mentioned
7. **Explain**: what it does, what you verified, what you did not

Weak loop: prompt → accept → next prompt.

## Review checklist for generated code

| Check | Question |
|---|---|
| Authorisation | Who may call this, and is it checked for this resource? |
| Input | Where does each external value end up: SQL, shell, path, HTML? |
| Secrets | Any key, password or token in the code or the tests? |
| Dependencies | Does every new package exist in the official registry? Is it needed? |
| APIs | Does every method and parameter exist in the version this project uses? |
| Edge cases | Empty, null/None, duplicate, negative, zero, very large, Unicode |
| Errors | Empty `catch`, `except: pass`, `return null`, 200 on failure? |
| Concurrency | Two calls at once: check-then-act, shared mutable state, blocking in `async` |
| Data access | Queries per item (N+1)? Unbounded result? Transaction where needed? |
| Arithmetic | Money in floating point? Overflow? Rounding mode? Off-by-one? |
| Tests | Would a test fail if the code were wrong? Anything besides the happy path? |
| Scope | Changes nobody asked for? |
| Claims | "All tests pass", "O(n)", "secure": verified by you? |

Severity order in a review: security → correctness → data loss → performance → style.

## Typical defects by language

| | Java | Python |
|---|---|---|
| Equality | `==` on `String`/`Integer`; `equals` without `hashCode` | `is` for values; mutable default argument |
| Errors | `catch (Exception e) {}`; `printStackTrace` | bare `except:`; `except Exception: pass` |
| Resources | Stream or connection not in try-with-resources | File or lock without `with` |
| Concurrency | `HashMap` shared between threads; check-then-act on `ConcurrentHashMap` | `time.sleep` or `requests` inside `async def`; shared counter without `Lock` |
| Data | N+1 with lazy relations; `@Transactional` on a private or self-called method | N+1 in ORM loops; no `commit`/rollback handling |
| Injection | SQL by concatenation; `Runtime.exec` with input | f-string SQL; `subprocess(..., shell=True)`; `pickle.loads`, `yaml.load`, `eval` |
| Outdated | `javax.*`, `new Date()`, field injection, raw types | `datetime.utcnow()`, `typing.List`, `%` formatting, `os.path` everywhere |
| Numbers | `int` overflow; `double` for money; `(lo + hi) / 2` | `round()` is half-to-even; `float` for money; `/` vs `//` |

## Task specification for an agent

```
Goal         One sentence: the behaviour that must exist afterwards
Context      Files to read first, conventions, how it is used
Scope        What to change
Out of scope What must not change
Constraints  Versions, libraries, performance, security
Done when    Verifiable checks (tests, commands, files touched)
Report       What changed, what was not done, open doubts
```

## Sentences that score points

- "Before I prompt, let me read how this is called."
- "My plan is X; I will ask the assistant only for step 1."
- "It suggests `round()`. I do not trust that for money: halves go to the even number. Let me test 30.5."
- "The tests pass, but the assistant wrote them. I will break the code and see whether one fails."
- "I have not verified concurrent calls; in production I would rely on a unique constraint."
- "I would not paste that credential into a prompt."

## Numbers worth remembering

- About 20% of packages recommended by 16 models in one study did not exist (about 5% for commercial models). Name: slopsquatting.
- Experienced developers in an early-2025 METR study were 19% slower with AI on their own repositories, and believed they were faster (a snapshot; tools have changed).
- Test pass rate does not predict security or maintainability of generated code.
