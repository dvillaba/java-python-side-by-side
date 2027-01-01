package ch12;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

/**
 * Solution 6: the k most frequent words. Pattern: count with a hash map, then a heap of size k.
 *
 * <p>Time O(n + m log k), where n is the number of words and m the number of different words.
 * Space O(m) for the counts plus O(k) for the heap.
 *
 * <p>Sorting all m entries is O(n + m log m) and is a perfectly good first answer; the heap
 * wins when k is much smaller than m.
 */
public final class TopKFrequent {

    private TopKFrequent() {
    }

    public static List<String> topK(List<String> words, int k) {
        Map<String, Integer> counts = new HashMap<>();
        for (String word : words) {
            counts.merge(word, 1, Integer::sum);
        }

        // The heap keeps the k best entries seen so far, with the WORST of them at the head,
        // because the head is the one poll() removes. Worst = lowest count; for equal counts,
        // the word that comes later in the alphabet.
        Comparator<Map.Entry<String, Integer>> worstFirst = (a, b) -> {
            int byCount = Integer.compare(a.getValue(), b.getValue());
            return byCount != 0 ? byCount : b.getKey().compareTo(a.getKey());
        };
        PriorityQueue<Map.Entry<String, Integer>> heap = new PriorityQueue<>(worstFirst);
        for (Map.Entry<String, Integer> entry : counts.entrySet()) {
            heap.offer(entry);
            if (heap.size() > k) {
                heap.poll();
            }
        }

        // poll() returns worst to best, so fill the list and reverse it
        List<String> result = new ArrayList<>();
        while (!heap.isEmpty()) {
            result.add(heap.poll().getKey());
        }
        Collections.reverse(result);
        return result;
    }
}
