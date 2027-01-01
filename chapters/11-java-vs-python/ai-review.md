# Spot the AI mistake · Java and Python side by side

Translating code between languages is a task people now give to an assistant without thinking. The result reads like a faithful copy, and it runs. Your job is to find where the behaviour changed: the port must return what the original returns, for every input.

Set a timer for 2 to 3 minutes per snippet. Read the original first and note what it does with negative numbers, large numbers, ties and repeated calls. Then read the port.

## Snippet 1 · "Port these Java methods to Python"

The original:

```java
static Map<Integer, Integer> histogram(List<Integer> readings) {
    return histogram(readings, new HashMap<>());
}

static Map<Integer, Integer> histogram(List<Integer> readings, Map<Integer, Integer> into) {
    for (int reading : readings) {
        into.merge(reading / 10 * 10, 1, Integer::sum);   // 27 -> bucket 20
    }
    return into;
}

static long roundedMean(List<Integer> readings) {
    long sum = 0;
    for (int reading : readings) {
        sum += reading;
    }
    return Math.round((double) sum / readings.size());
}
```

The port:

```python
def histogram(readings: list[int], into: dict[int, int] = {}) -> dict[int, int]:
    for reading in readings:
        bucket = reading // 10 * 10          # 27 -> bucket 20
        into[bucket] = into.get(bucket, 0) + 1
    return into


def rounded_mean(readings: list[int]) -> int:
    return round(sum(readings) / len(readings))
```

<details>
<summary>Answer</summary>

1. **A mutable default argument replaced the overload.** In Java, the one-argument method creates a new `HashMap` on every call. In Python, `into={}` is created once, when the function is defined, and every call without `into` adds to the same dict. `histogram([27])` returns `{20: 1}` the first time and `{20: 2}` the second time.
2. **`//` is not Java's `/`.** Java truncates towards zero: `-3 / 10 * 10` is `0` and `-15 / 10 * 10` is `-10`. Python rounds down: `-3 // 10 * 10` is `-10` and `-15 // 10 * 10` is `-20`. Every negative reading that is not a multiple of 10 lands in a different bucket. With positive test data you never see it.
3. **`round` is not `Math.round`.** Java rounds ties up: the mean of `[2, 3]` is 2.5 and `Math.round` gives 3. Python rounds ties to the even number and gives 2.
4. **The empty list behaves differently.** Java computes `0.0 / 0`, which is `NaN`, and `Math.round(NaN)` is `0`. Python raises `ZeroDivisionError`. Raising is arguably better, but it is a change, and the caller must know about it.

Fix:

```python
import math


def histogram(readings: list[int], into: dict[int, int] | None = None) -> dict[int, int]:
    if into is None:
        into = {}
    for reading in readings:
        bucket = int(reading / 10) * 10      # int() truncates towards zero, like Java's /
        into[bucket] = into.get(bucket, 0) + 1
    return into


def rounded_mean(readings: list[int]) -> int:
    return math.floor(sum(readings) / len(readings) + 0.5)   # ties go up, like Math.round
```

What to say in the interview: "The port has no test with a negative reading, none with a mean that ends in .5, and none that calls the function twice. Those are the three tests I would add before I accept it."

</details>

## Snippet 2 · "Port this Python function to Java"

The original:

```python
def changed_keys(old: dict[str, int], new: dict[str, int]) -> list[str]:
    """Keys present in both dicts whose value changed, biggest increase first."""
    changed = [key for key in old if key in new and old[key] != new[key]]
    return sorted(changed, key=lambda key: new[key] - old[key], reverse=True)
```

The port:

```java
/** Keys present in both maps whose value changed, biggest increase first. */
static List<String> changedKeys(Map<String, Integer> oldValues, Map<String, Integer> newValues) {
    List<String> changed = new ArrayList<>();
    for (String key : oldValues.keySet()) {
        if (newValues.containsKey(key) && oldValues.get(key) != newValues.get(key)) {
            changed.add(key);
        }
    }
    changed.sort((a, b) ->
            (newValues.get(b) - oldValues.get(b)) - (newValues.get(a) - oldValues.get(a)));
    return changed;
}
```

<details>
<summary>Answer</summary>

1. **`!=` on two `Integer` objects compares references.** Python's `!=` compares values. In the port, two equal values outside the cache range of -128 to 127 are different objects, so the key is reported as changed. With `{"requests": 1000}` in both maps, Python returns `[]` and Java returns `[requests]`. A test with small numbers passes.
2. **The subtractions overflow.** Python integers do not overflow. In Java, a change from -2 000 000 000 to 2 000 000 000 is a difference of 4 000 000 000, which wraps around to a negative `int`, so the biggest increase is sorted last. The outer subtraction in the comparator can overflow in the same way.
3. **The order of ties depends on the map.** Python's sort is stable and a `dict` keeps insertion order, so keys with the same increase stay in the order of `old`. `List.sort` is stable too, but it starts from `keySet()`, and a `HashMap` has no defined order: keys inserted as `b`, `a` come back as `a`, `b`. If callers rely on the order, the port must document that it needs a `LinkedHashMap`, or define the tie-break explicitly.

Fix:

```java
static List<String> changedKeys(Map<String, Integer> oldValues, Map<String, Integer> newValues) {
    List<String> changed = new ArrayList<>();
    for (String key : oldValues.keySet()) {
        if (newValues.containsKey(key) && !oldValues.get(key).equals(newValues.get(key))) {
            changed.add(key);
        }
    }
    // the difference of two ints always fits in a long
    changed.sort(Comparator.comparingLong(
            (String key) -> (long) newValues.get(key) - oldValues.get(key)).reversed());
    return changed;
}
```

What to say in the interview: "In Python these three things are safe by default: value equality, unbounded integers and ordered dicts. In Java each of them is a decision, and the port made none of them."

</details>

## The habit to build

For any code an assistant translates between Java and Python, ask these five questions:

1. What happens with a **negative** number in every `/`, `//` and `%`?
2. What happens with a **large** number: does the original rely on overflow, or does the port now overflow?
3. Is every comparison the right kind: `equals` or `==` in Java, `==` or `is` in Python?
4. Did an overload become a **mutable default**, or did state move to a place where it is shared?
5. Does the original depend on **order**, **rounding** or an **error** that the other language does differently?
