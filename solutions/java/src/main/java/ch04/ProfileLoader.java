package ch04;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

/**
 * Solution 2: combine two asynchronous calls with CompletableFuture.
 *
 * <p>Interview points: thenCombine for two independent futures (thenCompose is for a call that
 * needs the result of the previous one), a fallback that is scoped to the optional call only,
 * and no get()/join() on the way.
 */
public final class ProfileLoader {

    /** Remote call for the display name of a user. */
    public interface NameClient {
        CompletableFuture<String> fetchName(long userId);
    }

    /** Remote call for the recommendations of a user. Slow and unreliable. */
    public interface RecommendationClient {
        CompletableFuture<List<String>> fetchRecommendations(long userId);
    }

    private final NameClient nameClient;
    private final RecommendationClient recommendationClient;
    private final Duration recommendationTimeout;

    public ProfileLoader(
            NameClient nameClient, RecommendationClient recommendationClient, Duration recommendationTimeout) {
        this.nameClient = nameClient;
        this.recommendationClient = recommendationClient;
        this.recommendationTimeout = recommendationTimeout;
    }

    public CompletableFuture<Profile> load(long userId) {
        // Start both calls before waiting for anything: they run concurrently.
        CompletableFuture<String> name = nameClient.fetchName(userId);

        CompletableFuture<List<String>> recommendations = recommendationClient.fetchRecommendations(userId)
                // copy(): orTimeout completes the future it is called on, and that future
                // belongs to the client. The copy is ours.
                .copy()
                // After the timeout the future fails with TimeoutException (since Java 9) ...
                .orTimeout(recommendationTimeout.toMillis(), TimeUnit.MILLISECONDS)
                // ... and exceptionally turns any failure, timeout included, into the fallback.
                .exceptionally(failure -> List.of());

        // thenCombine waits for both without blocking a thread. If name fails, the result fails:
        // there is no fallback on that branch, on purpose.
        return name.thenCombine(recommendations, Profile::new);
    }
}
