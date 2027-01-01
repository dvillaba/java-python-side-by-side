# Interview questions · Live-coding patterns and Big-O

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

Most of a live-coding round is the problem itself, but these questions come before, during and after it.

### 1. How do you approach a problem you have not seen before?

I restate it and ask about the input: size, duplicates, empty input, what to return when there is no answer. I write one normal example and one edge case, describe the brute force and its cost, and then look for the bottleneck to remove. I only start coding when the interviewer agrees with the approach, and I test by hand before I say it is done.

**Follow-up:** What if you cannot find anything better than the brute force? I say so, code the brute force cleanly, and keep looking for the improvement while I test it. A working O(n²) solution scores more than an unfinished O(n) one.

### 2. What is the time and space complexity of your solution?

I count how many times the input is visited and what each visit costs, including the built-in calls: a `contains` on a list or a slice inside the loop is a hidden O(n). For space I count the extra structures and the recursion depth, not the input itself.

**Follow-up:** Can you do it with less memory? Typical trades: sort in place and use two pointers instead of a hash map (O(1) space, O(n log n) time), or keep only the last values of a DP table.

### 3. What is the complexity of a lookup in a `HashMap` or a `dict`, and when is it worse?

O(1) on average: the hash code selects a bucket directly. It degrades when many keys land in the same bucket, for example with a poor `hashCode`. In the worst case a Python `dict` lookup is O(n); in Java, since version 8, a large bucket becomes a balanced tree, so the worst case is O(log n).

**Follow-up:** And `x in list`? O(n): it compares element by element. If I need many membership tests, I build a set first.

### 4. What does "amortised O(1)" mean for appending to an `ArrayList` or a Python list?

Most appends write into free space in the underlying array, which is O(1). When the array is full, it is copied into a bigger one, which is O(n), but the capacity grows by a constant factor, so those copies are rare. Averaged over many appends, the cost per append is constant.

**Follow-up:** Is inserting at the front also amortised O(1)? No. Every insert at index 0 shifts all the elements: O(n) each time. Use `ArrayDeque` or `collections.deque`.

### 5. The array is sorted. Does that change your solution?

Yes, sorted input is a strong hint. I can find a value or a boundary with binary search in O(log n), or use two pointers from both ends to find pairs in O(n) time and O(1) space, where the unsorted version needs a hash map.

**Follow-up:** Is it worth sorting an unsorted input first? Often: O(n log n) is still much better than O(n²). But sorting loses the original positions and, unless I copy, changes the caller's data.

### 6. How do you write a binary search without an off-by-one error?

I pick one template and never mix them. For an exact match: closed range, `while (lo <= hi)`, and both moves skip `mid`. For a boundary, such as the first position of a value: `hi` starts at the length, `while (lo < hi)`, `lo = mid + 1` or `hi = mid`, and `lo` is the answer. Then I trace an empty array, one element and two elements.

**Follow-up:** Why `lo + (hi - lo) / 2`? In Java `lo + hi` can overflow `int` on a very large array and give a negative index. Python integers do not overflow.

**Follow-up:** When can the loop run forever? When an iteration does not shrink the range: `lo = mid` with `mid` rounded down and two elements left.

### 7. How do you recognise a sliding-window problem?

The statement asks for the best contiguous subarray or substring under a condition, and adding an element on the right or removing one on the left updates the condition in O(1). Then each element enters the window once and leaves once, so the total is O(n) although there is a loop inside a loop.

**Follow-up:** When does it not work? When shrinking the window does not move the condition in one direction, for example a target sum with negative numbers. Then I use prefix sums with a hash map.

### 8. BFS or DFS: when do you use each?

BFS visits nodes in order of distance, so it gives the shortest path when all edges cost the same, and it is the natural choice for "level by level". DFS goes deep first; it is enough for reachability, counting connected groups and detecting cycles, and the recursive form is shorter to write. Both are O(V + E) and both need a visited set on a graph.

**Follow-up:** What is the risk of recursive DFS? Stack depth. Python raises `RecursionError` at about 1000 nested calls and Java throws `StackOverflowError` on very deep recursion, so for large inputs I use an explicit stack.

### 9. Why a heap for "top k" instead of sorting?

Sorting everything is O(n log n). A heap that never holds more than k elements is O(n log k) time and O(k) memory, which matters when k is small and n is large, or when the data arrives as a stream. For the k largest I keep a min-heap, because the element to discard is always the smallest of those I hold.

**Follow-up:** How do you get a max-heap? Java: `new PriorityQueue<>(Comparator.reverseOrder())`. Python: `heapq` is a min-heap, so I push negated values or `(-priority, item)` tuples.

### 10. What is dynamic programming?

A way to solve a problem whose answer is built from answers to smaller versions of itself, when the same smaller versions are needed many times. I define the state, write the recurrence and the base cases, and store each result once. Top-down is recursion with a cache; bottom-up fills a table in a loop.

**Follow-up:** Why not greedy? Greedy takes the best local choice and never reconsiders. For coins `[1, 3, 4]` and amount 6 it gives `4 + 1 + 1`, but `3 + 3` is better.

**Follow-up:** Top-down or bottom-up? The same complexity. Top-down is closer to the recurrence and computes only the states it needs; bottom-up has no recursion depth problem and makes it easy to keep only the last rows.

### 11. Is the sort you called stable, and why would that matter?

A stable sort keeps elements that compare as equal in their original order. Python's `sorted` and `list.sort` are stable, and so are Java's `List.sort`, `Collections.sort` and `Arrays.sort` on objects. It matters when I sort by one key after another, or when the tests expect ties in input order.

**Follow-up:** And `Arrays.sort` on an `int[]`? It uses a quicksort variant that is not stable, which does not matter for primitives: equal values are indistinguishable.

### 12. Does your function modify its input?

I should know the answer before I am asked. Sorting in place, marking visited cells in the grid, or popping from the list I was given all change the caller's data. I ask at the start whether that is allowed; if it is not, I copy, and I say that the copy costs O(n) memory.

### 13. How do you test your code when you cannot run it?

I trace my example by hand, writing the value of each variable as it changes, and I read what the code does, not what I meant to write. Then I go through the edge cases: empty input, one element, duplicates, no answer, and the boundaries of each loop.

**Follow-up:** You found a bug while tracing. What now? I say what the bug is, fix it, and trace that case again. Finding your own bug is a good sign to the interviewer, not a bad one.

### 14. You may use an AI assistant in this round. How do you use it?

I still clarify the problem and choose the approach myself, and I tell the interviewer what I am going to ask for and why. I ask for a small, specific piece, read every line, and verify it: edge cases, the complexity it claims, whether it changes the input. I am responsible for the code, whoever typed it.

**Follow-up:** What do assistants get wrong in these problems? Hidden O(n) calls in a loop under an "O(n)" claim, boundaries in binary search, missing empty-input cases, recursion that is too deep for Python, and functions that silently modify their arguments.
