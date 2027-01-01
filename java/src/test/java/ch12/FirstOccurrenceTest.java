package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class FirstOccurrenceTest {

    @Test
    void findsTheFirstOfSeveralDuplicates() {
        assertThat(FirstOccurrence.indexOf(new int[] {1, 2, 2, 2, 3}, 2)).isEqualTo(1);
    }

    @Test
    void findsValuesWithoutDuplicates() {
        int[] sorted = {1, 3, 5, 7, 9};
        assertThat(FirstOccurrence.indexOf(sorted, 1)).isEqualTo(0);
        assertThat(FirstOccurrence.indexOf(sorted, 5)).isEqualTo(2);
        assertThat(FirstOccurrence.indexOf(sorted, 9)).isEqualTo(4);
    }

    @Test
    void allElementsEqualToTarget() {
        assertThat(FirstOccurrence.indexOf(new int[] {4, 4, 4, 4}, 4)).isEqualTo(0);
    }

    @Test
    void duplicatesAtTheEnd() {
        assertThat(FirstOccurrence.indexOf(new int[] {1, 2, 6, 6}, 6)).isEqualTo(2);
    }

    @Test
    void returnsMinusOneWhenTargetIsAbsent() {
        int[] sorted = {1, 3, 5, 7};
        assertThat(FirstOccurrence.indexOf(sorted, 0)).isEqualTo(-1); // smaller than all
        assertThat(FirstOccurrence.indexOf(sorted, 4)).isEqualTo(-1); // between two values
        assertThat(FirstOccurrence.indexOf(sorted, 8)).isEqualTo(-1); // larger than all
    }

    @Test
    void emptyArray() {
        assertThat(FirstOccurrence.indexOf(new int[] {}, 1)).isEqualTo(-1);
    }

    @Test
    void singleElement() {
        assertThat(FirstOccurrence.indexOf(new int[] {5}, 5)).isEqualTo(0);
        assertThat(FirstOccurrence.indexOf(new int[] {5}, 4)).isEqualTo(-1);
        assertThat(FirstOccurrence.indexOf(new int[] {5}, 6)).isEqualTo(-1);
    }

    @Test
    void largeArray() {
        // 0, 0, 1, 1, 2, 2, ... : value v first appears at index 2 * v
        int[] sorted = IntStream.range(0, 1_000_000).map(i -> i / 2).toArray();
        assertThat(FirstOccurrence.indexOf(sorted, 0)).isEqualTo(0);
        assertThat(FirstOccurrence.indexOf(sorted, 123_456)).isEqualTo(246_912);
        assertThat(FirstOccurrence.indexOf(sorted, 499_999)).isEqualTo(999_998);
        assertThat(FirstOccurrence.indexOf(sorted, 500_000)).isEqualTo(-1);
    }
}
