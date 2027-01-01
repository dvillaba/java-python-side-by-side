package ch03;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class UserDirectoryTest {

    private final UserDirectory directory = new UserDirectory(Map.of(
            "u1", new User("Ana", new Address("Gran Via 1", "Madrid")),
            "u2", new User("Ben", null),
            "u3", new User("Cleo", new Address("Unknown street", null)),
            "u4", new User("Dan", new Address("Main St 5", "   ")),
            "u5", new User("Eva", new Address("Rua Augusta 9", "  Lisbon "))));

    @Test
    void findsTheCity() {
        assertThat(directory.findCity("u1")).contains("Madrid");
    }

    @Test
    void stripsWhitespaceAroundTheCity() {
        assertThat(directory.findCity("u5")).contains("Lisbon");
    }

    @Test
    void emptyWhenUserIsUnknown() {
        assertThat(directory.findCity("nobody")).isEmpty();
    }

    @Test
    void emptyWhenAddressOrCityIsMissing() {
        assertThat(directory.findCity("u2")).isEmpty();
        assertThat(directory.findCity("u3")).isEmpty();
        assertThat(directory.findCity("u4")).isEmpty();
    }

    @Test
    void cityOrDefaultUsesTheFallbackOnlyWhenNeeded() {
        assertThat(directory.cityOrDefault("u1", "unknown")).isEqualTo("Madrid");
        assertThat(directory.cityOrDefault("u2", "unknown")).isEqualTo("unknown");
        assertThat(directory.cityOrDefault("nobody", "unknown")).isEqualTo("unknown");
    }

    @Test
    void firstKnownCitySkipsUsersWithoutCity() {
        assertThat(directory.firstKnownCity(List.of("nobody", "u2", "u4", "u5", "u1"))).contains("Lisbon");
    }

    @Test
    void firstKnownCityIsEmptyWhenNobodyHasOne() {
        assertThat(directory.firstKnownCity(List.of("u2", "u3"))).isEmpty();
        assertThat(directory.firstKnownCity(List.of())).isEmpty();
    }
}
