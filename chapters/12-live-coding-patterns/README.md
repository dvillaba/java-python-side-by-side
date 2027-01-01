# 12 · Live-coding patterns and Big-O, in both languages

**Time: 2.5 h** · theory 50 min · questions 15 min · AI review 10 min · practice 75 min

Most technical interviews include one or two small problems solved live, in 20 to 40 minutes each. The interviewer watches how you clarify, whether you can name the cost of your solution, and whether you test it before you say "done". About a dozen patterns cover most of these problems.

This page explains each pattern and shows one template, in Java or in Python. [templates.md](templates.md) holds the full template of every pattern in both languages: keep it open while you practise.

## What you should be able to do after this chapter

- Run a live-coding round in a fixed order, speaking aloud.
- State the time and space complexity of your code and of the built-in operations you call.
- Recognise the pattern from the words in the problem statement.
- Write each pattern from memory in Java and in Python.
- Write a binary search without an off-by-one error.

## 1. How to run a live-coding round

Follow the same seven steps every time. The order matters more than speed.

1. **Clarify.** Restate the problem. Ask about size, duplicates, empty input, sorting, "no answer", and whether you may modify the input. *"So I get a list of integers, maybe empty, and I return..."*
2. **Examples.** One normal case and one edge case, with the expected output. *"For `[2, 7, 11]` and 9 I expect `(0, 1)`. Correct?"*
3. **Brute force.** Say the obvious solution and its cost. Do not code it unless asked. *"Two nested loops, O(n²). I can do better."*
4. **Improve.** Name the bottleneck and the pattern that removes it. Wait for a nod. *"The inner loop is a search. A hash map makes it O(1)."*
5. **Code.** Clear names. Keep talking.
6. **Test by hand.** Trace your example, then empty, one element, duplicates, no answer. *"`i` is 0, the map is empty, so..."*
7. **Complexity.** Time and space. *"O(n) time, O(n) extra space for the map."*

For a 30-minute problem, spend about 5 minutes on steps 1 to 4, 15 on the code, and 10 on tests, complexity and follow-up questions. Candidates who type in the first minute usually solve the wrong problem.

**Think aloud.** Silence gives the interviewer nothing to score. Say what you are deciding and why: "I need the smallest element many times, so a heap".

**When you are stuck:** solve a small example by hand and watch what you do: that is often the algorithm. Ask whether sorting, a hash map or binary search would help. Solve a simpler version first (no duplicates, only positive numbers). And say where you are stuck: interviewers give hints, and using one well counts for you.

**When an AI assistant is allowed**, you still own the approach and the verification:

- Do steps 1 to 4 yourself, then ask for the approach you chose, not for "a solution".
- Read every line before you accept it, and say aloud what it does.
- Run the edge cases and check the complexity claim yourself. [ai-review.md](ai-review.md) shows why, and chapter [14](../14-working-with-ai/README.md) covers these rounds in detail.

## 2. Big-O in five minutes

Big-O says how the number of steps grows when the input grows. Drop constants and smaller terms: `3n + 10` is O(n).

`O(1)` < `O(log n)` < `O(n)` < `O(n log n)` < `O(n²)` < `O(2ⁿ)` < `O(n!)`

- Loops one after another **add**. Nested loops **multiply**. Halving at each step gives **log n**.
- Space counts too: extra data structures, and the depth of the recursion.
- With n around 100 000, O(n²) is too slow; aim for O(n log n) or O(n).

The cost of the built-in operations is part of your complexity:

| Operation | Java | Python | Cost |
|---|---|---|---|
| Read or write by index | `arr[i]`, `list.get(i)` | `lst[i]` | O(1) |
| Append at the end | `list.add(x)` | `lst.append(x)` | O(1) amortised |
| Insert or remove at the front | `list.add(0, x)`, `list.remove(0)` | `lst.insert(0, x)`, `lst.pop(0)` | **O(n)** |
| Search a list by value | `list.contains(x)` | `x in lst` | **O(n)** |
| Hash map or set: get, put, contains | `HashMap`, `HashSet` | `dict`, `set` | O(1) average |
| Deque: add or remove at either end | `ArrayDeque` | `collections.deque` | O(1) |
| Heap: push, pop | `PriorityQueue.offer`, `poll` | `heapq.heappush`, `heappop` | O(log n) |
| Sort | `Arrays.sort`, `list.sort` | `sorted`, `lst.sort` | O(n log n) |
| Build a string with `+=` in a loop | `s += x` | `s += x` | **O(n²)** in total |

The bold rows are the hidden loops that turn an "O(n)" solution into O(n²). Use a set instead of `x in lst`, `deque.popleft()` instead of `lst.pop(0)`, and `StringBuilder` or `"".join(parts)` instead of `+=`. "Amortised" and "average" are questions 3 and 4 in [questions.md](questions.md); the [cheatsheet](cheatsheet.md#cost-of-built-in-operations) has more rows.

## 3. Pattern: hash map and hash set

**Recognise it:** "have I seen this before?", "how many times?", "find the pair", "group by".

A hash map or set answers "is it there?" in O(1), so it replaces an inner search loop; you pay with memory. Three uses: remember what you have seen, count, and group.

```java
static boolean hasDuplicate(int[] nums) {
    Set<Integer> seen = new HashSet<>();
    for (int n : nums) {
        if (!seen.add(n)) return true;   // add returns false when n was already there
    }
    return false;
}
```

**Complexity:** O(n) time, O(n) space.

**Typical mistakes:**

- A list where a set is needed: every lookup is O(n) again.
- Reading a missing key: `null` in Java, `KeyError` in Python. Use `getOrDefault` or `merge`; `d.get` or `Counter`.
- A key that does not compare by value: a Java array, a Python list.

Python version, counting and grouping: [templates.md](templates.md#hash-map-and-set).

## 4. Pattern: two pointers

**Recognise it:** a **sorted** array or a string, and a question about pairs, palindromes, or removing elements in place.

Two indices move towards each other, or in the same direction at different speeds. Because the input is sorted, each comparison tells you which one to move. The example finds two values that add up to a target.

```python
def pair_in_sorted(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return left, right
        if total < target:
            left += 1                    # need a bigger sum
        else:
            right -= 1                   # need a smaller sum
    return None
```

**Complexity:** O(n) time, O(1) space: the advantage over a hash map when the input is already sorted.

**Typical mistakes:**

- Using it on unsorted input. Sorting first costs O(n log n) and loses the original indices.
- `left <= right` when the two elements must be different.
- A branch that moves neither pointer: infinite loop.

Java version: [templates.md](templates.md#two-pointers).

## 5. Pattern: sliding window

**Recognise it:** "longest / shortest / best **contiguous** subarray or substring that satisfies a condition".

The window `[left, right]` grows on the right and shrinks on the left; each element enters once and leaves once. The example: the length of the shortest subarray of positive numbers with sum >= target, or 0.

```java
static int shortestWindow(int[] nums, int target) {
    int best = Integer.MAX_VALUE, sum = 0, left = 0;
    for (int right = 0; right < nums.length; right++) {
        sum += nums[right];                       // grow: take nums[right] in
        while (sum >= target) {                   // shrink while the window is still valid
            best = Math.min(best, right - left + 1);
            sum -= nums[left++];
        }
    }
    return best == Integer.MAX_VALUE ? 0 : best;
}
```

**Complexity:** O(n) time, although there is a loop inside a loop: `left` only moves forward, so the inner loop runs at most n times in total. Say this sentence in the interview.

**Typical mistakes:**

- Recomputing the window from zero at each step: O(n·k) instead of O(n).
- A sum window with negative numbers: shrinking no longer makes the sum smaller, so the pattern does not apply.
- Moving `left` backwards (see the `"abba"` test in the practice).

Python version and the longest-window variant: [templates.md](templates.md#sliding-window).

## 6. Pattern: stack

**Recognise it:** nested structures (brackets, tags, expressions), "undo", or "the next greater / previous smaller element".

The most recent unfinished item is the first one you need. For **brackets**: push each opening bracket, pop and compare on a closing one, and require an empty stack at the end. A **monotonic stack** holds the items that still wait for their answer; a new item resolves every waiting item that it beats. The example: for each day, how many days until a warmer one?

```python
def days_until_warmer(temps):
    answer = [0] * len(temps)
    stack = []                           # indices still waiting for a warmer day
    for i, temp in enumerate(temps):
        while stack and temps[stack[-1]] < temp:
            j = stack.pop()
            answer[j] = i - j
        stack.append(i)
    return answer
```

**Complexity:** O(n) time, because each index is pushed once and popped at most once. O(n) space.

**Typical mistakes:**

- Popping from an empty stack. Check first.
- Forgetting the final "is the stack empty?" check in bracket matching.
- Storing values when you need positions. Store indices.

Java version: [templates.md](templates.md#stack).

## 7. Pattern: binary search

**Recognise it:** sorted input and "find", or the words "minimum value that is enough" / "maximum value that still works".

Each step discards half of the candidates. Learn two templates exactly and do not mix them. **Template A** finds an exact match. **Template B**, below, finds a boundary: the first index whose value is >= target, or the length if there is none.

```java
static int lowerBound(int[] sorted, int target) {
    int lo = 0, hi = sorted.length;
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (sorted[mid] < target) lo = mid + 1;   // mid is too small: discard it
        else hi = mid;                            // mid may be the answer: keep it
    }
    return lo;
}
```

Template B answers "first occurrence" (`i = lowerBound(target)`, then check `sorted[i] == target`), "last occurrence" (`lowerBound(target + 1) - 1`) and "how many". It also works without an array (**search on the answer**): a range of candidate answers and a yes/no test that is false up to some point and true after it.

**Complexity:** O(log n) time, O(1) space.

**The off-by-one rules:**

1. Template A: `hi = length - 1`, `while (lo <= hi)`, return when `sorted[mid] == target`, and **both** moves skip `mid` (`mid + 1`, `mid - 1`).
2. Template B: `hi = length`, `while (lo < hi)`, `lo = mid + 1` and `hi = mid`. When the loop ends, `lo == hi` is the answer.
3. Never write `lo = mid` when `mid` rounds down. With two candidates left, `mid == lo`, nothing changes, and the loop never ends.
4. Java: `lo + (hi - lo) / 2`, because `lo + hi` overflows `int` for very large arrays. Python integers do not overflow.
5. Trace by hand: empty, one element, two elements, target smaller than everything, target larger than everything.

Template A, both templates in Python, and a search on the answer: [templates.md](templates.md#binary-search).

## 8. Pattern: linked list

**Recognise it:** the problem gives you a `ListNode`.

Almost every question is one of two techniques: re-pointing `next` (reverse, merge, remove), shown below, or two pointers at different speeds. A fast pointer that moves two nodes per step finds the middle, and detects a cycle if it meets the slow one.

```python
def reverse(head):
    prev = None
    while head:
        nxt = head.next                  # save the rest of the list
        head.next = prev                 # turn the link around
        prev = head                      # move both pointers forward
        head = nxt
    return prev                          # prev is the new head; head is None here
```

**Complexity:** O(n) time, O(1) space.

**Typical mistakes:**

- Overwriting `head.next` before saving it: the rest of the list is lost.
- Returning `head` (now `None`) instead of `prev`.
- With a fast pointer, checking only `fast.next`: `fast` itself can be `None`.
- Special cases for the first node. Start from a dummy node before the head.

Java version and cycle detection: [templates.md](templates.md#linked-list).

## 9. Pattern: trees

**Recognise it:** the problem gives you a `TreeNode`.

Use recursive depth-first search (DFS) when the answer for a node comes from its children: depth, sum, "is it valid". Use breadth-first search (BFS) with a queue for levels; it is the loop of section 10 without the visited set.

```java
static int maxDepth(TreeNode node) {
    if (node == null) return 0;                   // base case first
    return 1 + Math.max(maxDepth(node.left), maxDepth(node.right));
}
```

**Complexity:** O(n) time. Space: O(h) for the recursion, where h is the height; O(w) for BFS, where w is the widest level.

**Typical mistakes:**

- No base case for `null` / `None`.
- In BFS by levels, reading the queue size while you add children. Read it once per level.
- A very deep tree overflows the call stack. Mention it, and offer the iterative version.

Python version, BFS by levels and the fact to know about binary search trees: [templates.md](templates.md#trees).

## 10. Pattern: graphs and grids

**Recognise it:** "connected", "reachable", "shortest path", "islands", "dependencies".

A grid is a graph where each cell has up to four neighbours. The template is a queue plus a **visited set**, because graphs have cycles. Taking the queue one level at a time counts the steps. The example: the fewest edges from start to target, or -1.

```python
def shortest_path(graph, start, target):
    queue = deque([start])
    visited = {start}
    steps = 0
    while queue:
        for _ in range(len(queue)):      # one level = one step
            node = queue.popleft()
            if node == target:
                return steps
            for nxt in graph.get(node, []):
                if nxt not in visited:
                    visited.add(nxt)     # mark when you enqueue
                    queue.append(nxt)
        steps += 1
    return -1
```

- **BFS** finds the shortest path when every edge costs the same. With different costs, name **Dijkstra's algorithm** (a heap instead of the queue).
- **DFS** (a stack or recursion) is enough for reachability and for counting connected groups.
- **Topological sort** (Kahn's algorithm) is the name to say when tasks have dependencies.

**Complexity:** O(V + E) time and O(V) space for V nodes and E edges.

**Typical mistakes:**

- No visited set: an infinite loop on the first cycle.
- Marking a node when you dequeue it, so it enters the queue many times. Mark when you enqueue.
- No bounds check on a grid neighbour. In Python a negative index does not fail: it reads the other side.

Java version, the neighbour loop for grids and Kahn's algorithm: [templates.md](templates.md#graphs-and-grids).

## 11. Pattern: heap and top-k

**Recognise it:** "the k largest / smallest / most frequent", "merge k sorted lists", "always take the smallest next".

A heap lets you read the minimum in O(1), and insert an element or remove the minimum in O(log n). For the k largest values, keep a **min**-heap that never holds more than k elements: the one you throw away is always the smallest.

```java
static List<Integer> kLargest(int[] nums, int k) {
    PriorityQueue<Integer> heap = new PriorityQueue<>();   // min-heap: smallest at the head
    for (int n : nums) {
        heap.offer(n);
        if (heap.size() > k) heap.poll();                  // drop the smallest of the k + 1
    }
    return new ArrayList<>(heap);                          // the right elements, in heap order
}
```

**Complexity:** O(n log k) time and O(k) space. Sorting everything is O(n log n): simpler, and a fine first answer. Say both.

**Typical mistakes:**

- The direction: the k largest need a min-heap, not a max-heap.
- Expecting sorted order when you iterate over a heap. Only the head is guaranteed.
- A max-heap by hand. Java: `Comparator.reverseOrder()`, never `(a, b) -> b - a`, which overflows. Python: `heapq` is a min-heap, so push negated values.

Python version: [templates.md](templates.md#heap-and-top-k).

## 12. Pattern: intervals

**Recognise it:** meetings, bookings, ranges, "overlap", "merge", "how many rooms".

The first line is almost always **sort by start**. After that, each interval is compared only with the previous one. The example checks whether one person can attend every meeting. **Merging** uses the same loop: extend the last interval of the result with `max`, or append a new one.

```python
def can_attend_all(meetings):
    ordered = sorted(meetings)           # by start; a new list, the input is untouched
    for i in range(1, len(ordered)):
        if ordered[i][0] < ordered[i - 1][1]:   # starts before the previous one ends
            return False
    return True
```

**Complexity:** O(n log n) time for the sort, O(n) space.

**Typical mistakes:**

- Forgetting to sort, or sorting by end when the logic needs start.
- `last.end = current.end` without `max`: `[1, 10]` followed by `[2, 3]` becomes `[1, 3]`.
- Not asking whether intervals that only touch (`[1, 4]` and `[4, 5]`) overlap. It changes `<` to `<=`.

Java version and the merge rule in full: [templates.md](templates.md#intervals).

## 13. Pattern: recursion and backtracking

**Recognise it:** "all subsets", "all permutations", "all combinations that...", "is there any way to...".

You build a candidate step by step: choose an option, explore everything that follows from it, then undo the choice before you try the next option.

```python
def subsets(nums):
    result = []
    current = []

    def backtrack(start):
        result.append(current[:])        # add a copy: current keeps changing
        for i in range(start, len(nums)):
            current.append(nums[i])      # choose
            backtrack(i + 1)             # explore
            current.pop()                # un-choose

    backtrack(0)
    return result
```

**Complexity:** exponential: O(n · 2ⁿ) for subsets, O(n · n!) for permutations. That is acceptable only because the output itself is that large and n is small.

**Typical mistakes:**

- Adding `current` itself instead of a copy: every entry is then the same list, empty at the end.
- Forgetting the un-choose step.
- No base case, or a recursive call that does not get closer to it.

Java version: [templates.md](templates.md#backtracking).

## 14. Pattern: dynamic programming, the first step

**Recognise it:** "how many ways", "minimum cost", "maximum value", and the answer for n is built from answers for smaller inputs that are needed again and again.

Dynamic programming (DP) is recursion that stores each sub-answer once. The recipe: say what the **state** `dp[i]` means; write the **recurrence** from smaller states; fix the **base cases**; choose an **order** in which every state you read is already computed.

Climbing stairs: you take 1 or 2 steps at a time; how many ways are there to climb n steps? The last move was 1 step or 2, so `ways(n) = ways(n - 1) + ways(n - 2)`, with `ways(0) = ways(1) = 1`.

```python
def climb_stairs(n):
    prev, curr = 1, 1                    # ways(0) and ways(1)
    for _ in range(2, n + 1):
        prev, curr = curr, prev + curr
    return curr
```

This is **bottom-up**: a loop from the base cases upwards. **Top-down** is the plain recursion plus a cache (memoisation): O(2ⁿ) without the cache, O(n) with it.

Coin change (practice problem 8) is the same recipe: `dp[a] = 1 + min(dp[a - coin])` over every coin that fits, and `dp[0] = 0`.

**Complexity:** number of states × work per state. Here O(n); coin change is O(amount × coins).

**Typical mistakes:**

- Going greedy. "Always take the largest coin" fails for coins `[1, 3, 4]` and amount 6.
- A sentinel for "impossible" that overflows: `Integer.MAX_VALUE + 1` is negative and wins every `min`.
- Top-down recursion thousands of levels deep, which hits Python's recursion limit.

Java version and the top-down form: [templates.md](templates.md#dynamic-programming).

## 15. Language toolbox

The patterns are the same in both languages; the library calls are not. The cheatsheet has a table of calls and traps for each: [Java toolbox](cheatsheet.md#java-toolbox) and [Python toolbox](cheatsheet.md#python-toolbox). Read both before the practice.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Three solutions that pass the example they came with and are still wrong or slow. Find the defects before you open the answers, and say your reasoning aloud.

## Practice (75 min)

Eight problems, each with a starter, tests and a solution in **both** languages. The starters do not name the pattern: recognising it is part of the exercise.

| # | Problem | Now | Java class | Python module |
|---|---|---|---|---|
| 1 | Two positions whose values add up to a target | Java | `PairSum` | `pair_sum` |
| 2 | Longest substring without repeated characters | Python | `LongestUniqueSubstring` | `longest_unique` |
| 3 | Valid brackets | Java | `Brackets` | `brackets` |
| 4 | Merge overlapping intervals | Python | `Intervals` | `intervals` |
| 5 | First position of a target in a sorted array | Java | `FirstOccurrence` | `first_occurrence` |
| 6 | The k most frequent words | extra | `TopKFrequent` | `top_k` |
| 7 | Count islands in a grid | Python | `Islands` | `islands` |
| 8 | Fewest coins for an amount | extra | `CoinChange` | `coin_change` |

**In the 75 minutes: six problems, three in each language**, 12 minutes each, plus 3 minutes at the end to read the solutions you did not reach. These six cover the patterns that come up most: hash map, sliding window, stack, intervals, binary search and graph search.

**Extra, for the days before an interview:** problems 6 (heap) and 8 (dynamic programming), any of the six in the other language, and from memory any problem whose solution you had to read.

For every problem: set a **12-minute timer** and stop when it rings; **speak aloud** and follow the seven steps (the Javadoc or docstring is your "clarify" step); trace one example and say the complexity before you run the tests.

Java code is in [`java/src/main/java/ch12`](../../java/src/main/java/ch12), tests in [`java/src/test/java/ch12`](../../java/src/test/java/ch12):

```bash
cd java && mvn test -Dtest='ch12.**'
mvn test -Dtest='ch12.PairSumTest'     # one problem
```

Python code is in [`python/ch12`](../../python/ch12), tests in [`python/tests/ch12`](../../python/tests/ch12):

```bash
cd python && pytest tests/ch12
pytest tests/ch12/test_ch12_pair_sum.py     # one problem
```

The tests fail until you implement the `TODO`s; they include empty input, one element, duplicates and no answer. Solutions are in [`solutions/java/src/main/java/ch12`](../../solutions/java/src/main/java/ch12) and [`solutions/python/ch12`](../../solutions/python/ch12); each names the pattern and its complexity. To run the Python tests against them: `SOLUTIONS=1 pytest tests/ch12`.

## Summary

1. Same order every round: clarify, examples, brute force, improve, code, test, complexity.
2. Think aloud, and state the brute force before the better idea.
3. `x in list`, `list.pop(0)` and string `+=` in a loop are hidden O(n) steps.
4. "Seen before", "count", "pair": hash map or set. O(n) time for O(n) memory.
5. Sorted input: two pointers or binary search. Contiguous subarray or substring: sliding window.
6. Binary search: one template, its three lines together, and `lo + (hi - lo) / 2` in Java.
7. Nested or "next greater": stack. "Top k": heap; for the k largest, a min-heap of size k.
8. Trees: DFS by recursion, BFS with a queue. Graphs and grids also need a visited set.
9. Intervals: sort by start first. Dynamic programming: state, recurrence, base cases, order.
10. With or without an AI assistant, you own the approach and the verification.

Next: [13 · SQL, REST and light system design](../13-sql-rest-system-design/README.md)
