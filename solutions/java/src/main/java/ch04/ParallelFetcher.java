package ch04;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletionException;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.function.Function;

/**
 * Solution 3: run blocking calls in parallel on virtual threads.
 *
 * <p>Interview points: one new virtual thread per task and no pool, results collected from the
 * futures in submission order, the executor closed with try-with-resources, and
 * InterruptedException handled by restoring the interrupt flag.
 */
public final class ParallelFetcher {

    private ParallelFetcher() {
    }

    public static <T, R> List<R> fetchAll(List<T> inputs, Function<? super T, ? extends R> fetch) {
        // Virtual threads are cheap, so there is nothing to pool: this executor starts a new one
        // for every task. ExecutorService is AutoCloseable since Java 19; close() waits for the
        // submitted tasks, so no thread outlives this method.
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            List<Future<R>> futures = new ArrayList<>(inputs.size());
            for (T input : inputs) {
                futures.add(executor.submit(() -> fetch.apply(input)));
            }

            // The futures are in input order, so the results are too. get() blocks this thread,
            // but the calls are already running at the same time.
            List<R> results = new ArrayList<>(futures.size());
            for (Future<R> future : futures) {
                results.add(future.get());
            }
            return results;
        } catch (ExecutionException e) {
            // ExecutionException is only a wrapper: the real failure is its cause.
            throw new CompletionException(e.getCause());
        } catch (InterruptedException e) {
            // Never swallow an interrupt: set the flag again so that callers can see it.
            Thread.currentThread().interrupt();
            throw new CompletionException(e);
        }
    }
}
