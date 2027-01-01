package ch03;

import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Exercise 3: Optional chains. Do not call isPresent(), isEmpty() or get(), and do not
 * write "== null": use ofNullable, map, filter, flatMap, orElse and friends.
 */
public final class UserDirectory {

    private final Map<String, User> usersById;

    public UserDirectory(Map<String, User> usersById) {
        this.usersById = Map.copyOf(usersById);
    }

    /**
     * The city of the user with that id, without leading or trailing whitespace.
     *
     * <p>Empty when there is no user with that id, when the user has no address (null), or
     * when the city is null or blank.
     */
    public Optional<String> findCity(String userId) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /** The city as returned by {@link #findCity}, or the fallback when there is none. */
    public String cityOrDefault(String userId, String fallback) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * The city of the first id in the list for which {@link #findCity} finds one, or empty
     * when none of them has a city.
     */
    public Optional<String> firstKnownCity(List<String> userIds) {
        // TODO: a stream of ids, and Optional::stream to drop the empty results
        throw new UnsupportedOperationException("TODO");
    }
}
