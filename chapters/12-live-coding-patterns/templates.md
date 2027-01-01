# Templates · Live-coding patterns in Java and Python

Every pattern of [chapter 12](README.md), with its full template in both languages. Keep this file open while you practise, and reread it before an interview. The README explains when to use each pattern and why it works; this file is the code.

Each section has: the signal in the problem statement, the Java template, the Python template, the complexity, and the language-specific points to watch.

| Pattern | Signal in the statement |
|---|---|
| [Hash map and set](#hash-map-and-set) | seen before, count, pair, group by |
| [Two pointers](#two-pointers) | sorted array, pair, palindrome, in place |
| [Sliding window](#sliding-window) | longest / shortest contiguous subarray or substring |
| [Stack](#stack) | brackets, nested, undo, next greater |
| [Binary search](#binary-search) | sorted + find; smallest value that is enough |
| [Linked list](#linked-list) | `ListNode`: reverse, middle, cycle |
| [Trees](#trees) | `TreeNode`: depth, sum, levels |
| [Graphs and grids](#graphs-and-grids) | connected, reachable, islands, shortest path |
| [Heap and top-k](#heap-and-top-k) | k largest / smallest / most frequent |
| [Intervals](#intervals) | meetings, ranges, overlap, merge |
| [Backtracking](#backtracking) | all subsets / permutations / combinations |
| [Dynamic programming](#dynamic-programming) | how many ways, minimum cost |

## Hash map and set

Three uses: "have I seen this?", count, and group.

```java
static boolean hasDuplicate(int[] nums) {
    Set<Integer> seen = new HashSet<>();
    for (int n : nums) {
        if (!seen.add(n)) return true;   // add returns false when n was already there
    }
    return false;
}

Map<Character, Integer> counts = new HashMap<>();                 // count
for (char c : s.toCharArray()) counts.merge(c, 1, Integer::sum);

Map<String, List<String>> groups = new HashMap<>();               // group anagrams
for (String w : words) {
    char[] letters = w.toCharArray();
    Arrays.sort(letters);
    groups.computeIfAbsent(new String(letters), k -> new ArrayList<>()).add(w);
}
```

```python
def has_duplicate(nums):
    seen = set()
    for n in nums:
        if n in seen:
            return True
        seen.add(n)
    return False

counts = Counter(s)                      # count

groups = defaultdict(list)               # group: a missing key starts as an empty list
for w in words:
    groups["".join(sorted(w))].append(w)
```

**Complexity:** O(n) time, O(n) space.

**Watch out:**

- Java: `map.get(key)` returns `null` for a missing key, and unboxing it into an `int` throws `NullPointerException`. Use `getOrDefault` or `merge`.
- Java: an array as a key (`Map<int[], ...>`) compares by identity, so you never find it again. Use a `String`, a `List` or a record.
- Python: `d[key]` raises `KeyError` for a missing key. Use `d.get(key, default)`, `defaultdict` or `Counter`.
- Python: a list cannot be a key (`TypeError: unhashable type`). Use a tuple.
- Python: `if d.get(key):` is also false when the stored value is `0`. Write `is not None` or `key in d`.

## Two pointers

Sorted input: indices of two values that add up to a target.

```java
static int[] pairInSorted(int[] sorted, int target) {
    int left = 0, right = sorted.length - 1;
    while (left < right) {
        int sum = sorted[left] + sorted[right];
        if (sum == target) return new int[] {left, right};
        if (sum < target) left++;     // need a bigger sum
        else right--;                 // need a smaller sum
    }
    return new int[0];
}
```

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

**Complexity:** O(n) time, O(1) space.

## Sliding window

Length of the shortest subarray with sum >= target, or 0. All numbers are positive.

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

```python
def shortest_window(nums, target):
    best = len(nums) + 1
    total = left = 0
    for right, value in enumerate(nums):
        total += value                   # grow: take nums[right] in
        while total >= target:           # shrink while the window is still valid
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    return best if best <= len(nums) else 0
```

For a **longest** window the loop is the mirror image: grow, then shrink `while` the window is **invalid**, then record the length. For a window of fixed size k, add the element that enters and subtract the one that leaves.

**Complexity:** O(n) time: `left` only moves forward, so the inner loop runs at most n times in total. Space is O(1), or O(k) when the window needs a map or set.

**Watch out:**

- Window length is `right - left + 1`, not `right - left`.
- A sum window does not work with negative numbers, because shrinking no longer makes the sum smaller. Use prefix sums and a hash map.

## Stack

**Matching brackets:** push each opening bracket; for a closing bracket, pop and compare; at the end the stack must be empty. It is practice problem 3.

**Monotonic stack:** for each day, how many days until a warmer one? 0 if it never comes.

```java
static int[] daysUntilWarmer(int[] temps) {
    int[] answer = new int[temps.length];
    Deque<Integer> stack = new ArrayDeque<>();    // indices still waiting for a warmer day
    for (int i = 0; i < temps.length; i++) {
        while (!stack.isEmpty() && temps[stack.peek()] < temps[i]) {
            int j = stack.pop();
            answer[j] = i - j;
        }
        stack.push(i);
    }
    return answer;
}
```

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

**Watch out:**

- Popping from an empty stack: `pop()` throws `NoSuchElementException` on an `ArrayDeque` and raises `IndexError` on a Python list. Check first.
- Java: do not use `java.util.Stack`. It is a legacy synchronized class; use `ArrayDeque`.

## Binary search

Template A finds an exact match. Template B finds a boundary: the first index whose value is >= target, or the length if there is none.

```java
// Template A - exact match. The candidates are the closed range [lo, hi].
static int binarySearch(int[] sorted, int target) {
    int lo = 0, hi = sorted.length - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        if (sorted[mid] == target) return mid;
        if (sorted[mid] < target) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}

// Template B - boundary: the first index whose value is >= target (sorted.length if none).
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

```python
def binary_search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

def lower_bound(nums, target):           # the same as bisect.bisect_left(nums, target)
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1                 # mid is too small: discard it
        else:
            hi = mid                     # mid may be the answer: keep it
    return lo
```

Template B answers the "first / last occurrence" questions:

- **First occurrence** of `target`: `i = lowerBound(target)`; it is there if `i < n` and `sorted[i] == target`.
- **Last occurrence** (integers): `lowerBound(target + 1) - 1`, with the same kind of check.
- **Count** of `target`: `lowerBound(target + 1) - lowerBound(target)`.

**Search on the answer.** Template B also works when there is no array, only a range of possible answers and a yes/no test that is false up to some point and true after it. Example: the smallest speed (items per hour) that empties every pile within `hours`, when each hour goes to a single pile.

```java
static int minSpeed(int[] piles, int hours) {
    int lo = 1, hi = Arrays.stream(piles).max().getAsInt();
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (canFinish(piles, mid, hours)) hi = mid;   // mid works: try slower
        else lo = mid + 1;                            // mid fails: must be faster
    }
    return lo;
}

static boolean canFinish(int[] piles, int speed, int hours) {
    long needed = 0;
    for (int p : piles) needed += (p + speed - 1) / speed;   // p / speed, rounded up
    return needed <= hours;
}
```

```python
def min_speed(piles, hours):
    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        needed = sum((p + mid - 1) // mid for p in piles)   # p / mid, rounded up
        if needed <= hours:
            hi = mid                     # mid works: try slower
        else:
            lo = mid + 1                 # mid fails: must be faster
    return lo
```

**Complexity:** O(log n) time and O(1) space for the array versions. Search on the answer costs O(n log m), where m is the size of the answer range.

**Watch out:** Java needs `lo + (hi - lo) / 2`, because `lo + hi` overflows `int` for very large arrays. Python integers do not overflow, so `(lo + hi) // 2` is fine there. The off-by-one rules are in the [README](README.md#7-pattern-binary-search).

## Linked list

```java
class ListNode {
    int val;
    ListNode next;
    ListNode(int val) { this.val = val; }
}

static ListNode reverse(ListNode head) {
    ListNode prev = null;
    while (head != null) {
        ListNode next = head.next;   // save the rest of the list
        head.next = prev;            // turn the link around
        prev = head;                 // move both pointers forward
        head = next;
    }
    return prev;                     // prev is the new head; head is null here
}

static boolean hasCycle(ListNode head) {
    ListNode slow = head, fast = head;
    while (fast != null && fast.next != null) {
        slow = slow.next;
        fast = fast.next.next;
        if (slow == fast) return true;
    }
    return false;
}
```

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def reverse(head):
    prev = None
    while head:
        nxt = head.next                  # save the rest of the list
        head.next = prev                 # turn the link around
        prev = head                      # move both pointers forward
        head = nxt
    return prev                          # prev is the new head; head is None here

def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False
```

The `hasCycle` loop without the `if` finds the **middle**: when `fast` reaches the end, `slow` is halfway.

**Complexity:** O(n) time, O(1) space.

**Watch out:** when you build or edit a list, the first node is a special case. Start from a dummy node placed before the head and return `dummy.next`.

## Trees

Recursive depth-first search (DFS) for the depth, and breadth-first search (BFS) level by level.

```java
class TreeNode {
    int val;
    TreeNode left, right;
    TreeNode(int val) { this.val = val; }
}

static int maxDepth(TreeNode node) {
    if (node == null) return 0;                   // base case first
    return 1 + Math.max(maxDepth(node.left), maxDepth(node.right));
}

static List<List<Integer>> levelOrder(TreeNode root) {
    List<List<Integer>> levels = new ArrayList<>();
    if (root == null) return levels;
    Deque<TreeNode> queue = new ArrayDeque<>();
    queue.add(root);
    while (!queue.isEmpty()) {
        int size = queue.size();                  // number of nodes in this level
        List<Integer> level = new ArrayList<>();
        for (int i = 0; i < size; i++) {
            TreeNode node = queue.poll();
            level.add(node.val);
            if (node.left != null) queue.add(node.left);
            if (node.right != null) queue.add(node.right);
        }
        levels.add(level);
    }
    return levels;
}
```

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def max_depth(node):
    if node is None:                     # base case first
        return 0
    return 1 + max(max_depth(node.left), max_depth(node.right))

def level_order(root):
    levels = []
    if root is None:
        return levels
    queue = deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):      # number of nodes in this level
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        levels.append(level)
    return levels
```

In a binary **search** tree, an in-order traversal (left, node, right) visits the values in sorted order. Many BST questions are this fact.

**Complexity:** O(n) time for both. Space: O(h) for the recursion, where h is the height (log n in a balanced tree, n in the worst case); O(w) for BFS, where w is the widest level.

**Watch out:**

- Java: do not read `queue.size()` in the loop condition. It changes while you add children; read it once before the loop.
- Java: `ArrayDeque` does not accept `null` elements. Check before you add.
- A very deep tree overflows the call stack: `StackOverflowError` in Java, `RecursionError` in Python at about 1000 levels.

## Graphs and grids

Fewest edges from start to target in an unweighted graph, or -1. It is the tree BFS plus a visited set.

```java
static int shortestPath(Map<String, List<String>> graph, String start, String target) {
    Deque<String> queue = new ArrayDeque<>(List.of(start));
    Set<String> visited = new HashSet<>(List.of(start));
    int steps = 0;
    while (!queue.isEmpty()) {
        for (int i = queue.size(); i > 0; i--) {              // one level = one step
            String node = queue.poll();
            if (node.equals(target)) return steps;
            for (String next : graph.getOrDefault(node, List.of())) {
                if (visited.add(next)) queue.add(next);       // mark when you enqueue
            }
        }
        steps++;
    }
    return -1;
}
```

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

In a grid, the neighbours come from a list of directions, and every neighbour needs a bounds check:

```java
static final int[][] DIRECTIONS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

for (int[] d : DIRECTIONS) {
    int nr = r + d[0], nc = c + d[1];
    if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;   // outside the grid
    // use grid[nr][nc]
}
```

```python
for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    nr, nc = r + dr, c + dc
    if 0 <= nr < rows and 0 <= nc < cols:
        ...  # use grid[nr][nc]
```

**Topological sort** orders tasks that have dependencies ("course A before course B"). Kahn's algorithm: start with the nodes that have no incoming edges, remove them, and repeat. If some nodes are never removed, there is a cycle.

**Complexity:** O(V + E) time and O(V) space for V nodes and E edges. For a grid: O(rows × cols) for both.

**Watch out:**

- Python: a negative index is legal, so `grid[-1][c]` silently reads the last row. The bounds check is not optional.
- Python: `queue.pop(0)` on a list is O(n). Use `deque.popleft()`.
- Python: recursive DFS on a large grid hits the recursion limit. Use an explicit stack or queue.

## Heap and top-k

The k largest values, with a min-heap that never holds more than k elements.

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

```python
def k_largest(nums, k):
    heap = []                            # heapq works on a plain list; smallest at heap[0]
    for n in nums:
        heapq.heappush(heap, n)
        if len(heap) > k:
            heapq.heappop(heap)          # drop the smallest of the k + 1
    return heap                          # the right elements, in heap order

heapq.nlargest(k, nums)                  # the library version, sorted from the largest
```

**Complexity:** O(n log k) time and O(k) space. Sorting everything is O(n log n) time.

**Watch out:**

- Iterating over a heap, or printing it, does not give sorted order. Only the head is guaranteed; pop repeatedly to get sorted output.
- Python: `heapq` is a min-heap. For a max-heap, push `-value`, or a tuple `(-priority, item)`. (Python 3.14 added `heappush_max` and friends; negation works on every version.)
- Python: tuples compare element by element. If two priorities are equal, Python compares the items, and that raises `TypeError` when they are not comparable (dicts, for example). Add a counter as the second element.
- Java: a max-heap is `new PriorityQueue<>(Comparator.reverseOrder())`. Do not write the comparator as `(a, b) -> b - a`: subtraction overflows.

## Intervals

Can one person attend every meeting? Meetings are {start, end}. Sort by start, then compare each interval with the previous one.

```java
static boolean canAttendAll(int[][] meetings) {
    int[][] sorted = meetings.clone();                            // do not reorder the caller's array
    Arrays.sort(sorted, (a, b) -> Integer.compare(a[0], b[0]));   // by start
    for (int i = 1; i < sorted.length; i++) {
        if (sorted[i][0] < sorted[i - 1][1]) return false;        // starts before the previous one ends
    }
    return true;
}
```

```python
def can_attend_all(meetings):
    ordered = sorted(meetings)           # by start; a new list, the input is untouched
    for i in range(1, len(ordered)):
        if ordered[i][0] < ordered[i - 1][1]:   # starts before the previous one ends
            return False
    return True
```

**Merging** uses the same loop: keep a result list; if the current interval starts before (or at) the end of the last one in the result, extend that one to `max(last end, current end)`; otherwise append the current interval. It is practice problem 4.

**Complexity:** O(n log n) time for the sort, O(n) space.

**Watch out:** sorting in place reorders the caller's data. Ask whether that is allowed, or copy: `clone()` in Java, `sorted()` in Python.

## Backtracking

All subsets of a list: choose, explore, un-choose.

```java
static List<List<Integer>> subsets(int[] nums) {
    List<List<Integer>> result = new ArrayList<>();
    backtrack(nums, 0, new ArrayList<>(), result);
    return result;
}

static void backtrack(int[] nums, int start, List<Integer> current, List<List<Integer>> result) {
    result.add(new ArrayList<>(current));          // add a copy: current keeps changing
    for (int i = start; i < nums.length; i++) {
        current.add(nums[i]);                      // choose
        backtrack(nums, i + 1, current, result);   // explore
        current.removeLast();                      // un-choose (before Java 21: remove(current.size() - 1))
    }
}
```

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

**Complexity:** O(n · 2ⁿ) for subsets, O(n · n!) for permutations.

**Watch out:** deep recursion. Python stops at about 1000 nested calls (`RecursionError`). Java allows deeper recursion, but it also ends, with `StackOverflowError`.

## Dynamic programming

Climbing stairs: you take 1 or 2 steps at a time; how many ways are there to climb n steps? `ways(n) = ways(n - 1) + ways(n - 2)`, with `ways(0) = ways(1) = 1`.

Bottom-up, a loop from the base cases upwards:

```java
static long climbStairs(int n) {
    long prev = 1, curr = 1;             // ways(0) and ways(1)
    for (int i = 2; i <= n; i++) {
        long next = prev + curr;
        prev = curr;
        curr = next;
    }
    return curr;
}
```

```python
def climb_stairs(n):
    prev, curr = 1, 1                    # ways(0) and ways(1)
    for _ in range(2, n + 1):
        prev, curr = curr, prev + curr
    return curr
```

Top-down, the plain recursion plus a cache (memoisation):

```python
@functools.cache
def ways(n):
    return 1 if n < 2 else ways(n - 1) + ways(n - 2)
```

Without the cache this recursion is O(2ⁿ); with it, O(n). In Java, the cache is an array or a `HashMap` that you check at the top of the method.

Coin change (fewest coins that add up to an amount): `dp[a]` is the fewest coins for amount `a`; `dp[a] = 1 + min(dp[a - coin])` over every coin that fits; `dp[0] = 0`. It is practice problem 8.

**Complexity:** number of states × work per state. Climbing stairs: O(n) time, O(1) space after keeping only the last two values. Coin change: O(amount × coins) time, O(amount) space.

**Watch out:**

- Java: `Integer.MAX_VALUE` as "impossible", then adding 1 to it. It overflows to a negative number and wins every `min`.
- Java: counting problems overflow `int` quickly. Use `long`, and ask about the expected range.
- Python: top-down recursion that goes thousands of levels deep hits the recursion limit. Bottom-up does not.
