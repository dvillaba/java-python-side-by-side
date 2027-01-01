# Interview questions · Java core and OOP

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is the difference between `==` and `equals`?

`==` compares primitive values or, for objects, whether two references point to the same object. `equals` compares logical equality as the class defines it; the default in `Object` is the same as `==`, so classes such as `String` and `Integer` override it.

**Follow-up:** Why is `Integer a = 127, b = 127; a == b` true but false with 128? The `Integer` cache holds -128 to 127, so small boxed values are the same object.

### 2. Explain the `equals` and `hashCode` contract.

Objects that are equal must return the same hash code. Hash-based collections first use `hashCode` to find the bucket and then `equals` to find the entry, so if two equal objects have different hash codes, `HashMap.get` and `HashSet.contains` fail to find them.

**Follow-up:** Can two unequal objects have the same hash code? Yes, that is a collision; it is legal but slows lookups.

### 3. Why is `String` immutable?

Security and safety (strings are used for class names, file paths, map keys), thread safety without locks, the string pool (sharing is only safe if nobody can change the value), and the hash code can be cached.

**Follow-up:** How many objects does `new String("abc")` create? Up to two: the literal in the pool (if not already there) and the new object on the heap.

### 4. `String` vs `StringBuilder` vs `StringBuffer`?

`String` is immutable. `StringBuilder` is a mutable buffer, not synchronized, and the normal choice for building text. `StringBuffer` is the same but synchronized, so it is slower and rarely needed.

### 5. Is Java pass-by-value or pass-by-reference?

Always pass-by-value. For objects the value copied is the reference, so a method can mutate the object but cannot change which object the caller's variable refers to.

### 6. Abstract class or interface: when do you use each?

An interface describes a capability and a class can implement many. An abstract class can hold state and constructors and a class can extend only one. I start with an interface and use an abstract class when implementations need to share fields or code.

**Follow-up:** What are default methods for? They let an interface add a method with a body without breaking existing implementations (added in Java 8 for `Collection.stream()` and similar).

**Follow-up:** Two interfaces have the same default method. What happens? The class does not compile until it overrides the method; it can call one with `InterfaceName.super.method()`.

### 7. Overloading vs overriding?

Overloading: several methods with the same name and different parameter lists, chosen by the compiler from the declared argument types. Overriding: a subclass redefines an inherited method with the same signature, chosen at runtime from the actual object.

**Follow-up:** Can you override a static method? No. A static method with the same signature in the subclass hides the parent method; the call is resolved at compile time.

### 8. What does `final` mean?

On a variable, it cannot be reassigned. On a method, it cannot be overridden. On a class, it cannot be extended. A `final` reference does not make the object immutable: `final List<String> list` can still have elements added.

### 9. How do you make a class immutable?

Final class, private final fields, no setters, and defensive copies of mutable inputs and outputs. Or use a record when the class is plain data.

**Follow-up:** Why bother? Thread safety without synchronization, safe map keys, fewer bugs from shared state.

### 10. Checked vs unchecked exceptions?

Checked exceptions extend `Exception` (not `RuntimeException`) and the compiler forces you to catch or declare them; they model recoverable external failures such as I/O. Unchecked exceptions extend `RuntimeException` and model programming errors or broken preconditions.

**Follow-up:** Which do you prefer for your own exceptions? Usually unchecked: they do not pollute signatures, and frameworks such as Spring roll back transactions on them by default.

### 11. `final`, `finally`, `finalize`?

`final` is a modifier. `finally` is the block that always runs after `try`. `finalize` is a deprecated method the garbage collector may call before reclaiming an object; it is unreliable and replaced by try-with-resources and `Cleaner`.

### 12. What is try-with-resources?

A `try` that declares resources implementing `AutoCloseable` and closes them automatically in reverse order, even when an exception is thrown. If both the body and `close` throw, the `close` exception is added as a suppressed exception instead of hiding the original.

### 13. What is the difference between `throw` and `throws`?

`throw` raises an exception object at that point. `throws` in a method signature declares that the method may pass that exception to its caller.

### 14. What does `static` mean, and can a static method access instance fields?

`static` members belong to the class and exist once, not per object. A static method has no `this`, so it can access instance fields only through an object reference it is given.

### 15. What methods does `Object` define?

The ones worth naming: `equals`, `hashCode`, `toString`, `getClass`, and the thread coordination methods `wait`, `notify`, `notifyAll`. Also `clone` (avoid; prefer copy constructors) and the deprecated `finalize`.
