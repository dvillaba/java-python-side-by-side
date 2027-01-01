package ch02;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Set;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;

class GenericsTest {

    private static final Comparator<Number> BY_DOUBLE_VALUE =
            Comparator.comparingDouble(Number::doubleValue);

    @Test
    void maxWithNaturalOrder() {
        assertThat(Generics.max(List.of(3, 9, 4), Comparator.naturalOrder())).isEqualTo(9);
        assertThat(Generics.max(Set.of("kiwi"), Comparator.naturalOrder())).isEqualTo("kiwi");
    }

    @Test
    void maxAcceptsAComparatorOfASupertype() {
        List<Integer> integers = List.of(3, 9, 4);

        // Comparator<Number> used for integers: this is "? super T"
        Integer largest = Generics.max(integers, BY_DOUBLE_VALUE);

        assertThat(largest).isEqualTo(9);
    }

    @Test
    void maxAcceptsACollectionOfASubtype() {
        List<Integer> integers = List.of(3, 9, 4);

        // T is Number, the collection holds integers: this is "? extends T"
        Number largest = Generics.<Number>max(integers, BY_DOUBLE_VALUE);

        assertThat(largest).isEqualTo(9);
    }

    @Test
    void maxReturnsTheFirstOfSeveralEqualElements() {
        Comparator<Object> byTextLength = Comparator.comparingInt(o -> o.toString().length());

        assertThat(Generics.max(List.of("bb", "a", "cc", "dd"), byTextLength)).isEqualTo("bb");
    }

    @Test
    void maxOfEmptyCollectionThrows() {
        assertThatThrownBy(() -> Generics.max(List.<String>of(), Comparator.naturalOrder()))
                .isInstanceOf(NoSuchElementException.class);
    }

    @Test
    void copyIfCopiesMatchingElementsInOrderAndReturnsTheCount() {
        List<Integer> source = List.of(5, -1, 8, -3, 2);
        List<Integer> destination = new ArrayList<>();

        int copied = Generics.copyIf(source, destination, n -> n > 0);

        assertThat(copied).isEqualTo(3);
        assertThat(destination).containsExactly(5, 8, 2);
    }

    @Test
    void copyIfAcceptsAWiderDestinationAndAWiderPredicate() {
        List<Integer> integers = List.of(1, 2, 3, 4);
        List<Number> numbers = new ArrayList<>(List.of(0.5));
        List<Object> objects = new ArrayList<>();
        Predicate<Number> isEven = n -> n.intValue() % 2 == 0;
        Predicate<Object> always = o -> true;

        assertThat(Generics.copyIf(integers, numbers, isEven)).isEqualTo(2);
        assertThat(Generics.copyIf(integers, objects, always)).isEqualTo(4);

        assertThat(numbers).containsExactly(0.5, 2, 4);
        assertThat(objects).containsExactly(1, 2, 3, 4);
    }

    @Test
    void copyIfWithNoMatchesAddsNothing() {
        List<String> destination = new ArrayList<>(List.of("kept"));

        int copied = Generics.copyIf(List.of("a", "b"), destination, String::isEmpty);

        assertThat(copied).isZero();
        assertThat(destination).containsExactly("kept");
    }
}
