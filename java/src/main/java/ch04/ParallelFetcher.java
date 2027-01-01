package ch04;

import java.util.List;
import java.util.function.Function;

/** Exercise 3: run blocking calls in parallel on virtual threads. */
public final class ParallelFetcher {

    private ParallelFetcher() {
    }

    /**
     * Calls {@code fetch} once for every input and returns the results in the order of the inputs.
     *
     * <p>{@code fetch} is a blocking call (think of an HTTP request or a JDBC query), so calling
     * it in a loop would take the sum of all the waiting times.
     *
     * <ul>
     *   <li>Every call runs in its own virtual thread, and all calls are in flight at the same
     *       time: 500 inputs mean 500 concurrent calls, with no pool that limits them.</li>
     *   <li>{@code result.get(i)} is the result for {@code inputs.get(i)}, whichever call
     *       finishes first.</li>
     *   <li>An empty input list gives an empty list.</li>
     *   <li>If a call throws, this method throws a {@link java.util.concurrent.CompletionException}
     *       whose cause is the exception thrown by that call.</li>
     *   <li>When this method returns or throws, no thread that it started is still running.</li>
     * </ul>
     */
    public static <T, R> List<R> fetchAll(List<T> inputs, Function<? super T, ? extends R> fetch) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
