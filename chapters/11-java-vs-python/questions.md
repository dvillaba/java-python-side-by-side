# Interview questions · Java and Python side by side

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

In a comparison question, never attack one of the languages. Describe the trade-off and say when each side wins.

In the 5-minute slot of this chapter, answer aloud the four that are asked most: 1 (main differences), 4 (threads and the GIL), 5 (`==`) and 9 (when to choose each). Keep the other six for your review before an interview.

### 1. What are the main differences between Java and Python?

Java is statically typed and compiled to bytecode that the JVM JIT-compiles, so the compiler finds many errors early and it is fast under sustained load. Python is dynamically typed and interpreted, so it is shorter to write and quick to change, and slower for CPU-heavy code. Java threads run in parallel on several cores; in CPython the GIL lets only one thread run Python code at a time.

**Follow-up:** "Java is compiled and Python is interpreted." Is that accurate? Only roughly. Both compile source code to bytecode and run it on a virtual machine. The difference is that the JVM then compiles hot code to machine code, while CPython interprets its bytecode.

### 2. Static or dynamic typing: what are the trade-offs?

With static typing the compiler checks every call before the program runs, which makes large codebases safer to refactor and gives better IDE support. Dynamic typing needs less code and is flexible, but a type error appears only when that line runs, so you depend more on tests. Type hints with a checker such as mypy give Python part of the static benefit.

**Follow-up:** Do type hints make Python statically typed? No. The interpreter does not enforce them; `def f(x: int)` accepts a string at runtime. They are checked by external tools and used by frameworks such as FastAPI and pydantic.

### 3. How does each language manage memory?

Both are garbage collected, with different mechanisms. The JVM uses a tracing, generational collector: it periodically finds the objects that are still reachable and frees the rest. CPython counts references and frees an object as soon as its count reaches zero, and a separate collector handles reference cycles.

**Follow-up:** Can you have a memory leak in either? Yes: objects that stay reachable are never collected, for example entries in a static map or a cache that only grows.

### 4. How do threads differ?

Java threads are operating-system threads that run in parallel on several cores, and since Java 21 there are also cheap virtual threads for blocking I/O. In CPython the GIL allows one thread at a time to execute Python code, so threads help only with I/O. For CPU work Python uses processes, and for many concurrent connections `asyncio`.

**Follow-up:** Is the GIL going away? There is an optional build of CPython without the GIL since 3.13. It is not the default, so the normal answer still applies.

### 5. What does `==` do in each language?

In Java, `==` on objects compares references, and `equals` compares values. In Python it is the other way round: `==` compares values through `__eq__`, and `is` compares identity. So the Java bug is `==` on strings or boxed numbers, and the Python bug is `is` where `==` was meant.

**Follow-up:** Why does `==` on two `Integer` objects sometimes work? Values from -128 to 127 are cached, so both variables point to the same object. CPython caches small integers too, which hides the same mistake with `is`.

### 6. How do integers behave differently?

A Java `int` has 32 bits and a `long` 64, and overflow wraps around silently: `Integer.MAX_VALUE + 1` is negative. A Python `int` has arbitrary precision and never overflows. Division differs too: Java's `/` on integers truncates towards zero and `%` takes the sign of the left operand; Python's `//` rounds down and `%` takes the sign of the right operand.

**Follow-up:** What is `-7 / 2` and `-7 % 2`? In Java, -3 and -1. In Python, `-7 // 2` is -4 and `-7 % 2` is 1.

**Follow-up:** How do you get Python's behaviour in Java? `Math.floorDiv` and `Math.floorMod`.

### 7. Python has no interfaces. How do you express a contract?

Python uses duck typing: any object with the right methods works, and nothing needs to be declared. To make the contract explicit there are two tools. An abstract base class (`ABC`) is the closest to a Java interface: subclasses inherit from it and cannot be instantiated until they implement the abstract methods. A `Protocol` is structural: a class matches it by having the methods, without inheriting, and a type checker verifies it.

**Follow-up:** Which is closer to a Java interface? `ABC`, because the relationship is declared. `Protocol` is closer to how Go interfaces work.

### 8. Java has checked exceptions and Python does not. What do you think of that?

Checked exceptions make the failure part of the method signature, so the caller cannot forget it. The cost is noise: signatures fill with `throws`, they do not work well with lambdas, and people end up swallowing them. Python, like most modern Java code and Spring, uses unchecked exceptions and relies on documentation and tests. In both languages the rule is the same: catch only what you can handle, and keep the cause when you wrap.

### 9. When would you choose Java, and when Python?

I choose by the problem and the team. Java for a large backend that many people maintain for years and that runs under high load: static types, real parallelism and the Spring ecosystem. Python for data and machine learning, automation, prototypes and small services, where development speed matters more than execution speed. Many systems use both, and the existing code and skills often decide.

**Follow-up:** Is Python too slow for a backend? Usually not. Most web services wait on a database or another service, and that time is the same in any language. For CPU-heavy parts, Python calls libraries written in C, or that part is written in another language.

### 10. How do you keep two languages fresh?

I have a routine: a one-page list of equivalents and traps that I read before I switch, and small problems that I solve in both languages. I let the tools catch what I carry over, the compiler in Java and a type checker and linter in Python, and I try to write each language in its own style.

**Follow-up:** What mistake do you make when you switch? Have a real one ready. For example: "After weeks of Python I compared two strings with `==` in Java; the IDE warning caught it", or "after Java I wrote `/` for an index in Python and got a float".
