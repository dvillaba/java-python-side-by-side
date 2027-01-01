package ch03;

import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Solution 3: Optional chains without isPresent() and get(). */
public final class UserDirectory {

    private final Map<String, User> usersById;

    public UserDirectory(Map<String, User> usersById) {
        this.usersById = Map.copyOf(usersById);
    }

    public Optional<String> findCity(String userId) {
        return Optional.ofNullable(usersById.get(userId)) // Map.get returns null when absent
                .map(User::address)                       // a mapper that returns null gives empty
                .map(Address::city)
                .map(String::strip)
                .filter(city -> !city.isEmpty());
    }

    public String cityOrDefault(String userId, String fallback) {
        // orElse is fine for a value that already exists; use orElseGet when the fallback
        // is expensive to compute, because the argument of orElse is always evaluated
        return findCity(userId).orElse(fallback);
    }

    public Optional<String> firstKnownCity(List<String> userIds) {
        return userIds.stream()
                .map(this::findCity)
                .flatMap(Optional::stream) // Optional.stream (Java 9): zero or one element
                .findFirst();              // lazy: stops at the first id that has a city
    }
}
