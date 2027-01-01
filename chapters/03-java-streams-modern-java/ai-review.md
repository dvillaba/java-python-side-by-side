# Spot the AI mistake · Streams, lambdas and modern Java

Each snippet is the kind of code an AI assistant produces when asked for something simple. It compiles and looks reasonable. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 5 minutes for the two snippets. Write your findings down before you open each answer.

## Snippet 1 · "From a list of users, give me the emails of the adults in alphabetical order, a lookup map by email, and the oldest user"

```java
public record User(String name, String email, int age) {}

public class UserReport {

    public static List<String> adultEmails(List<User> users) {
        List<String> emails = new ArrayList<>();
        users.parallelStream()
                .filter(u -> u.age() > 18)
                .forEach(u -> emails.add(u.email()));
        emails.stream().sorted();
        return emails;
    }

    public static Map<String, User> byEmail(List<User> users) {
        return users.stream().collect(Collectors.toMap(User::email, u -> u));
    }

    public static User oldest(List<User> users) {
        return users.stream().max(Comparator.comparing(User::age)).get();
    }
}
```

<details>
<summary>Answer</summary>

1. **Side effect from a parallel stream.** Several threads call `emails.add` on an `ArrayList`, which is not thread-safe. With a large list the result has missing elements or `null` entries, or the call throws `ArrayIndexOutOfBoundsException`. With a small test list it passes most of the time, which makes the bug hard to reproduce. There is also no reason for `parallelStream` here.
2. **`emails.stream().sorted();` does nothing.** It has no terminal operation, and a stream never changes its source anyway. The list is returned unsorted.
3. **Off by one.** `age() > 18` excludes people who are exactly 18. The usual rule is `>= 18`; if the prompt is not clear, ask.
4. **`toMap` without a merge function.** Two users with the same email throw `IllegalStateException: Duplicate key`. Either that is impossible (then say where it is guaranteed) or the code must decide which user wins.
5. **`get()` on an `Optional`.** For an empty list `max` returns an empty `Optional` and `get()` throws `NoSuchElementException`. The method should return `Optional<User>`.

Fix:

```java
public static List<String> adultEmails(List<User> users) {
    return users.stream()
            .filter(u -> u.age() >= 18)
            .map(User::email)
            .sorted()
            .toList();
}

public static Map<String, User> byEmail(List<User> users) {
    return users.stream()
            .collect(Collectors.toMap(User::email, u -> u, (first, second) -> first));
}

public static Optional<User> oldest(List<User> users) {
    return users.stream().max(Comparator.comparingInt(User::age));
}
```

What to say in the interview: "A happy-path test with two users passes nearly every time. I would test an empty list, a user aged exactly 18, a duplicate email, and unsorted input."

</details>

## Snippet 2 · "Model the result of a payment with a sealed interface and records, and turn it into a message for the user. We are on Java 17."

```java
// Works on Java 17 and later
public sealed interface PaymentResult permits Approved, Declined, Pending {}

public record Approved(String transactionId, List<String> appliedCoupons) implements PaymentResult {}
public record Declined(String reason) implements PaymentResult {}
public record Pending(Duration retryAfter) implements PaymentResult {}

public class PaymentMessages {

    public static String message(PaymentResult result) {
        return switch (result) {
            case Approved a -> "Paid. Transaction " + a.transactionId();
            case Declined d -> "Declined: " + d.reason();
            default -> "Unknown result";
        };
    }
}
```

<details>
<summary>Answer</summary>

1. **The `default` branch hides a missing case.** `Pending` is not handled, so a customer whose payment is still in progress reads "Unknown result". Without `default` the compiler would have rejected the switch and named the missing case. The `default` also switches that check off for every subtype added later.
2. **Wrong version claim.** Sealed types are final in Java 17 and records in 16, but type patterns in a `switch` are final only in **Java 21**. On Java 17 they are a preview feature, so this code does not compile there without `--enable-preview`. The prompt said Java 17; the assistant ignored the constraint and wrote a comment that states the opposite.
3. **The record is only shallowly immutable.** `Approved` stores the caller's list. The caller can add a coupon afterwards and the "immutable" result changes.

Fix, on Java 21:

```java
public record Approved(String transactionId, List<String> appliedCoupons) implements PaymentResult {
    public Approved {
        appliedCoupons = List.copyOf(appliedCoupons);
    }
}

public static String message(PaymentResult result) {
    return switch (result) {
        case Approved a -> "Paid. Transaction " + a.transactionId();
        case Declined d -> "Declined: " + d.reason();
        case Pending p -> "In progress. Try again in " + p.retryAfter().toSeconds() + " s";
    };
}
```

On Java 17 you would write the same logic with `if (result instanceof Approved a) ... else if ...`, which is final since 16, and lose the compiler's exhaustiveness check.

</details>

## The habit to build

For any stream or "modern Java" code an assistant writes, ask these five questions:

1. Does any lambda modify something outside the stream? Is there a `parallelStream` without a measured reason?
2. Does every pipeline end in a terminal operation, and is its result used?
3. What happens with an empty input, a duplicate key and a boundary value?
4. Is there a `get()` on an `Optional`, or a `default` in a switch over a sealed type?
5. Which Java version does this code really need, and is that the version of the project?
