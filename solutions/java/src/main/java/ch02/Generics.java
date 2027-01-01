package ch02;

import java.util.Collection;
import java.util.Comparator;
import java.util.Iterator;
import java.util.NoSuchElementException;
import java.util.function.Predicate;

/**
 * Solution 3: generic methods with bounded wildcards.
 *
 * <p>Interview points (PECS): a parameter you only READ T values from is a producer, so
 * {@code ? extends T}. A parameter you only GIVE T values to is a consumer, so
 * {@code ? super T}. The JDK does the same: see Collections.max and Collections.copy.
 */
public final class Generics {

    private Generics() {
    }

    public static <T> T max(Collection<? extends T> items, Comparator<? super T> comparator) {
        Iterator<? extends T> iterator = items.iterator();
        if (!iterator.hasNext()) {
            throw new NoSuchElementException("items is empty");
        }
        // reading from "? extends T" gives a T
        T best = iterator.next();
        while (iterator.hasNext()) {
            T candidate = iterator.next();
            // strictly greater, so the first of several equal elements wins
            if (comparator.compare(candidate, best) > 0) {
                best = candidate;
            }
        }
        return best;
    }

    public static <T> int copyIf(
            Collection<? extends T> source,
            Collection<? super T> destination,
            Predicate<? super T> condition) {
        int copied = 0;
        for (T item : source) {
            if (condition.test(item)) {
                // writing a T into "? super T" is always safe
                destination.add(item);
                copied++;
            }
        }
        return copied;
    }
}
