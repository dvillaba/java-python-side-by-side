package ch02;

import java.util.Collection;
import java.util.Comparator;
import java.util.function.Predicate;

/**
 * Exercise 3: generic methods with bounded wildcards (PECS: producer extends, consumer super).
 *
 * <p>The signatures are given, because the tests must compile. Before you write the bodies,
 * explain aloud why each wildcard is there. Then remove one wildcard and see which test
 * stops compiling.
 */
public final class Generics {

    private Generics() {
    }

    /**
     * Returns the largest element according to the comparator. If several elements are
     * equally large, returns the first of them in iteration order.
     *
     * <p>{@code items} produces T values, so it is {@code ? extends T}. The comparator
     * consumes T values, so it is {@code ? super T}: a {@code Comparator<Number>} can
     * compare integers.
     *
     * @throws java.util.NoSuchElementException if items is empty
     */
    public static <T> T max(Collection<? extends T> items, Comparator<? super T> comparator) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * Adds to {@code destination} every element of {@code source} that matches the condition,
     * in iteration order, and returns how many elements were added. The source is not changed
     * and the elements already in the destination stay there.
     */
    public static <T> int copyIf(
            Collection<? extends T> source,
            Collection<? super T> destination,
            Predicate<? super T> condition) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
