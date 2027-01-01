# Spot the AI mistake · Collections and generics

Each snippet is the kind of code an AI assistant produces when asked for something simple. It compiles and looks reasonable. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

The snippets are short. Set a timer for 10 minutes for the three and write your findings down before you open each answer.

## Snippet 1 · "Remove the expired sessions from the list and return how many were removed"

```java
public record Session(String id, Instant expiresAt) {}

public static int removeExpired(List<Session> sessions, Instant now) {
    int removed = 0;
    for (Session session : sessions) {
        if (session.expiresAt().isBefore(now)) {
            sessions.remove(session);
            removed++;
        }
    }
    return removed;
}
```

<details>
<summary>Answer</summary>

1. **Modifies the list inside a for-each.** After `sessions.remove(session)` the next call to the hidden iterator's `next()` throws `ConcurrentModificationException`. With the list `[expired, valid, valid]` the method crashes.
2. **Sometimes it does not crash, which is worse.** When the removed element is the second-to-last one, the loop ends early without an exception and the last element is never checked. `[expired, valid]` returns 1 and looks correct, so a quick test passes. `[expired, expired]` also returns 1 and leaves an expired session in the list.
3. **`remove(Object)` is a linear search.** Each removal scans the list from the start using `equals` and then shifts the rest, so the method is O(n²) even after the crash is fixed.
4. **It assumes a modifiable list.** With `List.of(...)` or the result of `stream.toList()` it throws `UnsupportedOperationException`, but only on the day one session is expired.

Fix:

```java
public static int removeExpired(List<Session> sessions, Instant now) {
    int before = sessions.size();
    sessions.removeIf(session -> session.expiresAt().isBefore(now));
    return before - sessions.size();
}
```

Also worth asking aloud: is a session that expires exactly at `now` expired? `isBefore` says no. The prompt does not say, so the boundary needs a decision and a test.

What to say in the interview: "The happy-path test with two sessions passes by accident. I would test three lists: the expired session first, last, and two expired in a row."

</details>

## Snippet 2 · "Return the top 3 players by score, highest first"

```java
public record Player(String name, int score) {}

public static List<Player> top3(List<Player> players) {
    Set<Player> sorted = new TreeSet<>((a, b) -> b.score() - a.score());
    sorted.addAll(players);
    return new ArrayList<>(sorted).subList(0, 3);
}
```

<details>
<summary>Answer</summary>

1. **Players with equal scores disappear.** A `TreeSet` decides that two elements are duplicates when the comparator returns 0; it never calls `equals`. Two players with 10 points compare as 0, so only the first one is kept. A tie for first place removes a player from the podium.
2. **Comparator by subtraction.** `b.score() - a.score()` overflows when the scores are far apart: with 2,000,000,000 and -2,000,000,000 the result has the wrong sign and the lowest score is ranked first.
3. **`subList(0, 3)` with fewer than three elements** throws `IndexOutOfBoundsException`. Because of defect 1 this happens even with three players, if two of them have the same score.
4. **No tie-break.** Once the duplicates are kept, the order of players with equal scores must be defined, or the podium depends on the order of the input.

Fix:

```java
public static List<Player> top3(List<Player> players) {
    List<Player> sorted = new ArrayList<>(players);
    sorted.sort(Comparator.comparingInt(Player::score).reversed()
            .thenComparing(Player::name));
    return List.copyOf(sorted.subList(0, Math.min(3, sorted.size())));
}
```

For a very long list and a small N, mention the alternative: a `PriorityQueue` that keeps only the best N, which is O(n log N) instead of O(n log n).

</details>

## Snippet 3 · "Write a generic helper that converts a list to an array"

```java
@SuppressWarnings("unchecked")
public static <T> T[] toArray(List<T> list) {
    T[] array = (T[]) new Object[list.size()];
    for (int i = 0; i < list.size(); i++) {
        array[i] = list.get(i);
    }
    return array;
}
```

Called as:

```java
String[] names = toArray(List.of("Ana", "Ben"));
```

<details>
<summary>Answer</summary>

1. **The cast does nothing, because of type erasure.** At runtime `T` is `Object`, so `(T[]) new Object[n]` is still an `Object[]`. The method itself runs without error. The caller then fails with a `ClassCastException` (an `Object[]` cannot be cast to `String[]`), at a line that contains no visible cast.
2. **The warning was silenced instead of understood.** The compiler reported an unchecked cast, which was exactly this problem. `@SuppressWarnings("unchecked")` is acceptable only next to a comment that explains why the cast is safe. Here it is not safe.
3. **It reinvents the JDK.** `Collection.toArray` already solves this, and it asks the caller for the array type because the method cannot know it.
4. **`list.get(i)` in a loop** is O(n²) for a `LinkedList`. Minor, but an iterator or for-each has no such risk.

Fix: delete the helper.

```java
String[] names = list.toArray(new String[0]);
// or, since Java 11:
String[] names = list.toArray(String[]::new);
```

If a helper is really needed, it must receive the array type from the caller, for example as an `IntFunction<T[]>` parameter.

What to say in the interview: "Generic array creation is not possible in Java because of erasure. Whenever I see `(T[]) new Object[...]` returned to a caller, I expect a `ClassCastException`."

</details>

## The habit to build

For any collection or generic code an assistant writes, ask these five questions:

1. Is a collection modified while it is being iterated?
2. What happens with an empty collection, one element, duplicates and ties?
3. Is the comparator safe (no subtraction), and is it used somewhere that treats "compares as 0" as "duplicate"?
4. Does the code assume the list it receives is modifiable, or return a view where a copy was expected?
5. Is there a raw type, an unchecked cast or a `@SuppressWarnings`? Each one is a place where the compiler stopped protecting you.
