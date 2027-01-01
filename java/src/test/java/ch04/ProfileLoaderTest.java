package ch04;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import org.junit.jupiter.api.Timeout.ThreadMode;

/**
 * The remote services are replaced by futures that the test completes by hand, so every test
 * decides exactly when and how each call finishes. No sleeps, no real threads.
 */
@Timeout(value = 3, unit = TimeUnit.SECONDS, threadMode = ThreadMode.SEPARATE_THREAD)
class ProfileLoaderTest {

    private static final Duration LONG_TIMEOUT = Duration.ofSeconds(30);

    private final CompletableFuture<String> name = new CompletableFuture<>();
    private final CompletableFuture<List<String>> recommendations = new CompletableFuture<>();
    private final AtomicInteger nameCalls = new AtomicInteger();
    private final AtomicInteger recommendationCalls = new AtomicInteger();

    private ProfileLoader loaderWithTimeout(Duration timeout) {
        return new ProfileLoader(
                userId -> {
                    nameCalls.incrementAndGet();
                    return name;
                },
                userId -> {
                    recommendationCalls.incrementAndGet();
                    return recommendations;
                },
                timeout);
    }

    @Test
    void combinesBothResults() throws Exception {
        CompletableFuture<Profile> profile = loaderWithTimeout(LONG_TIMEOUT).load(1L);

        recommendations.complete(List.of("Clean Code", "Effective Java"));
        name.complete("Ana");

        assertThat(profile.get(1, TimeUnit.SECONDS))
                .isEqualTo(new Profile("Ana", List.of("Clean Code", "Effective Java")));
    }

    @Test
    void startsBothCallsAtOnceAndDoesNotBlock() {
        // Neither remote call has answered yet.
        CompletableFuture<Profile> profile = loaderWithTimeout(LONG_TIMEOUT).load(1L);

        assertThat(profile).isNotDone();
        assertThat(nameCalls).as("calls to the name service").hasValue(1);
        assertThat(recommendationCalls).as("calls to the recommendation service").hasValue(1);

        name.complete("Ana");
        assertThat(profile).as("still waiting for the recommendations").isNotDone();

        recommendations.complete(List.of("Clean Code"));
        assertThat(profile).isCompletedWithValue(new Profile("Ana", List.of("Clean Code")));
        assertThat(nameCalls).as("calls to the name service").hasValue(1);
        assertThat(recommendationCalls).as("calls to the recommendation service").hasValue(1);
    }

    @Test
    void usesAnEmptyListWhenRecommendationsFail() throws Exception {
        CompletableFuture<Profile> profile = loaderWithTimeout(LONG_TIMEOUT).load(1L);

        recommendations.completeExceptionally(new IllegalStateException("recommendation service is down"));
        name.complete("Ana");

        assertThat(profile.get(1, TimeUnit.SECONDS)).isEqualTo(new Profile("Ana", List.of()));
    }

    @Test
    void usesAnEmptyListWhenRecommendationsAreTooSlow() throws Exception {
        CompletableFuture<Profile> profile = loaderWithTimeout(Duration.ofMillis(50)).load(1L);

        name.complete("Ana");
        // The recommendations never arrive. The profile must complete anyway, after about 50 ms.

        assertThat(profile.get(2, TimeUnit.SECONDS)).isEqualTo(new Profile("Ana", List.of()));
    }

    @Test
    void failsWhenTheNameCallFails() {
        IllegalStateException failure = new IllegalStateException("user service is down");
        CompletableFuture<Profile> profile = loaderWithTimeout(LONG_TIMEOUT).load(1L);

        recommendations.complete(List.of("Clean Code"));
        name.completeExceptionally(failure);

        assertThatThrownBy(() -> profile.get(1, TimeUnit.SECONDS))
                .isInstanceOf(ExecutionException.class)
                .cause()
                .isSameAs(failure);
    }
}
