package ch02;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.List;
import org.junit.jupiter.api.Test;

class LruCacheTest {

    @Test
    void returnsWhatWasPut() {
        LruCache<String, Integer> cache = new LruCache<>(2);
        cache.put("a", 1);

        assertThat(cache.get("a")).contains(1);
        assertThat(cache.get("missing")).isEmpty();
        assertThat(cache.size()).isEqualTo(1);
    }

    @Test
    void evictsTheLeastRecentlyUsedEntryWhenFull() {
        LruCache<String, Integer> cache = new LruCache<>(2);
        cache.put("a", 1);
        cache.put("b", 2);
        cache.put("c", 3);

        assertThat(cache.get("a")).isEmpty();
        assertThat(cache.get("b")).contains(2);
        assertThat(cache.get("c")).contains(3);
        assertThat(cache.size()).isEqualTo(2);
    }

    @Test
    void getCountsAsUse() {
        LruCache<String, Integer> cache = new LruCache<>(2);
        cache.put("a", 1);
        cache.put("b", 2);
        cache.get("a");
        cache.put("c", 3);

        assertThat(cache.get("b")).isEmpty();
        assertThat(cache.get("a")).contains(1);
        assertThat(cache.get("c")).contains(3);
    }

    @Test
    void putOnExistingKeyReplacesTheValueAndCountsAsUse() {
        LruCache<String, Integer> cache = new LruCache<>(2);
        cache.put("a", 1);
        cache.put("b", 2);
        cache.put("a", 10);

        assertThat(cache.size()).isEqualTo(2);
        assertThat(cache.keys()).containsExactly("b", "a");

        cache.put("c", 3);

        assertThat(cache.get("b")).isEmpty();
        assertThat(cache.get("a")).contains(10);
    }

    @Test
    void keysAreOrderedFromLeastToMostRecentlyUsed() {
        LruCache<String, Integer> cache = new LruCache<>(3);
        cache.put("a", 1);
        cache.put("b", 2);
        cache.put("c", 3);
        cache.get("a");

        assertThat(cache.keys()).containsExactly("b", "c", "a");
    }

    @Test
    void keysIsAnUnmodifiableCopyAndDoesNotCountAsUse() {
        LruCache<String, Integer> cache = new LruCache<>(2);
        cache.put("a", 1);
        cache.put("b", 2);

        List<String> keys = cache.keys();
        assertThatThrownBy(() -> keys.add("x")).isInstanceOf(UnsupportedOperationException.class);

        cache.put("c", 3);

        assertThat(keys).containsExactly("a", "b");
        assertThat(cache.keys()).containsExactly("b", "c");
    }

    @Test
    void capacityOneKeepsOnlyTheLastEntry() {
        LruCache<Integer, String> cache = new LruCache<>(1);
        cache.put(1, "one");
        cache.put(2, "two");

        assertThat(cache.get(1)).isEmpty();
        assertThat(cache.get(2)).contains("two");
        assertThat(cache.size()).isEqualTo(1);
    }

    @Test
    void staysWithinCapacityUnderManyOperations() {
        LruCache<Integer, Integer> cache = new LruCache<>(100);
        for (int i = 0; i < 10_000; i++) {
            cache.put(i, i * 2);
        }

        assertThat(cache.size()).isEqualTo(100);
        assertThat(cache.get(9_999)).contains(19_998);
        assertThat(cache.get(9_900)).contains(19_800);
        assertThat(cache.get(9_899)).isEmpty();
    }

    @Test
    void rejectsZeroOrNegativeCapacity() {
        assertThatThrownBy(() -> new LruCache<String, String>(0))
                .isInstanceOf(IllegalArgumentException.class);
        assertThatThrownBy(() -> new LruCache<String, String>(-1))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
