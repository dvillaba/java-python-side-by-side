package ch04;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.CompletableFuture;

/**
 * Exercise 2: combine two asynchronous calls with CompletableFuture.
 *
 * <p>A profile page needs the user's name (required) and a list of recommendations (nice to
 * have). Each comes from a remote service that returns a CompletableFuture.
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

    /**
     * Loads the profile of a user without blocking the calling thread.
     *
     * <ul>
     *   <li>Both remote calls are started immediately, each exactly once. Do not wait for the
     *       name before you ask for the recommendations.</li>
     *   <li>This method returns at once. It never calls {@code get()} or {@code join()}.</li>
     *   <li>When both calls succeed, the returned future completes with
     *       {@code new Profile(name, recommendations)}.</li>
     *   <li>Fallback: if the recommendation call fails, or has not completed within
     *       {@code recommendationTimeout}, the profile is built with an empty list instead.</li>
     *   <li>If the name call fails, the returned future completes exceptionally, and the
     *       original exception is the cause that {@code get()} reports.</li>
     * </ul>
     */
    public CompletableFuture<Profile> load(long userId) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
