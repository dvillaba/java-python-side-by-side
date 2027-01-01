package ch02;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;

class WordFrequencyTest {

    @Test
    void mostFrequentWordsComeFirst() {
        assertThat(WordFrequency.topWords("tea coffee tea milk tea coffee", 2))
                .containsExactly(new WordCount("tea", 3), new WordCount("coffee", 2));
    }

    @Test
    void tiesAreBrokenAlphabetically() {
        assertThat(WordFrequency.topWords("pear apple fig pear apple fig kiwi", 3))
                .containsExactly(
                        new WordCount("apple", 2), new WordCount("fig", 2), new WordCount("pear", 2));
    }

    @Test
    void countIsDescendingButTieBreakIsAscending() {
        assertThat(WordFrequency.topWords("b a c c", 3))
                .containsExactly(new WordCount("c", 2), new WordCount("a", 1), new WordCount("b", 1));
    }

    @Test
    void ignoresCaseAndReturnsLowerCase() {
        assertThat(WordFrequency.topWords("Java java JAVA Python", 1))
                .containsExactly(new WordCount("java", 3));
    }

    @Test
    void handlesAnyWhitespaceBetweenWords() {
        assertThat(WordFrequency.topWords("  one\ttwo \n two  ", 5))
                .containsExactly(new WordCount("two", 2), new WordCount("one", 1));
    }

    @Test
    void returnsAllWordsWhenThereAreFewerThanN() {
        assertThat(WordFrequency.topWords("b a", 5))
                .containsExactly(new WordCount("a", 1), new WordCount("b", 1));
    }

    @Test
    void zeroGivesEmptyList() {
        assertThat(WordFrequency.topWords("a b c", 0)).isEmpty();
    }

    @Test
    void nullOrBlankTextGivesEmptyList() {
        assertThat(WordFrequency.topWords(null, 3)).isEmpty();
        assertThat(WordFrequency.topWords("", 3)).isEmpty();
        assertThat(WordFrequency.topWords(" \n ", 3)).isEmpty();
    }

    @Test
    void negativeNIsRejected() {
        assertThatThrownBy(() -> WordFrequency.topWords("a b", -1))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
