package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class TopKFrequentTest {

    @Test
    void returnsMostFrequentFirst() {
        List<String> words = List.of("b", "a", "b", "c", "a", "b");
        assertThat(TopKFrequent.topK(words, 2)).containsExactly("b", "a");
        assertThat(TopKFrequent.topK(words, 1)).containsExactly("b");
    }

    @Test
    void frequencyWinsOverAlphabet() {
        assertThat(TopKFrequent.topK(List.of("zebra", "ant", "zebra"), 1)).containsExactly("zebra");
    }

    @Test
    void tiesAreOrderedAlphabetically() {
        List<String> words = List.of("pear", "apple", "fig", "pear", "apple", "kiwi");
        assertThat(TopKFrequent.topK(words, 4)).containsExactly("apple", "pear", "fig", "kiwi");
    }

    @Test
    void tieAtTheCutIsDecidedAlphabetically() {
        assertThat(TopKFrequent.topK(List.of("pear", "fig", "apple"), 2)).containsExactly("apple", "fig");
        assertThat(TopKFrequent.topK(List.of("d", "c", "b", "a", "d"), 3)).containsExactly("d", "a", "b");
    }

    @Test
    void kLargerThanTheNumberOfDifferentWordsReturnsAll() {
        assertThat(TopKFrequent.topK(List.of("x", "y", "x"), 10)).containsExactly("x", "y");
    }

    @Test
    void kZeroAndEmptyInputGiveEmptyList() {
        assertThat(TopKFrequent.topK(List.of("a", "b"), 0)).isEmpty();
        assertThat(TopKFrequent.topK(List.of(), 3)).isEmpty();
    }

    @Test
    void singleWord() {
        assertThat(TopKFrequent.topK(List.of("only"), 1)).containsExactly("only");
    }

    @Test
    void doesNotModifyTheInput() {
        List<String> words = new ArrayList<>(List.of("b", "a", "b"));

        TopKFrequent.topK(words, 1);

        assertThat(words).containsExactly("b", "a", "b");
    }
}
