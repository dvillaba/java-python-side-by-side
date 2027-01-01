# Cheatsheet · Live-coding patterns and Big-O

## The round, in order

1. **Clarify**: size, duplicates, empty input, sorted?, no answer?, may I modify the input?
2. **Examples**: one normal, one edge case, with expected output.
3. **Brute force**: say it and its cost. Do not code it.
4. **Improve**: name the bottleneck and the pattern. Wait for a nod.
5. **Code**: clear names, keep talking ("this loop keeps the window valid...").
6. **Test by hand**: your example, then empty / one element / duplicates / no answer.
7. **Complexity**: time and space, and what you would change with more time.

Stuck: small example by hand → sort? hash map? binary search? → simpler version → say where you are stuck.

With an AI assistant: steps 1-4 are yours, read every line, run the edge cases, check the complexity claim.

## Which pattern?

| The statement says | Pattern | Time | Space |
|---|---|---|---|
| seen before, count, pair, group by | Hash map / set | O(n) | O(n) |
| sorted array + pair, palindrome, in place | Two pointers | O(n) | O(1) |
| longest / shortest contiguous subarray or substring | Sliding window | O(n) | O(1) or O(k) |
| brackets, nested, undo, next greater | Stack | O(n) | O(n) |
| sorted + find; smallest value that is enough | Binary search | O(log n) | O(1) |
| `ListNode`: reverse, middle, cycle | Re-point `next`; fast and slow | O(n) | O(1) |
| `TreeNode`: depth, sum, valid | Recursive DFS | O(n) | O(h) |
| tree by levels | BFS with a queue | O(n) | O(w) |
| connected, reachable, islands, shortest path | BFS / DFS + visited set | O(V + E) | O(V) |
| tasks with dependencies | Topological sort (Kahn) | O(V + E) | O(V) |
| k largest / smallest / most frequent | Heap of size k | O(n log k) | O(k) |
| meetings, ranges, overlap | Sort by start, one pass | O(n log n) | O(n) |
| all subsets / permutations / combinations | Backtracking | O(n · 2ⁿ) / O(n · n!) | O(n) + output |
| how many ways, minimum cost | Dynamic programming | states × work per state | states |

## Cost of built-in operations

| Operation | Java | Python | Cost |
|---|---|---|---|
| Index | `arr[i]`, `list.get(i)` | `lst[i]` | O(1) |
| Append | `list.add(x)` | `lst.append(x)` | O(1) amortised |
| Insert / remove at front | `list.add(0, x)`, `list.remove(0)` | `lst.insert(0, x)`, `lst.pop(0)` | **O(n)** |
| Search a list | `list.contains(x)` | `x in lst` | **O(n)** |
| Hash map / set | `HashMap`, `HashSet` | `dict`, `set` | O(1) average |
| Deque, both ends | `ArrayDeque` | `deque` | O(1) |
| Heap push / pop | `offer`, `poll` | `heappush`, `heappop` | O(log n) |
| Heap peek | `peek()` | `heap[0]` | O(1) |
| Heapify | `new PriorityQueue<>(coll)` | `heapq.heapify(lst)` | O(n) |
| Sort | `Arrays.sort`, `list.sort` | `sorted`, `lst.sort` | O(n log n) |
| String `+=` in a loop | use `StringBuilder` | use `"".join(parts)` | **O(n²)** total |
| Slice / substring | `substring`, `copyOfRange` | `s[a:b]`, `lst[a:b]` | O(k) |
| Size | `size()`, `length()`, `length` | `len(x)` | O(1) |

`O(1)` < `O(log n)` < `O(n)` < `O(n log n)` < `O(n²)` < `O(2ⁿ)` < `O(n!)`

- Amortised O(1): the array behind the list is sometimes full and is copied to a bigger one, but rarely enough that the average cost per `add` is constant.
- Average O(1): assumes a reasonable hash function. With many collisions a lookup degrades.
- Loops one after another add; nested loops multiply; halving gives log n; sorting costs n log n.

## Binary search: two templates

```java
// A: exact match, closed range              // B: first index with value >= target
int lo = 0, hi = n - 1;                      int lo = 0, hi = n;
while (lo <= hi) {                           while (lo < hi) {
    int mid = lo + (hi - lo) / 2;                int mid = lo + (hi - lo) / 2;
    if (a[mid] == target) return mid;            if (a[mid] < target) lo = mid + 1;
    if (a[mid] < target) lo = mid + 1;           else hi = mid;
    else hi = mid - 1;                       }
}                                            return lo;   // n if every value is smaller
return -1;
```

- First occurrence: `i = lowerBound(t)`, check `i < n && a[i] == t`.
- Last occurrence: `lowerBound(t + 1) - 1`. Count: `lowerBound(t + 1) - lowerBound(t)`.
- Search on the answer: template B with `if (works(mid)) hi = mid; else lo = mid + 1;`.
- Never `lo = mid` with `mid` rounded down. Java: never `(lo + hi) / 2`.
- Python: `bisect.bisect_left(a, t)` is template B; `bisect_right` is the first index with value > t.

## Skeletons

The full, tested templates in both languages are in [templates.md](templates.md). These are the lines to remember.

| Pattern | Java | Python |
|---|---|---|
| Seen | `if (!seen.add(x)) ...` | `if x in seen: ...` then `seen.add(x)` |
| Window | `for right { add; while (invalid) { remove; left++; } best = max(...) }` | same |
| BFS level | `for (int i = q.size(); i > 0; i--)` | `for _ in range(len(q)):` |
| Visited | `if (visited.add(next)) q.add(next)` | `if nxt not in visited: visited.add(nxt); q.append(nxt)` |
| Grid | `int[][] D = {{1,0},{-1,0},{0,1},{0,-1}}` | `for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):` |
| Top k largest | min-heap, `if (heap.size() > k) heap.poll()` | `heapq.nlargest(k, items)` |
| Reverse list | `next = head.next; head.next = prev; prev = head; head = next;` | same four lines |
| Fast / slow | `while (fast != null && fast.next != null)` | `while fast and fast.next:` |
| Backtrack | add copy; `add` → recurse → `removeLast` | append copy; `append` → recurse → `pop` |
| DP | state → recurrence → base cases → order | `@functools.cache` for top-down |

## Edge cases to test every time

- Empty input. One element. Two elements.
- All elements equal. Duplicates. Already sorted. Reverse sorted.
- No answer exists. Answer at the first or last position.
- Negative numbers and zero. Very large values (Java overflow).

## Java toolbox

| Need | Use | Note |
|---|---|---|
| Stack | `Deque<Integer> stack = new ArrayDeque<>()` with `push`, `pop`, `peek` | Not `java.util.Stack` (legacy, synchronized) |
| Queue | `Deque<Integer> queue = new ArrayDeque<>()` with `offer`, `poll`, `peek` | `poll` and `peek` return `null` when empty; `remove` and `pop` throw |
| Count | `map.merge(key, 1, Integer::sum)` | Or `map.put(key, map.getOrDefault(key, 0) + 1)` |
| Group | `map.computeIfAbsent(key, k -> new ArrayList<>()).add(value)` | |
| Min-heap | `new PriorityQueue<Integer>()` | |
| Max-heap | `new PriorityQueue<Integer>(Comparator.reverseOrder())` | |
| Heap of pairs | `new PriorityQueue<int[]>((a, b) -> Integer.compare(a[0], b[0]))` | |
| Build a string | `StringBuilder`: `append`, `reverse`, `deleteCharAt`, `setLength`, `toString` | Never `+=` in a loop |
| Sort | `Arrays.sort(arr)`, `list.sort(comparator)`, `Arrays.sort(arr2d, comparator)` | `int[]` sorts only ascending; a comparator needs objects (`Integer[]`, `int[][]`) |
| Compare | `Integer.compare(a, b)`, `Comparator.comparingInt(...)` | Never `a - b`: it overflows |
| Midpoint | `lo + (hi - lo) / 2` | Never `(lo + hi) / 2` |
| Characters | `s.charAt(i)`, `s.toCharArray()`, `c - 'a'`, `Character.isDigit(c)` | `'a' + 1` is the `int` 98 |
| Circular index | `Math.floorMod(i, n)` | `%` is negative for a negative `i` |

`int[]` or `List<Integer>`? An array when the size is fixed and known: it is faster and has no boxing. A list when it grows. Three traps when you mix them:

```java
int[] arr = list.stream().mapToInt(Integer::intValue).toArray();   // List<Integer> -> int[]
List<Integer> boxed = Arrays.stream(arr).boxed().toList();         // int[] -> List<Integer>

list.remove(1);                    // removes the element at INDEX 1
list.remove(Integer.valueOf(1));   // removes the VALUE 1
boolean same = list.get(i).equals(list.get(j));   // not ==, which compares references
```

More Java traps:

- Sizes have three spellings: `arr.length`, `str.length()`, `list.size()`.
- Sums and products of `int` values overflow silently: `Integer.MAX_VALUE + 1` is negative. Use `long` when the numbers can be large.
- `map.get(missing)` is `null`; unboxing it throws. Use `getOrDefault` or `merge`.
- `ArrayDeque` rejects `null` elements.
- An `int[]` key in a `HashMap` compares by identity.

## Python toolbox

| Need | Use | Note |
|---|---|---|
| Stack | a `list` with `append`, `pop`, `stack[-1]` | |
| Queue | `collections.deque` with `append`, `popleft` | Never `list.pop(0)`: it is O(n) |
| Count | `Counter(items)`, `counter.most_common(k)` | |
| Group | `defaultdict(list)` | |
| Heap | `heapq.heappush`, `heappop`, `heapify`, `nlargest`, `nsmallest` | Min-heap only: negate, or push `(-priority, item)` tuples (max-heap functions exist since 3.14) |
| Binary search | `bisect.bisect_left(a, x)`, `bisect_right`, `insort` | `insort` finds the place in O(log n) but the insertion is O(n) |
| Sort | `sorted(items, key=..., reverse=True)` | Returns a new list; stable |
| Sort in place | `items.sort(key=...)` | Returns `None`: never write `x = items.sort()` |
| Two sort keys | `key=lambda p: (-p.score, p.name)` | Score descending, then name ascending |
| Index and value | `for i, x in enumerate(items)` | |
| Two lists in parallel | `for a, b in zip(xs, ys)` | Stops at the shorter one |
| "Infinity" | `float("inf")`, `math.inf` | |
| Build a string | `"".join(parts)` | |
| Memoise | `@functools.cache` | Arguments must be hashable |

Python traps:

- **Slicing copies.** `lst[1:]` and `s[::-1]` are O(n). A slice inside a loop or in every recursive call makes the whole solution O(n²). Pass indices instead.
- **The recursion limit.** `sys.getrecursionlimit()` is 1000 by default. A recursive solution on a list of 10 000 elements or on a large grid raises `RecursionError`. Prefer a loop with an explicit stack; say so even when you write the recursive version first.
- **A 2-D grid:** `[[0] * cols for _ in range(rows)]`. The shorter `[[0] * cols] * rows` repeats the **same** row object.
- **Integer division:** `/` always returns a float. Use `//` for indices.
- `x in lst` is O(n); `x in a_set` is O(1).
- `grid[-1]` is legal: check bounds with `0 <= r < rows`.
- `if x:` is false for `0`, `""` and `[]`, not only for `None`.
