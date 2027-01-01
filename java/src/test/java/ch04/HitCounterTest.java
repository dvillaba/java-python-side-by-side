package ch04;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

@Timeout(30)
class HitCounterTest {

    private static final int THREADS = 8;
    private static final int HITS_PER_THREAD = 25_000;
    private static final List<String> KEYS = List.of("/home", "/search", "/cart", "/checkout");

    @Test
    void countsHitsPerKey() {
        HitCounter counter = new HitCounter();
        counter.hit("/home");
        counter.hit("/home");
        counter.hit("/search");

        assertThat(counter.count("/home")).isEqualTo(2);
        assertThat(counter.count("/search")).isEqualTo(1);
    }

    @Test
    void unknownKeyHasZeroHits() {
        assertThat(new HitCounter().count("/never-visited")).isZero();
    }

    @Test
    void totalIsTheSumOverAllKeys() {
        HitCounter counter = new HitCounter();
        assertThat(counter.total()).isZero();

        counter.hit("/home");
        counter.hit("/home");
        counter.hit("/search");

        assertThat(counter.total()).isEqualTo(3);
    }

    @Test
    void noHitIsLostWhenManyThreadsHitTheSameKeys() throws Exception {
        HitCounter counter = new HitCounter();

        // Every thread hits each of the four keys 25 000 times.
        runInManyThreads(() -> {
            for (int i = 0; i < HITS_PER_THREAD; i++) {
                for (String key : KEYS) {
                    counter.hit(key);
                }
            }
        });

        for (String key : KEYS) {
            assertThat(counter.count(key)).as("hits for %s", key).isEqualTo((long) THREADS * HITS_PER_THREAD);
        }
    }

    @Test
    void totalCanBeReadWhileOtherThreadsAreWriting() throws Exception {
        HitCounter counter = new HitCounter();

        runInManyThreads(() -> {
            for (int i = 0; i < HITS_PER_THREAD; i++) {
                counter.hit(KEYS.get(i % KEYS.size()));
                if (i % 1_000 == 0) {
                    counter.total(); // must not throw and must not block the writers for long
                }
            }
        });

        assertThat(counter.total()).isEqualTo((long) THREADS * HITS_PER_THREAD);
    }

    /**
     * Runs the task in THREADS threads that all start at the same moment, and waits for them.
     * The latch matters: without it the first thread could finish before the last one starts,
     * and the test would prove nothing.
     */
    private static void runInManyThreads(Runnable task) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(THREADS);
        CountDownLatch ready = new CountDownLatch(THREADS);
        CountDownLatch start = new CountDownLatch(1);
        try {
            List<Future<?>> futures = new ArrayList<>();
            for (int t = 0; t < THREADS; t++) {
                futures.add(pool.submit(() -> {
                    ready.countDown();
                    start.await();
                    task.run();
                    return null;
                }));
            }
            assertThat(ready.await(5, TimeUnit.SECONDS)).isTrue();
            start.countDown();
            for (Future<?> future : futures) {
                future.get(20, TimeUnit.SECONDS); // rethrows anything a worker threw
            }
        } finally {
            pool.shutdownNow();
        }
    }
}
