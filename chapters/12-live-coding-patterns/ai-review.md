# Spot the AI mistake · Live-coding patterns and Big-O

Each snippet is what an AI assistant returns when you ask it for a classic interview problem. Each one came with an example, and the example passes. Your job is the job you have in an AI-assisted live-coding round: decide whether you would submit it.

Set a timer for 3 minutes per snippet. For each one, write down: is the result always correct, is the complexity claim true, and what happens to the caller's data.

## Snippet 1 · "Merge two sorted lists in Python, O(n + m)"

```python
def merge_sorted(a: list[int], b: list[int]) -> list[int]:
    """Merge two sorted lists into one sorted list. O(n + m) time."""
    if not a:
        return b
    if not b:
        return a
    if a[0] <= b[0]:
        return [a[0]] + merge_sorted(a[1:], b)
    return [b[0]] + merge_sorted(a, b[1:])


assert merge_sorted([1, 4, 9], [2, 3, 10]) == [1, 2, 3, 4, 9, 10]
```

<details>
<summary>Answer</summary>

The result is correct for small inputs. Everything else is wrong.

1. **It is quadratic, not O(n + m).** Each call copies a list twice: the slice `a[1:]` and the concatenation `[a[0]] + ...`. That is O(n + m) work in each of n + m calls, so O((n + m)²) in total. Doubling the input multiplies the time by four.
2. **It crashes on inputs of normal size.** There is one recursive call per element, and Python stops at about 1000 nested calls. Two lists of 500 elements raise `RecursionError`.
3. **It returns its own argument.** When one list is empty the function returns the other list object itself, not a copy: `merge_sorted([], b) is b`. A caller that then appends to the result also changes `b`.
4. **The complexity claim in the docstring is therefore false**, and it is the first thing an interviewer will ask you to justify.

Fix: two indices and a loop. No slices in the loop, no recursion, always a new list.

```python
def merge_sorted(a: list[int], b: list[int]) -> list[int]:
    merged = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            merged.append(a[i])
            i += 1
        else:
            merged.append(b[j])
            j += 1
    merged.extend(a[i:])   # one of these two is empty
    merged.extend(b[j:])
    return merged
```

What to say in the interview: "It is elegant, but every slice is a copy and every element is a stack frame. I would test it with 10 000 elements before I trust the O(n + m)."

</details>

## Snippet 2 · "Binary search in Java that returns the index of the target"

```java
/** Returns the index of target in the sorted array, or -1 if it is absent. O(log n). */
static int indexOf(int[] sorted, int target) {
    int lo = 0;
    int hi = sorted.length - 1;
    while (lo < hi) {
        int mid = (lo + hi) / 2;
        if (sorted[mid] == target) {
            return mid;
        } else if (sorted[mid] < target) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return -1;
}

// The example that came with it:
int[] data = {1, 3, 5, 7, 9};
indexOf(data, 5);   // 2
indexOf(data, 7);   // 3
indexOf(data, 4);   // -1
```

<details>
<summary>Answer</summary>

1. **Off by one: `while (lo < hi)` must be `while (lo <= hi)`.** With a closed range `[lo, hi]`, the loop stops when one candidate is left and never looks at it. `indexOf(data, 3)` and `indexOf(data, 9)` return -1, and so does `indexOf(new int[] {5}, 5)`. The example passes only because 5 and 7 happen to be midpoints.
2. **`(lo + hi) / 2` overflows.** For an array with more than about a billion elements, `lo + hi` exceeds `Integer.MAX_VALUE` and becomes negative: with `lo = 1_500_000_000` and `hi = 2_000_000_000` the "midpoint" is -397 483 648, and the array access throws `ArrayIndexOutOfBoundsException`. Write `lo + (hi - lo) / 2`.
3. **The example is not a test.** It checks two values that are found on the first or second step and one absent value. A binary search needs: the first element, the last element, a one-element array, an empty array, and a target smaller and larger than everything.

Fix: change the two lines.

```java
while (lo <= hi) {
    int mid = lo + (hi - lo) / 2;
```

The useful habit: for every binary search, ask "what do `lo` and `hi` mean, and does the loop condition agree with that?". Here `hi` is the last valid index, so `lo == hi` is still one candidate to check.

</details>

## Snippet 3 · "Return the k-th largest element in Python"

```python
def kth_largest(nums: list[int], k: int) -> int:
    """Return the k-th largest element (k = 1 is the largest). O(n) time, O(1) space."""
    nums.sort(reverse=True)
    return nums[k - 1]


assert kth_largest([3, 1, 4, 1, 5], 2) == 4
```

<details>
<summary>Answer</summary>

1. **It modifies its input.** `nums.sort()` sorts the caller's list in place. After the call the caller's `[3, 1, 4, 1, 5]` is `[5, 4, 3, 1, 1]`. Nothing in the name or the docstring says so.
2. **The complexity claim is wrong.** Sorting is O(n log n), not O(n).
3. **`k = 0` returns a wrong answer silently.** `nums[-1]` is a valid index in Python, so `kth_largest(nums, 0)` returns the smallest element instead of failing.
4. **Empty input and `k` larger than the list raise a bare `IndexError`.** The error says "list index out of range", not what the caller did wrong.

Fix: validate, and do not touch the input.

```python
import heapq


def kth_largest(nums: list[int], k: int) -> int:
    if not 1 <= k <= len(nums):
        raise ValueError(f"k={k} is out of range for {len(nums)} elements")
    return heapq.nlargest(k, nums)[-1]   # O(n log k), leaves nums alone
```

`sorted(nums, reverse=True)[k - 1]` is also fine: O(n log n), and `sorted` returns a new list. Say the true complexity of whichever one you choose.

</details>

## The habit to build

For any solution an assistant gives you in a coding round, ask these five questions before you submit:

1. What does it do with an empty input, one element, and no valid answer?
2. Is the complexity claim true? Look for hidden loops: slices, `in` on a list, `pop(0)`, string concatenation, a sort.
3. Does it change its arguments, or return one of them?
4. Where are the boundaries: `<` or `<=`, `mid` or `mid + 1`, and can an index be negative or overflow?
5. How deep does the recursion go for the largest input?
