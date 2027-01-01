package ch04;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.List;
import java.util.Set;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.Function;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

/** "Blocking" is simulated with latches, so the tests are exact and need no sleeps. */
@Timeout(15)
class ParallelFetcherTest {

    @Test
    void returnsResultsInInputOrderEvenWhenLaterCallsFinishFirst() {
        int n = 5;
        CountDownLatch[] finished = new CountDownLatch[n];
        for (int i = 0; i < n; i++) {
            finished[i] = new CountDownLatch(1);
        }
        // Call i returns only after call i + 1 has returned: they finish in reverse order.
        Function<Integer, String> fetch = i -> {
            if (i < n - 1) {
                await(finished[i + 1], "call %d is waiting for call %d: are the calls sequential?".formatted(i, i + 1));
            }
            finished[i].countDown();
            return "result-" + i;
        };

        List<String> results = ParallelFetcher.fetchAll(List.of(0, 1, 2, 3, 4), fetch);

        assertThat(results).containsExactly("result-0", "result-1", "result-2", "result-3", "result-4");
    }

    @Test
    void runsEveryCallInItsOwnVirtualThreadAtTheSameTime() {
        int n = 500;
        CountDownLatch allInFlight = new CountDownLatch(n);
        AtomicBoolean gaveUpWaiting = new AtomicBoolean();
        Set<Thread> threads = ConcurrentHashMap.newKeySet();
        // No call returns before all 500 have started.
        Function<Integer, Integer> fetch = i -> {
            threads.add(Thread.currentThread());
            allInFlight.countDown();
            try {
                if (!allInFlight.await(3, TimeUnit.SECONDS)) {
                    gaveUpWaiting.set(true);
                    while (allInFlight.getCount() > 0) {
                        allInFlight.countDown(); // let the other calls through, so the test fails fast
                    }
                }
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                gaveUpWaiting.set(true);
            }
            return i * 2;
        };
        List<Integer> inputs = IntStream.range(0, n).boxed().toList();

        List<Integer> results = ParallelFetcher.fetchAll(inputs, fetch);

        assertThat(gaveUpWaiting).as("some calls waited in vain for the others to start").isFalse();
        assertThat(results).containsExactlyElementsOf(inputs.stream().map(i -> i * 2).toList());
        assertThat(threads).hasSize(n).allMatch(Thread::isVirtual, "is a virtual thread");
    }

    @Test
    void emptyInputGivesEmptyList() {
        assertThat(ParallelFetcher.fetchAll(List.<Integer>of(), i -> i)).isEmpty();
    }

    @Test
    void aFailingCallIsReportedWithItsOriginalExceptionAsCause() {
        IllegalStateException failure = new IllegalStateException("service is down");
        Function<Integer, Integer> fetch = i -> {
            if (i == 2) {
                throw failure;
            }
            return i;
        };

        assertThatThrownBy(() -> ParallelFetcher.fetchAll(List.of(1, 2, 3), fetch))
                .isInstanceOf(CompletionException.class)
                .cause()
                .isSameAs(failure);
    }

    private static void await(CountDownLatch latch, String messageOnTimeout) {
        try {
            if (!latch.await(3, TimeUnit.SECONDS)) {
                throw new IllegalStateException(messageOnTimeout);
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(e);
        }
    }
}
